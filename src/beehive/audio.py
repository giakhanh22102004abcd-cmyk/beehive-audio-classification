"""Reading audio and bringing it to the common format: 8 kHz, mono, float32."""

from __future__ import annotations

import io
from collections.abc import Iterator
from contextlib import suppress
from itertools import islice
from math import gcd
from pathlib import Path

import numpy as np

from .config import SAMPLE_RATE, WINDOW_SAMPLES

MIN_SECONDS, MAX_SECONDS = 1.0, 30 * 60
HIGHEST_RATE = 400_000   # Hz: no recorder writes more, so a header that says so is damaged, and bringing such a file to 8 kHz would eat all memory

UNSAID = 1 << 48         # frames: what libsndfile gives for a FLAC whose recorder lost its power before it could write down how long the file is
LOUDEST = 1000           # times full scale: a file of floating numbers may go a little beyond 1, not this far
UNREADABLE = "Không đọc được tệp âm thanh. Hãy dùng WAV, FLAC, OGG hoặc MP3."


class AudioError(ValueError):
    """The audio cannot be analysed; the message is shown to the user as is."""


def check_rate(sr: int) -> None:
    """Asked before any memory is taken for a file: one wrong byte in its header can ask for all the memory there is."""
    said = f"{sr:,}".replace(",", ".")
    if not 1 <= sr <= HIGHEST_RATE:
        raise AudioError(f"Đầu tệp ghi tần số lấy mẫu {said} Hz, không máy ghi nào như vậy: tệp bị hỏng.")
    if sr < SAMPLE_RATE:
        raise AudioError(f"Tệp ghi ở {said} Hz, thiếu phần tiếng cao mà máy cần. Chỉnh tần số lấy mẫu của máy ghi lên 16 kHz.")


def check(frames: int, sr: int) -> None:
    """Is this a recording that can be heard: a rate that a recorder writes, and neither too short nor too long?"""
    check_rate(sr)
    if frames > MAX_SECONDS * sr:
        raise AudioError(f"Bản ghi dài {frames / sr / 60:.0f} phút; giới hạn là {MAX_SECONDS // 60} phút mỗi lần.")
    if frames < MIN_SECONDS * sr:
        raise AudioError("Bản ghi ngắn hơn 1 giây, chưa đủ để phân tích.")


def up_to_the_break(source) -> Iterator[np.ndarray]:
    """A sound file second by second, as far as it can be read: one that is damaged, or was never finished because the recorder lost its power."""
    import soundfile as sf

    with sf.SoundFile(source) as f:
        f.seekable = lambda: False   # soundfile looks for its place in the file after every read, and in a FLAC that was never finished there is none
        while True:
            try:
                piece = f.read(f.samplerate, dtype="float32", always_2d=False)
            except sf.LibsndfileError:
                return
            if not len(piece):
                return
            yield piece


def seconds_in(path: Path) -> float:
    """How long a sound file is, by its header; where that does not say, it is read through and counted. An ``AudioError`` for a rate that is none."""
    import soundfile as sf

    about = sf.info(str(path))
    check_rate(about.samplerate)
    frames = about.frames if about.frames < UNSAID else sum(map(len, up_to_the_break(str(path))))
    return frames / about.samplerate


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


def finished(data: bytes) -> bytes | None:
    """A WAV file whose recorder lost its power before it could write down how much sound it had written, with that put right; None for any other."""
    at = 12
    while data[:4] == b"RIFF" and at + 8 < len(data):
        size = int.from_bytes(data[at + 4 : at + 8], "little")
        if data[at : at + 4] == b"data":
            return None if size else data[: at + 4] + (len(data) - at - 8).to_bytes(4, "little") + data[at + 8 :]
        at += 8 + size + size % 2
    return None


def decode(sound: bytes | Path) -> tuple[np.ndarray, int]:
    """A wav / flac / ogg / mp3 file, or its bytes, as (mono float32, sample rate)."""
    import soundfile as sf

    if not (len(sound) if isinstance(sound, bytes) else sound.stat().st_size):
        raise AudioError("Tệp rỗng.")
    opened = lambda: io.BytesIO(sound) if isinstance(sound, bytes) else str(sound)  # noqa: E731
    try:
        with sf.SoundFile(opened()) as f:
            sr, frames, y = f.samplerate, f.frames, None
            check_rate(sr)
            if 0 < frames < UNSAID:
                check(frames, sr)
                with suppress(sf.LibsndfileError):
                    y = f.read(dtype="float32", always_2d=False)
        if not frames and (whole := finished(sound if isinstance(sound, bytes) else sound.read_bytes())):
            return decode(whole)
        if y is None:   # damaged or never finished: what can be heard of it, a second too many at most, so that a long one is seen to be too long
            heard = list(islice(up_to_the_break(opened()), MAX_SECONDS + 1))
            if len(heard) < 2:
                raise AudioError(UNREADABLE)
            y = np.concatenate(heard)
            check(len(y), sr)
    except (AudioError, OSError):
        raise
    except Exception as exc:  # libsndfile raises several types
        raise AudioError(UNREADABLE) from exc
    y = to_mono(np.asarray(y, dtype=np.float32))
    if not (np.abs(y) <= LOUDEST).all():   # neither is one that is no number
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
