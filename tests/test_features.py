import numpy as np
import pytest
import torch

from beehive.config import CLIP_SAMPLES, N_FRAMES, N_MELS, SAMPLE_RATE
from beehive.features import IMAGE_SIZE, LogMel, int16_to_float, logmel_librosa, to_image


@pytest.fixture(scope="module")
def clip():
    rng = np.random.default_rng(1)
    t = np.arange(CLIP_SAMPLES) / SAMPLE_RATE
    return (0.3 * np.sin(2 * np.pi * 250 * t) + 0.05 * rng.standard_normal(CLIP_SAMPLES)).astype(np.float32)


def test_librosa_logmel_has_report_shape_and_range(clip):
    db = logmel_librosa(clip)
    assert db.shape == (N_MELS, N_FRAMES) == (128, 173)
    assert db.max() == pytest.approx(0.0, abs=1e-4)
    assert db.min() >= -80.0 - 1e-4


def test_torch_logmel_matches_librosa(clip):
    ref = logmel_librosa(clip)
    got = LogMel("cpu")(torch.from_numpy(clip[None]))[0].numpy()
    assert got.shape == ref.shape
    # float32 FFTs differ slightly; well under 0.1 dB on almost every bin
    diff = np.abs(got - ref)
    assert np.percentile(diff, 99) < 0.1
    assert diff.max() < 1.0


def test_logmel_is_relative_to_clip_maximum(clip):
    lm = LogMel("cpu")
    a = lm(torch.from_numpy(clip[None]))
    b = lm(torch.from_numpy(3.0 * clip[None]))
    assert torch.allclose(a, b, atol=1e-3)  # gain does not change the picture


def test_to_image_gives_three_equal_normalised_channels(clip):
    img = to_image(LogMel("cpu")(torch.from_numpy(np.stack([clip, clip]))))
    assert img.shape == (2, 3, IMAGE_SIZE, IMAGE_SIZE)
    mean = torch.tensor([0.485, 0.456, 0.406]).view(1, 3, 1, 1)
    std = torch.tensor([0.229, 0.224, 0.225]).view(1, 3, 1, 1)
    raw = img * std + mean
    assert torch.allclose(raw[:, 0], raw[:, 1], atol=1e-5) and torch.allclose(raw[:, 1], raw[:, 2], atol=1e-5)
    assert raw.min() >= -1e-5 and raw.max() <= 1 + 1e-5


def test_int16_to_float_scale():
    assert int16_to_float(np.array([32767, -32767, 0], np.int16)).tolist() == [1.0, -1.0, 0.0]
