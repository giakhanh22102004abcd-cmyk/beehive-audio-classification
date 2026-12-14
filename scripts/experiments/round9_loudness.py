"""Round 9 (lần 32): is a queenless hive louder than its own baseline? A probe with no fitting.

Source: Abdollahi et al. 2026 (arXiv 2609.37845, 3,285 hives): in 160 pairs matched on date, hour and
colony size, queenless clips are louder in every mel band, about 3 dB below 150 Hz and 1 dB at
the wing-beat peak. The shipped recipe leaves the level out (it depends on the microphone), but
the product subtracts every hive's own first 12 hours, which removes the microphone's gain.

Two scores, sign fixed in advance (louder = alarm), nothing is trained:
  level  mean level in dB of the clip
  low    level of the six lowest mel bands (level + mean of their band_mean)
Each goes through the product's steps: mean per hourly recording, minus the hive's own first
12 hours, causal 24-hour mean. Scored on the four SBCM hives: pooled AUROC of loss and of
recovery, and loss inside each hive. Control: the shipped recipe, leave one hive out (0.781).

RULE, FIXED BEFORE THE RUN (2026-12-14): a score is a SIGNAL only if its pooled weakest
(min of loss, recovery) is >= 0.65 AND loss inside every hive that can be scored is > 0.55.
A signal earns a later pre-registered round that adds it to the model; it changes nothing now.
Otherwise the finding does not carry over to these four hives and is recorded as such.
"""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")
import sys
sys.path.insert(0, ROOT + "/src")
import numpy as np, pandas as pd
from beehive.config import PROCESSED_DIR
from beehive.evaluation import auroc
from beehive.experiment import baseline_mask, load_data, ranking, smooth_by_hive, unit_table, SMOOTH_HOURS
from beehive.features import acoustic_names

names = acoustic_names()
table = unit_table(load_data(), "clip")
X = np.load(PROCESSED_DIR / "clip_acoustic.npy")[:, : len(names)]
level = X[:, names.index("level_db")]
low = level + X[:, [names.index(f"band_mean_{i}") for i in range(6)]].mean(axis=1)
rows = []
for name, v in (("level", level), ("low", low)):
    t = table.assign(v=v)
    rec = t.groupby("recording", as_index=False).agg(hive=("hive", "first"), time=("time", "first"), day=("day", "first"),
                                                     status=("status", "first"), y_state=("y_state_rec", "first"), v=("v", "mean"))
    rec["y_alarm"] = (rec["y_state"] != 0).astype(int)
    rec = rec.sort_values(["hive", "time"]).reset_index(drop=True)
    rec["baseline"] = baseline_mask(rec)
    own = rec["v"].to_numpy().copy()
    for h in rec["hive"].unique():
        m = (rec["hive"] == h).to_numpy()
        own[m] -= own[m & rec["baseline"].to_numpy()].mean()
    rec["score"] = smooth_by_hive(rec, own, SMOOTH_HOURS)
    row = {"score": name}
    for c in ("loss", "recovery"):
        row[c] = ranking(rec, "score", ci=False, contrast=c)["auroc"]
    row["weakest"] = min(row["loss"], row["recovery"])
    after = rec[~rec["baseline"]]
    for h, g in after.groupby("hive"):
        gl = g[g["status"].isin((0, 1, 2))]
        row[f"loss_{h}"] = auroc(gl["y_alarm"].to_numpy(), gl["score"].to_numpy())
        row[f"dB_{h}"] = g.loc[g["status"].isin((1, 2)), "score"].mean() - g.loc[g["status"] == 0, "score"].mean()
    inside = [row[k] for k in row if k.startswith("loss_S") and np.isfinite(row[k])]
    row["verdict"] = "SIGNAL" if row["weakest"] >= 0.65 and min(inside) > 0.55 else "does not carry over"
    rows.append(row)
out = pd.DataFrame(rows)
out.to_csv(ROOT + "/reports/tables/round9_loudness.csv", index=False, float_format="%.4f")
print(out.to_string(index=False, float_format="%.3f"))
