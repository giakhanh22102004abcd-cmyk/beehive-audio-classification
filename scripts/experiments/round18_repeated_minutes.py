"""Round 18 (lần 42): one minute in six of SBCM is a four-second piece repeated.

HOW IT WAS FOUND (2026-12-26). While looking for what the shipped model listens to, the spectrograms of some
minutes showed the same picture every 4.2 seconds. In 1,135 of the 7,100 minutes the wave repeats itself every
4.224 s (autocorrelation 0.999): nearly always the sixth and last minute of a recording. A recording lasts
about 304 s; its files are cut to 60 s, and the last one holds the 4.2 s that were left, repeated to fill the
minute. Nothing in this repository repeats a signal when the store is built (``src/beehive/store.py``), so it
comes with the data set. Among the shipped features the spread between the five-second windows of such a
minute is close to zero, which no living hive gives.

WHAT IS MEASURED ON SBCM. The shipped recipe fitted with and without those minutes, and scored with and
without them, under the three hard splits, as the product scores (own mark, 24-hour mean), seed 42. These
numbers were seen in a scratch run before this file was written, so they decide nothing:

    scored on every minute        unseen hive     unseen recorder   unseen removal day
    fitted on every minute        0.811 (shipped) 0.691             0.594
    fitted without the repeats    0.900           0.733             0.567

UrBAN 2022 (round 15) can test the refitted recipe once.

WRITTEN BEFORE ANY OF ITS SCORES ON URBAN WAS COMPUTED (2026-12-26).

Candidate: the shipped recipe untouched (522 motion features, median imputer, standard scaler, logistic
regression C 0.01 and random forest with leaves of 15, one vote each, three states, seed 42), fitted on the
5,965 minutes of the four SBCM hives that do not repeat. Everything else is round 15 as it was: the same
recordings with bee sound (the shipped model's own gate), labels, mark (first 12 hours of 4 July), 24-hour
mean, primary measure and resampling.

Primary: AUROC of the daily score, three hives pooled, 95 % interval from 2,000 resamples of hive-days inside
each (hive, label) cell. Also the difference from the shipped model on the same resamples.
Secondary: inside each hive and their mean; per recording without a mark; hive 6 in June (QL against NQ).

Rules, fixed now (the same as round 17):
  C1 "worth a confirming round": the primary interval lies above 0.5, AND the mean inside hives is above
     0.5, AND the difference from the shipped model is above 0.03.
  C2 "no help on a new farm": the primary is below 0.5, or below the shipped model's 0.565.
  C3 anything else: "the measurement cannot tell".
  C4 In no case does the product change: rule 40 asks for five new dated loss events, UrBAN has two.
One run. No setting is changed after it.

    python scripts/experiments/round18_repeated_minutes.py          # the SBCM table; data/features only, about four minutes
    python scripts/experiments/round18_repeated_minutes.py score    # the candidate on UrBAN; needs its audio
    python scripts/experiments/round18_repeated_minutes.py urban    # the UrBAN table, from the scores kept in reports/tables
"""

from __future__ import annotations

import os
import sys
import wave
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts"), str(ROOT / "scripts" / "experiments")]
from check_training import load  # noqa: E402

DATA = Path(os.environ.get("BEEHIVE_DATA_DIR", ROOT / "data"))
TABLES = ROOT / "reports" / "tables"
SCORES = TABLES / "round18_repeated_minutes_urban_scores.csv"
SETTING = {"logreg": {"C": 0.01}, "random_forest": {"min_samples_leaf": 15}}
STILL_DB = 0.15  # the two kinds of minute lie far apart: at most about 0.13 dB, and from about 0.2 dB up


def repeated(x: np.ndarray) -> np.ndarray:
    """Minutes that repeat one short piece: the level of the 64 bands hardly differs between the
    twelve five-second windows. Read from the kept features, no audio needed."""
    from beehive.features import clip_columns, clip_names

    names = np.array(clip_names())[clip_columns("motion")]
    return x[:, np.char.startswith(names, "spread:band_mean_")].mean(axis=1) < STILL_DB


def fit(x: np.ndarray, table: pd.DataFrame, rows: np.ndarray):
    from beehive.config import SEED
    from beehive.ml import fit_model, make_pipeline

    pipe = make_pipeline("blend", SETTING, None, SEED, None)
    return fit_model(pipe, x[rows], table["y_state"].to_numpy()[rows], table["hive"].to_numpy()[rows])


def sbcm() -> None:
    from beehive.config import SEED
    from beehive.experiment import CONTRASTS, add_scores, per_recording, ranking
    from beehive.protocols import make_folds

    x, table = load()
    real, rows = ~repeated(x), []
    print(f"{(~real).sum()} of {len(real)} minutes repeat; share by hive and state:")
    print(table.assign(repeats=~real).pivot_table(index="hive", columns="status", values="repeats").round(3).to_string())
    for split in ("hive", "device", "cohort"):
        for fitted in ("every minute", "without the repeats"):
            proba = np.empty((len(x), 3), np.float32)
            for _, tr, te in make_folds(table, split, table["y_state"].to_numpy(), seed=SEED):
                proba[te] = fit(x, table, tr if fitted == "every minute" else tr[real[tr]]).predict_proba(x[te])
            for scored, keep in (("every minute", np.ones(len(x), bool)), ("without the repeats", real)):
                rec = add_scores(per_recording(table[keep].reset_index(drop=True), proba[keep]))
                scores = {c: ranking(rec, "score_smooth", contrast=c) for c in CONTRASTS}
                rows.append({"split": split, "fitted_on": fitted, "scored_on": scored, **{c: s["auroc"] for c, s in scores.items()},
                             "ci_low": scores["all"]["ci_low"], "ci_high": scores["all"]["ci_high"],
                             "inside_hive": scores["all"]["auroc_within_hive"], "worst_hive": scores["all"]["auroc_worst_hive"], "hours": scores["all"]["n"]})
                print(rows[-1], flush=True)
                pd.DataFrame(rows).to_csv(TABLES / "round18_repeated_minutes.csv", index=False, float_format="%.4f", lineterminator="\n")


def urban_features(rec: pd.DataFrame) -> np.ndarray:
    """The clip vector of every one-minute UrBAN recording, from the windows with bee sound the shipped
    model reads (every window that is not digital silence, as HiveAnalyzer does)."""
    from beehive.audio import resample, split_windows
    from beehive.features import Acoustic, acoustic_features, clip_columns, clip_vector

    cache = DATA / "tmp" / "round18_urban_motion.npy"
    if cache.is_file():
        return np.load(cache)
    tool, cols, out = Acoustic("cpu"), clip_columns("motion"), []
    for i, r in enumerate(rec.itertuples()):
        path = DATA / "raw" / "urban" / "audio" / r.hive / f"{r.time:%d-%m-%Y_%Hh%M}_{r.hive}.wav"
        with wave.open(str(path)) as w:
            y = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768.0
            sr = w.getframerate()
        out.append(clip_vector(acoustic_features(split_windows(resample(y, sr)), tool))[cols])
        if (i + 1) % 200 == 0:
            print(f"  {i + 1}/{len(rec)}", flush=True)
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.save(cache, np.stack(out).astype(np.float32))
    return np.load(cache)


def score() -> None:
    import joblib

    import round17_shelf_candidate as r17

    rec, (x, table) = r17.urban(), load()
    u = urban_features(rec)
    shipped = joblib.load(ROOT / "models" / "nghe_to" / "gbm.joblib")["state"].predict_proba(u)[:, 0]
    print(f"shipped model given back: largest difference in P(alarm) {np.abs((1 - shipped) - rec['p_alarm']).max():.4f}")
    p = fit(x, table, np.flatnonzero(~repeated(x))).predict_proba(u)[:, 0]
    rec[["hive", "time"]].assign(p_queenright=p).to_csv(SCORES, index=False, float_format="%.5f", lineterminator="\n")


def urban() -> None:
    import round17_shelf_candidate as r17

    r17.report(SCORES, TABLES / "round18_repeated_minutes_urban.csv")


if __name__ == "__main__":
    {"score": score, "urban": urban}.get(" ".join(sys.argv[1:]), sbcm)()
