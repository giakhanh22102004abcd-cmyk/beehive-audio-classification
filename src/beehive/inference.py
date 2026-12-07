"""Analyse a hive recording of any length: one prediction per 2-second window, then a
verdict for the whole recording with the action a beekeeper should take.

Used by the web app (``web/server.py``) and the command line (``scripts/analyze.py``).
"""

from __future__ import annotations

import base64
import io
from dataclasses import dataclass
from pathlib import Path

import numpy as np

from .config import CLASS_KEYS, CLASSES, CLIP_SAMPLES, MODELS_DIR, SAMPLE_RATE
from .dataset import resample, to_mono

BUNDLE_PATH = MODELS_DIR / "hive_classifier.joblib"
BUNDLE_VERSION = 1
MAX_SECONDS = 30 * 60
MIN_SECONDS = 1.0
SILENT_RMS = 1e-4  # digital silence or a dead microphone


class AudioError(ValueError):
    """The upload cannot be analysed; the message is shown to the user as is."""


def read_audio(data: bytes) -> tuple[np.ndarray, int]:
    """Decode wav / flac / ogg / mp3 bytes to (mono float32, sample rate)."""
    import soundfile as sf

    if not data:
        raise AudioError("Tệp rỗng.")
    try:
        y, sr = sf.read(io.BytesIO(data), dtype="float32", always_2d=False)
    except Exception as exc:  # libsndfile raises several types
        raise AudioError("Không đọc được tệp âm thanh. Hãy dùng WAV, FLAC, OGG hoặc MP3.") from exc
    y = to_mono(np.asarray(y, dtype=np.float32))
    if not np.isfinite(y).all():
        raise AudioError("Tệp âm thanh chứa giá trị lỗi.")
    return y, int(sr)


def split_windows(y: np.ndarray) -> np.ndarray:
    """Back-to-back 2 s windows at 44.1 kHz; a last piece of at least 1 s is zero-padded."""
    n_full = len(y) // CLIP_SAMPLES
    rest = len(y) - n_full * CLIP_SAMPLES
    wins = [y[i * CLIP_SAMPLES : (i + 1) * CLIP_SAMPLES] for i in range(n_full)]
    if rest >= MIN_SECONDS * SAMPLE_RATE:
        wins.append(np.pad(y[n_full * CLIP_SAMPLES :], (0, CLIP_SAMPLES - rest)))
    return np.stack(wins).astype(np.float32) if wins else np.zeros((0, CLIP_SAMPLES), np.float32)


CLOSE_CALL = {"nobee_margin": 0.10, "noqueen_margin": 0.15, "unsure_share": 0.5, "min_windows": 5}
UNSURE_NOTE_VI = "Máy chưa chắc về kết luận này. Hãy ghi âm thêm một lần nữa rồi so sánh trước khi quyết định."


def verdict(labels: list[str], rules: dict | None = None, sure: list[bool] | None = None) -> dict:
    """Whole-recording verdict from the window labels.

    * ``nobee`` when at least half of the windows hear no bees;
    * otherwise ``noqueen`` when at least half of the windows *with bee sound* sound queenless;
    * otherwise ``bee``.

    ``confident`` is False when the verdict is a close call: the deciding share lies near its
    threshold, the recording is very short, or (with ``sure``, one flag per window) more than half
    of the windows are ones the model is unsure about. The app then says so instead of sounding sure.
    """
    rules = {"nobee_share": 0.5, "noqueen_share": 0.5, **CLOSE_CALL, **(rules or {})}
    n = len(labels)
    counts = {k: labels.count(k) for k in CLASS_KEYS}
    share = {k: (counts[k] / n if n else 0.0) for k in CLASS_KEYS}
    sound = counts["bee"] + counts["noqueen"]
    noqueen_of_sound = counts["noqueen"] / sound if sound else 0.0
    if n == 0:
        status = "nobee"
    elif share["nobee"] >= rules["nobee_share"]:
        status = "nobee"
    elif noqueen_of_sound >= rules["noqueen_share"]:
        status = "noqueen"
    else:
        status = "bee"
    close = []
    if n < rules["min_windows"]:
        close.append("short")
    if abs(share["nobee"] - rules["nobee_share"]) < rules["nobee_margin"]:
        close.append("nobee_share")
    if status != "nobee" and abs(noqueen_of_sound - rules["noqueen_share"]) < rules["noqueen_margin"]:
        close.append("noqueen_share")
    if sure is not None and n and (1.0 - sum(map(bool, sure)) / n) > rules["unsure_share"]:
        close.append("unsure_windows")
    return {"status": status, "counts": counts, "share": share, "noqueen_of_sound": noqueen_of_sound,
            "confident": not close, "close_call": close}


def spectrogram_png(y: np.ndarray, sr: int = SAMPLE_RATE, width: int = 1200) -> str:
    """A small whole-recording Log-Mel picture (base64 PNG) for the timeline."""
    import librosa
    from matplotlib import colormaps
    from PIL import Image

    hop = max(512, int(len(y) / width) // 512 * 512 or 512)
    s = librosa.feature.melspectrogram(y=y, sr=sr, n_fft=2048, hop_length=hop, n_mels=64, fmax=8000)
    db = librosa.power_to_db(s, ref=np.max, top_db=80.0)
    img = (db + 80.0) / 80.0
    rgba = (colormaps["magma"](img[::-1]) * 255).astype(np.uint8)
    pic = Image.fromarray(rgba, "RGBA").convert("RGB").resize((width, 96), Image.BILINEAR)
    buf = io.BytesIO()
    pic.save(buf, format="PNG", optimize=True)
    return "data:image/png;base64," + base64.b64encode(buf.getvalue()).decode("ascii")


@dataclass
class HiveAnalyzer:
    bundle: dict
    extractor: object
    device: str

    @classmethod
    def load(cls, path: Path = BUNDLE_PATH, device: str | None = None, extractor=None) -> "HiveAnalyzer":
        import joblib

        bundle = joblib.load(path)
        if bundle.get("version") != BUNDLE_VERSION:
            raise ValueError(f"model bundle version {bundle.get('version')} != {BUNDLE_VERSION}; retrain")
        import torch

        device = device or ("cuda" if torch.cuda.is_available() else "cpu")
        if extractor is None:
            from .models import create_extractor

            extractor = create_extractor(pretrained=True)
        return cls(bundle=bundle, extractor=extractor.to(device).eval(), device=device)

    def predict_windows(self, wins: np.ndarray) -> np.ndarray:
        from .hybrid import embed_waves

        feats = embed_waves(wins, self.extractor, self.device)
        return self.bundle["pipeline"].predict_proba(feats)

    def analyze(self, y: np.ndarray, sr: int, with_picture: bool = True) -> dict:
        y = resample(to_mono(np.asarray(y, np.float32)), sr, SAMPLE_RATE)
        seconds = len(y) / SAMPLE_RATE
        if seconds < MIN_SECONDS:
            raise AudioError("Bản ghi ngắn hơn 1 giây, chưa đủ để phân tích.")
        if seconds > MAX_SECONDS:
            raise AudioError(f"Bản ghi dài {seconds / 60:.0f} phút; giới hạn là {MAX_SECONDS // 60} phút mỗi lần.")
        wins = split_windows(y)
        rms = np.sqrt(np.mean(wins**2, axis=1))
        silent = rms < SILENT_RMS
        proba = np.zeros((len(wins), len(CLASS_KEYS)), np.float32)
        if (~silent).any():
            proba[~silent] = self.predict_windows(wins[~silent])
        proba[silent] = np.eye(len(CLASS_KEYS))[CLASS_KEYS.index("nobee")]
        threshold = float(self.bundle.get("uncertain_below", 0.6))
        labels = [CLASS_KEYS[i] for i in proba.argmax(1)]
        windows = [
            {
                "start": round(i * 2.0, 2),
                "end": round(min((i + 1) * 2.0, seconds), 2),
                "label": labels[i],
                "p": {k: round(float(proba[i, j]), 4) for j, k in enumerate(CLASS_KEYS)},
                "sure": bool(proba[i].max() >= threshold),
                "silent": bool(silent[i]),
            }
            for i in range(len(wins))
        ]
        v = verdict(labels, self.bundle.get("verdict_rules"), sure=[w["sure"] for w in windows])
        cls_info = {c.key: c for c in CLASSES}[v["status"]]
        status_windows = [w for w in windows if w["label"] == v["status"]]
        return {
            "duration_s": round(seconds, 2),
            "n_windows": len(windows),
            "source_sample_rate": int(sr),
            "verdict": {
                **v,
                "title": cls_info.label_vi,
                "meaning": cls_info.meaning_vi,
                "action": cls_info.action_vi,
                "note": "" if v["confident"] else UNSURE_NOTE_VI,
                "mean_confidence": round(float(np.mean([w["p"][v["status"]] for w in status_windows])), 4)
                if status_windows
                else 0.0,
                "unsure_share": round(float(np.mean([not w["sure"] for w in windows])), 4) if windows else 0.0,
            },
            "windows": windows,
            "picture": spectrogram_png(y) if with_picture else None,
            "model": self.bundle.get("card", {}),
        }
