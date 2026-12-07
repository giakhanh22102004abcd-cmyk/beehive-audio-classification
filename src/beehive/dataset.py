"""Turn the NU-Hive recordings into labelled 2-second clips and split them.

Labelling rule (the report names the classes but not how they were cut, so this
rule is written down here and tested):

* each recording is cut into back-to-back 2 s windows starting at 0 s;
* a window is kept only if it lies entirely inside one annotated interval of the
  recording's ``.lab`` file (windows that cross a bee / nobee boundary are dropped);
* ``nobee`` interval            -> ``nobee``
* ``bee`` interval, queen present (``QueenBee`` in the file name)   -> ``bee``
* ``bee`` interval, queen absent  (``NO_QueenBee`` in the file name) -> ``noqueen``
"""

from __future__ import annotations

import re
from dataclasses import dataclass
from math import gcd
from pathlib import Path

import numpy as np
import pandas as pd
import soundfile as sf
from scipy.signal import resample_poly
from sklearn.model_selection import train_test_split

from .config import CLASS_INDEX, CLIP_SAMPLES, CLIP_SECONDS, SAMPLE_RATE, SEED, SPLIT_FRACTIONS

NAME_RE = re.compile(
    r"^Hive(?P<hive>\d+)_(?P<day>\d{2})_(?P<month>\d{2})_(?P<year>\d{4})_(?P<queen>NO_QueenBee|QueenBee)"
    r"_H\d+_audio_+(?P<hh>\d{2})_(?P<mm>\d{2})_(?P<ss>\d{2})$"
)


@dataclass(frozen=True)
class Interval:
    start: float
    end: float
    label: str  # "bee" or "nobee"


@dataclass(frozen=True)
class RecordingInfo:
    stem: str
    hive: str
    date: str  # ISO yyyy-mm-dd
    time: str  # hh:mm:ss
    queen: bool

    @property
    def session(self) -> str:
        """One hive on one day: recordings of a session share the queen status."""
        return f"H{self.hive}_{self.date}"


def parse_name(stem: str) -> RecordingInfo:
    m = NAME_RE.match(stem)
    if not m:
        raise ValueError(f"not a NU-Hive recording name: {stem!r}")
    g = m.groupdict()
    return RecordingInfo(
        stem=stem,
        hive=g["hive"],
        date=f"{g['year']}-{g['month']}-{g['day']}",
        time=f"{g['hh']}:{g['mm']}:{g['ss']}",
        queen=g["queen"] == "QueenBee",
    )


def parse_lab(text: str) -> list[Interval]:
    """Parse a ``.lab`` file: first line is the recording name, then ``start end label``."""
    out: list[Interval] = []
    for line in text.splitlines()[1:]:
        parts = line.split()
        if len(parts) != 3 or parts[2] not in ("bee", "nobee"):
            continue
        start, end = float(parts[0]), float(parts[1])
        if end > start:
            out.append(Interval(start, end, parts[2]))
    return sorted(out, key=lambda iv: iv.start)


def window_labels(
    intervals: list[Interval], duration: float, queen: bool, clip: float = CLIP_SECONDS
) -> list[tuple[float, str]]:
    """Return ``(start_second, class_key)`` for every 2 s window fully inside one interval."""
    out: list[tuple[float, str]] = []
    n = int(duration // clip)
    for i in range(n):
        t0, t1 = i * clip, (i + 1) * clip
        for iv in intervals:
            if iv.start <= t0 + 1e-6 and t1 <= iv.end + 1e-6:
                if iv.label == "nobee":
                    out.append((t0, "nobee"))
                else:
                    out.append((t0, "bee" if queen else "noqueen"))
                break
    return out


def to_mono(audio: np.ndarray) -> np.ndarray:
    return audio if audio.ndim == 1 else audio.mean(axis=1)


def resample(y: np.ndarray, sr: int, target: int = SAMPLE_RATE) -> np.ndarray:
    if sr == target:
        return y
    g = gcd(sr, target)
    return resample_poly(y, target // g, sr // g).astype(np.float32)


def load_audio(path: Path | str, target_sr: int = SAMPLE_RATE) -> np.ndarray:
    """Read any file libsndfile can open (wav, flac, ogg, mp3), mono, float32, ``target_sr``."""
    y, sr = sf.read(str(path), dtype="float32", always_2d=False)
    return resample(to_mono(y), sr, target_sr).astype(np.float32)


def to_int16(y: np.ndarray) -> np.ndarray:
    return np.clip(np.round(y * 32767.0), -32768, 32767).astype(np.int16)


def find_recordings(raw_dir: Path) -> list[tuple[Path, Path]]:
    """Pairs of (audio, lab) present in ``raw_dir``; .lab files without audio are skipped."""
    pairs = []
    for lab in sorted(raw_dir.glob("*.lab")):
        wav = lab.with_suffix(".wav")
        if wav.is_file():
            pairs.append((wav, lab))
    return pairs


def build_clips(raw_dir: Path, out_dir: Path, log=print) -> pd.DataFrame:
    """Cut every recording into labelled clips.

    Writes ``clips_int16.npy`` (N x 88 200 int16 waveforms) and returns the index table
    (also saved as ``clips.csv``).
    """
    out_dir.mkdir(parents=True, exist_ok=True)
    rows: list[dict] = []
    chunks: list[np.ndarray] = []
    rec_rows: list[dict] = []
    for wav, lab in find_recordings(raw_dir):
        info = parse_name(wav.stem)
        intervals = parse_lab(lab.read_text(encoding="utf-8", errors="replace"))
        meta = sf.info(str(wav))
        y = load_audio(wav)
        duration = len(y) / SAMPLE_RATE
        wins = window_labels(intervals, duration, info.queen)
        rec_rows.append(
            {
                "recording": info.stem,
                "hive": info.hive,
                "date": info.date,
                "session": info.session,
                "queen": info.queen,
                "source_sr": meta.samplerate,
                "source_channels": meta.channels,
                "duration_s": round(duration, 2),
                "annotated_bee_s": round(sum(iv.end - iv.start for iv in intervals if iv.label == "bee"), 2),
                "annotated_nobee_s": round(sum(iv.end - iv.start for iv in intervals if iv.label == "nobee"), 2),
                "clips": len(wins),
            }
        )
        for t0, key in wins:
            a = int(round(t0 * SAMPLE_RATE))
            seg = y[a : a + CLIP_SAMPLES]
            if len(seg) < CLIP_SAMPLES:
                continue
            chunks.append(to_int16(seg))
            rows.append(
                {
                    "clip_id": len(rows),
                    "recording": info.stem,
                    "hive": info.hive,
                    "date": info.date,
                    "session": info.session,
                    "start_s": t0,
                    "label": key,
                    "y": CLASS_INDEX[key],
                }
            )
        log(f"{info.stem}: {duration:.0f}s @ {meta.samplerate} Hz x{meta.channels} -> {len(wins)} clips")
    if not rows:
        raise FileNotFoundError(f"no recordings with .lab files in {raw_dir}")
    np.save(out_dir / "clips_int16.npy", np.stack(chunks))
    df = pd.DataFrame(rows)
    df.to_csv(out_dir / "clips.csv", index=False)
    pd.DataFrame(rec_rows).to_csv(out_dir / "recordings.csv", index=False)
    return df


def stratified_split(
    labels: np.ndarray, fractions: tuple[float, float, float] = SPLIT_FRACTIONS, seed: int = SEED
) -> np.ndarray:
    """Two-step stratified split (report Section IV-A): returns ``train|val|test`` per row."""
    idx = np.arange(len(labels))
    train_f, val_f, test_f = fractions
    tr, rest = train_test_split(idx, test_size=val_f + test_f, stratify=labels, random_state=seed)
    va, te = train_test_split(rest, test_size=test_f / (val_f + test_f), stratify=labels[rest], random_state=seed)
    split = np.empty(len(labels), dtype=object)
    split[tr], split[va], split[te] = "train", "val", "test"
    return split


def group_split(groups: np.ndarray, labels: np.ndarray, seed: int = SEED) -> np.ndarray:
    """Split by recording so that no recording has clips in two parts.

    Recordings are assigned greedily, class by class, towards the 70/15/15 target. Used for
    the extra "new recording" experiment, which the original report did not run.
    """
    rng = np.random.default_rng(seed)
    split = np.empty(len(labels), dtype=object)
    df = pd.DataFrame({"g": groups, "y": labels})
    majority = df.groupby("g")["y"].agg(lambda s: s.value_counts().idxmax())
    for _, gs in majority.groupby(majority):
        names = list(gs.index)
        rng.shuffle(names)
        sizes = df[df.g.isin(names)].groupby("g").size()
        total = sizes.sum()
        acc = 0
        for name in names:
            share = acc / total
            part = "train" if share < SPLIT_FRACTIONS[0] else ("val" if share < SPLIT_FRACTIONS[0] + SPLIT_FRACTIONS[1] else "test")
            split[df.g.values == name] = part
            acc += sizes[name]
    return split
