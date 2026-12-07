"""Pipeline B: frozen ResNet50 features -> standardise -> ANOVA top-k -> classical classifier.

Hyper-parameters (k and a small grid per model) are chosen on the validation split by
macro F1; the chosen pipeline is refit on the training split and scored once on test.
"""

from __future__ import annotations

import itertools
import time
from dataclasses import dataclass, field

import numpy as np
from sklearn.base import clone
from sklearn.feature_selection import SelectKBest, f_classif
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .config import SEED
from .evaluation import scores
from .features import LogMel, int16_to_float, to_image
from .models import EXTRACTOR_DIM, create_extractor
from .store import ClipStore

K_GRID = (256, 512, 1024, 2048)


def extract_embeddings(store: ClipStore, device: str | None = None, batch_size: int = 64, extractor=None, log=print) -> np.ndarray:
    """2048-d ResNet50 average-pool features for every clip (no augmentation)."""
    import torch

    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    model = (extractor or create_extractor()).to(device)
    logmel = LogMel(device)
    n = len(store.index)
    out = np.empty((n, EXTRACTOR_DIM), dtype=np.float32)
    t0 = time.time()
    with torch.no_grad(), torch.autocast(device_type="cuda", enabled=device.startswith("cuda")):
        for s in range(0, n, batch_size):
            idx = np.arange(s, min(n, s + batch_size))
            wave = torch.from_numpy(int16_to_float(store.batch(idx))).to(device)
            out[idx] = model(to_image(logmel(wave))).float().cpu().numpy()
            if s // batch_size % 50 == 0:
                log(f"embeddings {s + len(idx)}/{n} ({time.time() - t0:.0f}s)")
    return out


def embed_waves(waves: np.ndarray, extractor, device: str, batch_size: int = 64) -> np.ndarray:
    """Same features for float waveforms already at 44.1 kHz, shape (n, 88200)."""
    import torch

    logmel = LogMel(device)
    out = []
    with torch.no_grad(), torch.autocast(device_type="cuda", enabled=device.startswith("cuda")):
        for s in range(0, len(waves), batch_size):
            w = torch.from_numpy(np.ascontiguousarray(waves[s : s + batch_size], dtype=np.float32)).to(device)
            out.append(extractor(to_image(logmel(w))).float().cpu().numpy())
    return np.concatenate(out) if out else np.zeros((0, EXTRACTOR_DIM), np.float32)


@dataclass
class Candidate:
    name: str
    estimator: object
    grid: dict = field(default_factory=dict)


def candidates(use_gpu: bool = False) -> list[Candidate]:
    from lightgbm import LGBMClassifier
    from sklearn.ensemble import RandomForestClassifier
    from sklearn.linear_model import LogisticRegression
    from sklearn.neighbors import KNeighborsClassifier
    from sklearn.svm import SVC
    from xgboost import XGBClassifier

    return [
        Candidate("logreg", LogisticRegression(max_iter=3000), {"C": [0.01, 0.1, 1.0]}),
        Candidate("knn", KNeighborsClassifier(n_neighbors=5, n_jobs=-1)),
        Candidate("svm_rbf", SVC(kernel="rbf", gamma="scale", random_state=SEED), {"C": [1.0, 10.0]}),
        Candidate("random_forest", RandomForestClassifier(n_estimators=500, n_jobs=-1, random_state=SEED)),
        Candidate(
            "xgboost",
            XGBClassifier(
                n_estimators=600,
                learning_rate=0.05,
                max_depth=6,
                subsample=0.8,
                colsample_bytree=0.8,
                tree_method="hist",
                device="cuda" if use_gpu else "cpu",
                random_state=SEED,
                n_jobs=-1,
            ),
        ),
        Candidate(
            "lightgbm",
            LGBMClassifier(
                n_estimators=600,
                learning_rate=0.05,
                num_leaves=31,
                subsample=0.8,
                subsample_freq=1,
                colsample_bytree=0.8,
                random_state=SEED,
                n_jobs=-1,
                verbose=-1,
            ),
        ),
    ]


def make_pipeline(estimator, k: int) -> Pipeline:
    return Pipeline(
        [("scale", StandardScaler()), ("select", SelectKBest(f_classif, k=min(k, EXTRACTOR_DIM))), ("clf", clone(estimator))]
    )


def search(cand: Candidate, x_tr, y_tr, x_va, y_va, k_grid=K_GRID, log=print) -> dict:
    """Try every (k, params) on the validation split; return the best by macro F1."""
    keys = list(cand.grid)
    combos = list(itertools.product(*[cand.grid[k] for k in keys])) or [()]
    best = None
    tried = []
    for k in k_grid:
        for combo in combos:
            params = dict(zip(keys, combo))
            pipe = make_pipeline(cand.estimator, k)
            pipe.set_params(**{f"clf__{p}": v for p, v in params.items()})
            t0 = time.time()
            pipe.fit(x_tr, y_tr)
            f1 = scores(y_va, pipe.predict(x_va))["f1"]
            tried.append({"k": k, **params, "val_f1": f1, "fit_seconds": round(time.time() - t0, 1)})
            log(f"  {cand.name} k={k} {params} val_f1={f1:.4f}")
            if best is None or f1 > best["val_f1"]:
                best = {"k": k, "params": params, "val_f1": f1}
    best["tried"] = tried
    return best


def final_pipeline(cand: Candidate, best: dict) -> Pipeline:
    pipe = make_pipeline(cand.estimator, best["k"])
    pipe.set_params(**{f"clf__{p}": v for p, v in best["params"].items()})
    if cand.name == "svm_rbf":
        pipe.set_params(clf__probability=True)
    return pipe
