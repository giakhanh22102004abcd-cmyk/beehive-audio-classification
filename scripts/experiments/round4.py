"""Round 4 (SBCM only, NU-Hive dropped after round 3): front end x direction-stable features x model.

dev = leave-one-hive-out over S1 S3 S4 S5, per recording inside the held-out hive, mean of the
"loss" and "recovery" contrasts (same scorer as round 3). Bulić is not read here.

stable filter: inside the training fold only, the AUROC of every feature is measured in each
training hive separately; a feature is kept if every training hive agrees on its direction and
each is at least `thr` away from 0.5.

    python -I round4.py [--out round4.csv]
"""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")  # the repository

import sys, time, itertools
from pathlib import Path
sys.path.insert(0, ROOT + "/src")
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd
from scipy.stats import rankdata
from beehive.config import STATE_INDEX
from beehive.features import clip_columns
from beehive.ml import make_pipeline, fit_model
from round3 import hive_score, logit, STATUS, STEP

TMP = Path(ROOT + "/data/tmp")
MOTION = clip_columns("motion")
QR = STATE_INDEX["queenright"]
HIVES = ["S1", "S3", "S4", "S5"]


def load(front):
    if front == "raw":
        X, m = np.load(TMP / "sbcm_units2.npy"), pd.read_csv(TMP / "sbcm_units2.csv")
    else:
        X, m = np.load(TMP / f"{front}_sbcm.npy"), pd.read_csv(TMP / f"{front}_sbcm.csv")
    m["status"] = m.recording.map(STATUS)
    return X[:, MOTION], m


def auroc_columns(X, y):
    r = rankdata(X, axis=0)
    n1, n0 = y.sum(), len(y) - y.sum()
    return (r[y == 1].sum(0) - n1 * (n1 + 1) / 2) / (n1 * n0)


def stable_columns(X, m, thr):
    signs, mags = [], []
    for h in m.hive.unique():
        r = (m.hive == h).to_numpy()
        y = (m.y_state.to_numpy()[r] != 0).astype(int)
        a = auroc_columns(X[r], y) - 0.5
        signs.append(np.sign(a)); mags.append(np.abs(a))
    signs, mags = np.array(signs), np.array(mags)
    keep = (np.abs(signs.sum(0)) == len(signs)) & (mags.min(0) >= thr)
    if keep.sum() < 10:  # never fewer than 10: take the most consistent ones
        score = np.where(np.abs(signs.sum(0)) == len(signs), mags.min(0), -1)
        keep = np.zeros(X.shape[1], bool); keep[np.argsort(-score)[:10]] = True
    return np.flatnonzero(keep)


MODELS = {
    "blend": ("blend", {"logreg": {"C": 0.01}, "random_forest": {"min_samples_leaf": 15, "n_estimators": 200}}),
    "logreg_c0.001": ("logreg", {"C": 0.001}),
    "rf": ("random_forest", {"min_samples_leaf": 15, "n_estimators": 200}),
}


def evaluate(front, stable, model, X, m):
    name, params = MODELS[model]
    params = {**params, "_balance": "hive"}
    res, kept = {}, []
    for h in HIVES:
        te = (m.hive == h).to_numpy()
        tr = np.flatnonzero(~te)[::STEP]
        cols = np.arange(X.shape[1]) if stable == "off" else stable_columns(X[tr], m.iloc[tr], float(stable))
        kept.append(len(cols))
        pipe = fit_model(make_pipeline(name, params), X[tr][:, cols], m.y_state.to_numpy()[tr], m.hive.to_numpy()[tr])
        res[h], _ = hive_score(m[te], logit(1 - pipe.predict_proba(X[te][:, cols])[:, QR]))
    return {"front": front, "stable": stable, "model": model, **{f"h_{h}": round(v, 4) for h, v in res.items()},
            "sbcm_score": round(float(np.mean(list(res.values()))), 4), "worst": round(min(res.values()), 4),
            "n_features": int(np.mean(kept))}


if __name__ == "__main__":
    out = TMP / (sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "round4.csv")
    rows, t0 = [], time.time()
    for front in ("raw", "n2"):
        X, m = load(front)
        for stable, model in itertools.product(("off", "0", "0.03", "0.06"), MODELS):
            r = evaluate(front, stable, model, X, m)
            rows.append(r)
            pd.DataFrame(rows).to_csv(out, index=False)
            print(f"[{time.time() - t0:.0f}s] " + " ".join(f"{k}={v}" for k, v in r.items()), flush=True)
