"""[variant C: features standardised inside each hive] Does training on more hives help on hives and sites the model never heard?

Fixed recipe (the shipped one): motion features, logistic regression C=0.01 + random forest
(leaf 15) voting. All sources use the same norm2 preprocessing and 10-second units.

E1  new site: fit on SBCM (T0) or SBCM + NU-Hive (T1), score Bulić 2026 inside (hive, device).
E2  leave one hive out over the 6 training hives, with and without NU-Hive in training.
"""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")  # the repository

import sys, json, time
sys.path.insert(0, ROOT + "/src")
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from beehive.config import STATE_INDEX
from beehive.features import clip_columns
from beehive.ml import make_pipeline, fit_model

TMP = ROOT + "/data/tmp/"
COLS = clip_columns("motion")
SETTING = json.load(open(ROOT + "/reports/final.json", encoding="utf-8"))["setting"]
QR = STATE_INDEX["queenright"]


def per_group(X, groups):
    """Standardise every feature inside each group (a hive on one device); no labels used."""
    X = X.astype(np.float64).copy()
    for g in np.unique(groups):
        r = groups == g
        X[r] = (X[r] - X[r].mean(0)) / np.maximum(X[r].std(0), 1e-6)
    return X.astype(np.float32)


def part(name):
    m = pd.read_csv(TMP + f"n2_{name}.csv")
    X = np.load(TMP + f"n2_{name}.npy")[:, COLS]
    g = (m.hive + "/" + m.device.astype(str)).to_numpy()
    if name == "bulic":  # the bad sessions 1-2 are dropped before the groups are measured
        keep = ~m.session.isin([1, 2]).to_numpy()
        X, m, g = X[keep], m[keep].reset_index(drop=True), g[keep]
    return per_group(X, g), m


def fit(X, m, balance=True):
    params = {**SETTING["params"], **({"_balance": "hive"} if balance else {})}
    return fit_model(make_pipeline(SETTING["model"], params), X, m.y_state.to_numpy(), m.hive.to_numpy())


def p_alarm(pipe, X):
    return 1 - pipe.predict_proba(X)[:, QR]


def bulic_scores(pipe, Xb, mb):
    g = mb[~mb.session.isin([1, 2])].copy()
    g["p"] = p_alarm(pipe, Xb[g.index.to_numpy()])
    y = (g.y_state != 0).astype(int)
    strata = {f"{h}/{d}": roc_auc_score((s.y_state != 0), s.p) for (h, d), s in g.groupby(["hive", "device"]) if s.y_state.nunique() == 2}
    return {"pooled": roc_auc_score(y, g.p), **strata, "strata_mean": float(np.mean(list(strata.values()))), "mean_p": float(g.p.mean())}


def main():
    Xs, ms = part("sbcm"); Xn, mn = part("nuhive"); Xb, mb = part("bulic")
    X1 = np.vstack([Xs, Xn]); m1 = pd.concat([ms, mn], ignore_index=True)
    rows = []
    t0 = time.time()
    for name, X, m in (("T0 SBCM, 4 hives", Xs, ms), ("T1 SBCM + NU-Hive, 6 hives", X1, m1)):
        for balance in (True, False):
            r = bulic_scores(fit(X, m, balance), Xb, mb)
            rows.append({"test": "E1 Bulić 2026", "train": name, "balance": balance, **r})
            print(f"[{time.time()-t0:.0f}s] E1 {name} balance={balance}: " + ", ".join(f"{k} {v:.3f}" for k, v in r.items()), flush=True)
    for h in ["N1", "N3", "S1", "S3", "S4", "S5"]:
        te = (m1.hive == h).to_numpy()
        y = (m1.y_state[te] != 0).astype(int)
        for name, keep in (("without NU-Hive", (m1.source == "sbcm").to_numpy()), ("with NU-Hive", np.ones(len(m1), bool))):
            tr = keep & ~te
            pipe = fit(X1[tr], m1[tr].reset_index(drop=True))
            a = roc_auc_score(y, p_alarm(pipe, X1[te]))
            rows.append({"test": f"E2 held-out {h}", "train": name, "balance": True, "pooled": a, "n_train_hives": m1[tr].hive.nunique()})
            print(f"[{time.time()-t0:.0f}s] E2 held-out {h} {name} ({m1[tr].hive.nunique()} hives): AUROC inside hive {a:.3f}", flush=True)
    pd.DataFrame(rows).to_csv(TMP + "more_hives_center.csv", index=False)


if __name__ == "__main__":
    main()
