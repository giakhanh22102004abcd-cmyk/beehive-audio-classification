"""Round 22 (lần 46): does rain on the lid, or wind against the walls, change the lamp?

WHY. It is the first thing a keeper asks, and nobody could answer. The four hives were recorded in California in June and
July, where it did not rain; the limits said nothing of it. A yard in Viet Nam has weeks of rain.

WHAT IS NOT KNOWN, AND STAYS SO. The group has no recording of real rain inside a hive that comes with a dry one beside it.
The two noises here are made by a computer after what rain and wind are known to be like. A pass says only "these noises do
no harm"; a failure says "be careful in the rain". Neither replaces a recorder in a wet yard.

    rain    a steady hiss (white, falling below 500 Hz) and 60 drops a second, each a click that dies away in 4 ms, of
            uneven strength; as much power in the drops as in the hiss
    wind    a rumble from 20 Hz up whose power falls by 6 dB an octave, swelling and sinking in gusts slower than 0.5 Hz

Each is laid over the first minute of every SBCM recording (four hives, 1,222 recordings) with the bees 10 dB louder than
the noise, as loud, and 10 dB softer. The clean and the noisy minute are read by the shipped recipe fitted on the other
three hives, then as the product reads them: a minute without bee sound is not counted (the shipped gate), minus the
hive's own mark (first 12 hours, dry), mean of the last 24 hours, at least 8 recordings, the two shipped lines.

    a spell     the last 1, 3, 6, 12 or 24 hours before a reading are noisy, all the others are not. Every scored hour is
                taken once as the end of a spell.
    after it    the same reading 6, 12 and 18 hours after a spell of 6 hours. After 24 hours nothing is left of it.
    the mark    only the healthy hours were recorded in the noise.

200 recordings of UrBAN go through the same noises under the shipped model; only the move of the score is reported.

RULES, FIXED BEFORE ANY NOISE WAS LAID OVER ANY RECORDING (2026-12-26).
  R1 "does no harm", for rain and for wind apart: after a spell of 6 hours with noise as loud as the bees, at most 10 % of
     the scored hours show another colour.
  R2 A noise that fails R1 goes into the README's limits with that share, and the guides say what to do: wait until the
     lamp has 24 dry hours. If the mark in the noise changes the colour of more than 10 % of the hours, the guides say not
     to record the healthy sound in it.
  R3 A guard is tried in the same run, whatever R1 says. A recording that is much rougher than its hive's healthy hours is
     not counted, as if it held no bees. Two numbers, both already measured for every window: how far the band 2400-4000 Hz
     (rain), and the band 50-150 Hz (wind), stand above the band 300-600 Hz, in dB, less the same number of the hive's mark.
     The limit of each is the 99.5 % quantile over the clean recordings of the other three hives.
  R4 The guard goes into the product only if all four hold:
       G1 on clean sound at most 2 % of the scored hours change colour or go dark, and the AUROC moves by at most 0.01;
       G2 after a spell of 6 hours at most 10 % of the scored hours show another colour, for rain and for wind, with noise
          as loud as the bees and with noise 10 dB louder;
       G3 the same at 10 dB softer;
       G4 at the farm in Montréal, whose real rain and wind are in the recordings, it leaves out at most 10 % of the
          recordings with bee sound.
     If one fails there is no guard, only R2.
  R5 Neither the model nor its two lines change in any case.
One run. No setting is changed after it.

    python scripts/experiments/round22_rain_and_wind.py          # the tables, from the scores kept in reports/tables
    python scripts/experiments/round22_rain_and_wind.py score    # hear everything again; needs the audio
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
SCORES, FARM_SCORES, FARM_ROUGH = (TABLES / f"round22_rain_and_wind{k}.csv" for k in ("_scores", "_urban_scores", "_urban_rough"))
RATE, SEED, DAY = 8000, 42, 24 * 3600
DROPS, RING, GUST = 60, 0.004, 0.7          # drops a second, seconds a click takes to die away, how deep the gusts are
LEVELS = (10, 0, -10)                       # dB of the bees above the noise
NAMES = ["clean", *(f"{kind}{level:+d}" for kind in ("rain", "wind") for level in LEVELS)]
SPELLS, AFTER, QUANTILE = (1, 3, 6, 12, 24), (6, 12, 18), 0.995


# ---------------------------------------------------------------- the noises
def shaped(n: int, rng: np.random.Generator, gain) -> np.ndarray:
    """White noise with this gain at every frequency, of unit power."""
    f = np.fft.rfftfreq(n, 1 / RATE)
    y = np.fft.irfft(np.fft.rfft(rng.standard_normal(n)) * gain(f), n)
    return y / y.std()


def rain(n: int, rng: np.random.Generator) -> np.ndarray:
    from scipy.signal import lfilter

    hits = np.zeros(n)
    np.add.at(hits, rng.integers(n, size=rng.poisson(DROPS * n / RATE)), 1.0)
    hits[hits > 0] *= rng.lognormal(0, 1, int((hits > 0).sum()))
    clicks = lfilter([1.0], [1.0, -np.exp(-1 / (RING * RATE))], hits) * rng.standard_normal(n)
    f = np.fft.rfftfreq(n, 1 / RATE)
    clicks = np.fft.irfft(np.fft.rfft(clicks) * f / np.hypot(f, 300), n)
    y = shaped(n, rng, lambda g: g / np.hypot(g, 500)) + clicks / clicks.std()
    return y / y.std()


def wind(n: int, rng: np.random.Generator) -> np.ndarray:
    rumble = shaped(n, rng, lambda f: np.where(f < 20, 0.0, 20 / np.maximum(f, 20)))
    y = rumble * np.exp(GUST * shaped(n, rng, lambda f: ((f > 0) & (f < 0.5)).astype(float)))
    return y / y.std()


def row(job: tuple) -> np.ndarray:
    """One minute, clean and under every noise: (versions, windows, features)."""
    file, i, sr = job
    from beehive.audio import resample, split_windows
    from beehive.features import Acoustic, acoustic_features

    global _TOOL
    if "_TOOL" not in globals():
        _TOOL = Acoustic("cpu")
    y = resample(np.array(np.load(file, mmap_mode="r")[i]) / np.float32(32767), sr)
    loud = y[RATE:].std()                   # after the switch-on noise of the first second
    out = [y]
    for k, noise in enumerate((rain, wind)):
        z = noise(len(y), np.random.default_rng([SEED, k, i]))
        out += [y + z * loud * 10 ** (-level / 20) for level in LEVELS]
    return np.stack([acoustic_features(split_windows(v.astype(np.float32)), _TOOL) for v in out]).astype(np.float32)


def hear(file: Path, sr: int, n: int, name: str) -> np.ndarray:
    out = []
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as pool:
        for i, x in enumerate(pool.map(row, ((str(file), i, sr) for i in range(n)), chunksize=4)):
            out.append(x)
            if (i + 1) % 100 == 0:
                print(f"  {name} {i + 1}/{n}", flush=True)
    return np.stack(out)


def rough(x: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """How far the hiss and the rumble of a minute stand above the hum, in dB: over the last axis' features, mean of the windows."""
    from beehive.features import acoustic_names

    at = {n: i for i, n in enumerate(acoustic_names())}
    share = lambda band: x[..., at[f"ratio_{band}"]].mean(-1) * 10 / np.log(10)  # noqa: E731
    return share("2400_4000") - share("300_600"), share("50_150") - share("300_600")


def farm_windows() -> tuple[pd.DataFrame, np.ndarray]:
    """The windows of every UrBAN recording with bee sound, in the order of round 15's table."""
    import wave

    from beehive.audio import resample, split_windows
    from beehive.features import Acoustic, acoustic_features

    rec, kept = pd.read_csv(TABLES / "round15_urban_recordings.csv", parse_dates=["time"]), DATA / "tmp" / "round22_urban_windows.npy"
    if not kept.is_file():
        tool, out = Acoustic("cpu"), []
        for r in rec.itertuples():
            with wave.open(str(DATA / "raw" / "urban" / "audio" / r.hive / f"{r.time:%d-%m-%Y_%Hh%M}_{r.hive}.wav")) as w:
                y = np.frombuffer(w.readframes(60 * w.getframerate()), "<i2") / np.float32(32767)
                out.append(acoustic_features(split_windows(resample(y, w.getframerate())), tool))
        np.save(kept, np.stack(out).astype(np.float32))
    x = np.load(kept)
    assert len(x) == len(rec)
    return rec, x


def score() -> None:
    import joblib

    from beehive.config import SEED as FOLD_SEED
    from beehive.features import clip_columns, clip_vector
    from beehive.protocols import make_folds
    from check_training import load
    from round18_repeated_minutes import fit as fit_recipe
    from round19_compressed_files import farm_minutes, first_minutes

    every, table = load()
    mine = table.loc[table.sort_values("clip_id").drop_duplicates("recording").index].reset_index(drop=True)
    first_minutes(mine["clip_id"].to_numpy())
    shipped, cols = joblib.load(ROOT / "models" / "nghe_to" / "gbm.joblib"), clip_columns("motion")

    def bees(x: np.ndarray) -> np.ndarray:   # share of the windows in which the shipped gate hears no bees
        return (shipped["bee"].predict_proba(x.reshape(-1, x.shape[-1]))[:, 1] < 0.5).reshape(x.shape[:-1]).mean(-1)

    def table_of(who: pd.DataFrame, x: np.ndarray, p: np.ndarray) -> pd.DataFrame:
        hiss, rumble = rough(x)
        silent = bees(x)
        return pd.concat([who.assign(version=v, p_trouble=p[:, k], nobee_share=silent[:, k], hiss_db=hiss[:, k], rumble_db=rumble[:, k]) for k, v in enumerate(NAMES)])

    x = hear(DATA / "tmp" / "round19_first_minutes.npy", RATE, len(mine), "SBCM")
    clips, p = np.stack([[clip_vector(v)[cols] for v in r] for r in x]), np.empty((len(mine), len(NAMES)))
    for hive, train, _ in make_folds(table, "hive", table["y_state"].to_numpy(), seed=FOLD_SEED):
        test, model = np.flatnonzero(mine["hive"].to_numpy() == hive), fit_recipe(every, table, train)
        for k in range(len(NAMES)):
            p[test, k] = 1 - model.predict_proba(clips[test, k])[:, 0]
        print(f"  scored without {hive}: {len(test)} recordings", flush=True)
    table_of(mine[["recording"]], x, p).to_csv(SCORES, index=False, float_format="%.4f", lineterminator="\n")

    rec, _ = farm_minutes()
    u = hear(DATA / "tmp" / "round19_urban_minutes.npy", 16000, len(rec), "UrBAN")
    q = np.stack([1 - shipped["state"].predict_proba(np.stack([clip_vector(r[k])[cols] for r in u]))[:, 0] for k in range(len(NAMES))], axis=1)
    table_of(rec[["hive", "time"]], u, q).to_csv(FARM_SCORES, index=False, float_format="%.4f", lineterminator="\n")

    rec, w = farm_windows()
    hiss, rumble = rough(w)
    rec[["hive", "time", "label", "is_mark"]].assign(hiss_db=hiss, rumble_db=rumble).to_csv(FARM_ROUGH, index=False, float_format="%.3f", lineterminator="\n")


# ---------------------------------------------------------------- what the scores say
def read(t: np.ndarray, mark: np.ndarray, dry: np.ndarray, wet: np.ndarray, rules: dict, spell: float = 0, after: float = 0,
         base: np.ndarray | None = None) -> tuple[np.ndarray, np.ndarray]:
    """The lamp (-1 dark, 0 green, 1 amber, 2 red) and the day's score after every recording of one hive, as ``inference.monitor``
    reads them. ``wet`` stands for ``dry`` in the ``spell`` hours that ended ``after`` hours ago; nan is a recording not counted."""
    own = np.nanmean((dry if base is None else base)[mark])
    lamp, day = np.full(len(t), -1), np.full(len(t), np.nan)
    for i in np.flatnonzero(~mark):
        end = t[i] - after * 3600
        z = np.where((t <= end) & (t > end - spell * 3600), wet, dry)
        heard = np.flatnonzero(~mark & (t <= t[i]) & np.isfinite(z))
        if not len(heard):
            continue
        last = heard[t[heard] > t[heard[-1]] - DAY]
        if len(last) >= rules["monitor_min_recordings"]:
            day[i] = z[last].mean() - own
            lamp[i] = int(day[i] >= rules["monitor_watch"]) + int(day[i] >= rules["monitor_threshold"])
    return lamp, day


def tables() -> None:
    from beehive.evaluation import auroc
    from beehive.experiment import baseline_mask, logit
    from check_training import FOLDER

    rules = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
    rec = pd.read_csv(FOLDER / "sbcm_recordings.csv", parse_dates=["time"]).sort_values(["hive", "time"]).reset_index(drop=True)
    rec["y_alarm"] = rec["status"].isin([1, 2]).astype(int)
    mark, y, hive = baseline_mask(rec), rec["y_alarm"].to_numpy(), rec["hive"].to_numpy()
    t = rec["time"].to_numpy().astype("datetime64[s]").astype(np.int64)
    kept = pd.read_csv(SCORES).set_index(["version", "recording"])
    of = {v: kept.loc[v].loc[rec["recording"]] for v in NAMES}
    who = {h: np.flatnonzero(hive == h) for h in np.unique(hive)}

    # the guard: how much rougher than the hive's own mark, and where the limit lies when the other three hives set it
    above = {v: np.stack([of[v][c].to_numpy(float) for c in ("hiss_db", "rumble_db")]) for v in NAMES}
    for at in who.values():
        own = above["clean"][:, at[mark[at]]].mean(1, keepdims=True)
        for v in NAMES:
            above[v][:, at] -= own
    limit = {h: np.quantile(above["clean"][:, ~mark & (hive != h)], QUANTILE, axis=1) for h in who}
    limits = pd.DataFrame([{"set_by": "all four hives", **dict(zip(("hiss_db", "rumble_db"), np.quantile(above["clean"][:, ~mark], QUANTILE, axis=1)))},
                           *({"set_by": f"without {h}", "hiss_db": v[0], "rumble_db": v[1]} for h, v in limit.items())])
    limits.to_csv(TABLES / "round22_guard_limits.csv", index=False, float_format="%.3f", lineterminator="\n")
    print("limits of the guard, dB above the hive's own mark\n" + limits.round(2).to_string(index=False))

    def scores(v: str, guard: bool) -> np.ndarray:
        z = np.where(of[v]["nobee_share"] >= rules["nobee_share"], np.nan, logit(of[v]["p_trouble"].to_numpy()))
        if guard:
            for h, at in who.items():
                z[at[(above[v][:, at] > limit[h][:, None]).any(0)]] = np.nan
        return z

    def through(v: str, guard: bool, **how) -> tuple[np.ndarray, np.ndarray]:
        dry, wet = scores("clean", guard), scores(v, guard)
        lamp, day = np.empty(len(t), int), np.empty(len(t))
        for at in who.values():
            use = {"spell": 0, "base": wet[at]} if how.get("mark") else how
            lamp[at], day[at] = read(t[at], mark[at], dry[at], wet[at], rules, **{k: x for k, x in use.items() if k != "mark"})
        return lamp, day

    first, day = through("clean", False)
    seen = first >= 0
    print(f"\nclean: {seen.sum()} scored hours, AUROC {auroc(y[seen], day[seen]):.4f}, {np.isnan(scores('clean', False)).sum()} recordings without bee sound")

    def judge(v: str, guard: bool, against: np.ndarray, **how) -> dict:
        lamp, _ = through(v, guard, **how)
        lit, calm, sick = lamp[seen] >= 0, (y == 0)[seen], (y == 1)[seen]
        was, now = against[seen], lamp[seen]
        return {"other_colour": (lit & (now != was)).mean(), "gone_dark": (~lit).mean(),
                "calm_green_turned": (now > 0)[calm & (was == 0)].mean(), "trouble_lit_put_out": (now == 0)[sick & (was > 0)].mean()}

    out = []
    for guard in (False, True):
        for v in NAMES[1:]:
            out += [{"noise": v, "guard": guard, "how": "spell", "hours": s, **judge(v, guard, first, spell=s)} for s in SPELLS]
            out += [{"noise": v, "guard": guard, "how": "after 6 hours of it", "hours": k, **judge(v, guard, first, spell=6, after=k)} for k in AFTER]
            out.append({"noise": v, "guard": guard, "how": "in the mark only", "hours": 0, **judge(v, guard, first, mark=True)})
    out.append({"noise": "clean", "guard": True, "how": "spell", "hours": 0, **judge("clean", True, first)})
    r = pd.DataFrame(out)
    r.to_csv(TABLES / "round22_rain_and_wind.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\n" + r.round(3).to_string(index=False))

    moves = []
    farm = pd.read_csv(FARM_SCORES).set_index("version")
    for name, get in (("SBCM", lambda v: of[v]), ("UrBAN", lambda v: farm.loc[v])):
        z0 = logit(get("clean")["p_trouble"].to_numpy())
        for v in NAMES[1:]:
            z, m = get(v), None
            m = logit(z["p_trouble"].to_numpy()) - z0
            moves.append({"farm": name, "noise": v, "recordings": len(m), "median_move": np.median(m), "median_size": np.median(np.abs(m)), "p90_size": np.quantile(np.abs(m), 0.9),
                          "without_bees": (z["nobee_share"] >= rules["nobee_share"]).mean()})
    m = pd.DataFrame(moves)
    m.to_csv(TABLES / "round22_moves.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\none minute alone, the move of its score\n" + m.round(3).to_string(index=False))

    guarded, after = through("clean", True)
    both = seen & (guarded >= 0)
    shift = auroc(y[both], after[both]) - auroc(y[both], day[both])
    u = pd.read_csv(FARM_ROUGH)
    cols, line = ["hiss_db", "rumble_db"], limits.loc[0, ["hiss_db", "rumble_db"]].to_numpy(float)
    own = u["hive"].map(u[u["is_mark"]].groupby("hive")[cols].mean().to_dict("index")).apply(pd.Series)
    out_there = ((u[cols].to_numpy() - own[cols].to_numpy()) > line)[~u["is_mark"].to_numpy()]
    pick = lambda v, guard, s=6: r.query("noise == @v and guard == @guard and how == 'spell' and hours == @s").iloc[0]  # noqa: E731
    changed = r.iloc[-1]["other_colour"] + r.iloc[-1]["gone_dark"]
    rows = [{"rule": f"R1 {kind}", "found": pick(f"{kind}+0", False)["other_colour"], "at_most": 0.10} for kind in ("rain", "wind")]
    rows += [{"rule": f"R2 mark in {kind}", "found": r.query("noise == @v and not guard and how == 'in the mark only'")["other_colour"].item(), "at_most": 0.10}
             for kind in ("rain", "wind") for v in [f"{kind}+0"]]
    rows += [{"rule": "G1 clean hours changed", "found": changed, "at_most": 0.02}, {"rule": "G1 AUROC moved", "found": abs(shift), "at_most": 0.01}]
    rows += [{"rule": f"{'G3' if v.endswith('+10') else 'G2'} {v}", "found": pick(v, True)["other_colour"], "at_most": 0.10} for v in NAMES[1:]]
    rows += [{"rule": "G4 left out in Montréal", "found": out_there.any(1).mean(), "at_most": 0.10}]
    verdict = pd.DataFrame(rows)
    verdict["kept"] = verdict["found"] <= verdict["at_most"]
    verdict.to_csv(TABLES / "round22_verdict.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\n" + verdict.round(4).to_string(index=False))
    print("the guard " + ("goes into the product" if verdict[verdict["rule"].str.startswith("G")]["kept"].all() else "stays out"))


if __name__ == "__main__":
    if sys.argv[1:] == ["score"]:
        score()
    tables()
