"""Round 5: how the hourly scores of the shipped model are combined (no training).

Replays the held-out predictions (reports/predictions/final_{hive,device}.csv) with:
  mark    sub   = minus the mean of the hive's first 12 h (shipped)
          z     = minus the mean, divided by the spread of those hours (floor: median spread of the other hives)
          med   = minus the median
  window  24 / 36 / 48 hours, causal
  stat    mean (shipped) / median
Pick rule (round 1's): robust = min over (unseen hive, unseen recorder) of min(loss, recovery), pooled AUROC.
Also: hours from the first problem hour to the first alarm at the "watch" line (80 % specificity,
threshold taken from the other hives).
"""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")  # the repository

import sys, itertools
sys.path.insert(0, ROOT + "/src")
import numpy as np, pandas as pd
from beehive.experiment import logit, ranking

P = ROOT + "/reports/predictions/"


def mark_score(rec, how):
    z = logit(rec.p_alarm.to_numpy())
    out = np.empty(len(z))
    spreads = {h: z[(rec.hive == h).to_numpy() & rec.baseline.to_numpy()].std() for h in rec.hive.unique()}
    for h in rec.hive.unique():
        m = (rec.hive == h).to_numpy()
        b = z[m & rec.baseline.to_numpy()]
        centre = np.median(b) if how == "med" else b.mean()
        out[m] = z[m] - centre
        if how == "z":
            floor = np.median([s for k, s in spreads.items() if k != h])
            out[m] /= max(b.std(), floor)
    return out


def smooth(rec, v, hours, stat):
    out = np.empty(len(v))
    t = rec.time.to_numpy().astype("datetime64[s]").astype(np.int64)
    for h in rec.hive.unique():
        idx = np.flatnonzero((rec.hive == h).to_numpy())
        idx = idx[np.argsort(t[idx])]
        for j, i in enumerate(idx):
            w = idx[(t[idx] > t[i] - hours * 3600) & (t[idx] <= t[i])]
            out[i] = np.median(v[w]) if stat == "median" else v[w].mean()
    return out


def delay(rec, col, spec=0.8):
    """Median hours from the first problem hour to the first alarm, threshold from the other hives."""
    out = []
    for h in rec.hive.unique():
        other = rec[(rec.hive != h) & ~rec.baseline & (rec.y_alarm == 0)]
        thr = np.quantile(other[col], spec)
        g = rec[(rec.hive == h)].sort_values("time")
        first = g[g.y_alarm == 1]
        if first.empty:
            continue
        t0 = first.time.iloc[0]
        hit = g[(g.time >= t0) & (g[col] > thr)]
        out.append((hit.time.iloc[0] - t0).total_seconds() / 3600 if len(hit) else np.nan)
    return float(np.nanmedian(out)) if out else np.nan, int(np.isnan(out).sum())


rows = []
data = {k: pd.read_csv(P + f"final_{k}.csv", parse_dates=["time"]) for k in ("hive", "device")}
for how, hours, stat in itertools.product(("sub", "z", "med"), (24, 36, 48), ("mean", "median")):
    r = {"mark": how, "hours": hours, "stat": stat}
    for k, rec in data.items():
        rec = rec.sort_values(["hive", "time"]).reset_index(drop=True)
        rec["s"] = smooth(rec, mark_score(rec, how), hours, stat)
        for c in ("all", "loss", "recovery"):
            q = ranking(rec, "s", ci=False, contrast=c)
            r[f"{k}_{c}"] = round(q["auroc"], 4)
            r[f"{k}_{c}_inside"] = round(q["auroc_within_hive"], 4)
        r[f"{k}_delay_h"], r[f"{k}_missed"] = delay(rec, "s")
    r["robust"] = min(r["hive_loss"], r["hive_recovery"], r["device_loss"], r["device_recovery"])
    rows.append(r)
    print(" ".join(f"{k}={v}" for k, v in r.items() if "inside" not in k), flush=True)
pd.DataFrame(rows).to_csv(ROOT + "/data/tmp/round5.csv", index=False)
