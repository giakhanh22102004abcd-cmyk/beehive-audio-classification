"""Fit the shipped recipe on SBCM units of k windows, score Bulić inside (hive, station)."""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")  # the repository

import sys, json, time
sys.path.insert(0, ROOT + "/src")
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from beehive.config import STATE_INDEX
from beehive.features import clip_columns, clip_vector
from beehive.ml import make_pipeline, fit_model

k = int(sys.argv[1]); balance = len(sys.argv) > 2 and sys.argv[2] == "hive"
tmp = ROOT + "/data/tmp/"
final = json.load(open(ROOT + "/reports/final.json", encoding="utf-8"))
params = dict(final["setting"]["params"]) if "setting" in final else None
print("recipe", final.get("setting"))
cols = clip_columns("motion")
X = np.load(tmp + f"sbcm_units{k}.npy")[:, cols]; meta = pd.read_csv(tmp + f"sbcm_units{k}.csv")
if balance:
    params = {**params, "_balance": "hive"}
t0 = time.time()
pipe = fit_model(make_pipeline(final["setting"]["model"], params), X, meta.y_state.to_numpy(), meta.hive.to_numpy())
print(f"fit {time.time()-t0:.0f}s on {X.shape}")
d = np.load(tmp + "bulic_feats.npz", allow_pickle=True)
b = pd.DataFrame.from_records(d["meta"])
Xb = np.stack([clip_vector(f) for f in d["feats"]])[:, cols]
b["p_alarm"] = 1 - pipe.predict_proba(Xb)[:, STATE_INDEX["queenright"]]
good = b[~b.session.isin([1, 2])]
st = [roc_auc_score(g.ql, g.p_alarm) for _, g in good.groupby(["hive", "station"]) if g.ql.nunique() == 2]
print(f"k={k} balance={balance}: pooled {roc_auc_score(good.ql, good.p_alarm):.3f}  strata {np.round(st,3)} mean {np.mean(st):.3f}  mean p_alarm {good.p_alarm.mean():.2f}")
