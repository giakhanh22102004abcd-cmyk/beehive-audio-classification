"""Synthetic NU-Hive-like data, so the tests never need the 3.2 GB download."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

SR_SOURCE = 16_000  # deliberately not 44.1 kHz, to exercise resampling


def tone(seconds: float, freq: float, sr: int, rng, noise: float = 0.05) -> np.ndarray:
    t = np.arange(int(seconds * sr)) / sr
    hum = sum(np.sin(2 * np.pi * freq * h * t) / h for h in (1, 2, 3))
    return (0.2 * hum + noise * rng.standard_normal(len(t))).astype(np.float32)


def write_recording(folder: Path, stem: str, segments: list[tuple[float, str]], freq: float, rng, lab=True):
    """segments: (seconds, 'bee'|'nobee'); bee parts hum at ``freq``, nobee parts are faint noise."""
    parts, t, lines = [], 0.0, [stem]
    for seconds, label in segments:
        if label == "bee":
            parts.append(tone(seconds, freq, SR_SOURCE, rng))
        else:
            parts.append((0.01 * rng.standard_normal(int(seconds * SR_SOURCE))).astype(np.float32))
        lines.append(f"{t:g}\t{t + seconds:g}\t{label}")
        t += seconds
    y = np.concatenate(parts)
    stereo = np.stack([y, y], axis=1)
    sf.write(folder / f"{stem}.wav", stereo, SR_SOURCE, subtype="PCM_16")
    if lab:
        (folder / f"{stem}.lab").write_text("\n".join(lines) + "\n.\n", encoding="utf-8")


@pytest.fixture(scope="session")
def raw_dir(tmp_path_factory) -> Path:
    rng = np.random.default_rng(0)
    d = tmp_path_factory.mktemp("raw")
    for i in range(3):
        write_recording(
            d, f"Hive1_12_06_2018_QueenBee_H1_audio___15_{i}0_00", [(8, "bee"), (3, "nobee"), (9, "bee")], 250, rng
        )
        write_recording(
            d, f"Hive3_31_05_2018_NO_QueenBee_H3_audio___15_{i}0_00", [(10, "bee"), (6, "nobee"), (4, "bee")], 420, rng
        )
    # an annotation whose audio is missing (as in the Zenodo record) must be skipped
    (d / "Hive3_15_07_2017_NO_QueenBee_H3_audio___16_00_00.lab").write_text("x\n0\t5\tbee\n", encoding="utf-8")
    return d


@pytest.fixture(scope="session")
def processed_dir(raw_dir, tmp_path_factory) -> Path:
    from beehive.dataset import build_clips, group_split, stratified_split

    out = tmp_path_factory.mktemp("processed")
    df = build_clips(raw_dir, out, log=lambda *_: None)
    df["split_random"] = stratified_split(df["y"].to_numpy())
    df["split_recording"] = group_split(df["recording"].to_numpy(), df["y"].to_numpy())
    df.to_csv(out / "clips.csv", index=False)
    return out


class TinyExtractor:
    """Stands in for ResNet50 in tests: (b, 3, 224, 224) -> (b, 2048), deterministic."""

    def __new__(cls):
        import torch
        import torch.nn as nn

        torch.manual_seed(0)
        m = nn.Sequential(nn.AdaptiveAvgPool2d((8, 8)), nn.Flatten(), nn.Linear(192, 2048))
        m.eval()
        return m


@pytest.fixture(scope="session")
def tiny_extractor():
    return TinyExtractor()


@pytest.fixture(scope="session")
def model_bundle(processed_dir, tiny_extractor, tmp_path_factory) -> Path:
    """A real bundle file (LogReg on tiny-extractor features of the synthetic clips)."""
    import joblib
    from sklearn.linear_model import LogisticRegression

    from beehive.config import CLASS_KEYS
    from beehive.features import int16_to_float
    from beehive.hybrid import embed_waves, make_pipeline
    from beehive.inference import BUNDLE_VERSION
    from beehive.store import ClipStore

    store = ClipStore(processed_dir)
    x = embed_waves(int16_to_float(np.asarray(store.waves)), tiny_extractor, "cpu")
    pipe = make_pipeline(LogisticRegression(max_iter=2000), 256).fit(x, store.y)
    path = tmp_path_factory.mktemp("models") / "hive_classifier.joblib"
    joblib.dump(
        {
            "version": BUNDLE_VERSION,
            "pipeline": pipe,
            "model_name": "logreg",
            "classes": list(CLASS_KEYS),
            "uncertain_below": 0.6,
            "verdict_rules": {"nobee_share": 0.5, "noqueen_share": 0.5},
            "card": {"model": "logreg", "test_f1": 1.0},
        },
        path,
    )
    return path
