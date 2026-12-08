"""Round 3: factor test over the 6 training hives (SBCM S1 S3 S4 S5, NU-Hive N1 N3).

Every recipe is scored by leave-one-hive-out, inside the held-out hive, per recording (the
units of a recording are averaged on the logit scale): SBCM hives by the mean of the "loss"
(status 0 vs 1+2) and "recovery" (3 vs 1+2) contrasts, NU-Hive hives by their queenless day vs
queenright day. dev = mean of the SBCM mean and the NU-Hive mean. Bulić is not read here.

    python -I round3.py [--only front=p2,...] [--out round3.csv]
"""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")  # the repository

import sys, itertools, json, time
from pathlib import Path
sys.path.insert(0, ROOT + "/src")
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from beehive.config import STATE_INDEX
from beehive.features import clip_columns
from beehive.ml import make_pipeline, fit_model

TMP = Path(ROOT + "/data/tmp")
MOTION = clip_columns("motion")
QR = STATE_INDEX["queenright"]
STATUS = pd.read_csv(ROOT + "/data/processed/recordings.csv").set_index("recording")["status"]
HIVES = ["S1", "S3", "S4", "S5", "N1", "N3"]
STEP = 3  # train on every third unit: neighbouring 10-second units are near copies


def per_group(X, groups):
    X = X.astype(np.float64).copy()
    for g in np.unique(groups):
        r = groups == g
        X[r] = (X[r] - X[r].mean(0)) / np.maximum(X[r].std(0), 1e-6)
    return X.astype(np.float32)


def load(front, modspec, per_hive):
    Xs, ms = [], []
    for src in ("sbcm", "nuhive"):
        m = pd.read_csv(TMP / f"{front}_{src}.csv")
        X = np.load(TMP / f"{front}_{src}.npy")[:, MOTION]
        if modspec:
            X = np.hstack([X, np.load(TMP / f"p2mod_{src}.npy")])
        if per_hive:
            X = per_group(X, (m.hive + "/" + m.device.astype(str)).to_numpy())
        Xs.append(X); ms.append(m)
    m = pd.concat(ms, ignore_index=True)
    m["status"] = m.recording.map(STATUS)
    return np.vstack(Xs), m


def logit(p):
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p))


def hive_score(m, s):
    """Per-recording score inside one hive: SBCM mean of loss and recovery AUROC; NU-Hive one contrast."""
    r = pd.DataFrame({"rec": m.recording.to_numpy(), "s": s, "y": m.y_state.to_numpy(), "status": m.status.to_numpy()})
    r = r.groupby("rec").agg(s=("s", "mean"), y=("y", "first"), status=("status", "first"))
    if r.status.notna().any():  # SBCM
        out = []
        prob = r[r.status.isin([1, 2])]
        for base in (0, 3):
            ok = r[r.status == base]
            if len(ok) >= 3 and len(prob) >= 3:
                out.append(roc_auc_score(np.r_[np.zeros(len(ok)), np.ones(len(prob))], np.r_[ok.s, prob.s]))
        return float(np.mean(out)), out
    return roc_auc_score(r.y != 0, r.s), []


def evaluate(cfg, cache):
    key = (cfg["front"], cfg["modspec"], cfg["per_hive"])
    if key not in cache:
        cache.clear(); cache[key] = load(*key)
    X, m = cache[key]
    params = {"logreg": {"C": 0.01}, "random_forest": {"min_samples_leaf": 15, "n_estimators": 200}, "_balance": "hive"}
    if cfg["target"] == "alarm":
        params["_target"] = "alarm"
    res = {}
    for h in HIVES:
        te = (m.hive == h).to_numpy()
        allowed = np.ones(len(m), bool) if cfg["nuhive"] else (m.source == "sbcm").to_numpy()
        tr = np.flatnonzero(allowed & ~te)[::STEP]
        pipe = fit_model(make_pipeline("blend", params), X[tr], m.y_state.to_numpy()[tr], m.hive.to_numpy()[tr])
        s = logit(1 - pipe.predict_proba(X[te])[:, QR])
        res[h], _ = hive_score(m[te], s)
    sb, nu = np.mean([res[h] for h in HIVES[:4]]), np.mean([res[h] for h in HIVES[4:]])
    return {**cfg, **{f"h_{h}": round(v, 4) for h, v in res.items()}, "sbcm_score": round(sb, 4), "nu_score": round(nu, 4),
            "dev": round((sb + nu) / 2, 4), "worst": round(min(res.values()), 4)}


def grid(only):
    space = {"front": ["n2", "p2"], "modspec": [False, True], "per_hive": [False, True], "nuhive": [False, True], "target": ["state", "alarm"]}
    for vals in itertools.product(*space.values()):
        cfg = dict(zip(space, vals))
        if cfg["modspec"] and cfg["front"] != "p2":
            continue
        if all(str(cfg[k]) == v for k, v in only.items()):
            yield cfg


if __name__ == "__main__":
    only = dict(kv.split("=") for kv in sys.argv[sys.argv.index("--only") + 1].split(",")) if "--only" in sys.argv else {}
    out = TMP / (sys.argv[sys.argv.index("--out") + 1] if "--out" in sys.argv else "round3.csv")
    done = pd.read_csv(out) if out.exists() else pd.DataFrame()
    rows, cache, t0 = done.to_dict("records"), {}, time.time()
    seen = {json.dumps({k: str(r[k]) for k in ("front", "modspec", "per_hive", "nuhive", "target")}) for r in rows}
    for cfg in sorted(grid(only), key=lambda c: (c["front"], c["modspec"], c["per_hive"])):
        if json.dumps({k: str(v) for k, v in cfg.items()}) in seen:
            continue
        r = evaluate(cfg, cache)
        rows.append(r)
        pd.DataFrame(rows).to_csv(out, index=False)
        print(f"[{time.time() - t0:.0f}s] " + " ".join(f"{k}={v}" for k, v in r.items()), flush=True)
