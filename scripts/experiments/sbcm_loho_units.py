"""Leave-one-hive-out on SBCM units: AUROC inside the held-out hive (queen problem vs queenright)."""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")  # the repository

import sys, json
sys.path.insert(0, ROOT + "/src")
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from beehive.config import STATE_INDEX
from beehive.features import clip_columns
from beehive.ml import make_pipeline, fit_model
k = int(sys.argv[1]); tmp = ROOT + "/data/tmp/"
s = json.load(open(ROOT + "/reports/final.json", encoding="utf-8"))["setting"]
X = np.load(tmp + f"sbcm_units{k}.npy")[:, clip_columns("motion")]; m = pd.read_csv(tmp + f"sbcm_units{k}.csv")
y = m.y_state.to_numpy(); prob = (y != STATE_INDEX["queenright"]).astype(int)
for h in sorted(m.hive.unique()):
    te = (m.hive == h).to_numpy()
    pipe = fit_model(make_pipeline(s["model"], s["params"]), X[~te], y[~te], m.hive.to_numpy()[~te])
    p = 1 - pipe.predict_proba(X[te])[:, STATE_INDEX["queenright"]]
    print(f"k={k} held-out {h}: AUROC inside hive {roc_auc_score(prob[te], p):.3f} (n={te.sum()})", flush=True)
