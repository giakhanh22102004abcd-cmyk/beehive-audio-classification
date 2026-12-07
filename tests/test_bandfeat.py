"""Band-limited features and per-recording normalisation (scripts/08_cross_session.py)."""

import numpy as np
import pytest

from beehive.bandfeat import BandStats, band_features, normalise_by_group
from beehive.config import CLIP_SAMPLES, SAMPLE_RATE

torch = pytest.importorskip("torch")
pytest.importorskip("torchaudio")


def tone(freq, gain=0.1):
    t = np.arange(CLIP_SAMPLES) / SAMPLE_RATE
    return (gain * np.sin(2 * np.pi * freq * t)).astype(np.float32)


def noise(gain=0.1, seed=0):
    return (gain * np.random.default_rng(seed).standard_normal(CLIP_SAMPLES)).astype(np.float32)


def test_shape_and_finite():
    stats = BandStats(n_bands=16)
    x = band_features(np.stack([tone(300), tone(2000)]), stats)
    assert x.shape == (2, stats.n_features) == (2, 49)
    assert np.isfinite(x).all()


def test_gain_moves_only_the_level():
    stats = BandStats(n_bands=16)
    quiet, loud = band_features(np.stack([noise(0.01), noise(0.1)]), stats)
    assert np.allclose(quiet[:-1], loud[:-1], atol=1e-2)  # the shape of the spectrum is the same
    assert loud[-1] - quiet[-1] == pytest.approx(20.0, abs=0.5)  # ten times louder is 20 dB


def test_band_limit_ignores_what_is_above_it():
    stats = BandStats(f_max=4000.0, n_bands=16)
    a = noise()
    b = a + tone(15000, 0.1)
    x = band_features(np.stack([a, b]), stats)
    assert np.allclose(x[0], x[1], atol=0.5)


def test_normalise_by_group():
    rng = np.random.default_rng(0)
    x = np.concatenate([rng.normal(5, 2, (50, 3)), rng.normal(-3, 0.5, (50, 3)), rng.normal(9, 1, (2, 3))]).astype(np.float32)
    g = np.array(["a"] * 50 + ["b"] * 50 + ["c"] * 2)
    z = normalise_by_group(x, g)
    for k in "ab":
        assert np.allclose(z[g == k].mean(0), 0, atol=1e-4) and np.allclose(z[g == k].std(0), 1, atol=0.01)
    assert np.allclose(z[g == "c"].mean(0), 0, atol=1e-4)  # a short group is only centred
    assert np.allclose(z[g == "c"], x[g == "c"] - x[g == "c"].mean(0), atol=1e-4)
