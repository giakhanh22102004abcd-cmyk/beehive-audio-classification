"""Compact audio store: every recording at 8 kHz int16 in one memory-mapped file.

``audio_8k.i16``   all samples back to back, little-endian int16 (about 4.6 GB for 79 hours)
``clips.csv``      one row per source file: where its samples are, which recording it belongs to
``recordings.csv`` one row per recording: hive, time, queen state, sensor readings
``windows.csv``    one row per 5-second window: where it starts, bee / no-bee, queen state

The 20.7 GB SBCM archive is read file by file from the zip and can be deleted afterwards.
"""

from __future__ import annotations

import io
import zipfile
from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from .audio import resample, to_int16, to_mono, window_starts
from .config import PROCESSED_DIR, SAMPLE_RATE, WINDOW_SAMPLES, WINDOW_SECONDS
from .datasets import label_windows, parse_lab, parse_nuhive_name, parse_segment_name, read_sbcm_table

AUDIO_FILE = "audio_8k.i16"
_ZIP: zipfile.ZipFile | None = None


def _zip(path: str) -> zipfile.ZipFile:
    global _ZIP
    if _ZIP is None or _ZIP.filename != path:
        _ZIP = zipfile.ZipFile(path)
    return _ZIP


def convert_zip_member(args: tuple[str, str]) -> tuple[str, np.ndarray, float, int]:
    """Worker: read one WAV from the zip -> (name, int16 at 8 kHz, gain, source rate)."""
    import soundfile as sf

    zip_path, name = args
    y, sr = sf.read(io.BytesIO(_zip(zip_path).read(name)), dtype="float32", always_2d=False)
    x, gain = to_int16(resample(to_mono(y), sr))
    return name, x, gain, int(sr)


def convert_file(path: str) -> tuple[str, np.ndarray, float, int]:
    import soundfile as sf

    y, sr = sf.read(path, dtype="float32", always_2d=False)
    x, gain = to_int16(resample(to_mono(y), sr))
    return path, x, gain, int(sr)


def expected_length(n_src: int, sr: int) -> int:
    from math import gcd

    g = gcd(sr, SAMPLE_RATE)
    up, down = SAMPLE_RATE // g, sr // g
    return -(-n_src * up // down)


class StoreWriter:
    """Append little-endian int16 audio to ``audio_8k.i16`` (no header: it is memory-mapped)."""

    def __init__(self, out_dir: Path):
        self.out_dir = out_dir
        out_dir.mkdir(parents=True, exist_ok=True)
        self.raw = open(out_dir / AUDIO_FILE, "wb")
        self.offset = 0
        self.clips: list[dict] = []

    def add(self, x: np.ndarray, **row) -> int:
        self.raw.write(np.ascontiguousarray(x, dtype="<i2").tobytes())
        self.clips.append({"clip_id": len(self.clips), "offset": self.offset, "n_samples": len(x), **row})
        self.offset += len(x)
        return len(self.clips) - 1

    def close(self) -> pd.DataFrame:
        self.raw.close()
        clips = pd.DataFrame(self.clips)
        clips.to_csv(self.out_dir / "clips.csv", index=False)
        return clips


def build_windows(clips: pd.DataFrame, recordings: pd.DataFrame, intervals: dict[str, list]) -> pd.DataFrame:
    """Cut every clip into 5 s windows.

    SBCM clips are in-hive recordings without annotation: every window counts as bee sound.
    NU-Hive windows (hop 2.5 s) are kept only when they lie inside one annotated interval.
    """
    rec = recordings.set_index("recording")
    rows = []
    for c in clips.itertuples(index=False):
        r = rec.loc[c.recording]
        if r["dataset"] == "sbcm":
            for s in window_starts(c.n_samples):
                rows.append((c.clip_id, c.recording, c.offset + s, s / SAMPLE_RATE, 1, int(r["y_state"])))
        else:
            starts = list(range(0, c.n_samples - WINDOW_SAMPLES + 1, WINDOW_SAMPLES // 2))
            labs = label_windows(intervals[c.recording], [s / SAMPLE_RATE for s in starts], WINDOW_SECONDS)
            for s, lab in zip(starts, labs):
                if lab is None:
                    continue
                bee = int(lab == "bee")
                rows.append((c.clip_id, c.recording, c.offset + s, s / SAMPLE_RATE, bee, int(r["y_state"]) if bee else -1))
    win = pd.DataFrame(rows, columns=["clip_id", "recording", "start", "start_s", "bee", "y_state"])
    win.insert(0, "window_id", np.arange(len(win)))
    return win


def build_store(sbcm_zip: Path | None, nuhive_dir: Path | None, out_dir: Path = PROCESSED_DIR, workers: int = 6, log=print) -> None:
    from concurrent.futures import ProcessPoolExecutor

    writer = StoreWriter(out_dir)
    rec_tables = []
    intervals: dict[str, list] = {}
    with ProcessPoolExecutor(max_workers=workers) as pool:
        if sbcm_zip is not None:
            z = zipfile.ZipFile(sbcm_zip)
            table = read_sbcm_table(io.BytesIO(z.read("all_data_updated.csv")))
            known = set(table["recording"])
            members = []
            for name in sorted(z.namelist()):
                parsed = parse_segment_name(name)
                if parsed and parsed[0] in known:
                    members.append((name, *parsed))
            members.sort(key=lambda m: (m[1], m[2]))
            log(f"SBCM: {len(members)} audio files for {len({m[1] for m in members})} of {len(table)} recordings")
            jobs = [(str(sbcm_zip), m[0]) for m in members]
            for i, ((_, x, gain, sr), m) in enumerate(zip(pool.map(convert_zip_member, jobs, chunksize=8), members)):
                writer.add(x, recording=m[1], segment=m[2], gain=round(gain, 6), source_sr=sr)
                if i % 500 == 0:
                    log(f"  sbcm {i}/{len(members)}")
            have = {m[1] for m in members}
            rec_tables.append(table[table["recording"].isin(have)])
        if nuhive_dir is not None:
            pairs = [(lab.with_suffix(".wav"), lab) for lab in sorted(Path(nuhive_dir).glob("*.lab")) if lab.with_suffix(".wav").is_file()]
            log(f"NU-Hive: {len(pairs)} recordings")
            rows = []
            for (_, x, gain, sr), (wav, lab) in zip(pool.map(convert_file, [str(w) for w, _ in pairs]), pairs):
                info = parse_nuhive_name(wav.stem)
                intervals[info["recording"]] = parse_lab(lab.read_text(encoding="utf-8", errors="replace"))
                writer.add(x, recording=info["recording"], segment=0, gain=round(gain, 6), source_sr=sr)
                rows.append(info)
            rec_tables.append(pd.DataFrame(rows))
    clips = writer.close()
    recordings = pd.concat(rec_tables, ignore_index=True)
    recordings.to_csv(out_dir / "recordings.csv", index=False)
    windows = build_windows(clips, recordings, intervals)
    windows.to_csv(out_dir / "windows.csv", index=False)
    log(f"store: {writer.offset / SAMPLE_RATE / 3600:.2f} h, {len(clips)} files, {len(recordings)} recordings, {len(windows)} windows")


@dataclass
class AudioStore:
    root: Path = PROCESSED_DIR

    def __post_init__(self):
        self.audio = np.memmap(self.root / AUDIO_FILE, dtype="<i2", mode="r")
        self.clips = pd.read_csv(self.root / "clips.csv")
        self.recordings = pd.read_csv(self.root / "recordings.csv", parse_dates=["time"])
        self.windows = pd.read_csv(self.root / "windows.csv")

    def batch(self, starts: np.ndarray, length: int = WINDOW_SAMPLES) -> np.ndarray:
        """int16 windows beginning at the given absolute sample positions."""
        out = np.empty((len(starts), length), dtype=np.int16)
        for i, s in enumerate(starts):
            out[i] = self.audio[s : s + length]
        return out

    def window_table(self) -> pd.DataFrame:
        """Windows joined with their recording's metadata (hive, time, sensors, ...)."""
        return self.windows.merge(self.recordings, on="recording", how="left", suffixes=("", "_rec"))
