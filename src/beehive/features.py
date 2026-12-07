"""Log-Mel spectrogram (report Section III-A) and the 3-channel image fed to the CNNs.

Two implementations give the same numbers:

* :func:`logmel_librosa` - the reference, one clip at a time on the CPU (librosa);
* :class:`LogMel` - a batched torch module (CPU or GPU) used for training and the web app.
  ``tests/test_features.py`` checks the two agree.
"""

from __future__ import annotations

import numpy as np

from .config import HOP_LENGTH, N_FFT, N_MELS, SAMPLE_RATE, TOP_DB

IMAGE_SIZE = 224  # input size of the ImageNet models (ViT-Base/16 needs exactly 224 x 224)
IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


def logmel_librosa(y: np.ndarray, sr: int = SAMPLE_RATE) -> np.ndarray:
    """Log-Mel spectrogram in dB relative to the clip's maximum, shape (128, frames)."""
    import librosa

    s = librosa.feature.melspectrogram(
        y=y.astype(np.float32), sr=sr, n_fft=N_FFT, hop_length=HOP_LENGTH, n_mels=N_MELS, window="hann", power=2.0
    )
    return librosa.power_to_db(s, ref=np.max, top_db=TOP_DB).astype(np.float32)


def _torch():
    import torch

    return torch


class LogMel:
    """Batched Log-Mel transform matching :func:`logmel_librosa` (librosa 0.11 defaults).

    Call with a float tensor of shape (batch, samples); returns (batch, 128, frames) in dB.
    """

    def __init__(self, device: str = "cpu", sr: int = SAMPLE_RATE):
        torch = _torch()
        import torchaudio

        self.device = device
        self.mel = torchaudio.transforms.MelSpectrogram(
            sample_rate=sr,
            n_fft=N_FFT,
            hop_length=HOP_LENGTH,
            n_mels=N_MELS,
            window_fn=torch.hann_window,
            power=2.0,
            center=True,
            pad_mode="constant",  # librosa >= 0.10 pads with zeros
            norm="slaney",
            mel_scale="slaney",
        ).to(device)

    def __call__(self, wave):
        torch = _torch()
        with torch.autocast(device_type="cuda", enabled=False):
            s = self.mel(wave.float())
        amin = 1e-10
        db = 10.0 * torch.log10(torch.clamp(s, min=amin))
        ref = 10.0 * torch.log10(torch.clamp(s.amax(dim=(-2, -1), keepdim=True), min=amin))
        db = db - ref
        return torch.clamp(db, min=-TOP_DB)


def to_image(db, size: int = IMAGE_SIZE):
    """(batch, 128, frames) dB in [-80, 0] -> ImageNet-normalised (batch, 3, size, size).

    The grey spectrogram is scaled to [0, 1], resized, and copied to the three RGB channels
    (report Section III-A), then normalised with the ImageNet mean and std.
    """
    torch = _torch()
    import torch.nn.functional as F

    x = (db + TOP_DB) / TOP_DB
    x = x.unsqueeze(1)
    x = F.interpolate(x, size=(size, size), mode="bilinear", align_corners=False)
    x = x.repeat(1, 3, 1, 1)
    mean = torch.tensor(IMAGENET_MEAN, device=x.device).view(1, 3, 1, 1)
    std = torch.tensor(IMAGENET_STD, device=x.device).view(1, 3, 1, 1)
    return (x - mean) / std


def int16_to_float(batch: np.ndarray) -> np.ndarray:
    return batch.astype(np.float32) / 32767.0
