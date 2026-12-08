"""SBCM clip vectors over k consecutive 5-s windows (k=2: 10-s units, like a Bulić file)."""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")  # the repository

import sys
sys.path.insert(0, ROOT + "/src")
import numpy as np, pandas as pd
from beehive.features import clip_vector

k = int(sys.argv[1]); root = ROOT + "/data/processed/"
w = pd.read_csv(root + "windows.csv")
rec = pd.read_csv(root + "recordings.csv")
F = np.load(root + "feat_acoustic.npy", mmap_mode="r")
sb = w[w.recording.isin(rec.loc[rec.dataset == "sbcm", "recording"])]
units, rows = [], []
for cid, g in sb.groupby("clip_id", sort=True):
    idx = g.window_id.to_numpy()
    for j in range(0, len(idx) - k + 1, k):
        units.append(clip_vector(F[idx[j:j + k]]))
        rows.append((cid, g.recording.iloc[0], j // k))
meta = pd.DataFrame(rows, columns=["clip_id", "recording", "part"]).merge(
    rec[["recording", "hive", "device", "time", "state", "y_state"]], on="recording", how="left")
np.save(ROOT + f"/data/tmp/sbcm_units{k}.npy", np.stack(units).astype(np.float32))
meta.to_csv(ROOT + f"/data/tmp/sbcm_units{k}.csv", index=False)
print(len(meta), "units;", meta.groupby(["hive", "state"]).size().unstack(fill_value=0).to_string())
