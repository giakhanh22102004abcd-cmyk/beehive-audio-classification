"""Round 25 (lần 49): does a recorder that sets its own volume change the lamp?

WHY. The page asks the phone to leave the volume alone (web/static/app.js, autoGainControl: false). Nobody asked the same of a
recorder bought for the yard, and many of them turn soft sound up and loud sound down by themselves: voice recorders, some phones,
cheap microphone boards. The model listens to how evenly the hum runs, which is just what such a recorder smooths out, or stirs up:
after one loud sound it stays deaf for a while.

WHAT IS PLAYED. The MAX9814, a microphone amplifier sold on ready-made boards, by its data sheet (Analog Devices): it lowers the gain
within 1.1 ms when the output passes a line, holds it for 30 ms, then lets it rise again; the range is 20 dB; from the bottom to the
top it takes 500, 2000 or 4000 times as long as the way down, which the capacitor on the board sets, 0.03 to 4.4 s in the maker's
tables. Two of them here:

    slow    20 dB in 4.4 s
    quick   20 dB in 0.7 s

The line lies so that the healthy sound of the hive (the median of its first 12 hours) is held down by 10 dB, the middle of the
range: a recorder at work, neither idle nor at its stop. The gain is worked out every millisecond. The first second, in which the
recorders of this data set switch on with a click, is passed at the gain at which the second one begins.

Every recording goes through it, the healthy hours too: a recorder that was like this from the first day. As in round 22: the first
minute of every SBCM recording (four hives, 1,222 recordings), the shipped recipe fitted on the other three hives, read as the
product reads it (a minute without bee sound is not counted, minus the hive's own healthy sound, mean of the last 24 hours, at least
8 recordings, the two shipped lines), beside the same minutes untouched.

NOT KNOWN, AND STAYS SO. This is a data sheet, not a recorder in a hive. Phones and voice recorders follow rules of their own that
their makers do not publish; the noise that such a recorder turns up in quiet moments is not played.

RULES, FIXED BEFORE ANY RECORDING WENT THROUGH IT (2026-12-27).
  A1 "Does no harm", if for the slow one and for the quick one:
       a) at most 10 % of the scored hours show another colour or go dark (the bar of rounds 19, 22 and 24);
       b) the AUROC of the day's score is at most 0.02 lower.
  A2 If one of the four fails, the README's limits, the guide, the station's guide and the first step on the page say: a recorder whose
     volume stays where it was put, automatic volume off; the guide names the kind of board to leave. If all hold, they say that it
     was tried by computer and did no harm, and nothing is asked of the keeper.
  A3 A sign of it is tried in the same run, whatever A1 says. Its number: how much the level of a minute goes up and down, as the
     standard deviation in dB of its 59 seconds after the first. Such a recorder makes it small. The limit is the 0.5 % quantile of
     the untouched recordings of the other three hives. A hive's day carries the sign if at least half of the recordings of the last
     24 hours (at least 8) lie under the limit. Page and station warn of it only if the untouched hours carry it in at most 1 % of
     the readings, and the hours of the slow and of the quick recorder each in at least 80 %. If not, there is no warning.
  A4 How the replayed station fares (losses told, reminders) is reported and decides nothing.
  A5 Neither the model nor its two lines change in any case.
One run. No setting is changed after it.

    python scripts/experiments/round25_automatic_volume.py          # the tables, from the scores kept in reports/tables
    python scripts/experiments/round25_automatic_volume.py score    # hear everything again; needs the audio
"""

from __future__ import annotations

import json
import math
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
SCORES = TABLES / "round25_automatic_volume_scores.csv"
RATE, STEP, DAY = 8000, 8, 24 * 3600              # samples a second, samples a millisecond
ATTACK, HOLD, RANGE = 1.1, 30, 20.0               # ms, ms, dB
RELEASE = {"slow": 4.4, "quick": 0.7}             # seconds for the whole range
HELD, QUANTILE = 10.0, 0.005                      # dB by which the healthy sound is held down; of the sign
NAMES = ["untouched", *RELEASE]
LEVEL = ("queenright", "watch", "alarm")


def peaks(y: np.ndarray) -> np.ndarray:
    """The highest point of every millisecond, in dB."""
    return 20 * np.log10(np.maximum(np.abs(y[: len(y) // STEP * STEP]).reshape(-1, STEP).max(1), 1e-9))


def loudness(y: np.ndarray) -> float:
    """How high the sound reaches after the first second: what the line of such a recorder is compared with."""
    return float(np.quantile(peaks(y)[1000:], 0.99))


def own_volume(y: np.ndarray, line: float, release: float) -> np.ndarray:
    """The sound as a recorder writes it down that keeps its peaks at ``line`` dB, within its range."""
    need = np.clip(line - peaks(y), -RANGE, 0.0).tolist()   # the gain at which this millisecond just touches the line
    down, up = 1 - math.exp(-1 / ATTACK), RANGE / (release * 1000)

    def run(needed: list[float], g: float) -> tuple[list[float], float]:
        gains, wait = [], 0
        for n in needed:
            if g > n:
                g, wait = g + (n - g) * down, HOLD
            elif wait:
                wait -= 1
            else:
                g = min(0.0, g + up)
            gains.append(g)
        return gains, g

    _, begin = run(need[1000:6000], 0.0)                    # it has been at work for a while when the second second begins
    gains = np.r_[np.full(1000, begin), run(need[1000:], begin)[0]]
    at = (np.arange(len(gains)) + 0.5) * STEP
    return y * 10 ** (np.interp(np.arange(len(y)), at, gains) / 20)


def restless(y: np.ndarray) -> float:
    """How much the level goes up and down from second to second, in dB: the number of the sign."""
    second = y[RATE : len(y) // RATE * RATE].reshape(-1, RATE)
    return float(np.std(10 * np.log10(np.maximum((second.astype(float) ** 2).mean(1), 1e-18))))


def minute(i: int) -> np.ndarray:
    return np.array(np.load(DATA / "tmp" / "round19_first_minutes.npy", mmap_mode="r")[i]) / np.float32(32767)


def height(i: int) -> float:
    return loudness(minute(i))


def row(job: tuple[int, float]) -> tuple[np.ndarray, list[float]]:
    """One minute, untouched and through both recorders: (versions, windows, features), and how restless each is."""
    i, line = job
    from beehive.audio import resample, split_windows
    from beehive.features import Acoustic, acoustic_features

    global _TOOL
    if "_TOOL" not in globals():
        _TOOL = Acoustic("cpu")
    y = minute(i)
    out = [y, *(own_volume(y, line, s) for s in RELEASE.values())]
    return (np.stack([acoustic_features(split_windows(resample(v.astype(np.float32), RATE)), _TOOL) for v in out]).astype(np.float32), [restless(v) for v in out])


def score() -> None:
    import joblib

    from beehive.config import SEED as FOLD_SEED
    from beehive.experiment import baseline_mask
    from beehive.features import clip_columns, clip_vector
    from beehive.protocols import make_folds
    from check_training import FOLDER, load
    from round18_repeated_minutes import fit as fit_recipe
    from round19_compressed_files import first_minutes

    every, table = load()
    mine = table.loc[table.sort_values("clip_id").drop_duplicates("recording").index].reset_index(drop=True)
    first_minutes(mine["clip_id"].to_numpy())
    rec = pd.read_csv(FOLDER / "sbcm_recordings.csv", parse_dates=["time"]).sort_values(["hive", "time"]).reset_index(drop=True)
    rec["y_alarm"] = rec["status"].isin([1, 2]).astype(int)
    healthy = set(rec.loc[baseline_mask(rec), "recording"])
    shipped, cols = joblib.load(ROOT / "models" / "nghe_to" / "gbm.joblib"), clip_columns("motion")

    x, moves = [], []
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as pool:
        high = pd.Series(list(pool.map(height, range(len(mine)), chunksize=16)))
        line = high[mine["recording"].isin(healthy)].groupby(mine["hive"]).median() - HELD
        print("the line of the recorder in each hive, dB of full scale\n" + line.round(1).to_string(), flush=True)
        for i, (f, m) in enumerate(pool.map(row, ((i, line[h]) for i, h in enumerate(mine["hive"])), chunksize=4)):
            x.append(f)
            moves.append(m)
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
    pd.concat([mine[["recording"]].assign(version=v, p_trouble=p[:, k], nobee_share=silent[:, k], restless_db=np.array(moves)[:, k]) for k, v in enumerate(NAMES)]).to_csv(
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
        lamp[v], day[v] = np.empty(len(t), int), np.empty(len(t))
        for at in who.values():
            lamp[v][at], day[v][at] = read(t[at], mark[at], z[v][at], z[v][at], rules)
    seen = lamp["untouched"] >= 0

    # the sign: the recordings of a day that go up and down less than nearly every untouched one of the other three hives
    move = {v: of[v]["restless_db"].to_numpy() for v in NAMES}
    limit = {h: np.quantile(move["untouched"][hive != h], QUANTILE) for h in who}
    signed = {}
    for v in NAMES:
        low, out = move[v] < np.array([limit[h] for h in hive]), np.zeros(len(t), bool)
        for at in who.values():
            for i in at[~mark[at]]:
                last = at[~mark[at] & (t[at] <= t[i]) & (t[at] > t[i] - DAY)]
                out[i] = len(last) >= rules["monitor_min_recordings"] and low[last].mean() >= 0.5
        signed[v] = out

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
            "recorder": v, "scored_hours": int(seen.sum()), "other_colour": (both & (lamp[v] != lamp["untouched"])).sum() / seen.sum(), "gone_dark": (seen & (lamp[v] < 0)).sum() / seen.sum(),
            "auroc": auroc(y[both], day[v][both]), **{f"auroc_{h}": auroc(y[at][both[at]], day[v][at][both[at]]) for h, at in who.items()},
            "calm_lit": (lamp[v][calm] > 0).mean(), "trouble_lit": (lamp[v][sick_] > 0).mean(), "without_bees": np.isnan(z[v]).mean(),
            "restless_median_db": np.median(move[v]), "carries_the_sign": signed[v][seen].mean(),
            "reminders": reminders, "wrong": wrong, "losses_told": sum(np.isfinite(x) for x in waits.values()), "slowest_h": max(waits.values())})
    r = pd.DataFrame(rows)
    r.to_csv(TABLES / "round25_automatic_volume.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(r.round(3).T.to_string(header=False))
    print("\nlimit of the sign, dB: " + ", ".join(f"{h} {x:.2f}" for h, x in limit.items()))

    by = r.set_index("recorder")
    checks = []
    for v in RELEASE:
        checks += [{"rule": f"A1 a) {v}: hours of another colour or dark", "found": by.loc[v, "other_colour"] + by.loc[v, "gone_dark"], "at_most": 0.10},
                   {"rule": f"A1 b) {v}: AUROC lost", "found": by.loc["untouched", "auroc"] - by.loc[v, "auroc"], "at_most": 0.02}]
    checks += [{"rule": "A3 the sign on untouched hours", "found": by.loc["untouched", "carries_the_sign"], "at_most": 0.01},
               *({"rule": f"A3 {v}: hours without the sign", "found": 1 - by.loc[v, "carries_the_sign"], "at_most": 0.20} for v in RELEASE)]
    out = pd.DataFrame(checks)
    out["kept"] = out["found"] <= out["at_most"]
    out.to_csv(TABLES / "round25_verdict.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\n" + out.round(4).to_string(index=False))
    a1, a3 = (out[out["rule"].str.startswith(k)]["kept"].all() for k in ("A1", "A3"))
    print("\nautomatic volume " + ("does no harm here" if a1 else "does harm: the guides say to turn it off") + "; the sign " + ("goes into page and station" if a3 else "stays out"))


if __name__ == "__main__":
    if sys.argv[1:] == ["score"]:
        score()
    tables()
