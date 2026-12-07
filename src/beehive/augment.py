"""Training-only augmentation for Pipeline A (report Table I), done on the GPU in batches.

| Operation              | Report setting                    | Here                                        |
|------------------------|-----------------------------------|---------------------------------------------|
| Time shift             | +-50-100 ms                       | circular shift, 50-100 ms, random sign      |
| Additive noise         | SNR 15-30 dB                      | white noise at a random SNR in [15, 30] dB  |
| Random gain            | +-3 dB                            | uniform in [-3, +3] dB                      |
| Pitch shift / stretch  | +-1 semitone; 0.95-1.05x          | speed change 0.95-1.05x (moves pitch by     |
|                        |                                   | about +-0.9 semitone), then crop / pad 2 s  |
| Time masking           | 1-2 masks, width <= 10 % frames   | same                                        |
| Frequency masking      | 1-2 masks, width <= 15 % Mel bins | same                                        |
| Mixup (optional)       | alpha = 0.2                       | off by default, ``--mixup 0.2`` turns it on |

Each waveform operation is applied with probability ``p`` (default 0.5).
"""

from __future__ import annotations

from dataclasses import dataclass

from .config import SAMPLE_RATE


@dataclass
class AugmentConfig:
    p: float = 0.5
    shift_ms: tuple[float, float] = (50.0, 100.0)
    snr_db: tuple[float, float] = (15.0, 30.0)
    gain_db: float = 3.0
    speed: tuple[float, float] = (0.95, 1.05)
    time_masks: tuple[int, int] = (1, 2)
    time_mask_frac: float = 0.10
    freq_masks: tuple[int, int] = (1, 2)
    freq_mask_frac: float = 0.15


def _uniform(lo, hi, n, gen, device):
    import torch

    return lo + (hi - lo) * torch.rand(n, generator=gen, device=device)


def augment_wave(wave, cfg: AugmentConfig, gen=None):
    """wave: (batch, samples) float tensor -> augmented copy, same shape."""
    import torch
    import torch.nn.functional as F

    b, n = wave.shape
    dev = wave.device
    out = wave.clone()

    def chosen():
        return torch.rand(b, generator=gen, device=dev) < cfg.p

    # speed change (pitch + stretch), per sample
    m = chosen()
    if m.any():
        rates = _uniform(cfg.speed[0], cfg.speed[1], b, gen, dev)
        for i in torch.nonzero(m).flatten().tolist():
            new_len = int(round(n / float(rates[i])))
            y = F.interpolate(out[i].view(1, 1, -1), size=new_len, mode="linear", align_corners=False).view(-1)
            out[i] = y[:n] if new_len >= n else F.pad(y, (0, n - new_len))

    # time shift
    m = chosen()
    if m.any():
        ms = _uniform(cfg.shift_ms[0], cfg.shift_ms[1], b, gen, dev)
        sign = torch.where(torch.rand(b, generator=gen, device=dev) < 0.5, -1, 1)
        shifts = (sign * ms * SAMPLE_RATE / 1000.0).round().long()
        for i in torch.nonzero(m).flatten().tolist():
            out[i] = torch.roll(out[i], shifts=int(shifts[i]))

    # gain
    m = chosen()
    if m.any():
        g = _uniform(-cfg.gain_db, cfg.gain_db, b, gen, dev)
        factor = torch.where(m, 10 ** (g / 20.0), torch.ones_like(g))
        out = out * factor.unsqueeze(1)

    # additive white noise at a target SNR
    m = chosen()
    if m.any():
        snr = _uniform(cfg.snr_db[0], cfg.snr_db[1], b, gen, dev)
        power = out.pow(2).mean(dim=1).clamp(min=1e-10)
        noise_power = power / (10 ** (snr / 10.0))
        noise = torch.randn(out.shape, generator=gen, device=dev) * noise_power.sqrt().unsqueeze(1)
        out = out + noise * m.unsqueeze(1)
    return out


def mask_spec(db, cfg: AugmentConfig, gen=None, fill: float | None = None):
    """SpecAugment-style masks on (batch, mels, frames) dB spectrograms."""
    import torch

    out = db.clone()
    b, n_mels, n_frames = out.shape
    dev = out.device
    for i in range(b):
        value = float(out[i].min()) if fill is None else fill
        for count, frac, axis, size in (
            (cfg.time_masks, cfg.time_mask_frac, 2, n_frames),
            (cfg.freq_masks, cfg.freq_mask_frac, 1, n_mels),
        ):
            k = int(torch.randint(count[0], count[1] + 1, (1,), generator=gen, device=dev))
            max_w = max(1, int(size * frac))
            for _ in range(k):
                w = int(torch.randint(1, max_w + 1, (1,), generator=gen, device=dev))
                s = int(torch.randint(0, size - w + 1, (1,), generator=gen, device=dev))
                if axis == 2:
                    out[i, :, s : s + w] = value
                else:
                    out[i, s : s + w, :] = value
    return out


def mixup(x, y_onehot, alpha: float, gen=None):
    import torch

    if alpha <= 0:
        return x, y_onehot
    lam = float(torch.distributions.Beta(alpha, alpha).sample())
    perm = torch.randperm(x.shape[0], generator=gen, device=x.device)
    return lam * x + (1 - lam) * x[perm], lam * y_onehot + (1 - lam) * y_onehot[perm]
