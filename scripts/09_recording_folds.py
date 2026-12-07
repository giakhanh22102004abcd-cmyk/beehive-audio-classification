"""The web app's model on recordings it has not heard, from hive days it has: five folds by recording.

    python scripts/09_recording_folds.py

Run after scripts/02_pipeline_b.py. The 35 recordings are dealt into five folds (whole recordings,
every class in every fold). For each fold the app's model is refit without it and judges it, so
every recording gets a verdict from a model that never heard that recording. The model has heard
other recordings of the same hive on the same day: this is the easier question. The harder one, a
hive day never heard, is scripts/02_pipeline_b.py (step 3) and scripts/08_cross_session.py.

Also measured here: the "not sure" rule of ``beehive.inference.verdict`` (how many verdicts it
flags, and how many of the wrong ones are among them).

Writes models/leave_recording_out/fold<i>.joblib (reused by 06_web_samples.py),
reports/tables/leave_recording_out.csv and leave_recording_out_recordings.csv.
"""

import _bootstrap  # noqa: F401

import json

import joblib
import numpy as np
import pandas as pd
from sklearn.model_selection import StratifiedGroupKFold

from beehive.config import CLASS_KEYS, MODELS_DIR, PROCESSED_DIR, SEED, TABLES_DIR
from beehive.hybrid import candidates, final_pipeline
from beehive.inference import BUNDLE_PATH, verdict
from beehive.evaluation import scores
from beehive.store import ClipStore

FOLDS = 5
OUT_DIR = MODELS_DIR / "leave_recording_out"


def main():
    store = ClipStore()
    x = np.load(PROCESSED_DIR / "embeddings_resnet50.npy")
    y = store.y
    recs = store.index["recording"].to_numpy()
    sessions = store.index["session"].to_numpy()
    bundle = joblib.load(BUNDLE_PATH)
    row = pd.read_csv(TABLES_DIR / "pipeline_b.csv").sort_values("val_f1", ascending=False).iloc[0]
    assert row["model"] == bundle["model_name"], "the bundle and pipeline_b.csv disagree; rerun 02_pipeline_b.py"
    cand = {c.name: c for c in candidates(False)}[row["model"]]
    best = {"k": int(row["k"]), "params": json.loads(row["params"])}
    threshold = float(bundle.get("uncertain_below", 0.6))
    rules = bundle.get("verdict_rules")

    OUT_DIR.mkdir(parents=True, exist_ok=True)
    rows_f, rows_r = [], []
    split = StratifiedGroupKFold(n_splits=FOLDS, shuffle=True, random_state=SEED).split(x, y, recs)
    for i, (tr, te) in enumerate(split):
        pipe = final_pipeline(cand, best).fit(x[tr], y[tr])
        held = sorted(set(recs[te]))
        joblib.dump({"model_name": row["model"], "k": best["k"], "params": best["params"], "fold": i,
                     "recordings": held, "pipeline": pipe}, OUT_DIR / f"fold{i}.joblib", compress=3)
        proba = pipe.predict_proba(x[te])
        pred = proba.argmax(1)
        s = scores(y[te], pred)
        rows_f.append({"fold": i, "recordings": len(held), "clips": int(len(te)), "accuracy": s["accuracy"], "f1": s["f1"]})
        for r in held:
            m = recs[te] == r
            sure = (proba[m].max(1) >= threshold).tolist()
            true_v = verdict([CLASS_KEYS[j] for j in y[te][m]], rules)
            pred_v = verdict([CLASS_KEYS[j] for j in pred[m]], rules, sure=sure)
            rows_r.append({"fold": i, "session": sessions[te][m][0], "recording": r, "clips": int(m.sum()),
                           "clip_accuracy": round(float(np.mean(pred[m] == y[te][m])), 4),
                           "true": true_v["status"], "pred": pred_v["status"], "confident": pred_v["confident"]})
        print(f"fold {i}: {len(held)} recordings, clip accuracy {s['accuracy']:.4f}, macro F1 {s['f1']:.4f}")
    pd.DataFrame(rows_f).to_csv(TABLES_DIR / "leave_recording_out.csv", index=False)
    df = pd.DataFrame(rows_r)
    df.to_csv(TABLES_DIR / "leave_recording_out_recordings.csv", index=False)
    right = df["true"] == df["pred"]
    conf = df["confident"]
    print(f"recordings: verdict right {int(right.sum())}/{len(df)}")
    print(f"marked not sure: {int((~conf).sum())}/{len(df)}; of the {int((~right).sum())} wrong verdicts, {int((~right & ~conf).sum())} are marked")
    print(f"verdicts given as sure: {int(conf.sum())}, right {int((right & conf).sum())}")


if __name__ == "__main__":
    main()
