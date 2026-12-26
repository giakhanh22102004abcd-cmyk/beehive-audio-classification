"""Round 20 (lần 44): how many minutes of sound does the lamp need every hour?

HOW IT CAME UP (2026-12-26). Every published number rests on SBCM as it is: a recording of about five minutes every
hour, cut into six files of one minute, the sixth filled by repeating its last 4.2 seconds (round 18). The guide for
keepers said "one minute every hour". The control of round 19 used the first minute of every recording alone and gave
0.70 where the whole recordings give 0.81. So the advice had never been measured, and it looked wrong.

SEEN BEFORE THIS FILE WAS WRITTEN: that 0.70; each of the six minutes alone (0.66 to 0.82); the first two to five
minutes (0.78 to 0.80); one minute drawn at random, 200 times (mean 0.74, from 0.56 to 0.86). This round therefore
accepts or rejects nothing. It measures the advice properly and says what a keeper gets for how much sound.

WHAT IS MEASURED. The shipped recipe under the split by hive, as published (fitted on every minute of the other three
hives). Of every recording 1 to 5 of its real minutes are drawn at random (the repeated ones never), of the day's hours
every one, every second or every third; their probabilities are averaged, then the product's own rule: minus the
hive's mark, mean of 24 hours, the two shipped lines. 200 draws of each kind. Reported: mean AUROC and the range that
holds nine draws in ten, and how often the lamp is lit in troubled and in calm hours.

Neither the model nor its lines change. What changes is the advice: how long to record, and how much of a file that
runs for hours the page and the station listen to.

    python scripts/experiments/round20_minutes_per_hour.py         # the table, from the scores kept in reports/tables; about five minutes
    python scripts/experiments/round20_minutes_per_hour.py fit     # those scores again, from data/features
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts"), str(ROOT / "scripts" / "experiments")]
TABLES = ROOT / "reports" / "tables"
SCORES = TABLES / "round20_minutes_per_hour_scores.csv"
DRAWS, SEED = 200, 42


def fit() -> None:
    """P(trouble) of every minute, from the recipe that never heard its hive."""
    from beehive.config import SEED as FOLD_SEED
    from beehive.protocols import make_folds
    from check_training import load
    from round18_repeated_minutes import fit as fit_recipe
    from round18_repeated_minutes import repeated

    x, table = load()
    p = np.empty(len(x))
    for _, train, test in make_folds(table, "hive", table["y_state"].to_numpy(), seed=FOLD_SEED):
        p[test] = 1 - fit_recipe(x, table, train).predict_proba(x[test])[:, 0]
    table["minute"] = table.sort_values("clip_id").groupby("recording").cumcount() + 1
    table.assign(repeats=repeated(x).astype(int), p_trouble=p)[["recording", "minute", "repeats", "p_trouble"]].to_csv(
        SCORES, index=False, float_format="%.5f", lineterminator="\n")


def measure() -> None:
    from beehive.evaluation import auroc, smooth_causal
    from beehive.experiment import SMOOTH_HOURS, baseline_mask, logit
    from check_training import FOLDER

    rules = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
    rec = pd.read_csv(FOLDER / "sbcm_recordings.csv", parse_dates=["time"]).sort_values(["hive", "time"]).reset_index(drop=True)
    rec["y_alarm"] = rec["status"].isin([1, 2]).astype(int)
    s = pd.read_csv(SCORES)
    all_, real = s.pivot(index="recording", columns="minute", values="p_trouble"), s[s["repeats"] == 0].pivot(index="recording", columns="minute", values="p_trouble")
    all_, real = all_.reindex(rec["recording"]).to_numpy(), real.reindex(rec["recording"]).to_numpy()
    base, status, y = baseline_mask(rec), rec["status"].to_numpy(), rec["y_alarm"].to_numpy()
    hour, hives = rec["time"].dt.hour.to_numpy(), [np.flatnonzero(rec["hive"] == h) for h in rec["hive"].unique()]
    times = rec["time"].to_numpy()

    def day(p: np.ndarray, kept: np.ndarray) -> np.ndarray:
        """The day's score of every kept recording. A hive none of whose first hours is kept has its mark from all of them."""
        z, out = logit(p), np.full(len(p), np.nan)
        for rows in hives:
            mine = rows[kept[rows]]
            mark = mine[base[mine]] if base[mine].any() else rows[base[rows]]
            out[mine] = smooth_causal(times[mine], z[mine] - z[mark].mean(), SMOOTH_HOURS)
        return out

    def told(p: np.ndarray, kept: np.ndarray) -> list[float]:
        kept = kept & ~np.isnan(p)   # a recording all of whose minutes are repeats was never made
        d, use = day(p, kept), kept & ~base
        rank = [auroc(y[k], d[k]) for k in (use, use & (status != 3), use & (status != 0))]
        lit = [(d[use & (y == v)] >= rules[line]).mean() for line in ("monitor_watch", "monitor_threshold") for v in (1, 0)]
        return [*rank, *lit]

    names = ("auroc", "loss", "recovery", "lit_in_trouble", "lit_in_calm", "red_in_trouble", "red_in_calm")
    every, rows, rng = np.ones(len(rec), bool), [], np.random.default_rng(SEED)
    mean = lambda x: np.where(np.isnan(x).all(1), np.nan, np.nansum(x, 1) / np.maximum((~np.isnan(x)).sum(1), 1))
    for what, p in (("as published, the repeated minute too", mean(all_)), ("all real minutes", mean(real))):
        rows.append({"recordings_a_day": 24, "minutes": what, **dict(zip(names, told(p, every)))})
    for step in (1, 2, 3):
        for minutes in (1, 2, 3, 5):
            draws = []
            for _ in range(DRAWS):
                order = np.where(np.isnan(real), 2.0, rng.random(real.shape)).argsort(1)[:, :minutes]   # a missing minute comes last
                p = mean(np.take_along_axis(real, order, 1))
                draws.append(told(p, hour % step == rng.integers(step)))
            d = np.array(draws)
            rows.append({"recordings_a_day": 24 // step, "minutes": minutes, **dict(zip(names, d.mean(0))), "auroc_p5": np.quantile(d[:, 0], 0.05), "auroc_p95": np.quantile(d[:, 0], 0.95)})
            print(rows[-1], flush=True)
    t = pd.DataFrame(rows)[["recordings_a_day", "minutes", "auroc", "auroc_p5", "auroc_p95", *names[1:]]]
    t.to_csv(TABLES / "round20_minutes_per_hour.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(t.round(3).to_string(index=False))


if __name__ == "__main__":
    if sys.argv[1:] == ["fit"]:
        fit()
    measure()
