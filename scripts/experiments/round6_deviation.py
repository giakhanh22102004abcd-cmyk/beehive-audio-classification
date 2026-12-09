"""Round 6 (lần 29): learn the deviation from the hive's own baseline, instead of subtracting it afterwards.

Pre-registered before the run (the rule is fixed here and not changed after seeing numbers):
  control  A  = shipped recipe: motion features -> blend (logistic C=0.01 + random forest leaf 15), then the
               hive's first-12-h mean is subtracted from the logit and the score is averaged over the last 24 h.
  candidate B = the same blend trained on x - mean(x over the hive's own first 12 h), no logit subtraction,
               same 24-h average. The baseline uses no label: only the first 12 hours of each hive.
Test: leave-one-hive-out over S1, S3, S4, S5 (each hive unseen). Scored per hour (one recording), pooled over
the four held-out hives with one threshold, AUROC for "loss" (queenless vs queenright after the baseline) and
"recovery" (rejecting vs queenright). robust = min(loss, recovery).
Adopt B only if robust(B) >= robust(A) + 0.03 AND robust(B) >= 0.60. Otherwise B is recorded as a loss.
"""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")  # the repository

import sys, json, time
sys.path.insert(0, ROOT + "/src")
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from beehive.features import clip_columns
from beehive.ml import make_pipeline, fit_model

TMP = ROOT + "/data/tmp/"
COLS = clip_columns("motion")
SETTING = json.load(open(ROOT + "/reports/final.json", encoding="utf-8"))["setting"]
HIVES = ["S1", "S3", "S4", "S5"]
BASE_H, SMOOTH_H = 12, 24


def load():
    m = pd.read_csv(TMP + "n2_sbcm.csv", parse_dates=["time"])
    X = np.load(TMP + "n2_sbcm.npy")[:, COLS].astype(np.float32)
    return X, m


def baseline_mask(m):
    first = m.groupby("hive").time.transform("min")
    return ((m.time - first) < pd.Timedelta(hours=BASE_H)).to_numpy()


def centre(X, m, base):
    Xc = X.copy()
    for h in HIVES:
        idx = (m.hive == h).to_numpy()
        Xc[idx] = X[idx] - X[idx & base].mean(axis=0)
    return Xc


def fit(X, m):
    params = {**SETTING["params"], "_balance": "hive"}
    return fit_model(make_pipeline(SETTING["model"], params), X, m.y_state.to_numpy(), m.hive.to_numpy())


def hourly(m, p):
    """Mean probability of the 10-s units of each recording, then the trailing 24-h mean per hive."""
    r = pd.DataFrame({"hive": m.hive.values, "time": m.time.values, "rec": m.recording.values, "p": p, "y": m.y_state.values})
    r = r.groupby(["hive", "rec"], as_index=False).agg(time=("time", "first"), p=("p", "mean"), y=("y", "first"))
    r = r.sort_values(["hive", "time"])
    r["s"] = 0.0
    for h, g in r.groupby("hive"):
        t = g.time.values.astype("datetime64[s]").astype(np.int64)
        vals = g.p.values
        out = np.array([vals[(t > ti - SMOOTH_H * 3600) & (t <= ti)].mean() for ti in t])
        r.loc[g.index, "s"] = out
    return r


def logit(p):
    p = np.clip(p, 1e-6, 1 - 1e-6)
    return np.log(p / (1 - p))


def score(r, mode):
    """mode 'A': subtract the hive's first-12-h mean from the logit before the 24-h average; 'B': no change."""
    out = r.copy()
    if mode == "A":
        z = logit(out.p.values)
        base_mask = out.groupby("hive").time.transform(lambda s: (s - s.min()) < pd.Timedelta(hours=BASE_H)).values
        for h in HIVES:
            idx = (out.hive == h).values
            z[idx] = z[idx] - z[idx & base_mask].mean()
        out["p"] = z
        for h, g in out.groupby("hive"):
            t = g.time.values.astype("datetime64[s]").astype(np.int64)
            v = g.p.values
            out.loc[g.index, "s"] = [v[(t > ti - SMOOTH_H * 3600) & (t <= ti)].mean() for ti in t]
    return out


def contrast_auroc(r, positive):
    """Pooled AUROC over hours after the baseline: positive vs queenright only."""
    keep = r.y.isin([0, positive]) & ~r.is_base
    y = (r.y[keep] == positive).astype(int)
    return roc_auc_score(y, r.s[keep]) if y.nunique() == 2 else float("nan")


def main():
    t0 = time.time()
    X, m = load()
    base = baseline_mask(m)
    Xc = centre(X, m, base)
    rows = []
    results = {}
    for name, feat, mode in (("A shipped (logit minus baseline)", X, "A"), ("B learned deviation", Xc, "B")):
        parts = []
        for h in HIVES:
            te = (m.hive == h).values
            pipe = fit(feat[~te], m[~te].reset_index(drop=True))
            p = 1 - pipe.predict_proba(feat[te])[:, QR]
            r = hourly(m[te].reset_index(drop=True), p)
            parts.append(r)
            print(f"[{time.time()-t0:.0f}s] {name}: held-out {h} fitted", flush=True)
        R = pd.concat(parts, ignore_index=True)
        R["is_base"] = R.groupby("hive").time.transform(lambda s: (s - s.min()) < pd.Timedelta(hours=BASE_H)).values
        R = score(R, mode)
        loss = contrast_auroc(R, 1)
        rec = contrast_auroc(R, 2)
        results[mode] = (loss, rec)
        rows.append({"model": name, "loss": round(loss, 4), "recovery": round(rec, 4), "robust": round(min(loss, rec), 4)})
        print(f"  {name}: loss {loss:.3f}, recovery {rec:.3f}, robust {min(loss, rec):.3f}", flush=True)
    A = rows[0]["robust"]; B = rows[1]["robust"]
    verdict = "ADOPT" if (B >= A + 0.03 and B >= 0.60) else "LOSS: keep shipped recipe"
    rows.append({"model": "decision", "loss": "", "recovery": "", "robust": verdict})
    pd.DataFrame(rows).to_csv(ROOT + "/reports/tables/round6_deviation.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))


QR = 0  # queenright index (STATE_INDEX): alarm probability = 1 - P(queenright)

if __name__ == "__main__":
    main()
