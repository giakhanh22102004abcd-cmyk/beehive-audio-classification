"""Round 34 (lần 58): an engine beside the yard, a road with motorbikes, people and loudspeakers. When does the lamp go wrong, and how far is far enough?

WHY. Rain, wind and propolis have been tried (rounds 22 and 33). Nobody has asked about the noises that people make, and a yard in Viet Nam has
them: a pump, a generator, the road, a house with a loudspeaker. The guide for keepers does not say a word about them.

WHAT IS NOT KNOWN, AND STAYS SO. The group has no recording of a hive with an engine running beside it and of the same hive without. The three
noises here are made by a computer after what such noises are known to be like. A pass says only "these noises do no harm", a failure says "be
careful"; neither replaces a recorder in a noisy yard.

    engine   a pump or a generator, one cylinder, four strokes, 3,000 turns a minute: 25 firings a second, 10 % uneven, the speed wandering by 1 %;
             each firing rings in the exhaust at 90, 180 and 400 Hz and is gone within some hundredths of a second; 6 dB under it the hiss of fan
             and valves
    road     motorbikes, eight a minute on average, none like the other: 40 to 60 firings a second, nearest for about three seconds, with their
             tyres; 10 dB under them the rumble of a road further off that never falls silent
    voices   people talking, a television, a loudspeaker: noise with the average spectrum of speech (level from 100 to 500 Hz, falling by 9 dB an
             octave above), swelling with the syllables four times a second or so, and silent for a third of the time

All three come in through the wall of the hive, which lets low sound through better than high: 6 dB an octave above 500 Hz. Each is laid over the
first minute of every SBCM recording (four hives, 1,222 recordings) as loud as the bees of that hive when it was healthy, 10 dB softer (in the
open: three times as far away) and 20 dB softer (ten times). The loudness of a noise does not follow the bees: an engine does not care. The
shipped recipe, fitted on the other three hives, reads every version, then the product's rules: a minute without bee sound is not counted, minus
the hive's own healthy hours, mean of the last 24 hours, at least 8 recordings, the two shipped lines.

    a spell     the last 1, 3, 6, 12 or 24 hours before a reading are noisy, all the others are not. Every scored hour is taken once as the end.
    after it    the same reading 6, 12 and 18 hours after a spell of 6 hours
    the mark    only the healthy hours were recorded in the noise
    evenings    three hours of every day, 18 to 21 h, the healthy days too
    always      every hour, the healthy ones too

RULES, FIXED BEFORE ANY OF THESE NOISES WAS LAID OVER ANY RECORDING (2026-12-27).
  N1 A noise "misleads the lamp" if after a spell of 6 hours, as loud as the bees, more than 10 % of the scored hours show another colour or go
     dark: the bar of rounds 19, 21, 22, 24, 25, 31 and 33.
  N2 For a noise that does, the guides say how far is far enough: three times as far if 10 dB softer stays within the bar, ten times if only 20 dB
     softer does. If neither does, they say: no such noise while the recorder is running.
  N3 For a noise that is there every hour, the healthy ones too, as loud as the bees: if at most 10 % change, the guides say that such a place will
     do as long as the healthy sound was recorded in the same noise; if more, they say not to put a recorder there. The three hours of every
     evening are judged in the same way.
  N4 If the healthy sound alone was recorded in the noise, as loud as the bees, and more than 10 % change, the guides say to record it in silence.
  N5 The untouched minutes must give the AUROC of round 25 again (within 0.005), else the run counts for nothing (rule 55).
  N6 No sign is sought by which the machine could tell by itself that an engine is running. Three such signs have failed (rounds 22, 25 and 33); a
     fourth, sought on the same four hives, would have been chosen and not found.
  N7 Neither the model nor its two lines change.
One run. No setting is changed after it.

    python scripts/experiments/round34_noise_of_people.py          # the tables, from the scores kept in reports/tables
    python scripts/experiments/round34_noise_of_people.py score    # hear everything again; needs the audio
    python scripts/experiments/round34_noise_of_people.py sounds   # the three sounds of the page, added after the run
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
SCORES = TABLES / "round34_noise_of_people_scores.csv"
RATE, SEED, WALL, BAR = 8000, 42, 500.0, 0.10
SOFTER = (0, 10, 20)                       # dB of the healthy bees above the noise
KINDS = ("engine", "road", "voices")
NAMES = ["clean", *(f"{kind}+{level}" for kind in KINDS for level in SOFTER)]
SPELLS, AFTER, EVENING = (1, 3, 6, 12, 24), (6, 12, 18), (18, 19, 20)


# ---------------------------------------------------------------- the noises
def shaped(n: int, rng: np.random.Generator, gain) -> np.ndarray:
    """White noise with this gain at every frequency, of unit power."""
    f = np.fft.rfftfreq(n, 1 / RATE)
    y = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * gain(f), n)
    return y / y.std()


def exhaust(n: int, rng: np.random.Generator, firings: float, tones: tuple[tuple[float, float], ...]) -> np.ndarray:
    """An engine with so many firings a second; each rings at these tones (Hz) and dies away in that time (s)."""
    from scipy.signal import lfilter

    speed = firings * (1 + 0.01 * shaped(n, rng, lambda f: ((f > 0) & (f < 0.5)).astype(float)))
    at = np.flatnonzero(np.diff(np.floor(np.cumsum(speed) / RATE)) > 0)
    hits = np.zeros(n)
    hits[at] = 1 + 0.1 * rng.standard_normal(len(at))
    y = np.zeros(n)
    for hz, gone in tones:
        a, w = np.exp(-1 / (gone * RATE)), 2 * np.pi * hz / RATE
        y += lfilter([np.sin(w)], [1, -2 * a * np.cos(w), a * a], hits)
    y -= y.mean()
    return y / y.std() + 0.5 * shaped(n, rng, lambda f: 500 / np.hypot(f, 500))


def engine(n: int, rng: np.random.Generator) -> np.ndarray:
    return exhaust(n, rng, 25, ((90, 0.012), (180, 0.008), (400, 0.004)))


def road(n: int, rng: np.random.Generator) -> np.ndarray:
    t, y = np.arange(n) / RATE, np.zeros(n)
    for _ in range(rng.poisson(8 * n / RATE / 60)):
        near = 1 / np.hypot(1, (t - rng.uniform(0, n / RATE)) / 1.5)          # the sound falls with the distance of what drives past
        y += near * rng.lognormal(0, 0.5) * exhaust(n, rng, rng.uniform(40, 60), ((120, 0.010), (300, 0.006), (700, 0.003)))
    far = shaped(n, rng, lambda f: np.where(f < 20, 0.0, 100 / np.hypot(f, 100)))
    return y + far * (0.3 * y.std() if y.any() else 1.0)


def voices(n: int, rng: np.random.Generator) -> np.ndarray:
    speech = shaped(n, rng, lambda f: np.where(f < 100, 0.0, np.where(f < 500, 1.0, (500 / np.maximum(f, 500)) ** 1.5)))
    syllables = np.exp(0.9 * shaped(n, rng, lambda f: ((f > 2) & (f < 6)).astype(float)))
    talking = shaped(n, rng, lambda f: ((f > 0) & (f < 0.5)).astype(float)) > -0.43      # two thirds of the time
    return speech * syllables * talking


def inside(kind: str, n: int, i: int) -> np.ndarray:
    """The noise as it is in the hive, of unit power."""
    y = {"engine": engine, "road": road, "voices": voices}[kind](n, np.random.default_rng([SEED, KINDS.index(kind), i]))
    f = np.fft.rfftfreq(n, 1 / RATE)
    y = np.fft.irfft(np.fft.rfft(y) * WALL / np.hypot(f, WALL), n)
    return y / y.std()


def size(i: int) -> float:
    from round25_automatic_volume import minute

    return float(minute(i)[RATE:].std())      # after the switch-on noise of the first second


def row(job: tuple[int, float]) -> np.ndarray:
    """One minute, as it was and in every noise: (versions, windows, features)."""
    from beehive.audio import split_windows
    from beehive.features import Acoustic, acoustic_features
    from round25_automatic_volume import minute

    global _TOOL
    if "_TOOL" not in globals():
        _TOOL = Acoustic("cpu")
    i, bees = job
    y = minute(i)
    heard = [y]
    for kind in KINDS:
        z = inside(kind, len(y), i) * bees
        heard += [y + z * 10 ** (-level / 20) for level in SOFTER]
    return np.stack([acoustic_features(split_windows(v.astype(np.float32)), _TOOL) for v in heard]).astype(np.float32)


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
    shipped, cols = joblib.load(ROOT / "models" / "nghe_to" / "gbm.joblib"), clip_columns("motion")
    x = []
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as pool:
        loud = pd.Series(list(pool.map(size, range(len(mine)), chunksize=16)), index=mine["recording"])
        own = rec[baseline_mask(rec)].assign(loud=lambda r: r["recording"].map(loud)).groupby("hive")["loud"].median()
        for i, f in enumerate(pool.map(row, enumerate(mine["hive"].map(own)), chunksize=4)):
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


def sounds() -> None:
    """The three sounds that the page lets a keeper hold a test recording against: one healthy hive in a quiet place, with an engine 10 dB
    softer than its bees, and with one as loud. The bees are equally loud in all three."""
    import soundfile as sf

    long, seam = 10 * RATE, RATE // 2
    y, rate = sf.read(ROOT / "web" / "static" / "samples" / "s4-queenright0-1.ogg", dtype="float32")
    assert rate == RATE
    whole = [y[i : i + long + seam] for i in range(RATE, len(y) - long - seam, RATE)]
    bees = min(whole, key=lambda x: abs(np.log(x.std() / y[RATE:].std())))           # the piece that is as loud as the whole minute
    noise = inside("engine", long + seam, 0) * bees.std()
    ramp = np.linspace(0, 1, seam)

    def ring(x: np.ndarray) -> np.ndarray:   # the end runs into the beginning, so that it can be played over and over
        return np.r_[x[:seam] * np.sqrt(ramp) + x[long:] * np.sqrt(1 - ramp), x[seam:long]]

    out = {"yen": ring(bees), "xa": ring(bees + noise * 10 ** (-10 / 20)), "gan": ring(bees + noise)}
    top = 0.89 / max(np.abs(v).max() for v in out.values())
    folder = ROOT / "web" / "static" / "samples" / "cho"
    folder.mkdir(exist_ok=True)
    for name, v in out.items():
        sf.write(folder / f"{name}.ogg", (v * top).astype(np.float32), RATE, format="OGG", subtype="VORBIS")
        print(name, (folder / f"{name}.ogg").stat().st_size, "bytes", round(20 * np.log10(v.std() / out["yen"].std()), 2), "dB above the quiet place")


# ---------------------------------------------------------------- what the scores say
def tables() -> None:
    from beehive.evaluation import auroc
    from beehive.experiment import baseline_mask, logit
    from check_training import FOLDER
    from round22_rain_and_wind import read

    rules = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
    rec = pd.read_csv(FOLDER / "sbcm_recordings.csv", parse_dates=["time"]).sort_values(["hive", "time"]).reset_index(drop=True)
    rec["y_alarm"] = rec["status"].isin([1, 2]).astype(int)
    mark, y, hive = baseline_mask(rec), rec["y_alarm"].to_numpy(), rec["hive"].to_numpy()
    t, evening = rec["time"].to_numpy().astype("datetime64[s]").astype(np.int64), rec["time"].dt.hour.isin(EVENING).to_numpy()
    kept = pd.read_csv(SCORES).set_index(["version", "recording"])
    of = {v: kept.loc[v].loc[rec["recording"]] for v in NAMES}
    z = {v: np.where(of[v]["nobee_share"] >= rules["nobee_share"], np.nan, logit(of[v]["p_trouble"].to_numpy())) for v in NAMES}
    who = [np.flatnonzero(hive == h) for h in np.unique(hive)]

    def lamps(dry: np.ndarray, wet: np.ndarray, base: np.ndarray, **how) -> tuple[np.ndarray, np.ndarray]:
        lamp, day = np.full(len(t), -1), np.full(len(t), np.nan)
        for at in who:
            lamp[at], day[at] = read(t[at], mark[at], dry[at], wet[at], rules, base=base[at], **how)
        return lamp, day

    first, day = lamps(z["clean"], z["clean"], z["clean"])
    seen = first >= 0
    found, known = auroc(y[seen], day[seen]), pd.read_csv(TABLES / "round25_automatic_volume.csv").iloc[0]["auroc"]
    print(f"clean: {seen.sum()} scored hours, AUROC {found:.4f}")
    assert abs(found - known) <= 0.005, f"the untouched minutes give {found:.4f}, round 25 gave {known:.4f}: nothing here counts"

    def judge(lamp: np.ndarray) -> dict:
        was, now, calm = first[seen], lamp[seen], (y == 0)[seen]
        return {"other_colour": ((now >= 0) & (now != was)).mean(), "gone_dark": (now < 0).mean(), "calm_lit": (now[calm] > 0).mean(), "trouble_lit": (now[~calm] > 0).mean()}

    rows = [{"noise": "none", "softer_db": 0, "how": "clean", "hours": 0, **judge(first)}]
    for v in NAMES[1:]:
        kind, level = v.split("+")
        dry, wet, night = z["clean"], z[v], np.where(evening, z[v], z["clean"])
        ways = [("spell", s, lamps(dry, wet, dry, spell=s)) for s in SPELLS] + [("after 6 hours of it", k, lamps(dry, wet, dry, spell=6, after=k)) for k in AFTER]
        ways += [("in the mark only", 0, lamps(dry, dry, wet)), ("every evening", 3, lamps(night, night, night)), ("always", 24, lamps(wet, wet, wet))]
        rows += [{"noise": kind, "softer_db": int(level), "how": how, "hours": h, **judge(lamp)} for how, h, (lamp, _) in ways]
    r = pd.DataFrame(rows)
    r.to_csv(TABLES / "round34_noise_of_people.csv", index=False, float_format="%.4f", lineterminator="\n")
    r["wrong"] = r["other_colour"] + r["gone_dark"]
    print(r[1:].pivot_table(index=["noise", "softer_db"], columns=["how", "hours"], values="wrong", sort=False).round(3).to_string())
    print(r[r["how"].isin(["clean", "always"]) | (r["how"].eq("spell") & r["hours"].eq(6))].round(3).to_string(index=False))

    pick = lambda kind, how, h, level=0: r.query("noise == @kind and how == @how and hours == @h and softer_db == @level")["wrong"].item()  # noqa: E731
    verdict = []
    for kind in KINDS:
        near = [pick(kind, "spell", 6, level) for level in SOFTER]
        far = "harmless" if near[0] <= BAR else "three times as far" if near[1] <= BAR else "ten times as far" if near[2] <= BAR else "not while the recorder runs"
        verdict += [{"rule": f"N1 {kind}, six hours", "found": near[0]}, {"rule": f"N2 {kind}, six hours, 10 dB softer", "found": near[1]}, {"rule": f"N2 {kind}, six hours, 20 dB softer", "found": near[2]},
                    {"rule": f"N3 {kind}, every hour", "found": pick(kind, "always", 24)}, {"rule": f"N3 {kind}, every evening", "found": pick(kind, "every evening", 3)},
                    {"rule": f"N4 {kind}, in the healthy hours only", "found": pick(kind, "in the mark only", 0)}]
        print(f"{kind}: {far}")
    v = pd.DataFrame(verdict)
    v["at_most"], v["kept"] = BAR, v["found"] <= BAR
    v.to_csv(TABLES / "round34_verdict.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\n" + v.round(4).to_string(index=False))


if __name__ == "__main__":
    if sys.argv[1:] == ["sounds"]:
        sounds()
        sys.exit()
    if sys.argv[1:] == ["score"]:
        score()
    tables()
