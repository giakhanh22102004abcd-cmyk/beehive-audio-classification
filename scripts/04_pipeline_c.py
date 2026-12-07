"""Pipeline C (ensemble): soft voting of the two best end-to-end models.

    python scripts/04_pipeline_c.py

The report fixes the pair (RegNetY-040 + EfficientNet-B3); this script also records which two
models have the best *validation* F1 in this rewrite, so the choice can be checked.
"""

import _bootstrap  # noqa: F401

import json

import numpy as np
import pandas as pd

from beehive.config import CLASS_KEYS, REPORTS_DIR, TABLES_DIR
from beehive.evaluation import bootstrap_f1, scores, soft_vote

PAIR = ("regnety_040", "efficientnet_b3")

if __name__ == "__main__":
    a_dir = REPORTS_DIR / "pipeline_a"
    results = {p.stem.replace("_result", ""): json.loads(p.read_text(encoding="utf-8")) for p in a_dir.glob("*_result.json")}
    by_val = sorted((r for r in results.values() if r["model"] != "cnn1d"), key=lambda r: -r["val_f1"])
    preds = {}
    for name in PAIR:
        preds[name] = pd.read_csv(a_dir / f"{name}_test.csv")
    ids = preds[PAIR[0]]["clip_id"].to_numpy()
    for name in PAIR[1:]:
        if not np.array_equal(ids, preds[name]["clip_id"].to_numpy()):
            raise ValueError("test predictions are not aligned")
    cols = [f"p_{k}" for k in CLASS_KEYS]
    proba = soft_vote([preds[n][cols].to_numpy() for n in PAIR])
    y = preds[PAIR[0]]["y"].to_numpy()
    s = scores(y, proba.argmax(1))
    lo, hi = bootstrap_f1(y, proba.argmax(1))
    out = pd.DataFrame(proba, columns=cols)
    out.insert(0, "clip_id", ids)
    out.insert(1, "y", y)
    (REPORTS_DIR / "predictions").mkdir(parents=True, exist_ok=True)
    out.to_csv(REPORTS_DIR / "predictions" / "C_ensemble_test.csv", index=False)
    row = {
        "model": "+".join(PAIR),
        **{f"test_{m}": v for m, v in s.items()},
        "test_f1_ci_low": lo,
        "test_f1_ci_high": hi,
        "best_two_by_val": "+".join(r["model"] for r in by_val[:2]),
    }
    pd.DataFrame([row]).to_csv(TABLES_DIR / "pipeline_c.csv", index=False)
    print(json.dumps(row, indent=1))
