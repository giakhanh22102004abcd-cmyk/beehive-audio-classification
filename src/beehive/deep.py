"""End-to-end network: Log-Mel picture + sensor readings -> queen state and bee presence.

::

    waveform 5 s -> Log-Mel 64 x 251 -> EfficientNet-B0 (ImageNet start, 1 channel) -> 1280
    sensors (13 numbers + "is present" flags) -> MLP -> 32                              |
                                                     concat -> dropout -> queen state (3)
                                                                       -> bee present (1)

Training details that matter for a hive the network has never heard:

* the sensor branch is switched off at random for 30 % of the samples, so the same network
  also works from sound alone;
* every batch is balanced over (hive, state), so no hive dominates;
* each window gets a random smooth frequency response (+-6 dB) before normalisation, plus
  SpecAugment: a different microphone or placement mostly changes exactly that;
* the recipe (epochs, learning rate) is fixed in advance and is the same for every fold;
  the held-out hive is never used to pick a checkpoint.
"""

from __future__ import annotations

import time
from dataclasses import dataclass

import numpy as np

from .audio import int16_to_float
from .config import N_MELS, SEED, STATE_KEYS, TOP_DB, WINDOW_SAMPLES
from .env import INSTANT

BACKBONE = "efficientnet_b0.ra_in1k"


@dataclass(frozen=True)
class DeepSettings:
    epochs: int = 8
    steps_per_epoch: int = 200
    batch_size: int = 64
    lr: float = 1e-3
    weight_decay: float = 0.02
    warmup_steps: int = 100
    label_smoothing: float = 0.05
    env_dropout: float = 0.3
    bee_weight: float = 0.5
    eq_db: float = 6.0
    freq_mask: int = 8
    time_mask: int = 30
    jitter_seconds: float = 2.5
    use_env: bool = True
    seed: int = SEED


def build_network(n_env: int, pretrained: bool = True, backbone: str = BACKBONE):
    import timm
    import torch
    import torch.nn as nn
    import torch.nn.functional as F

    class FusionNet(nn.Module):
        def __init__(self):
            super().__init__()
            self.backbone = timm.create_model(backbone, pretrained=pretrained, in_chans=1, num_classes=0)
            d = self.backbone.num_features
            self.n_env = n_env
            self.env = nn.Sequential(nn.Linear(2 * n_env, 64), nn.ReLU(inplace=True), nn.Linear(64, 32), nn.ReLU(inplace=True)) if n_env else None
            self.drop = nn.Dropout(0.3)
            self.state = nn.Linear(d + (32 if n_env else 0), len(STATE_KEYS))
            self.bee = nn.Linear(d, 1)

        def forward(self, db, env=None, env_mask=None):
            """``db`` (batch, mels, frames) relative dB in [-80, 0]; ``env`` standardised sensor
            values with zeros where missing, ``env_mask`` 1 where a value is present."""
            x = ((db + TOP_DB) / TOP_DB - 0.5) / 0.25
            x = F.interpolate(x.unsqueeze(1), size=(2 * N_MELS, 256), mode="bilinear", align_corners=False)
            a = self.backbone(x)
            bee = self.bee(self.drop(a)).squeeze(1)
            if self.env is not None:
                if env is None:
                    env = torch.zeros(len(a), self.n_env, device=a.device)
                    env_mask = torch.zeros_like(env)
                e = self.env(torch.cat([env * env_mask, env_mask], dim=1).float())
                a = torch.cat([a, e], dim=1)
            return self.state(self.drop(a)), bee

    return FusionNet()


def augment_db(db_abs, s: DeepSettings, generator):
    """Random frequency response, then relative normalisation, then SpecAugment."""
    import torch

    b, m, t = db_abs.shape
    dev = db_abs.device
    if s.eq_db > 0:
        # smooth curve over the Mel axis: random values at 5 anchors, linearly interpolated
        anchors = (torch.rand(b, 1, 5, device=dev, generator=generator) * 2 - 1) * s.eq_db
        curve = torch.nn.functional.interpolate(anchors, size=m, mode="linear", align_corners=True)
        db_abs = db_abs + curve.transpose(1, 2)
    db = db_abs - db_abs.amax(dim=(1, 2), keepdim=True)
    db = torch.clamp(db, min=-TOP_DB)
    for _ in range(2):
        if s.freq_mask:
            w = torch.randint(0, s.freq_mask + 1, (b,), device=dev, generator=generator)
            f0 = (torch.rand(b, device=dev, generator=generator) * (m - w)).long()
            ar = torch.arange(m, device=dev)[None, :]
            db = db.masked_fill(((ar >= f0[:, None]) & (ar < (f0 + w)[:, None]))[:, :, None], -TOP_DB)
        if s.time_mask:
            w = torch.randint(0, s.time_mask + 1, (b,), device=dev, generator=generator)
            t0 = (torch.rand(b, device=dev, generator=generator) * (t - w)).long()
            ar = torch.arange(t, device=dev)[None, :]
            db = db.masked_fill(((ar >= t0[:, None]) & (ar < (t0 + w)[:, None]))[:, None, :], -TOP_DB)
    return db


class EnvScaler:
    """Standardise the sensor columns with training statistics; NaN -> 0 with mask 0."""

    def __init__(self, columns=INSTANT):
        self.columns = tuple(columns)
        self.mean = np.zeros(len(self.columns), np.float32)
        self.std = np.ones(len(self.columns), np.float32)

    def fit(self, values: np.ndarray) -> "EnvScaler":
        if np.isfinite(values).any():
            with np.errstate(all="ignore"):
                mean, std = np.nanmean(values, axis=0), np.nanstd(values, axis=0)
            self.mean = np.where(np.isfinite(mean), mean, 0.0).astype(np.float32)
            self.std = np.where(np.isfinite(std) & (std > 1e-6), std, 1.0).astype(np.float32)
        return self

    def transform(self, values: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        values = np.asarray(values, np.float32).reshape(-1, len(self.columns))
        mask = np.isfinite(values)
        z = np.where(mask, (values - self.mean) / self.std, 0.0)
        return np.clip(z, -5, 5).astype(np.float32), mask.astype(np.float32)

    def state(self) -> dict:
        return {"columns": list(self.columns), "mean": self.mean.tolist(), "std": self.std.tolist()}

    @classmethod
    def from_state(cls, state: dict) -> "EnvScaler":
        out = cls(state["columns"])
        out.mean = np.asarray(state["mean"], np.float32)
        out.std = np.asarray(state["std"], np.float32)
        return out


def balanced_probabilities(strata: np.ndarray) -> np.ndarray:
    """Sampling probability per row so that every stratum (hive x label) is drawn equally."""
    _, inv, counts = np.unique(strata, return_inverse=True, return_counts=True)
    w = 1.0 / counts[inv]
    return w / w.sum()


def train_network(audio, table, env_values, train_rows, settings: DeepSettings = DeepSettings(), device: str | None = None,
                  pretrained: bool = True, log=print, row_weight: np.ndarray | None = None):
    """Train on ``table`` rows ``train_rows``.

    ``audio``       the int16 memmap of the store
    ``table``       one row per window with: start, y_state (-1 = unknown), bee, hive,
                    lo / hi (first and last allowed start sample for a jittered crop)
    ``env_values``  (n_windows, n_env) raw sensor features, NaN where missing
    ``row_weight``  optional (n_windows,) multiplier of the sampling probability, e.g. to
                    draw a second dataset less often than the main one
    Returns (network, EnvScaler, history).
    """
    import torch
    import torch.nn.functional as F

    from .features import LogMel

    s = settings
    device = device or ("cuda" if torch.cuda.is_available() else "cpu")
    torch.manual_seed(s.seed)
    rng = np.random.default_rng(s.seed)
    gen = torch.Generator(device=device).manual_seed(s.seed)
    n_env = env_values.shape[1] if s.use_env else 0
    net = build_network(n_env, pretrained=pretrained).to(device)
    scaler = EnvScaler().fit(env_values[train_rows]) if n_env else None
    logmel = LogMel(device)

    start = table["start"].to_numpy()
    lo, hi = table["lo"].to_numpy(), table["hi"].to_numpy()
    y_state = table["y_state"].to_numpy().astype(np.int64)
    bee = table["bee"].to_numpy().astype(np.float32)
    strata = (table["hive"].astype(str) + "/" + table["y_state"].astype(str) + "/" + table["bee"].astype(str)).to_numpy()[train_rows]
    prob = balanced_probabilities(strata)
    if row_weight is not None:
        prob = prob * np.asarray(row_weight, float)[train_rows]
        prob = prob / prob.sum()

    params = [
        {"params": net.backbone.parameters(), "lr": s.lr * 0.3},
        {"params": [p for n, p in net.named_parameters() if not n.startswith("backbone.")], "lr": s.lr},
    ]
    opt = torch.optim.AdamW(params, weight_decay=s.weight_decay)
    total = s.epochs * s.steps_per_epoch
    base_lrs = [g["lr"] for g in opt.param_groups]
    scaler_amp = torch.amp.GradScaler(enabled=device.startswith("cuda"))
    jitter = int(s.jitter_seconds * 8000)
    history, step, t0 = [], 0, time.time()
    for epoch in range(s.epochs):
        net.train()
        run = {"loss": 0.0, "state_right": 0, "state_n": 0}
        for _ in range(s.steps_per_epoch):
            lr_scale = min(1.0, (step + 1) / s.warmup_steps) * 0.5 * (1 + np.cos(np.pi * step / total))
            for g, base in zip(opt.param_groups, base_lrs):
                g["lr"] = base * lr_scale
            rows = train_rows[rng.choice(len(train_rows), s.batch_size, p=prob)]
            st = np.clip(start[rows] + rng.integers(-jitter, jitter + 1, len(rows)), lo[rows], hi[rows])
            cuts = np.stack([audio[a : a + WINDOW_SAMPLES] for a in st])
            wave = torch.from_numpy(int16_to_float(cuts)).to(device)
            ys = torch.from_numpy(y_state[rows]).to(device)
            yb = torch.from_numpy(bee[rows]).to(device)
            with torch.no_grad():
                db = augment_db(logmel(wave, relative=False), s, gen)
            env = mask = None
            if scaler is not None:
                e, m = scaler.transform(env_values[rows])
                off = rng.random(len(rows)) < s.env_dropout
                m[off] = 0.0
                env, mask = torch.from_numpy(e).to(device), torch.from_numpy(m).to(device)
            with torch.autocast(device_type="cuda", enabled=device.startswith("cuda")):
                logit_s, logit_b = net(db, env, mask)
                known = ys >= 0
                loss = s.bee_weight * F.binary_cross_entropy_with_logits(logit_b.float(), yb)
                if known.any():
                    loss = loss + F.cross_entropy(logit_s[known].float(), ys[known], label_smoothing=s.label_smoothing)
            opt.zero_grad(set_to_none=True)
            scaler_amp.scale(loss).backward()
            scaler_amp.step(opt)
            scaler_amp.update()
            step += 1
            run["loss"] += float(loss)
            if known.any():
                run["state_right"] += int((logit_s[known].argmax(1) == ys[known]).sum())
                run["state_n"] += int(known.sum())
        history.append({"epoch": epoch + 1, "loss": run["loss"] / s.steps_per_epoch,
                        "train_state_accuracy": run["state_right"] / max(1, run["state_n"]), "seconds": round(time.time() - t0, 1)})
        log(f"    epoch {epoch + 1}/{s.epochs} loss {history[-1]['loss']:.4f} acc {history[-1]['train_state_accuracy']:.3f} {time.time() - t0:.0f}s")
    return net, scaler, history


def predict_network(net, scaler, audio, starts: np.ndarray, env_values: np.ndarray | None, device: str, batch_size: int = 192,
                    use_env: bool = True) -> tuple[np.ndarray, np.ndarray]:
    """(state probabilities (n, 3), bee probability (n,)) for windows at ``starts``."""
    import torch

    from .features import LogMel

    logmel = LogMel(device)
    net.eval()
    ps, pb = [], []
    with torch.inference_mode(), torch.autocast(device_type="cuda", enabled=device.startswith("cuda")):
        for i in range(0, len(starts), batch_size):
            st = starts[i : i + batch_size]
            wave = torch.from_numpy(int16_to_float(np.stack([audio[a : a + WINDOW_SAMPLES] for a in st]))).to(device)
            env = mask = None
            if scaler is not None:
                vals = env_values[i : i + batch_size] if (use_env and env_values is not None) else np.full((len(st), len(scaler.columns)), np.nan)
                e, m = scaler.transform(vals)
                env, mask = torch.from_numpy(e).to(device), torch.from_numpy(m).to(device)
            logit_s, logit_b = net(logmel(wave), env, mask)
            ps.append(torch.softmax(logit_s.float(), dim=1).cpu().numpy())
            pb.append(torch.sigmoid(logit_b.float()).cpu().numpy())
    return np.concatenate(ps), np.concatenate(pb)


def predict_waves(net, scaler, waves: np.ndarray, env_row: np.ndarray | None, device: str, batch_size: int = 128):
    """Same as :func:`predict_network` for float waveforms already in memory (the app)."""
    import torch

    from .features import LogMel

    logmel = LogMel(device)
    net.eval()
    ps, pb = [], []
    with torch.inference_mode(), torch.autocast(device_type="cuda", enabled=device.startswith("cuda")):
        for i in range(0, len(waves), batch_size):
            wave = torch.from_numpy(np.ascontiguousarray(waves[i : i + batch_size], dtype=np.float32)).to(device)
            env = mask = None
            if scaler is not None:
                vals = np.full((len(wave), len(scaler.columns)), np.nan, np.float32) if env_row is None else np.repeat(np.asarray(env_row, np.float32)[None], len(wave), 0)
                e, m = scaler.transform(vals)
                env, mask = torch.from_numpy(e).to(device), torch.from_numpy(m).to(device)
            logit_s, logit_b = net(logmel(wave), env, mask)
            ps.append(torch.softmax(logit_s.float(), dim=1).cpu().numpy())
            pb.append(torch.sigmoid(logit_b.float()).cpu().numpy())
    if not ps:
        return np.zeros((0, len(STATE_KEYS)), np.float32), np.zeros((0,), np.float32)
    return np.concatenate(ps), np.concatenate(pb)
