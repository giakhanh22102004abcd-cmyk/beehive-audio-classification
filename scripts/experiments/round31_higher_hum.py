"""Round 31 (lần 55): the native bee is smaller and beats its wings faster. What does a higher hum do to the lamp?

WHY. Many keepers in Viet Nam have native bees (Apis cerana). Every recording that the model learned from, and every one that it was
judged on, comes from Apis mellifera. No recording of a native colony with the state of its queen written down has been found, so the
question itself cannot be answered here. One part of it can: a worker of the native bee weighs a little more than half as much and
beats its wings 306 times a second, against 235 (Park and others 2015, BMC Genomics 16:1, table 1, doi 10.1186/1471-2164-16-1). Its
hum lies about 1.3 times higher, and the model looks at how the hum is spread over the frequencies.

WHAT IS PLAYED. As in rounds 22 and 25: the first minute of every SBCM recording (four hives, 1,222 recordings), the shipped recipe
fitted on the other three hives, read as the product reads it (a minute without bee sound is not counted, minus the hive's own healthy
sound, mean of the last 24 hours, at least 8 recordings, the two shipped lines). Each minute is played faster, so that every frequency
in it rises alike, the healthy hours too, because a keeper of native bees records those with the same bees:

    untouched     as recorded
    half way      1.15 times as high
    native bee    306/235 = 1.30 times as high

A minute played 1.3 times as fast lasts 46 seconds. All three versions are cut to that length, so that none has more to go by.

NOT KNOWN, AND STAYS SO. This is a colony of Apis mellifera played too fast, not a colony of native bees: the background rises with
the bees, everything also happens faster, and what a native colony does when its queen is gone (unusually many of its workers become
able to lay, doi 10.1007/s00359-012-0710-9) is not in it. Much of the hum inside a hive comes from fanning and from muscles that warm,
not from flight; that it rises by the same factor is an assumption. A good result therefore does not say that the lamp works for
native bees. A bad one does say that it cannot be trusted there.

RULES, FIXED BEFORE ANY RECORDING WAS PLAYED FASTER (2026-12-27).
  P1 "Pitch alone does no harm", if for "native bee":
       a) at most 10 % of the scored hours show another colour or go dark (the bar of rounds 19, 22, 24 and 25);
       b) the AUROC of the day's score is at most 0.02 lower.
     Then page, station and guide call the lamp of a native colony "for reference", and say that no native colony was ever heard.
  P2 If a) or b) fails, they tell a keeper of native bees not to go by the lamp at all, with this result as the reason. In both cases
     the reminder that a hive has fallen silent and the calendar of inspections go on: they do not use the model.
  P3 Lowering the pitch before the model listens does not go into the product, whatever comes out: here it would only undo what the
     computer did. It is the first thing to try once there are recordings of native bees with the state of the queen.
  P4 "Half way", the single hives and the replayed station (losses told, reminders) are reported and decide nothing.
  P5 Neither the model nor its two lines change in any case.
One run. No setting is changed after it.

    python scripts/experiments/round31_higher_hum.py          # the tables, from the scores kept in reports/tables
    python scripts/experiments/round31_higher_hum.py score    # hear everything again; needs the audio
"""

from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts"), str(ROOT / "scripts" / "experiments")]
DATA = Path(os.environ.get("BEEHIVE_DATA_DIR", ROOT / "data"))
TABLES = ROOT / "reports" / "tables"
SCORES = TABLES / "round31_higher_hum_scores.csv"
RATE = 8000
FASTER = {"untouched": (1, 1), "half way": (23, 20), "native bee": (306, 235)}     # how many times as high, as a fraction
NAMES = list(FASTER)
LENGTH = 60 * RATE * 235 // 306     # what is left of a minute at the highest pitch
LEVEL = ("queenright", "watch", "alarm")


def higher(y: np.ndarray, up: int, down: int) -> np.ndarray:
    """The sound played up/down times as fast, cut to the common length: every frequency in it is up/down times as high."""
    from beehive.audio import resample

    return resample(np.asarray(y, np.float32), up, down)[:LENGTH]


def row(i: int) -> np.ndarray:
    """One minute at the three pitches: (versions, windows, features)."""
    from beehive.audio import split_windows
    from beehive.features import Acoustic, acoustic_features
    from round25_automatic_volume import minute

    global _TOOL
    if "_TOOL" not in globals():
        _TOOL = Acoustic("cpu")
    y = minute(i)
    return np.stack([acoustic_features(split_windows(higher(y, *f)), _TOOL) for f in FASTER.values()]).astype(np.float32)


def score() -> None:
    import joblib

    from beehive.config import SEED as FOLD_SEED
    from beehive.features import clip_columns, clip_vector
    from beehive.protocols import make_folds
    from check_training import load
    from round18_repeated_minutes import fit as fit_recipe
    from round19_compressed_files import first_minutes

    every, table = load()
    mine = table.loc[table.sort_values("clip_id").drop_duplicates("recording").index].reset_index(drop=True)
    first_minutes(mine["clip_id"].to_numpy())
    shipped, cols = joblib.load(ROOT / "models" / "nghe_to" / "gbm.joblib"), clip_columns("motion")
    x = []
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as pool:
        for i, f in enumerate(pool.map(row, range(len(mine)), chunksize=4)):
            x.append(f)
            if (i + 1) % 200 == 0:
                print(f"  heard {i + 1}/{len(mine)}", flush=True)
    x = np.stack(x)
    clips, p = np.stack([[clip_vector(v)[cols] for v in r] for r in x]), np.empty((len(mine), len(NAMES)))
    for hive, train, _ in make_folds(table, "hive", table["y_state"].to_numpy(), seed=FOLD_SEED):
        test, model = np.flatnonzero(mine["hive"].to_numpy() == hive), fit_recipe(every, table, train)
        for k in range(len(NAMES)):
            p[test, k] = 1 - model.predict_proba(clips[test, k])[:, 0]
        print(f"  scored without {hive}: {len(test)} recordings", flush=True)
    silent = (shipped["bee"].predict_proba(x.reshape(-1, x.shape[-1]))[:, 1] < 0.5).reshape(x.shape[:-1]).mean(-1)
    pd.concat([mine[["recording"]].assign(version=v, p_trouble=p[:, k], nobee_share=silent[:, k]) for k, v in enumerate(NAMES)]).to_csv(
        SCORES, index=False, float_format="%.4f", lineterminator="\n")


def tables() -> None:
    from beehive.evaluation import auroc
    from beehive.experiment import baseline_mask, logit
    from beehive.station import flash
    from check_training import FOLDER
    from round22_rain_and_wind import read

    rules = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
    rec = pd.read_csv(FOLDER / "sbcm_recordings.csv", parse_dates=["time"]).sort_values(["hive", "time"]).reset_index(drop=True)
    lost = {h["id"]: next(pd.Timestamp(e["t"]).value // 10**9 for e in h["events"] if e["kind"] == "queen_removed")
            for h in json.loads((ROOT / "web" / "static" / "data" / "hives.json").read_text(encoding="utf-8"))["hives"]}
    rec["y_alarm"] = rec["status"].isin([1, 2]).astype(int)
    mark, y, hive = baseline_mask(rec), rec["y_alarm"].to_numpy(), rec["hive"].to_numpy()
    t = rec["time"].to_numpy().astype("datetime64[s]").astype(np.int64)
    kept = pd.read_csv(SCORES).set_index(["version", "recording"])
    of = {v: kept.loc[v].loc[rec["recording"]] for v in NAMES}
    who = {h: np.flatnonzero(hive == h) for h in np.unique(hive)}
    z = {v: np.where(of[v]["nobee_share"] >= rules["nobee_share"], np.nan, logit(of[v]["p_trouble"].to_numpy())) for v in NAMES}

    lamp, day = {}, {}
    for v in NAMES:
        lamp[v], day[v] = np.full(len(t), -1), np.full(len(t), np.nan)
        for at in who.values():
            if np.isfinite(z[v][at][mark[at]]).any():       # a hive whose healthy sound is not taken for bees has no lamp at all
                lamp[v][at], day[v][at] = read(t[at], mark[at], z[v][at], z[v][at], rules)
    seen = lamp["untouched"] >= 0

    rows = []
    for v in NAMES:
        reminders = wrong = 0
        waits = {}
        for h, at in who.items():
            later = at[~mark[at]]
            series = [{"t": str(t[i]), "level": LEVEL[max(lamp[v][i], 0)], "recordings": 0 if lamp[v][i] < 0 else rules["monitor_min_recordings"]} for i in later]
            sick = {str(t[i]): bool(y[i]) for i in later}
            rung = [x for x, c in flash(series, rules["monitor_min_recordings"]) if c != "ok"]
            right = [int(x) for x in rung if sick[x]]
            reminders, wrong = reminders + len(rung), wrong + sum(not sick[x] for x in rung)
            waits[h] = (right[0] - lost[h]) / 3600 if right else np.inf
        both = seen & (lamp[v] >= 0)
        calm, sick_ = seen & (y == 0), seen & (y == 1)
        rows.append({
            "pitch": v, "times_as_high": round(FASTER[v][0] / FASTER[v][1], 3), "scored_hours": int(seen.sum()),
            "other_colour": (both & (lamp[v] != lamp["untouched"])).sum() / seen.sum(), "gone_dark": (seen & (lamp[v] < 0)).sum() / seen.sum(),
            "auroc": auroc(y[both], day[v][both]), **{f"auroc_{h}": auroc(y[at][both[at]], day[v][at][both[at]]) for h, at in who.items()},
            "calm_lit": (lamp[v][calm] > 0).mean(), "trouble_lit": (lamp[v][sick_] > 0).mean(), "without_bees": np.isnan(z[v]).mean(),
            "reminders": reminders, "wrong": wrong, "losses_told": sum(np.isfinite(x) for x in waits.values()), "slowest_h": max(waits.values())})
    r = pd.DataFrame(rows)
    r.to_csv(TABLES / "round31_higher_hum.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(r.round(3).T.to_string(header=False))

    by = r.set_index("pitch")
    out = pd.DataFrame([
        {"rule": "P1 a) native bee: hours of another colour or dark", "found": by.loc["native bee", "other_colour"] + by.loc["native bee", "gone_dark"], "at_most": 0.10},
        {"rule": "P1 b) native bee: AUROC lost", "found": by.loc["untouched", "auroc"] - by.loc["native bee", "auroc"], "at_most": 0.02}])
    out["kept"] = out["found"] <= out["at_most"]
    out.to_csv(TABLES / "round31_verdict.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\n" + out.round(4).to_string(index=False))
    print("\na hum as high as a native bee's " + ("does no harm by itself: the lamp is for reference there" if out["kept"].all() else "misleads the lamp: a keeper of native bees is told not to go by it"))


if __name__ == "__main__":
    if sys.argv[1:] == ["score"]:
        score()
    tables()
