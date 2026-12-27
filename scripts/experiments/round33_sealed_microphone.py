"""Round 33 (lần 57): the bees seal the microphone with propolis. When does the lamp go wrong, and does the sound itself give it away?

WHY. Bees cover whatever is foreign to them with propolis and wax; the guide asks for a frame with steel mesh on both faces round the
microphone, and for scraping it at the next opening. Nobody has asked what the lamp does while the holes close. A hive that sounds dull
because of its microphone must not look like a hive in trouble, nor like a calm one.

WHAT A CLOSING MESH DOES. The frame is a small room, the open holes are its necks: together they let the low sound in and keep the high
sound out, above f = c / 2 pi * sqrt(n S / (V L)). Here c = 350 m/s in the warmth of the hive; the frame of the guide, 10 x 10 cm wide
and 2 cm deep, V = 200 cm3; a hole of the 3.2 mm mesh is 2.7 mm wide, S = 7.3 mm2; L = 0.5 mm of wire plus 0.85 of the hole's radius
on either side = 3.1 mm. Both faces have 1950 holes. So:

    one hole in twenty left     97 holes    1.9 kHz
    one in two hundred          10 holes    600 Hz
    one hole left                1 hole     190 Hz

Above f the sound falls by 12 dB an octave (a second-order low pass; its sharpness is taken as Q = 1). The microphone's own noise does not
fall with it: white, 40 dB under the hive's healthy sound, which is a microphone of 61 dB signal to noise (INMP441, the maker's sheet, at
94 dB) in a hive of 73 dB. It is added to every version, the open one too.

WHAT IS PLAYED. The first minute of every SBCM recording (four hives, 1,222 recordings), the shipped recipe fitted on the other three hives,
read as the product reads it. The healthy sound is always taken through the open mesh, for the microphone was new then; everything after it
goes through the mesh as it is at that stage.

THE SIGN. One number needs no learning: how loud the high sound is (Mel bands from 1.5 to 4 kHz) against the band of the hum (150 to 600 Hz), in
dB, the median of the recording's windows, minus the median of the hive's healthy recordings. A hive is called dull when its last N recordings
all lie D = 10 dB or more below: a tenth of the power, the line of round 30.

RULES, FIXED BEFORE ANY MINUTE WENT THROUGH THE MESH AND BEFORE THE SIGN WAS COMPUTED FOR ANY RECORDING (2026-12-27).
  K1 A stage "misleads the lamp" if more than 10 % of the scored hours show another colour or go dark (the bar of rounds 19, 22, 24, 25, 31).
  K2 N is the smallest of 3, 6, 12 and 24 with which the open microphones of the four hives of California call dull at most once in all, and
     those of Montréal (1,394 recordings, another recorder) at most once in all, as in round 30. Every such call is a wrong one.
  K3 The sign goes into the product if there is such an N and if, at every stage that misleads the lamp, at least 80 % of the scored hours carry
     it. Then a dull hive has no lamp, the keeper is told to look at the microphone, and no reminder about the queen is sent for it.
  K4 If a stage misleads the lamp and the sign does not catch it, the guides say so: the lamp goes wrong, the machine cannot tell, scrape the mesh
     at every opening.
  K5 If no stage misleads the lamp, that is written down and nothing goes into the product.
  K6 The untouched minutes without added noise must give the AUROC of round 25 again (within 0.005), else the run counts for nothing (rule 55).
  K7 Neither the model nor its lines change.
One run. No setting is changed after it.

NOT KNOWN, AND STAYS SO. No mesh was ever sealed by bees and recorded. Propolis also moves with the sound, like a skin, and lets some of it
through; a bare microphone, sealed at its own opening, is another case. The size of the room and of the holes is that of the guide.

    python scripts/experiments/round33_sealed_microphone.py          # the tables, from the scores kept in reports/tables
    python scripts/experiments/round33_sealed_microphone.py score    # hear everything again; needs the audio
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
SCORES, SIGN = TABLES / "round33_sealed_microphone_scores.csv", TABLES / "round33_clearness.csv"
RATE = 8000
ROOM, HOLE, NECK, WARM, SHARP = 200e-6, 2.7e-3**2, 3.1e-3, 350.0, 1.0      # m3, m2, m, m/s, Q
NOISE = -40.0                                                             # dB against the hive's healthy sound
LEFT = {"one hole in twenty": 97, "one in two hundred": 10, "one hole": 1}
NAMES = ["as recorded", "open mesh", *LEFT]
HIGH, HUM, DULL, LEAST, MOST = (1500, 4000), (150, 600), 10.0, (3, 6, 12, 24), 1
FARMS = ("California", "Montréal")


def edge(holes: int) -> float:
    """The frequency above which a room with so many open holes keeps the sound out, Hz."""
    return WARM / (2 * math.pi) * math.sqrt(holes * HOLE / (ROOM * NECK))


def through(y: np.ndarray, hz: float) -> np.ndarray:
    """A second-order low pass (bilinear, R. Bristow-Johnson's cookbook)."""
    from scipy.signal import lfilter

    w = 2 * math.pi * hz / RATE
    a, c = math.sin(w) / (2 * SHARP), math.cos(w)
    return lfilter(np.array([(1 - c) / 2, 1 - c, (1 - c) / 2]) / (1 + a), [1, -2 * c / (1 + a), (1 - a) / (1 + a)], y).astype(np.float32)


def clear(x: np.ndarray) -> np.ndarray:
    """The high sound against the hum, dB, of windows (..., 322 numbers)."""
    from beehive.features import acoustic_names
    from round27_one_number import bands

    names = acoustic_names()
    of = lambda b: x[..., [names.index(f"band_mean_{i}") for i in bands(*b)]].mean(-1)  # noqa: E731
    return of(HIGH) - of(HUM)


def size(i: int) -> float:
    from round25_automatic_volume import minute

    return float(np.sqrt(np.mean(minute(i) ** 2)))


def row(job: tuple[int, float]) -> np.ndarray:
    """One minute as it was, and with the microphone's noise through every mesh: (versions, windows, features)."""
    from beehive.audio import split_windows
    from beehive.features import Acoustic, acoustic_features
    from round25_automatic_volume import minute

    global _TOOL
    if "_TOOL" not in globals():
        _TOOL = Acoustic("cpu")
    i, noise = job
    y = minute(i)
    hiss = np.random.default_rng(i).normal(0, noise, len(y)).astype(np.float32)
    heard = [y, y + hiss, *(through(y, edge(n)) + hiss for n in LEFT.values())]
    return np.stack([acoustic_features(split_windows(v), _TOOL) for v in heard]).astype(np.float32)


def score() -> None:
    import joblib

    from beehive.config import SEED as FOLD_SEED
    from beehive.experiment import baseline_mask
    from beehive.features import clip_columns, clip_vector
    from beehive.protocols import make_folds
    from check_training import FOLDER, load
    from round18_repeated_minutes import fit as fit_recipe
    from round19_compressed_files import first_minutes
    from round22_rain_and_wind import farm_windows

    every, table = load()
    mine = table.loc[table.sort_values("clip_id").drop_duplicates("recording").index].reset_index(drop=True)
    first_minutes(mine["clip_id"].to_numpy())
    rec = pd.read_csv(FOLDER / "sbcm_recordings.csv", parse_dates=["time"]).sort_values(["hive", "time"]).reset_index(drop=True)
    rec["y_alarm"] = rec["status"].isin([1, 2]).astype(int)
    rec["healthy"] = baseline_mask(rec)
    shipped, cols = joblib.load(ROOT / "models" / "nghe_to" / "gbm.joblib"), clip_columns("motion")
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as pool:
        loud = pd.Series(list(pool.map(size, range(len(mine)), chunksize=16)), index=mine["recording"])
        own = rec[rec["healthy"]].assign(loud=lambda r: r["recording"].map(loud)).groupby("hive")["loud"].median()
        noise = mine["hive"].map(own).to_numpy() * 10 ** (NOISE / 20)
        x = []
        for i, f in enumerate(pool.map(row, enumerate(noise), chunksize=4)):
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
    high = np.median(clear(x), axis=-1)
    pd.concat([mine[["recording"]].assign(version=v, p_trouble=p[:, k], nobee_share=silent[:, k], clear=high[:, k]) for k, v in enumerate(NAMES)]).to_csv(
        SCORES, index=False, float_format="%.4f", lineterminator="\n")
    # the open microphones of both farms, for the false calls
    there, w = farm_windows()
    home = rec.assign(farm=FARMS[0], clear=rec["recording"].map(pd.Series(high[:, 0], index=mine["recording"])))
    away = there.assign(farm=FARMS[1], healthy=there["is_mark"], clear=np.median(clear(w), axis=1))
    pd.concat([home, away])[["farm", "hive", "time", "healthy", "clear"]].sort_values(["farm", "hive", "time"]).to_csv(SIGN, index=False, float_format="%.2f", lineterminator="\n")


def dull(off: np.ndarray, n: int) -> np.ndarray:
    """At which recordings have the last ``n`` all lain DULL dB or more below the healthy sound?"""
    run, out = 0, np.zeros(len(off), bool)
    for i, d in enumerate(off):
        run = run + 1 if d <= -DULL else 0
        out[i] = run >= n
    return out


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
    who = {h: np.flatnonzero(hive == h) for h in np.unique(hive)}
    z = {v: np.where(of[v]["nobee_share"] >= rules["nobee_share"], np.nan, logit(of[v]["p_trouble"].to_numpy())) for v in NAMES}

    # K2: the false calls of open microphones, seven colonies
    open_ = pd.read_csv(SIGN, parse_dates=["time"])
    own = open_[open_["healthy"]].groupby(["farm", "hive"])["clear"].median().rename("own")
    later = open_[~open_["healthy"]].join(own, on=["farm", "hive"]).dropna(subset=["own"]).sort_values(["farm", "hive", "time"])
    later["off"] = later["clear"] - later["own"]
    calls = pd.DataFrame([{"farm": farm, "hive": h, "in_a_row": n, "recordings": len(g), "lowest_dB": g["off"].min(),
                           "calls": int(np.diff(np.r_[0, dull(g["off"].to_numpy(), n).astype(int)]).clip(0).sum())} for (farm, h), g in later.groupby(["farm", "hive"]) for n in LEAST])
    calls.to_csv(TABLES / "round33_false_calls.csv", index=False, float_format="%.2f", lineterminator="\n")
    per = calls.groupby(["in_a_row", "farm"])["calls"].sum()
    in_a_row = next((n for n in LEAST if all(per[n, f] <= MOST for f in FARMS)), None)

    lamp, day, sign = {}, {}, {}
    for v in NAMES:
        base = z["as recorded" if v == "as recorded" else "open mesh"]          # the healthy sound came through the open mesh
        clean = of["as recorded" if v == "as recorded" else "open mesh"]["clear"].to_numpy()
        lamp[v], day[v], sign[v] = np.full(len(t), -1), np.full(len(t), np.nan), np.zeros(len(t), bool)
        for at in who.values():
            lamp[v][at], day[v][at] = read(t[at], mark[at], z[v][at], z[v][at], rules, base=base[at])
            after = at[~mark[at]]
            sign[v][after] = dull(of[v]["clear"].to_numpy()[after] - np.median(clean[at][mark[at]]), in_a_row or max(LEAST))
    seen = lamp["open mesh"] >= 0
    rows = []
    for v in NAMES:
        both = seen & (lamp[v] >= 0)
        rows.append({"version": v, "holes": LEFT.get(v, 1950 if v == "open mesh" else 0), "edge_hz": edge(LEFT[v]) if v in LEFT else 0.0, "scored_hours": int(seen.sum()),
                     "other_colour": (both & (lamp[v] != lamp["open mesh"])).sum() / seen.sum(), "gone_dark": (seen & (lamp[v] < 0)).sum() / seen.sum(),
                     "auroc": auroc(y[both], day[v][both]), "calm_lit": (lamp[v][seen & (y == 0)] > 0).mean(), "trouble_lit": (lamp[v][seen & (y == 1)] > 0).mean(),
                     "carries_sign": sign[v][seen].mean(), "clear_dB": float(np.median(of[v]["clear"][~mark]) - np.median(of["open mesh"]["clear"][~mark]))})
    r = pd.DataFrame(rows)
    r["misleads"] = r["other_colour"] + r["gone_dark"] > 0.10
    r.to_csv(TABLES / "round33_sealed_microphone.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(r.round(3).T.to_string(header=False), "\n")
    print(calls.pivot_table(index=["farm", "hive"], columns="in_a_row", values="calls").to_string(), "\n")
    print(calls.groupby(["farm", "hive"])["lowest_dB"].min().to_string(), "\n")

    known = pd.read_csv(TABLES / "round25_automatic_volume.csv").iloc[0]["auroc"]
    assert abs(r.iloc[0]["auroc"] - known) <= 0.005, f"the untouched minutes give {r.iloc[0]['auroc']:.4f}, round 25 gave {known:.4f}: nothing here counts"
    bad = r[r["version"].isin(LEFT) & r["misleads"]]
    caught = in_a_row is not None and (bad["carries_sign"] >= 0.80).all()
    verdict = "K5: no stage misleads the lamp" if bad.empty else f"K3: the sign goes into the product, {in_a_row} recordings in a row" if caught else "K4: the lamp goes wrong and the machine cannot tell"
    pd.DataFrame([{"in_a_row": in_a_row or 0, "stages_that_mislead": len(bad), "least_caught": bad["carries_sign"].min() if len(bad) else np.nan, "verdict": verdict}]).to_csv(
        TABLES / "round33_verdict.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(verdict)


if __name__ == "__main__":
    if sys.argv[1:] == ["score"]:
        score()
    tables()
