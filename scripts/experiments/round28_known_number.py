"""Round 28 (lần 52): the hardest simple rival, which the group already had in hand.

WHY. Round 27 tried three numbers of the 300-600 Hz band and said that no fourth would be tried. A stronger one was left out, and it was
in hand before that sentence was written: how far the twelve five-second pieces of a minute lie apart. It is the number behind the
sentence a keeper is told ("the hum is less even, now loud, now soft"), and question 7 of docs/phan_bien.md has carried its AUROC inside
each hive since 26 December: 0.84, 0.89, 0.86, 0.86 (S1, S3, S4, S5), where the model has 0.77, 0.72, 0.87, 0.86. To stop at three would
spare the model its hardest rival. So that sentence of round 27 is set aside, once, for this number only: it can make the model look
worse, never better. The verdict of round 27 stays as it was.

NOT A BLIND TEST IN CALIFORNIA: the four figures above were known. New are one line for all hives together, the direction taken from the
hives that are not being scored, and Montréal, where this number was never computed.

WHAT IS TRIED. apart: the spread, between the twelve windows of a minute, of the level of a band (spread:band_mean), mean over the bands
between 300 and 600 Hz and over the minutes of a recording. Everything else is round 27's own code: minus the hive's healthy hours, the
mean of 24 hours, the same four tests, the same intervals. The minutes that repeat one short piece (docs/phan_bien.md, question 5) stay
in, as they do for the model.

RULES, FIXED BEFORE ITS FIGURES IN THE FOUR TESTS WERE SEEN (2026-12-27).
  P1 "One number is enough", if it comes within 0.03 of the model, or above it, in all four tests: the same line as O1 of round 27.
  P2 If P1 holds, question 7 and the README say at once that a far simpler listener does as well on these hives, and the number joins
     the queue of ideas for the day on which a model may be changed (reports/chung_cat/quy_tac.md, rule 40). The shipped model stays.
  P3 If P1 fails, question 7 says where the number falls short and where it leads.
  P4 Whatever comes out, the next yard with known dates is scored with this number and with `unsteady` of round 27 beside the model. If
     one of them does as well there, the group builds on the simple one: question 30 says so from now on.
  P5 The hives one by one, the intervals, and the number without the repeated minutes are reported and decide nothing.
One run.

    python scripts/experiments/round28_known_number.py   # a minute; Montréal needs the windows kept by round 22 (audio)
"""

from __future__ import annotations

import numpy as np
import pandas as pd
import round27_one_number as r27

FARM = r27.TABLES / "round28_known_number_urban_scores.csv"


def main() -> None:
    from beehive.config import N_MELS
    from beehive.features import acoustic_names, clip_columns
    from check_training import load
    from round18_repeated_minutes import repeated

    m, rec, (x, table) = r27.model(), r27.recordings(), load()
    names, at = acoustic_names(), {c: i for i, c in enumerate(clip_columns("motion"))}
    level = r27.columns()["unsteady"] - N_MELS   # band_std_7 and band_mean_7 are the same band, N_MELS places apart
    assert [names[i].rsplit("_", 1)[0] for i in level] == ["band_mean"] * len(level)
    minutes = x[:, [at[len(names) + i] for i in level]].mean(1)   # the second half of a clip vector is the spread between its windows
    windows = r27.DATA / "tmp" / "round22_urban_windows.npy"
    if windows.is_file():
        w = np.load(windows, mmap_mode="r")
        m["farm"][["hive", "time"]].assign(apart=np.asarray(w[:, :, level]).std(1).mean(1)).to_csv(FARM, index=False, float_format="%.5f", lineterminator="\n")
    r27.judge(m, rec, {"apart": r27.hourly(rec, table, minutes)}, pd.read_csv(FARM), "round28_known_number")

    clean = ~repeated(x)
    hour = r27.hourly(rec, table[clean], minutes[clean])
    left = np.isfinite(hour)
    some = rec[left].reset_index(drop=True)
    a, by_hive, _ = r27.california(hour[left], some, "hive", True)
    print(f"\nwithout the repeated minutes ({(~clean).sum()} of {len(clean)}): {a:.3f} over {left.sum()} recordings; " + ", ".join(f"{h} {v:.2f}" for h, v in by_hive.items()))


if __name__ == "__main__":
    main()
