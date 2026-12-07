"""Band-limited sound features that do not carry the recorder's sample rate.

The ResNet50 features of pipeline B see the whole spectrum up to 22 kHz. Hive 1 of NU-Hive was
recorded at 32 kHz, so its clips are empty above 16 kHz and a model can tell the hive (and with
it the queen status) from that alone (``scripts/07_session_check.py``).

:class:`BandStats` looks only at 60 Hz - ``f_max`` (8 kHz by default, where bee sound lives) and
describes each 2-second clip by the shape of its spectrum, not its loudness:

* ``mean``  - average level of each Mel band, after removing the frame's overall level (gain);
* ``std``   - how much each band moves during the clip;
* ``flux``  - average frame-to-frame change of each band;
* ``level`` - the clip's overall level in dB (kept last, so a model can leave it out).

Per-recording normalisation (:func:`normalise_by_group`) rescales every feature inside one
recording, which removes what is constant in it: the microphone, its position, the gain.
"""

from __future__ import annotations

import numpy as np

from .config import HOP_LENGTH, N_FFT, SAMPLE_RATE

F_MIN = 60.0
F_MAX = 8000.0
N_BANDS = 64


class BandStats:
    """Batched features: (batch, samples) float waveform -> (batch, 3 * n_bands + 1)."""

    def __init__(self, device: str = "cpu", sr: int = SAMPLE_RATE, f_max: float | None = F_MAX, n_bands: int = N_BANDS):
        import torch
        import torchaudio

        self.device = device
        self.n_bands = n_bands
        self.mel = torchaudio.transforms.MelSpectrogram(
            sample_rate=sr,
            n_fft=N_FFT,
            hop_length=HOP_LENGTH,
            f_min=F_MIN,
            f_max=f_max,
            n_mels=n_bands,
            window_fn=torch.hann_window,
            power=2.0,
            center=True,
            pad_mode="constant",
            norm="slaney",
            mel_scale="slaney",
        ).to(device)

    @property
    def n_features(self) -> int:
        return 3 * self.n_bands + 1

    def __call__(self, wave):
        import torch

        with torch.autocast(device_type="cuda", enabled=False):
            s = self.mel(wave.float())  # (batch, bands, frames)
        db = 10.0 * torch.log10(torch.clamp(s, min=1e-10))
        level = db.mean(dim=(1, 2))
        shape = db - db.mean(dim=1, keepdim=True)  # every frame without its overall level
        mean = shape.mean(dim=2)
        std = shape.std(dim=2)
        flux = (db[:, :, 1:] - db[:, :, :-1]).abs().mean(dim=2)
        return torch.cat([mean, std, flux, level[:, None]], dim=1)


def band_features(waves: np.ndarray, stats: BandStats, batch_size: int = 256) -> np.ndarray:
    """Features for float32 waveforms (n, samples) at 44.1 kHz."""
    import torch

    out = np.empty((len(waves), stats.n_features), np.float32)
    with torch.inference_mode():
        for i in range(0, len(waves), batch_size):
            x = torch.from_numpy(np.ascontiguousarray(waves[i : i + batch_size], dtype=np.float32)).to(stats.device)
            out[i : i + batch_size] = stats(x).float().cpu().numpy()
    return out


def normalise_by_group(x: np.ndarray, groups: np.ndarray, min_rows: int = 5) -> np.ndarray:
    """Z-score every feature inside each group (one recording). Groups shorter than
    ``min_rows`` only have their mean removed: their spread is not known well enough."""
    x = np.asarray(x, np.float32)
    out = np.empty_like(x)
    groups = np.asarray(groups)
    for g in np.unique(groups):
        m = groups == g
        part = x[m]
        centred = part - part.mean(axis=0, keepdims=True)
        if m.sum() >= min_rows:
            centred = centred / (part.std(axis=0, keepdims=True) + 1e-3)
        out[m] = centred
    return out
