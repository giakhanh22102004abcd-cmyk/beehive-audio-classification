"""Round 16 (lần 39): what the rounding-noise column is worth (rule 44), and how much a rounding of
the features alone moves the published numbers. A description, not a contest: whatever comes out, the
shipped model stays (rule 40 asks for five new dated loss events before any change).

Rule 44 left one thing unmeasured: the shipped features hold ``spread:mfcc_mean_0``, a column that is
zero by construction and carries only the rounding noise of 32-bit arithmetic, blown up to unit variance
by the scaler. Three settings, each fitted again under the three hard splits, scored as the product is
(own mark, 24-hour mean), seed 42:

    shipped      the 522 motion columns as they are
    no_noise     the same without that column (521)
    half_bits    the 522 columns rounded to 16-bit floats: a change that means nothing about bees

(The numbers were first seen in a scratch run of the same three settings on the day this file was
written, so nothing here was decided blind. That is why no rule hangs on it.)

    python scripts/experiments/round16_noise_column.py      # about eight minutes, needs data/features only
"""

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]

import numpy as np
import pandas as pd
from check_training import load

from beehive.config import STATE_KEYS, TABLES_DIR
from beehive.experiment import CONTRASTS, add_scores, per_recording, ranking
from beehive.features import clip_columns, clip_names
from beehive.ml import cross_validate

SETTING = {"logreg": {"C": 0.01}, "random_forest": {"min_samples_leaf": 15}}


def main() -> None:
    x, table = load()
    y = table["y_state"].to_numpy()
    noise = list(np.array(clip_names())[clip_columns("motion")]).index("spread:mfcc_mean_0")
    settings = {"shipped": x, "no_noise": np.delete(x, noise, axis=1), "half_bits": x.astype(np.float16).astype(np.float32)}
    rows = []
    for name, features in settings.items():
        for split in ("hive", "device", "cohort"):
            proba, _ = cross_validate(features, y, table, split, "blend", params=SETTING, n_classes=len(STATE_KEYS))
            rec = add_scores(per_recording(table, proba))
            scores = {c: ranking(rec, "score_smooth", ci=False, contrast=c) for c in CONTRASTS}
            rows.append({"setting": name, "columns": features.shape[1], "split": split, **{c: s["auroc"] for c, s in scores.items()}, "inside_hive": scores["all"]["auroc_within_hive"]})
            print(rows[-1], flush=True)
            pd.DataFrame(rows).to_csv(TABLES_DIR / "round16_noise_column.csv", index=False, float_format="%.4f", lineterminator="\n")


if __name__ == "__main__":
    main()
