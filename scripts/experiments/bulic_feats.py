"""Window features for the Bulić 2026 set, same extractor as the store. Writes an npz."""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")  # the repository

import sys, re
from pathlib import Path
sys.path.insert(0, ROOT + "/src")
import numpy as np, pandas as pd
from beehive.audio import load, split_windows
from beehive.features import Acoustic, acoustic_features

root = Path(sys.argv[1]); out = Path(sys.argv[2])
SESS = {1:(4,"QR"),2:(3,"QR"),3:(4,"QR"),4:(4,"QR"),5:(2,"QR"),6:(2,"QR"),7:(1,"QR"),8:(1,"QR"),9:(1,"QR"),
        10:(4,"QL"),11:(4,"QL"),12:(2,"QL"),13:(1,"QL"),14:(1,"QL")}
rows, feats = [], []
ex = Acoustic("cpu")
for w in sorted(root.glob("data_sound/session_*/*.wav")):
    s = int(w.parent.name.split("_")[1])
    m = re.match(r"(\d{8}T\d{6})_esp32-(\d+)_seq(\d+)", w.stem)
    y = load(w)
    wins = split_windows(y)
    f = acoustic_features(wins, ex)
    feats.append(f)
    rows.append(dict(file=w.name, session=s, hive=SESS[s][0], ql=int(SESS[s][1] == "QL"), station=int(m.group(2)),
                     time=pd.Timestamp(m.group(1)), n_windows=len(wins), rms=float(np.sqrt(np.mean(y**2)))))
meta = pd.DataFrame(rows)
np.savez(out, feats=np.array(feats, dtype=object), meta=meta.to_records(index=False))
meta.to_csv(out.with_suffix(".csv"), index=False)
print(meta.groupby(["session", "hive", "station", "ql"]).size().to_string())
print("windows per file", meta.n_windows.value_counts().to_dict())
