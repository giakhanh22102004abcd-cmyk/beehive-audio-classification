"""Synthetic stand-ins for the two datasets, so the tests never touch the real 24 GB."""

from __future__ import annotations

import io
import sys
import zipfile
from pathlib import Path

import numpy as np
import pandas as pd
import pytest
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

SBCM_SR = 22_050
NU_SR = 16_000
# hum frequency of each queen status, so a model has something to learn
STATUS_FREQ = {0: 230.0, 1: 310.0, 2: 410.0, 3: 230.0}
HIVE_DEVICE = {1: 2, 3: 2, 4: 1, 5: 1}
HIVE_START = {3: "2022-06-05", 5: "2022-06-05", 1: "2022-06-20", 4: "2022-06-20"}


def tone(seconds: float, freq: float, sr: int, rng, noise: float = 0.05) -> np.ndarray:
    t = np.arange(int(seconds * sr)) / sr
    hum = sum(np.sin(2 * np.pi * freq * h * t) / h for h in (1, 2, 3))
    return (0.2 * hum + noise * rng.standard_normal(len(t))).astype(np.float32)


def wav_bytes(y: np.ndarray, sr: int) -> bytes:
    buf = io.BytesIO()
    sf.write(buf, y, sr, format="WAV", subtype="PCM_16")
    return buf.getvalue()


@pytest.fixture(scope="session")
def sbcm_zip(tmp_path_factory) -> Path:
    """4 hives x 8 hourly recordings (two of each queen status), each stored as two 10 s files."""
    rng = np.random.default_rng(0)
    path = tmp_path_factory.mktemp("sbcm") / "beehive-sounds.zip"
    rows = []
    with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as z:
        for hive, device in HIVE_DEVICE.items():
            t0 = pd.Timestamp(HIVE_START[hive] + " 08:00:00") + pd.Timedelta(minutes=7 * hive)
            for k, status in enumerate([0, 0, 1, 1, 2, 2, 3, 3]):
                t = t0 + pd.Timedelta(hours=6 * k)
                stamp = t.strftime("%Y-%m-%d--%H-%M-%S")
                for seg in range(2):
                    z.writestr(f"sound_files/sound_files/{stamp}_{device}__segment{seg}.wav",
                               wav_bytes(tone(10, STATUS_FREQ[status] + 3 * hive, SBCM_SR, rng), SBCM_SR))
                outage = hive == 1 and k == 0
                rows.append({
                    "device": device, "hive number": hive, "date": t.strftime("%Y-%m-%d %H:%M:%S"),
                    "hive temp": 34.0 + rng.normal(0, 0.5) - (2.0 if status == 1 else 0.0), "hive humidity": 45.0 + rng.normal(0, 3),
                    "hive pressure": 1007.0 + k, "weather temp": 20.0 + 5 * np.sin(k), "weather humidity": 0 if outage else 55,
                    "weather pressure": 0 if outage else 1012 + k, "wind speed": 3.0, "gust speed": np.nan, "weatherID": 800,
                    "cloud coverage": 20, "rain": 0, "lat": 37.29, "long": -121.95, "file name": f"{stamp}_{device}.raw",
                    "queen presence": int(status != 1), "queen acceptance": 2, "frames": 8, "target": 0, "time": 0.5, "queen status": status,
                })
        # a file that belongs to no row of the table must be ignored
        z.writestr("sound_files/sound_files/2022-07-30--00-00-00_9__segment0.wav", wav_bytes(tone(6, 200, SBCM_SR, rng), SBCM_SR))
        z.writestr("all_data_updated.csv", pd.DataFrame(rows).to_csv(index=False))
    return path


def write_nuhive(folder: Path, stem: str, segments: list[tuple[float, str]], freq: float, rng) -> None:
    parts, t, lines = [], 0.0, [stem]
    for seconds, label in segments:
        parts.append(tone(seconds, freq, NU_SR, rng) if label == "bee" else (0.01 * rng.standard_normal(int(seconds * NU_SR))).astype(np.float32))
        lines.append(f"{t:g}\t{t + seconds:g}\t{label}")
        t += seconds
    y = np.concatenate(parts)
    sf.write(folder / f"{stem}.wav", np.stack([y, y], axis=1), NU_SR, subtype="PCM_16")
    (folder / f"{stem}.lab").write_text("\n".join(lines) + "\n.\n", encoding="utf-8")


@pytest.fixture(scope="session")
def nuhive_dir(tmp_path_factory) -> Path:
    rng = np.random.default_rng(1)
    d = tmp_path_factory.mktemp("nuhive")
    write_nuhive(d, "Hive1_12_06_2018_QueenBee_H1_audio___15_00_00", [(12, "bee"), (8, "nobee"), (10, "bee")], 230, rng)
    write_nuhive(d, "Hive3_31_05_2018_NO_QueenBee_H3_audio___15_00_00", [(10, "bee"), (9, "nobee"), (11, "bee")], 310, rng)
    # an annotation whose audio is missing (as in the Zenodo record) must be skipped
    (d / "Hive3_15_07_2017_NO_QueenBee_H3_audio___16_00_00.lab").write_text("x\n0\t5\tbee\n", encoding="utf-8")
    return d


@pytest.fixture(scope="session")
def store_dir(sbcm_zip, nuhive_dir, tmp_path_factory) -> Path:
    from beehive.store import build_store

    out = tmp_path_factory.mktemp("store")
    build_store(sbcm_zip, nuhive_dir, out, workers=1, log=lambda *_: None)
    return out
