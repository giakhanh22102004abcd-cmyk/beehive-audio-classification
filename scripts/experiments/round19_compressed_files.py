"""Round 19 (lần 43): does the lamp still work when the recorder writes compressed files?

WHY. The page and the station take MP3, OGG and M4A beside WAV and FLAC, and phones and pocket recorders write
the compressed kinds by default. Every number of this project was measured on uncompressed sound. How much a
compressed file moves the score was never measured.

HOW IT CAME UP, AND WHAT WAS SEEN BEFORE THIS FILE WAS WRITTEN (2026-12-26). The 29 example recordings of the
page are OGG copies. Heard by the shipped model, a copy differs from its original minute by 0.09 on the score
(median), by 0.45 at most; minutes of trouble mostly move down, calm ones slightly up. The two lines of the lamp
stand at 0.12 and 0.24. Nothing else was looked at: no other format, no AUROC, no lamp.

WHAT IS MEASURED. The first minute of every SBCM recording (four hives, 1,222 recordings), from the 8 kHz store.
Each minute is written in a format, read back, brought to 8 kHz by the product's own resampler and scored by the
shipped recipe fitted on the other three hives' uncompressed minutes, so no hive is scored by a model that heard
it. Then as the product scores: minus the hive's own mark (first 12 hours), mean of the last 24 hours, the two
shipped lines.

    wav44      no compression, only brought to 44.1 kHz and back (control)
    m4a128     AAC, 44.1 kHz mono, 128 kbit/s: what a phone's recorder writes
    m4a64      AAC, 44.1 kHz mono, 64 kbit/s
    mp3_128    MP3, 44.1 kHz mono, 128 kbit/s
    mp3_64     MP3, 44.1 kHz mono, 64 kbit/s
    mp3_32     MP3, 22.05 kHz mono, 32 kbit/s: the "long play" of a pocket recorder
    opus32     Opus, 48 kHz mono, 32 kbit/s: a voice message
    vorbis8    OGG Vorbis, 8 kHz, as the examples of the page were written

Each format is used in two ways: ``start``: every recording of the hive, the healthy sound too; ``later``: the
healthy sound is uncompressed and what follows is not, as when a keeper changes recorders or settings.
The store holds nothing above 4 kHz, so an encoder here has more bits for the bees than in a real file. To see
how much that flatters, 200 recordings of UrBAN (16 kHz), evenly spaced among those of round 15, go through the
same formats under the shipped model; only the change of the score is reported, and no rule hangs on it.

RULES, FIXED BEFORE ANY OF THESE NUMBERS WAS COMPUTED. A format is compared with the same minutes left alone.
  K1 "as good as WAV": used from the start, its AUROC (trouble against calm, four hives pooled, daily score) is
     at most 0.02 lower, AND at most 10 % of the scored hours show another lamp.
  K2 "do not change on the way": K1 holds from the start, but not when only the later recordings are in it.
  K3 "not for this use": K1 fails from the start.
What the product does then:
  - every format is still taken; a file under K3 comes in with a plain warning, and the documents name WAV and
    FLAC first; under K2 they say to keep one kind of file from the healthy sound on;
  - the page warns below the lowest bit rate at which M4A and MP3 both pass K1; if they never do, it warns about
    every compressed file.
  K4 Neither the model nor its lines change in any case.
One run. No setting is changed after it.

    python scripts/experiments/round19_compressed_files.py          # the tables, from the scores kept in reports/tables
    python scripts/experiments/round19_compressed_files.py score    # hear everything again; needs the audio and ffmpeg
"""

from __future__ import annotations

import io
import json
import os
import subprocess
import sys
import tempfile
import wave
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts"), str(ROOT / "scripts" / "experiments")]

DATA = Path(os.environ.get("BEEHIVE_DATA_DIR", ROOT / "data"))
TABLES = ROOT / "reports" / "tables"
SCORES, FARM_SCORES = TABLES / "round19_compressed_files_scores.csv", TABLES / "round19_compressed_files_urban_scores.csv"
MINUTE, FARM = 60 * 8000, 200
FORMATS = {  # sample rate, ffmpeg's encoder, the ending of the file
    "wav44": (44100, None, "wav"),
    "m4a128": (44100, ["aac", "-b:a", "128k"], "m4a"),
    "m4a64": (44100, ["aac", "-b:a", "64k"], "m4a"),
    "mp3_128": (44100, ["libmp3lame", "-b:a", "128k"], "mp3"),
    "mp3_64": (44100, ["libmp3lame", "-b:a", "64k"], "mp3"),
    "mp3_32": (22050, ["libmp3lame", "-b:a", "32k"], "mp3"),
    "opus32": (48000, ["libopus", "-b:a", "32k"], "ogg"),
    "vorbis8": (8000, None, "ogg"),
}


# ---------------------------------------------------------------- the sound
def first_minutes(clips: np.ndarray) -> np.ndarray:
    """The samples (int16, 8 kHz) of these clips, one row each, kept for the next run."""
    kept = DATA / "tmp" / "round19_first_minutes.npy"
    if not kept.is_file():
        store = pd.read_csv(DATA / "processed" / "clips.csv").set_index("clip_id").loc[clips]
        audio = np.memmap(DATA / "processed" / "audio_8k.i16", dtype="<i2", mode="r")
        kept.parent.mkdir(parents=True, exist_ok=True)
        out = np.lib.format.open_memmap(kept, mode="w+", dtype=np.int16, shape=(len(clips), MINUTE))
        for i, (at, n) in enumerate(zip(store["offset"], store["n_samples"])):
            assert n == MINUTE
            out[i] = audio[at : at + n]
        out.flush()
    y = np.load(kept, mmap_mode="r")
    assert y.shape == (len(clips), MINUTE)
    assert np.asarray(y[:, ::997]).any(axis=1).all(), f"{kept} holds silent recordings: audio_8k.i16 is not the whole store"
    return y


def farm_minutes() -> tuple[pd.DataFrame, np.ndarray]:
    """Every so many of the UrBAN recordings of round 15 (int16, 16 kHz)."""
    import round17_shelf_candidate as r17

    rec = r17.urban().sort_values(["time", "hive"]).reset_index(drop=True)
    rec = rec.iloc[np.linspace(0, len(rec) - 1, FARM).round().astype(int)].reset_index(drop=True)
    kept = DATA / "tmp" / "round19_urban_minutes.npy"
    if not kept.is_file():
        rows = []
        for r in rec.itertuples():
            with wave.open(str(DATA / "raw" / "urban" / "audio" / r.hive / f"{r.time:%d-%m-%Y_%Hh%M}_{r.hive}.wav")) as w:
                assert w.getframerate() == 16000
                rows.append(np.frombuffer(w.readframes(2 * MINUTE), "<i2"))
        kept.parent.mkdir(parents=True, exist_ok=True)
        np.save(kept, np.stack([np.pad(y, (0, 2 * MINUTE - len(y))) for y in rows]))
    return rec, np.load(kept, mmap_mode="r")


def through(x: np.ndarray, sr: int, name: str) -> np.ndarray:
    """A minute written in a format and read back, as float samples at 8 kHz."""
    import soundfile as sf

    from beehive.audio import resample

    rate, codec, ending = FORMATS[name]
    if name == "vorbis8":  # as scripts/07_web_data.py writes the examples
        made = io.BytesIO()
        sf.write(made, resample(x / 32767.0, sr), rate, format="OGG", subtype="VORBIS")
        made.seek(0)
        return sf.read(made, dtype="float32")[0]
    quiet = ["ffmpeg", "-nostdin", "-v", "error", "-y"]
    raw = ["-f", "s16le", "-ar", str(sr), "-ac", "1", "-i", "pipe:0"]
    with tempfile.TemporaryDirectory() as folder:
        file = str(Path(folder) / f"minute.{ending}")
        subprocess.run([*quiet, *raw, "-ar", str(rate), "-ac", "1", "-c:a", *(codec or ["pcm_s16le"]), file], input=x.astype("<i2").tobytes(), check=True)
        back = subprocess.run([*quiet, "-i", file, "-f", "f32le", "-ac", "1", "-ar", str(rate), "pipe:1"], capture_output=True, check=True).stdout
    return resample(np.frombuffer(back, "<f4"), rate)[:MINUTE]


def features(y: np.ndarray) -> np.ndarray:
    from beehive.audio import split_windows
    from beehive.features import Acoustic, acoustic_features, clip_columns, clip_vector

    global _TOOL
    if "_TOOL" not in globals():
        _TOOL = Acoustic("cpu")
    return clip_vector(acoustic_features(split_windows(y), _TOOL))[clip_columns("motion")].astype(np.float32)


def row(job: tuple) -> np.ndarray:
    file, i, sr = job
    from beehive.audio import resample

    x = np.array(np.load(file, mmap_mode="r")[i])
    return np.stack([features(resample(x / np.float32(32767), sr)), *(features(through(x, sr, name)) for name in FORMATS)])


def hear(file: Path, sr: int, n: int, name: str) -> np.ndarray:
    """(recordings, 1 + formats, features); the first of the second axis is the sound left alone."""
    out = []
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as pool:
        for i, x in enumerate(pool.map(row, ((str(file), i, sr) for i in range(n)), chunksize=4)):
            out.append(x)
            if (i + 1) % 100 == 0:
                print(f"  {name} {i + 1}/{n}", flush=True)
    return np.stack(out)


def score() -> None:
    import joblib

    from beehive.config import SEED
    from beehive.ml import fit_model, make_pipeline
    from beehive.protocols import make_folds
    from check_training import load

    setting = json.loads((ROOT / "reports" / "final.json").read_text(encoding="utf-8"))["setting"]
    every, table = load()
    first = table.sort_values("clip_id").drop_duplicates("recording").index.to_numpy()
    mine = table.loc[first].reset_index(drop=True)
    first_minutes(mine["clip_id"].to_numpy())
    x = hear(DATA / "tmp" / "round19_first_minutes.npy", 8000, len(mine), "SBCM")
    print(f"features given back: largest difference {np.nanmax(np.abs(x[:, 0] - every[first])):.5f}")
    names, p = ["wav", *FORMATS], np.empty((len(mine), 1 + len(FORMATS)))
    for hive, train, _ in make_folds(table, "hive", table["y_state"].to_numpy(), seed=SEED):
        test = np.flatnonzero(mine["hive"].to_numpy() == hive)
        model = fit_model(make_pipeline(setting["model"], setting["params"], None, SEED, None), every[train], table["y_state"].to_numpy()[train], table["hive"].to_numpy()[train])
        for k in range(len(names)):
            p[test, k] = 1 - model.predict_proba(x[test, k])[:, 0]
        print(f"  scored without {hive}: {len(test)} recordings", flush=True)
    mine[["recording"]].join(pd.DataFrame(p, columns=names)).to_csv(SCORES, index=False, float_format="%.5f", lineterminator="\n")

    rec, _ = farm_minutes()
    u = hear(DATA / "tmp" / "round19_urban_minutes.npy", 16000, len(rec), "UrBAN")
    shipped = joblib.load(ROOT / "models" / "nghe_to" / "gbm.joblib")["state"]
    q = pd.DataFrame({name: 1 - shipped.predict_proba(u[:, k])[:, 0] for k, name in enumerate(names)})
    rec[["hive", "time"]].join(q).to_csv(FARM_SCORES, index=False, float_format="%.5f", lineterminator="\n")


# ---------------------------------------------------------------- what they say
def lamps(score_: np.ndarray, rules: dict) -> np.ndarray:
    return (score_ >= rules["monitor_watch"]).astype(int) + (score_ >= rules["monitor_threshold"]).astype(int)


def tables() -> None:
    from beehive.evaluation import auroc
    from beehive.experiment import add_scores, baseline_mask, logit, ranking
    from check_training import FOLDER

    rules = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
    rec = pd.read_csv(FOLDER / "sbcm_recordings.csv", parse_dates=["time"])
    rec["day"], rec["y_alarm"] = rec["hive"] + "_" + rec["time"].dt.strftime("%Y-%m-%d"), rec["status"].isin([1, 2]).astype(int)
    p = pd.read_csv(SCORES).set_index("recording").loc[rec["recording"]].reset_index(drop=True)
    base = baseline_mask(rec)

    def product(now: np.ndarray) -> pd.DataFrame:
        return add_scores(rec.assign(p_alarm=now))

    left = product(p["wav"].to_numpy())
    scored, y = ~left["baseline"].to_numpy(), left["y_alarm"].to_numpy()
    lamp, days = lamps(left["score_smooth"].to_numpy(), rules), left["day"].to_numpy()
    print(f"sound left alone, first minutes only: AUROC {ranking(left, 'score_smooth', ci=False)['auroc']:.4f}, {scored.sum()} scored hours")
    out = []
    for name in FORMATS:
        move = logit(p[name]) - logit(p["wav"])
        for use in ("start", "later"):
            t = product(np.where(base & (use == "later"), p["wav"], p[name]))
            s, was = t["score_smooth"].to_numpy(), left["score_smooth"].to_numpy()
            got = {c: ranking(t, "score_smooth", ci=False, contrast=c)["auroc"] for c in ("all", "loss", "recovery")}
            before = ranking(left, "score_smooth", ci=False)["auroc"]
            rng, some = np.random.default_rng(42), np.unique(days[scored])  # whole days drawn again, the same ones for both
            where = {d: np.flatnonzero(scored & (days == d)) for d in some}
            draws = []
            for _ in range(1000):
                k = np.concatenate([where[d] for d in rng.choice(some, len(some))])
                draws.append(auroc(y[k], s[k]) - auroc(y[k], was[k]) if 0 < y[k].sum() < len(k) else np.nan)
            now = lamps(s, rules)
            ok = before - got["all"] <= 0.02 and (now != lamp)[scored].mean() <= 0.10
            out.append({"format": name, "use": use, "score_moves_median": np.median(np.abs(move)), "score_moves_p90": np.quantile(np.abs(move), 0.9),
                        "trouble_moves": move[rec["y_alarm"] == 1].mean(), "calm_moves": move[rec["y_alarm"] == 0].mean(),
                        "auroc": got["all"], "auroc_change": got["all"] - before, "change_low": np.nanquantile(draws, 0.025), "change_high": np.nanquantile(draws, 0.975),
                        "loss": got["loss"], "recovery": got["recovery"], "other_lamp": (now != lamp)[scored].mean(),
                        "red_when_trouble": (now == 2)[scored & (y == 1)].mean(), "red_when_calm": (now == 2)[scored & (y == 0)].mean(), "as_good_as_wav": ok})
    t = pd.DataFrame(out)
    t.to_csv(TABLES / "round19_compressed_files.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(t.round(3).to_string(index=False))
    was = {"red_when_trouble": (lamp == 2)[scored & (y == 1)].mean(), "red_when_calm": (lamp == 2)[scored & (y == 0)].mean()}
    print("left alone:", {k: round(v, 3) for k, v in was.items()})
    passed = {(r.format, r.use): r.as_good_as_wav for r in t.itertuples()}
    for name in FORMATS:
        print(f"{name:8s} {'K3 not for this use' if not passed[name, 'start'] else 'K2 do not change on the way' if not passed[name, 'later'] else 'K1 as good as WAV'}")

    q = pd.read_csv(FARM_SCORES)
    rows = []
    for name in FORMATS:
        move = np.abs(logit(q[name]) - logit(q["wav"]))
        rows.append({"format": name, "recordings": len(q), "score_moves_median": np.median(move), "score_moves_p90": np.quantile(move, 0.9)})
    pd.DataFrame(rows).to_csv(TABLES / "round19_compressed_files_urban.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\nUrBAN, the change of the score alone:\n" + pd.DataFrame(rows).round(3).to_string(index=False))


if __name__ == "__main__":
    if sys.argv[1:] == ["score"]:
        score()
    tables()
