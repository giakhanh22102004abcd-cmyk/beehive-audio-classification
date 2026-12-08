"""Sound features of a 5-second window.

:class:`LogMel`      64-band Log-Mel spectrogram, 50-4000 Hz, 20 ms hop: the picture the deep
                     networks look at.
:class:`Acoustic`    322 hand-made numbers per window for the classical models:

* ``band_mean`` (64)  spectrum shape: level of each Mel band after removing the frame's
  overall level, so microphone gain drops out;
* ``band_std`` (64)   how much each band moves during the window;
* ``band_flux`` (64)  average frame-to-frame change of each band;
* ``mfcc_mean`` / ``mfcc_std`` (20 + 20)  cepstral summary of the shape;
* ``delta_mean`` (20) average absolute change of the MFCCs between frames;
* ``mod`` (6 x 8 = 48) slow rhythm of the loudness in six frequency regions (0.5-25 Hz
  modulation, where fanning and piping show up);
* ``ratio`` (6)       share of energy in the six regions;
* ``shape`` (15)      centroid, spread, skew, kurtosis, flatness, roll-off, hum peak and its
  sharpness, crest factor, zero-crossing rate, loudness percentiles;
* ``level`` (1)       overall level in dB (depends on the microphone; kept last).
"""

from __future__ import annotations

import numpy as np

from .config import F_MAX, F_MIN, HOP_LENGTH, N_FFT, N_MELS, SAMPLE_RATE, TOP_DB

# Frequency regions (Hz): sub-hum, wing-beat fundamental, its 2nd harmonic / piping,
# upper harmonics, hiss.
REGIONS = ((50, 150), (150, 300), (300, 600), (600, 1200), (1200, 2400), (2400, 4000))
MOD_EDGES = (0.5, 1.0, 2.0, 4.0, 6.0, 9.0, 13.0, 18.0, 25.0)
N_MFCC = 20


def _torch():
    import torch

    return torch


class LogMel:
    """(batch, samples) float waveform at 8 kHz -> (batch, 64, frames) dB."""

    def __init__(self, device: str = "cpu"):
        torch = _torch()
        import torchaudio

        self.device = device
        self.mel = torchaudio.transforms.MelSpectrogram(
            sample_rate=SAMPLE_RATE,
            n_fft=N_FFT,
            hop_length=HOP_LENGTH,
            f_min=F_MIN,
            f_max=F_MAX,
            n_mels=N_MELS,
            window_fn=torch.hann_window,
            power=2.0,
            center=True,
            pad_mode="reflect",
            norm="slaney",
            mel_scale="slaney",
        ).to(device)

    def power(self, wave):
        torch = _torch()
        with torch.autocast(device_type="cuda", enabled=False):
            return self.mel(wave.float())

    def __call__(self, wave, relative: bool = True):
        """dB; with ``relative`` each window is referred to its own maximum and floored at
        -80 dB, which removes the recording level."""
        torch = _torch()
        db = 10.0 * torch.log10(torch.clamp(self.power(wave), min=1e-10))
        if relative:
            db = db - db.amax(dim=(-2, -1), keepdim=True)
            db = torch.clamp(db, min=-TOP_DB)
        return db


def acoustic_names() -> list[str]:
    names = [f"band_mean_{i}" for i in range(N_MELS)]
    names += [f"band_std_{i}" for i in range(N_MELS)]
    names += [f"band_flux_{i}" for i in range(N_MELS)]
    names += [f"mfcc_mean_{i}" for i in range(N_MFCC)]
    names += [f"mfcc_std_{i}" for i in range(N_MFCC)]
    names += [f"delta_mean_{i}" for i in range(N_MFCC)]
    for lo, hi in REGIONS:
        names += [f"mod_{lo}_{hi}_{a:g}_{b:g}" for a, b in zip(MOD_EDGES[:-1], MOD_EDGES[1:])]
    names += [f"ratio_{lo}_{hi}" for lo, hi in REGIONS]
    names += [
        "centroid", "spread", "skew", "kurtosis", "flatness", "rolloff85", "rolloff95",
        "hum_peak_hz", "hum_peak_sharpness", "crest_db", "zcr", "level_p10", "level_p50", "level_p90", "level_range",
    ]
    names += ["level_db"]
    return names


class Acoustic:
    """Batched hand-made features on CPU or GPU."""

    def __init__(self, device: str = "cpu"):
        torch = _torch()
        import torchaudio

        self.device = device
        self.logmel = LogMel(device)
        self.window = torch.hann_window(N_FFT, device=device)
        self.freqs = torch.fft.rfftfreq(N_FFT, 1.0 / SAMPLE_RATE).to(device)
        self.dct = torchaudio.functional.create_dct(N_MFCC, N_MELS, norm="ortho").to(device)  # (mels, mfcc)
        self.region_masks = torch.stack([(self.freqs >= lo) & (self.freqs < hi) for lo, hi in REGIONS]).float()
        self.band = (self.freqs >= F_MIN) & (self.freqs <= F_MAX)
        self.hum = (self.freqs >= 100) & (self.freqs <= 600)
        self.names = acoustic_names()

    @property
    def n_features(self) -> int:
        return len(self.names)

    def __call__(self, wave):
        torch = _torch()
        wave = wave.float()
        eps = 1e-10
        with torch.autocast(device_type="cuda", enabled=False):
            stft = torch.stft(wave, N_FFT, HOP_LENGTH, window=self.window, center=True, pad_mode="reflect", return_complex=True)
            spec = stft.abs() ** 2  # (batch, bins, frames)
            mel = self.logmel.mel.mel_scale(spec)
        db = 10.0 * torch.log10(torch.clamp(mel, min=eps))
        level = db.mean(dim=(1, 2))
        shape = db - db.mean(dim=1, keepdim=True)
        band_mean = shape.mean(dim=2)
        band_std = shape.std(dim=2)
        band_flux = (db[:, :, 1:] - db[:, :, :-1]).abs().mean(dim=2)

        mfcc = torch.matmul((db - level[:, None, None]).transpose(1, 2), self.dct)  # level removed: gain-free
        mfcc_mean = mfcc.mean(dim=1)
        mfcc_std = mfcc.std(dim=1)
        delta_mean = (mfcc[:, 1:] - mfcc[:, :-1]).abs().mean(dim=1)

        # Loudness rhythm per region: spectrum of the (log) envelope, 50 frames per second.
        reg = torch.einsum("rf,bft->brt", self.region_masks, spec)  # (batch, regions, frames)
        env = torch.log(torch.clamp(reg, min=eps))
        env = env - env.mean(dim=2, keepdim=True)
        n_t = env.shape[2]
        mod = torch.fft.rfft(env * torch.hann_window(n_t, device=env.device), dim=2).abs() ** 2
        mfreq = torch.fft.rfftfreq(n_t, HOP_LENGTH / SAMPLE_RATE).to(env.device)
        mods = []
        for a, b in zip(MOD_EDGES[:-1], MOD_EDGES[1:]):
            m = (mfreq >= a) & (mfreq < b)
            mods.append(torch.log(torch.clamp(mod[:, :, m].mean(dim=2), min=eps)))
        mods = torch.stack(mods, dim=2).flatten(1)  # (batch, regions * bands)

        total = torch.clamp(reg.sum(dim=(1, 2)), min=eps)
        ratio = torch.log(torch.clamp(reg.sum(dim=2) / total[:, None], min=1e-8))

        avg = spec.mean(dim=2) * self.band  # long-term spectrum inside 50-4000 Hz
        p = avg / torch.clamp(avg.sum(dim=1, keepdim=True), min=eps)
        f = self.freqs[None, :]
        centroid = (p * f).sum(dim=1)
        spread = torch.sqrt(torch.clamp((p * (f - centroid[:, None]) ** 2).sum(dim=1), min=eps))
        z = (f - centroid[:, None]) / spread[:, None]
        skew = (p * z**3).sum(dim=1)
        kurt = (p * z**4).sum(dim=1)
        inband = avg[:, self.band]
        flatness = torch.exp(torch.log(torch.clamp(inband, min=eps)).mean(dim=1)) / torch.clamp(inband.mean(dim=1), min=eps)
        cum = torch.cumsum(p, dim=1)
        roll85 = self.freqs[torch.clamp((cum < 0.85).sum(dim=1), max=len(self.freqs) - 1)]
        roll95 = self.freqs[torch.clamp((cum < 0.95).sum(dim=1), max=len(self.freqs) - 1)]
        hum = avg[:, self.hum]
        hum_idx = hum.argmax(dim=1)
        hum_peak = self.freqs[self.hum][hum_idx]
        hum_sharp = 10.0 * torch.log10(torch.clamp(hum.max(dim=1).values / torch.clamp(hum.mean(dim=1), min=eps), min=eps))
        rms = torch.sqrt(torch.clamp((wave**2).mean(dim=1), min=eps))
        crest = 20.0 * torch.log10(torch.clamp(wave.abs().amax(dim=1) / rms, min=eps))
        zcr = ((wave[:, 1:] * wave[:, :-1]) < 0).float().mean(dim=1)
        frame_level = 10.0 * torch.log10(torch.clamp(spec.sum(dim=1), min=eps))
        q = torch.quantile(frame_level, torch.tensor([0.1, 0.5, 0.9], device=frame_level.device), dim=1)
        # Percentiles relative to the median, so they describe how steady the sound is.
        shape15 = torch.stack(
            [centroid, spread, skew, kurt, flatness, roll85, roll95, hum_peak, hum_sharp, crest, zcr,
             q[0] - q[1], q[1] - level, q[2] - q[1], q[2] - q[0]],
            dim=1,
        )
        return torch.cat([band_mean, band_std, band_flux, mfcc_mean, mfcc_std, delta_mean, mods, ratio, shape15, level[:, None]], dim=1)


GROUPS = ("band_mean", "band_std", "band_flux", "mfcc_mean", "mfcc_std", "delta_mean", "mod", "ratio")
# Groups that measure how the sound moves in time, in dB. A fixed frequency response - another
# microphone, another place in the box - adds a constant to every dB value of a band, and a
# constant drops out of a spread, a change or a modulation depth.
MOTION_GROUPS = ("band_std", "band_flux", "mfcc_std", "delta_mean", "mod")


def feature_group(name: str) -> str:
    for g in GROUPS:
        if name.startswith(g):
            return g
    return "level" if name.startswith("level") or name == "crest_db" else "shape"


def clip_names() -> list[str]:
    """Names of a clip vector: every window feature averaged over the clip, then its spread
    between the windows of the clip."""
    names = acoustic_names()
    return [f"mean:{n}" for n in names] + [f"spread:{n}" for n in names]


def clip_columns(family: str = "acoustic") -> np.ndarray:
    """Columns of a clip vector used by a feature family.

    ``acoustic``  everything: the colour of the sound (which bands are loud) and its motion;
    ``motion``    only what a fixed microphone response cannot change: the motion groups, and
                  the spread between windows of every feature measured in dB."""
    names = acoustic_names()
    n = len(names)
    if family == "acoustic":
        return np.arange(2 * n)
    if family == "motion":
        group = np.array([feature_group(x) for x in names])
        in_db = np.isin(group, ("band_mean", "band_std", "band_flux", "mfcc_mean", "mfcc_std", "delta_mean", "mod", "level"))
        return np.concatenate([np.flatnonzero(np.isin(group, MOTION_GROUPS)), n + np.flatnonzero(in_db)])
    raise KeyError(f"unknown feature family {family!r}")


def clip_vector(window_features: np.ndarray) -> np.ndarray:
    """(n_windows, n_features) of one clip -> its clip vector (mean, then spread)."""
    x = np.asarray(window_features, dtype=np.float64)
    return np.concatenate([x.mean(axis=0), x.std(axis=0)]).astype(np.float32)


def acoustic_features(waves: np.ndarray, extractor: Acoustic, batch_size: int = 256) -> np.ndarray:
    """Features for float32 waveforms (n, samples) at 8 kHz."""
    torch = _torch()
    out = np.empty((len(waves), extractor.n_features), np.float32)
    with torch.inference_mode():
        for i in range(0, len(waves), batch_size):
            x = torch.from_numpy(np.ascontiguousarray(waves[i : i + batch_size], dtype=np.float32)).to(extractor.device)
            out[i : i + batch_size] = extractor(x).float().cpu().numpy()
    return out
