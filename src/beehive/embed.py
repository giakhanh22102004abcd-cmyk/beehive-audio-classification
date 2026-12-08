"""Frozen pretrained encoders: one fixed vector per 5-second window.

``resnet50``  ImageNet ResNet50 looking at the Log-Mel picture (the transfer used in version 1).
``cnn14``     PANNs CNN14 trained on AudioSet (Kong et al., 2020): a network that has already
              heard two million sound clips. The architecture is written out here so the only
              download is the published weight file.
"""

from __future__ import annotations

from pathlib import Path

import numpy as np

from .config import MODELS_DIR, SAMPLE_RATE, TOP_DB

RESNET = "resnet50.tv_in1k"
EMBED_DIM = {"resnet50": 2048, "cnn14": 2048}
CNN14_URL = "https://zenodo.org/records/3987831/files/Cnn14_mAP%3D0.431.pth?download=1"
CNN14_PATH = MODELS_DIR / "pretrained" / "Cnn14_mAP=0.431.pth"
CNN14_SR = 32_000
IMAGENET_MEAN = (0.485, 0.456, 0.406)
IMAGENET_STD = (0.229, 0.224, 0.225)


def to_image(db, size: int = 224):
    """(batch, mels, frames) dB in [-80, 0] -> ImageNet-normalised (batch, 3, size, size)."""
    import torch
    import torch.nn.functional as F

    x = ((db + TOP_DB) / TOP_DB).unsqueeze(1)
    x = F.interpolate(x, size=(size, size), mode="bilinear", align_corners=False).repeat(1, 3, 1, 1)
    mean = torch.tensor(IMAGENET_MEAN, device=x.device).view(1, 3, 1, 1)
    std = torch.tensor(IMAGENET_STD, device=x.device).view(1, 3, 1, 1)
    return (x - mean) / std


def create_resnet(pretrained: bool = True):
    import timm

    model = timm.create_model(RESNET, pretrained=pretrained, num_classes=0)
    model.eval()
    for p in model.parameters():
        p.requires_grad_(False)
    return model


def _cnn14_module():
    import torch
    import torch.nn as nn
    import torch.nn.functional as F
    import torchaudio

    class ConvBlock(nn.Module):
        def __init__(self, cin, cout):
            super().__init__()
            self.conv1 = nn.Conv2d(cin, cout, 3, padding=1, bias=False)
            self.conv2 = nn.Conv2d(cout, cout, 3, padding=1, bias=False)
            self.bn1 = nn.BatchNorm2d(cout)
            self.bn2 = nn.BatchNorm2d(cout)

        def forward(self, x, pool=(2, 2)):
            x = F.relu_(self.bn1(self.conv1(x)))
            x = F.relu_(self.bn2(self.conv2(x)))
            return F.avg_pool2d(x, pool)

    class Cnn14(nn.Module):
        """PANNs CNN14 up to the 2048-d embedding (no AudioSet classifier)."""

        def __init__(self):
            super().__init__()
            self.mel = torchaudio.transforms.MelSpectrogram(
                sample_rate=CNN14_SR, n_fft=1024, hop_length=320, f_min=50, f_max=14000, n_mels=64,
                power=2.0, center=True, pad_mode="reflect", norm="slaney", mel_scale="slaney",
            )
            self.bn0 = nn.BatchNorm2d(64)
            self.conv_block1 = ConvBlock(1, 64)
            self.conv_block2 = ConvBlock(64, 128)
            self.conv_block3 = ConvBlock(128, 256)
            self.conv_block4 = ConvBlock(256, 512)
            self.conv_block5 = ConvBlock(512, 1024)
            self.conv_block6 = ConvBlock(1024, 2048)
            self.fc1 = nn.Linear(2048, 2048)

        def forward(self, wave32k):
            with torch.autocast(device_type="cuda", enabled=False):
                x = 10.0 * torch.log10(torch.clamp(self.mel(wave32k.float()), min=1e-10))
            x = x.transpose(1, 2).unsqueeze(1)  # (batch, 1, frames, mels)
            x = self.bn0(x.transpose(1, 3)).transpose(1, 3)
            for i, block in enumerate(
                (self.conv_block1, self.conv_block2, self.conv_block3, self.conv_block4, self.conv_block5, self.conv_block6)
            ):
                x = block(x, (2, 2) if i < 5 else (1, 1))
            x = x.mean(dim=3)
            x = x.max(dim=2).values + x.mean(dim=2)
            return F.relu_(self.fc1(x))

    return Cnn14


def create_cnn14(weights: Path | None = CNN14_PATH):
    import torch

    model = _cnn14_module()()
    if weights is not None:
        state = torch.load(weights, map_location="cpu", weights_only=True)["model"]
        own = model.state_dict()
        picked = {k: v for k, v in state.items() if k in own and own[k].shape == v.shape}
        missing = [k for k in own if k not in picked and not k.startswith("mel.")]
        if missing:
            raise ValueError(f"CNN14 weight file lacks {missing[:4]}")
        model.load_state_dict(picked, strict=False)
    model.eval()
    for p in model.parameters():
        p.requires_grad_(False)
    return model


class Embedder:
    """Turns float waveforms (n, samples) at 8 kHz into fixed vectors."""

    def __init__(self, name: str, device: str = "cpu", model=None):
        import torch
        import torchaudio

        from .features import LogMel

        if name not in EMBED_DIM:
            raise KeyError(f"unknown encoder {name!r}; choose from {sorted(EMBED_DIM)}")
        self.name, self.device = name, device
        if name == "resnet50":
            self.model = (model or create_resnet()).to(device)
            self.logmel = LogMel(device)
        else:
            self.model = (model or create_cnn14()).to(device)
            self.up = torchaudio.transforms.Resample(SAMPLE_RATE, CNN14_SR).to(device)
        self.torch = torch

    def __call__(self, waves: np.ndarray, batch_size: int = 64) -> np.ndarray:
        torch = self.torch
        out = []
        with torch.inference_mode(), torch.autocast(device_type="cuda", enabled=self.device.startswith("cuda")):
            for s in range(0, len(waves), batch_size):
                w = torch.from_numpy(np.ascontiguousarray(waves[s : s + batch_size], dtype=np.float32)).to(self.device)
                if self.name == "resnet50":
                    e = self.model(to_image(self.logmel(w)))
                else:
                    e = self.model(self.up(w))
                out.append(e.float().cpu().numpy())
        return np.concatenate(out) if out else np.zeros((0, EMBED_DIM[self.name]), np.float32)
