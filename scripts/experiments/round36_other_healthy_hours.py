"""Round 36 (lần 60): the healthy sound taken at another time, or shorter. How much of 0.81 hangs on it, and are three recordings enough?

WHY. Round 35 left a question open. Leaving a single quiet hour out of the twelve already changes the lamp in 9 of 100 hours, so the hive's own mark is a
thin number. Then the published 0.81 may owe something to luck: it rests on the first twelve hours of each hive, and nobody has looked at any other twelve.
And the page, the guide and the station let a keeper begin with three recordings; nobody has asked whether a lamp that rests on three can be trusted.

KNOWN BEFORE, and so not blind: with marks that always start at the first hour, the first three hours gave 0.83, twelve 0.81, twenty-four 0.75
(final_sweep.csv). Other hours than the first were never tried.

COUNTED FIRST (rule 59). Healthy recordings before the queen is taken: S1 78, S3 66, S4 29, S5 2. S5 has no choice and always keeps its two.

HOW. The published scores of models that never heard the hive (reports/predictions/final_hive.csv); nothing is heard or learned again. A healthy sound is
any K recordings in a row out of a hive's healthy run. It is taken off the mean of the last 24 hours, as published, and its own hours are not scored.
  AUROC   for every way to choose one healthy sound for each of S1, S3 and S4, pooled over the four hives: the median, and the middle 90 %.
  colour  for every two healthy sounds of one hive that share no recording: the share of the hours after the healthy run in which they light different
          colours; averaged over the pairs, pooled over the hives by hours. K = 3, 6 and 12; K = 24 only for S1 and S3, and it decides nothing.

RULES, FIXED BEFORE ANY OF THIS WAS WORKED OUT (2026-12-27).
  T1 From now on 0.81 is told together with the median and the middle 90 % over every choice of twelve. If 0.81 stands above the 95th percentile, or the
     median is below 0.75, the README says so among its limits, in plain words.
  T2 If two healthy sounds of three recordings disagree in at least 5 more of 100 hours than two of twelve, then the page, the guide and the station ask
     for twelve and call three a beginning that is not to be trusted yet. Else three stays as it is.
  T3 Nothing else changes: not the model, not its two lines, not the twelve hours. To pick better hours on four hives would be to pick by luck.
  T4 The first twelve hours must give the published AUROC again (0.811, within 0.002), else the run counts for nothing (rule 55).
One run. No setting is changed after it.

LOOKED AT AFTERWARDS, deciding nothing (round36_by_hive.csv): the same hive by hive, how much the score of one healthy hour goes up and down, and how
far healthy hours of the day (6 to 18 h) and of the night stand apart.

    python scripts/experiments/round36_other_healthy_hours.py
"""

from __future__ import annotations

import itertools
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src")]
TABLES, SCORES = ROOT / "reports" / "tables", ROOT / "reports" / "predictions" / "final_hive.csv"
LENGTHS, PUBLISHED = (3, 6, 12, 24), 0.811


def ranked(y: np.ndarray, s: np.ndarray) -> float:
    """AUROC by ranks, equal scores counted half."""
    _, at, many = np.unique(s, return_inverse=True, return_counts=True)
    rank = (np.cumsum(many) - (many - 1) / 2)[at]
    up = y.sum()
    return float((rank[y].sum() - up * (up + 1) / 2) / (up * (len(y) - up)))


def main() -> None:
    from beehive.experiment import add_scores, smooth_by_hive

    rules = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
    rec = add_scores(pd.read_csv(SCORES, parse_dates=["time"]))
    rec["day_mean"] = smooth_by_hive(rec, rec["score_raw"].to_numpy(), rules["monitor_hours"])
    lines = np.array([rules["monitor_watch"], rules["monitor_threshold"]])
    hives = {}
    for name, g in rec.groupby("hive"):
        alarm = g["y_alarm"].to_numpy().astype(bool)
        hives[name] = {"y": alarm, "z": g["score_raw"].to_numpy(), "day": g["day_mean"].to_numpy(), "healthy": int(np.argmax(alarm)), "light": g["time"].dt.hour.between(6, 17).to_numpy()}
    print({name: h["healthy"] for name, h in hives.items()})

    def marks(h: dict, k: int) -> list[tuple[int, int]]:
        k = min(k, h["healthy"])
        return [(s, s + k) for s in range(h["healthy"] - k + 1)]

    def one(chosen: dict[str, tuple[int, int]]) -> float:
        ys, ss = [], []
        for name, (a, b) in chosen.items():
            h = hives[name]
            ys += [h["y"][:a], h["y"][b:]]
            own = h["z"][a:b].mean()
            ss += [h["day"][:a] - own, h["day"][b:] - own]
        return ranked(np.concatenate(ys), np.concatenate(ss))

    first = one({name: marks(h, 12)[0] for name, h in hives.items()})
    print(f"the first twelve hours: AUROC {first:.4f}, published {PUBLISHED}")
    assert abs(first - PUBLISHED) <= 0.002, "nothing here counts"

    rows, each = [], []
    for k in LENGTHS:
        found = np.array([one(dict(zip(hives, chosen))) for chosen in itertools.product(*(marks(h, k) for h in hives.values()))])
        begin = one({name: marks(h, k)[0] for name, h in hives.items()})
        apart, hours, pairs = 0.0, 0, 0
        for name, h in hives.items():
            if h["healthy"] < 2 * k:
                continue
            after = h["day"][h["healthy"] :]
            lamp = np.array([(after[:, None] - h["z"][a:b].mean() >= lines).sum(1) for a, b in marks(h, k)])
            two = [(i, j) for i in range(len(lamp)) for j in range(i + k, len(lamp))]
            here = np.mean([(lamp[i] != lamp[j]).mean() for i, j in two])
            apart += here * len(after)
            z, light = h["z"][: h["healthy"]], h["light"][: h["healthy"]]
            each.append({"recordings": k, "hive": name, "healthy": h["healthy"], "pairs": len(two), "other_colour": here, "one_hour_sd": z.std(ddof=1), "day_minus_night": z[light].mean() - z[~light].mean()})
            hours, pairs = hours + len(after), pairs + len(two)
        low, middle, high = np.quantile(found, [0.05, 0.5, 0.95])
        rows.append({"recordings": k, "choices": len(found), "auroc_first": begin, "auroc_low": low, "auroc_median": middle, "auroc_high": high, "below_the_first": np.mean(found < begin),
                     "pairs": pairs, "hives_compared": sum(h["healthy"] >= 2 * k for h in hives.values()), "other_colour": apart / hours})
    r = pd.DataFrame(rows).set_index("recordings")
    r.to_csv(TABLES / "round36_other_healthy_hours.csv", float_format="%.4f", lineterminator="\n")
    print(r.round(3).to_string())
    pd.DataFrame(each).to_csv(TABLES / "round36_by_hive.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(pd.DataFrame(each).round(3).to_string(index=False))

    twelve = r.loc[12]
    said = bool(first > twelve["auroc_high"] or twelve["auroc_median"] < 0.75)
    short = r.loc[3, "other_colour"] - twelve["other_colour"]
    verdict = [{"rule": "T1 the README must say it among its limits", "found": float(said)}, {"rule": "T2 three recordings against twelve, more hours of another colour", "found": short},
               {"rule": "T2 ask for twelve, call three a beginning", "found": float(short >= 0.05)}]
    pd.DataFrame(verdict).to_csv(TABLES / "round36_verdict.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(pd.DataFrame(verdict).round(4).to_string(index=False))


if __name__ == "__main__":
    main()
