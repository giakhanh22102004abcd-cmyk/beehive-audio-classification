"""How many confirmed recordings of a new hive day does the app's model need? (calibration curve)

    python scripts/10_calibration.py

Run after scripts/02_pipeline_b.py. One session (one hive on one day) is taken out. The app's model
is refit on the four other sessions plus k recordings of the new one (k = 0, 1, 2: what a beekeeper
has after opening the hive k times and writing down what they saw), then judges the rest of that
day's recordings. Every choice of the k recordings is tried when there are at most ``MAX_DRAWS``;
otherwise ``MAX_DRAWS`` random choices.

What this does and does not show: all recordings of one session share one queen state, so k >= 1
tells the model that state for that day. The curve says how fast the model locks on to a hive day
once it is told, not that it can find a queen loss in a hive nobody has opened.

Writes reports/tables/calibration.csv (one row per draw) and calibration_summary.csv.
"""

import _bootstrap  # noqa: F401

import itertools
import json

import joblib
import numpy as np
import pandas as pd

from beehive.config import CLASS_KEYS, PROCESSED_DIR, SEED, TABLES_DIR
from beehive.hybrid import candidates, final_pipeline
from beehive.inference import BUNDLE_PATH, verdict
from beehive.store import ClipStore

KS = (0, 1, 2)
MAX_DRAWS = 6


def one(cand, best, x, y, recs, train, test, session, k, known):
    pipe = final_pipeline(cand, best)
    pipe.set_params(clf__probability=False)  # only labels are needed here; five times faster
    pred = pipe.fit(x[train], y[train]).predict(x[test])
    r_test = recs[test]
    right = sum(
        verdict([CLASS_KEYS[i] for i in y[test][r_test == r]])["status"] == verdict([CLASS_KEYS[i] for i in pred[r_test == r]])["status"]
        for r in np.unique(r_test)
    )
    return {"session": session, "k": k, "known": "|".join(known), "clips": int(test.sum()),
            "clip_accuracy": round(float(np.mean(pred == y[test])), 4),
            "recordings": int(len(np.unique(r_test))), "recordings_right": int(right)}


def main():
    store = ClipStore()
    x = np.load(PROCESSED_DIR / "embeddings_resnet50.npy")
    y = store.y
    recs = store.index["recording"].to_numpy()
    sessions = store.index["session"].to_numpy()
    bundle = joblib.load(BUNDLE_PATH)
    row = pd.read_csv(TABLES_DIR / "pipeline_b.csv").sort_values("val_f1", ascending=False).iloc[0]
    assert row["model"] == bundle["model_name"]
    cand = {c.name: c for c in candidates(False)}[row["model"]]
    best = {"k": int(row["k"]), "params": json.loads(row["params"])}

    rng = np.random.default_rng(SEED)
    jobs = []
    for s in sorted(set(sessions)):
        inside = sessions == s
        names = sorted(set(recs[inside]))
        for k in KS:
            if k >= len(names):
                continue
            draws = list(itertools.combinations(names, k))
            if len(draws) > MAX_DRAWS:
                draws = [draws[i] for i in rng.choice(len(draws), MAX_DRAWS, replace=False)]
            for known in draws:
                seen = np.isin(recs, known)
                jobs.append(joblib.delayed(one)(cand, best, x, y, recs, ~inside | seen, inside & ~seen, s, k, known))
    rows = joblib.Parallel(n_jobs=6, verbose=5)(jobs)
    df = pd.DataFrame(rows)
    df.to_csv(TABLES_DIR / "calibration.csv", index=False)
    per = df.groupby(["session", "k"]).agg(draws=("k", "size"), clip_accuracy=("clip_accuracy", "mean"),
                                           recordings=("recordings", "sum"), recordings_right=("recordings_right", "sum")).reset_index()
    per["clip_accuracy"] = per["clip_accuracy"].round(4)
    per["recordings_right_share"] = (per["recordings_right"] / per["recordings"]).round(4)
    per.to_csv(TABLES_DIR / "calibration_summary.csv", index=False)
    print(per.to_string(index=False))
    tot = per.groupby("k").agg(recordings=("recordings", "sum"), right=("recordings_right", "sum"))
    print((tot.assign(share=(tot["right"] / tot["recordings"]).round(4))).to_string())


if __name__ == "__main__":
    main()
