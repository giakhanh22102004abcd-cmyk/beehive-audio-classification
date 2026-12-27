"""Reading audio and bringing it to the common format: 8 kHz, mono, float32."""

from __future__ import annotations

import io
from math import gcd
from pathlib import Path

import numpy as np

from .config import SAMPLE_RATE, WINDOW_SAMPLES

MIN_SECONDS = 1.0


class AudioError(ValueError):
    """The audio cannot be analysed; the message is shown to the user as is."""


def to_mono(audio: np.ndarray) -> np.ndarray:
    return audio if audio.ndim == 1 else audio.mean(axis=1)


def resample(y: np.ndarray, sr: int, target: int = SAMPLE_RATE) -> np.ndarray:
    """Polyphase resampling with the anti-alias filter of ``scipy.signal.resample_poly``."""
    if sr == target:
        return np.asarray(y, np.float32)
    g = gcd(int(sr), int(target))
    try:
        from scipy.signal import resample_poly
    except ImportError:   # a station with numpy alone
        return polyphase(np.asarray(y, np.float32), int(target) // g, int(sr) // g)
    return resample_poly(y, target // g, sr // g).astype(np.float32)


def polyphase(y: np.ndarray, up: int, down: int, piece: int = 1 << 15) -> np.ndarray:
    """``resample_poly(y, up, down)`` with numpy alone: a Kaiser low-pass (beta 5, ten zero crossings a side), zeros beyond both ends."""
    most = max(up, down)
    half = 10 * most
    t = np.arange(-half, half + 1)
    h = np.sinc(t / most) * np.kaiser(2 * half + 1, 5.0)
    h = np.pad(h * up / h.sum(), (up, 2 * up)).astype(np.float32)   # room for the taps of a phase that fall outside
    reach = half // up + 1                    # samples of ``y`` a tap may lie before or after the output
    n = -(-len(y) * up // down)
    rows = np.lib.stride_tricks.sliding_window_view(np.pad(np.asarray(y, np.float32), reach), 2 * reach + 1)
    out = np.empty(n, np.float32)
    for phase in range(min(up, n)):           # outputs whose taps are the same ones lie ``up`` apart
        first = phase * down
        taps = h[half + up + first % up + up * np.arange(reach, -reach - 1, -1)]
        at = first // up + down * np.arange(len(range(phase, n, up)))
        for i in range(0, len(at), piece):
            out[phase + up * i : phase + up * (i + piece) : up] = rows[at[i : i + piece]] @ taps
    return out


def decode(data: bytes) -> tuple[np.ndarray, int]:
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


def load(path: Path | str, target_sr: int = SAMPLE_RATE) -> np.ndarray:
    import soundfile as sf

    y, sr = sf.read(str(path), dtype="float32", always_2d=False)
    return resample(to_mono(y), sr, target_sr)


def to_int16(y: np.ndarray) -> tuple[np.ndarray, float]:
    """Scale to int16. Returns the samples and the gain applied (1.0 unless the float
    signal exceeds full scale, which some SBCM files do)."""
    peak = float(np.abs(y).max()) if len(y) else 0.0
    gain = 1.0 if peak <= 0.999 else 0.999 / peak
    return np.clip(np.round(y * gain * 32767.0), -32768, 32767).astype(np.int16), gain


def int16_to_float(x: np.ndarray) -> np.ndarray:
    return x.astype(np.float32) / 32767.0


def split_windows(y: np.ndarray, hop: int = WINDOW_SAMPLES) -> np.ndarray:
    """5-second windows at 8 kHz. A last piece of at least 1 s is padded by repeating the
    signal, so the padding does not look like silence."""
    n = len(y)
    if n < MIN_SECONDS * SAMPLE_RATE:
        return np.zeros((0, WINDOW_SAMPLES), np.float32)
    if n < WINDOW_SAMPLES:
        reps = -(-WINDOW_SAMPLES // n)
        return np.tile(y, reps)[None, :WINDOW_SAMPLES].astype(np.float32)
    starts = list(range(0, n - WINDOW_SAMPLES + 1, hop))
    wins = [y[s : s + WINDOW_SAMPLES] for s in starts]
    rest = n - (starts[-1] + WINDOW_SAMPLES)
    if rest >= MIN_SECONDS * SAMPLE_RATE:
        wins.append(y[n - WINDOW_SAMPLES :])  # last full window, overlapping the previous one
    return np.stack(wins).astype(np.float32)


def window_starts(n: int, hop: int = WINDOW_SAMPLES) -> list[int]:
    """Start samples matching :func:`split_windows`."""
    if n < MIN_SECONDS * SAMPLE_RATE:
        return []
    if n < WINDOW_SAMPLES:
        return [0]
    starts = list(range(0, n - WINDOW_SAMPLES + 1, hop))
    if n - (starts[-1] + WINDOW_SAMPLES) >= MIN_SECONDS * SAMPLE_RATE:
        starts.append(n - WINDOW_SAMPLES)
    return starts
