"""Score the Bulić clips with a fitted state model; AUROC pooled and inside (hive, station)."""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")  # the repository

import sys
sys.path.insert(0, ROOT + "/src")
import joblib, numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from beehive.config import STATE_INDEX
from beehive.features import clip_columns, clip_vector

d = np.load(sys.argv[1], allow_pickle=True)
meta = pd.DataFrame.from_records(d["meta"])
X = np.stack([clip_vector(f) for f in d["feats"]])
gbm = joblib.load(ROOT + "/models/nghe_to/gbm.joblib")
cols = clip_columns(gbm.get("family", "acoustic"))
p = gbm["state"].predict_proba(X[:, cols])
meta["p_alarm"] = 1 - p[:, STATE_INDEX["queenright"]]

def report(m, tag):
    good = m[~m.session.isin([1, 2])]
    print(f"[{tag}] pooled AUROC {roc_auc_score(m.ql, m.p_alarm):.3f}  without bad sessions 1-2 {roc_auc_score(good.ql, good.p_alarm):.3f}")
    strata = []
    for (h, s), g in good.groupby(["hive", "station"]):
        if g.ql.nunique() == 2:
            a = roc_auc_score(g.ql, g.p_alarm); strata.append(a)
            print(f"   hive {h} station {s}: n={len(g)} QL={g.ql.sum()} AUROC {a:.3f}")
    print(f"   mean inside hive+station {np.mean(strata):.3f}")
    print("   per session mean p_alarm:", good.groupby(["session", "ql"]).p_alarm.mean().round(3).to_dict())
report(meta, "shipped model, no mark")
