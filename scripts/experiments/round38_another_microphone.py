"""Round 38 (lần 62): another microphone. Must the healthy sound be recorded again when one is changed, and will a cheap one of another kind do?

WHY. The guides say that a new microphone needs a new healthy sound, and question 28 owns up that this was reasoned and never measured. The page says of
other microphones only that nobody knows. Both cost a keeper work or money: half a day beside a hive that must be opened first, or a microphone thrown
away. What the group learned from was one kind, the INMP441, the same as in its own recorder.

WHAT IS PLAYED. The first minute of every SBCM recording (four hives, 1,222 recordings), taken as what a perfect ear would hear, then heard through a
microphone that colours it. The microphone's own hiss is added after that: white, 40 dB under the hive's healthy sound, as in round 33. The shipped
recipe, fitted on the other three hives, reads every version; then the product's rules.

    the same kind    five other pieces of it: the gain at every octave off by chance (a standard deviation of 1 dB, joined smoothly), the low corner
                     anywhere from 40 to 90 Hz
    from 100 Hz      a microphone whose sheet begins at 100, 200 or 300 Hz: 3 dB down there, 12 dB an octave below it (Butterworth, second order)
    from 200 Hz
    from 300 Hz
    speech only      from 300 to 3,400 Hz, as a telephone or a headset passes it (fourth order on both sides)
    brighter         2 dB more with every octave above 500 Hz
    duller           2 dB less with every octave above 500 Hz
    a peak           8 dB more at 2.5 kHz (Q = 1.5), as a narrow tube or a cap before the microphone gives
    more hiss        the hiss 25 dB under the bees and not 40: a cheap amplifier

    changed midway   the healthy sound came through the old microphone, everything after it comes through the new one
    from the start   all of it came through the other one

RULES, FIXED BEFORE ANY MINUTE WAS COLOURED (2026-12-27).
  L1 A microphone "misleads the lamp" if more than 10 % of the scored hours show another colour or go dark: the bar of rounds 19, 21, 22, 24, 25, 31,
     33 and 34. Compared with the same hours through the old microphone.
  L2 Changed midway, the same kind: if the middle one of the five pieces stays within the bar, the guides say that a microphone of the same kind in the
     same place needs no new healthy sound; if not, that it does.
  L3 Changed midway, another kind: the advice to record the healthy sound anew stays, with its number, if any of the eight misleads; it goes, for a
     change of kind, if none does. For a change of place it stays in any case, for that is not tried here.
  L4 From the start: the guides tell a buyer to look for a sheet that begins at the highest of 100, 200 and 300 Hz that stays within the bar, or lower;
     if none of them does, to take an INMP441. A telephone, a bright, a dull, a peaked or a hissing microphone that misleads is named as one that will
     not do; one that does not mislead is named as one that will.
  L5 The untouched minutes without added hiss must give the AUROC of round 25 again (within 0.005), else the run counts for nothing (rule 55).
  L6 Neither the model nor its two lines change.
One run. No setting is changed after it.

NOT KNOWN, AND STAYS SO. No hive was recorded with two microphones side by side. A microphone may also distort, pick up its own cable or sit in another
place; none of that is in here. A pass says "the colour of a microphone does no harm", not "any microphone will do".

    python scripts/experiments/round38_another_microphone.py          # the tables, from the scores kept in reports/tables
    python scripts/experiments/round38_another_microphone.py score    # hear everything again; needs the audio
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
TABLES = ROOT / "reports" / "tables"
SCORES = TABLES / "round38_another_microphone_scores.csv"
RATE, SEED, BAR, HISS, MORE_HISS = 8000, 42, 0.10, -40.0, -25.0
PIECES = [f"the same kind, piece {k}" for k in range(1, 6)]
STARTS = {"from 100 Hz": 100, "from 200 Hz": 200, "from 300 Hz": 300}
KINDS = [*STARTS, "speech only", "brighter", "duller", "a peak", "more hiss"]
NAMES = ["as recorded", "old microphone", *PIECES, *KINDS]
OCTAVES = np.array([31.25, 62.5, 125, 250, 500, 1000, 2000, 4000])


def gain(name: str, f: np.ndarray) -> np.ndarray:
    """What the microphone makes of every frequency, as a factor. The pieces of the same kind are the same for every recording."""
    from scipy.interpolate import PchipInterpolator

    f = np.maximum(f, 1.0)
    above = np.log2(np.maximum(f, 500) / 500)
    high = lambda corner, order: 1 / np.sqrt(1 + (corner / f) ** (2 * order))  # noqa: E731  Butterworth, sound below the corner kept out
    if name in PIECES:
        rng = np.random.default_rng(SEED + PIECES.index(name))
        off, corner = rng.normal(0, 1, len(OCTAVES)), rng.uniform(40, 90)
        return 10 ** (PchipInterpolator(np.log2(OCTAVES), off)(np.clip(np.log2(f), np.log2(31.25), np.log2(4000))) / 20) * high(corner, 2) / high(60, 2)
    if name in STARTS:
        return high(STARTS[name], 2)
    if name == "speech only":
        return high(300, 4) / np.sqrt(1 + (f / 3400) ** 8)
    if name in ("brighter", "duller"):
        return 10 ** ((2 if name == "brighter" else -2) * above / 20)
    if name == "a peak":
        r = f / 2500   # of a peaking filter whose gain is A at its middle and 1 far from it
        a = 10 ** (8 / 20)
        return np.sqrt(((1 - r**2) ** 2 + (a * r / 1.5) ** 2) / ((1 - r**2) ** 2 + (r / 1.5) ** 2))
    return np.ones_like(f)


def heard(name: str, y: np.ndarray, hiss: np.ndarray) -> np.ndarray:
    """A minute through this microphone, with its hiss; ``hiss`` is as loud as the healthy bees of the hive."""
    if name == "as recorded":
        return y
    coloured = np.fft.irfft(np.fft.rfft(y) * gain(name, np.fft.rfftfreq(len(y), 1 / RATE)), len(y))
    return (coloured + hiss * 10 ** ((MORE_HISS if name == "more hiss" else HISS) / 20)).astype(np.float32)


def size(i: int) -> float:
    from round25_automatic_volume import minute

    return float(np.sqrt(np.mean(minute(i) ** 2)))


def row(job: tuple[int, float]) -> np.ndarray:
    """One minute through every microphone: (versions, windows, features)."""
    from beehive.audio import split_windows
    from beehive.features import Acoustic, acoustic_features
    from round25_automatic_volume import minute

    global _TOOL
    if "_TOOL" not in globals():
        _TOOL = Acoustic("cpu")
    i, bees = job
    y = minute(i)
    hiss = np.random.default_rng(i).normal(0, bees, len(y))
    return np.stack([acoustic_features(split_windows(heard(v, y, hiss)), _TOOL) for v in NAMES]).astype(np.float32)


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
    rec["healthy"] = baseline_mask(rec)
    shipped, cols = joblib.load(ROOT / "models" / "nghe_to" / "gbm.joblib"), clip_columns("motion")
    clips, silent = np.empty((len(mine), len(NAMES), len(cols)), np.float32), np.empty((len(mine), len(NAMES)))
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as pool:
        loud = pd.Series(list(pool.map(size, range(len(mine)), chunksize=16)), index=mine["recording"])
        own = rec[rec["healthy"]].assign(loud=lambda r: r["recording"].map(loud)).groupby("hive")["loud"].median()
        for i, x in enumerate(pool.map(row, enumerate(mine["hive"].map(own).to_numpy()), chunksize=4)):
            clips[i] = [clip_vector(v)[cols] for v in x]
            silent[i] = (shipped["bee"].predict_proba(x.reshape(-1, x.shape[-1]))[:, 1] < 0.5).reshape(x.shape[:-1]).mean(-1)
            if (i + 1) % 200 == 0:
                print(f"  heard {i + 1}/{len(mine)}", flush=True)
    p = np.empty((len(mine), len(NAMES)))
    for hive, train, _ in make_folds(table, "hive", table["y_state"].to_numpy(), seed=FOLD_SEED):
        test, model = np.flatnonzero(mine["hive"].to_numpy() == hive), fit_recipe(every, table, train)
        for k in range(len(NAMES)):
            p[test, k] = 1 - model.predict_proba(clips[test, k])[:, 0]
        print(f"  scored without {hive}: {len(test)} recordings", flush=True)
    pd.concat([mine[["recording"]].assign(version=v, p_trouble=p[:, k], nobee_share=silent[:, k]) for k, v in enumerate(NAMES)]).to_csv(
        SCORES, index=False, float_format="%.4f", lineterminator="\n")


def tables() -> None:
    from beehive.evaluation import auroc
    from beehive.experiment import baseline_mask, logit
    from check_training import FOLDER
    from round22_rain_and_wind import read

    rules = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
    rec = pd.read_csv(FOLDER / "sbcm_recordings.csv", parse_dates=["time"]).sort_values(["hive", "time"]).reset_index(drop=True)
    rec["y_alarm"] = rec["status"].isin([1, 2]).astype(int)
    mark, y, hive = baseline_mask(rec), rec["y_alarm"].to_numpy(), rec["hive"].to_numpy()
    t = rec["time"].to_numpy().astype("datetime64[s]").astype(np.int64)
    kept = pd.read_csv(SCORES).set_index(["version", "recording"])
    of = {v: kept.loc[v].loc[rec["recording"]] for v in NAMES}
    z = {v: np.where(of[v]["nobee_share"] >= rules["nobee_share"], np.nan, logit(of[v]["p_trouble"].to_numpy())) for v in NAMES}
    who = [np.flatnonzero(hive == h) for h in np.unique(hive)]

    def lamps(version: str, healthy: str) -> tuple[np.ndarray, np.ndarray]:
        lamp, day = np.full(len(t), -1), np.full(len(t), np.nan)
        for at in who:
            lamp[at], day[at] = read(t[at], mark[at], z[version][at], z[version][at], rules, base=z[healthy][at])
        return lamp, day

    old, _ = lamps("old microphone", "old microphone")
    seen, rows = old >= 0, []
    for v in NAMES:
        for use, healthy in (("from the start", v), ("changed midway", "old microphone")):
            if v in NAMES[:2] and use == "changed midway":
                continue
            lamp, day = lamps(v, healthy)
            both = seen & (lamp >= 0)
            other, dark = (both & (lamp != old)).sum() / seen.sum(), (seen & (lamp < 0)).sum() / seen.sum()
            rows.append({"microphone": v, "use": use, "scored_hours": int(seen.sum()), "other_colour": other, "gone_dark": dark, "auroc": auroc(y[both], day[both]),
                         "calm_lit": (lamp[seen & (y == 0)] > 0).mean(), "trouble_lit": (lamp[seen & (y == 1)] > 0).mean(), "misleads": other + dark > BAR})
    r = pd.DataFrame(rows)
    r.to_csv(TABLES / "round38_another_microphone.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(r.round(3).to_string(index=False), "\n")

    known = pd.read_csv(TABLES / "round25_automatic_volume.csv").iloc[0]["auroc"]
    assert abs(r.iloc[0]["auroc"] - known) <= 0.005, f"the untouched minutes give {r.iloc[0]['auroc']:.4f}, round 25 gave {known:.4f}: nothing here counts"
    r["changed"] = r["other_colour"] + r["gone_dark"]
    at = r.set_index(["use", "microphone"])
    same = float(at.loc["changed midway"].loc[PIECES, "changed"].median())
    midway, start = at.loc["changed midway"].loc[KINDS, "changed"], at.loc["from the start"].loc[KINDS, "changed"]
    good = [hz for name, hz in STARTS.items() if start[name] <= BAR]
    verdict = [{"rule": "L2 changed midway, the same kind (middle of five)", "found": same, "says": "no new healthy sound" if same <= BAR else "a new healthy sound"},
               {"rule": f"L3 changed midway, another kind, the worst ({midway.idxmax()})", "found": midway.max(), "says": "a new healthy sound" if midway.max() > BAR else "no new healthy sound"},
               {"rule": "L4 the highest beginning of a sheet that will do, Hz", "found": max(good) if good else 0, "says": "or lower" if good else "take an INMP441"},
               *({"rule": f"L4 from the start: {k}", "found": start[k], "says": "will do" if start[k] <= BAR else "will not do"} for k in KINDS)]
    pd.DataFrame(verdict).to_csv(TABLES / "round38_verdict.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(pd.DataFrame(verdict).round(4).to_string(index=False))


if __name__ == "__main__":
    if sys.argv[1:] == ["score"]:
        score()
    tables()
