"""The shipped model with numpy alone: what the station and the web server hear with.

It was trained with torch, scikit-learn and LightGBM, several gigabytes of libraries that a small computer at a yard does not
need. Here are the same steps from the sound to the answer:

``acoustic``   the 322 numbers of ``features.Acoustic``; ``log_mel`` and ``picture`` the drawing of a recording;
``analyzer``   the shipped trees and coefficients, read from the very file the page uses (``scripts/09_web_model.py`` writes it and
               refits nothing), behind ``inference.HiveAnalyzer``: verdicts, reasons and texts are not written twice.

``tests/test_light.py`` holds both ways to the same answer.
"""

from __future__ import annotations

import base64
import json
import struct
import zlib
from functools import lru_cache, partial
from pathlib import Path

import numpy as np

from .config import F_MAX, F_MIN, HOP_LENGTH, N_FFT, N_MELS, ROOT, SAMPLE_RATE, TOP_DB
from .features import MOD_EDGES, N_MFCC, REGIONS, acoustic_names
from .inference import BUNDLE_DIR, HiveAnalyzer

MODEL = ROOT / "web" / "static" / "model" / "nghe-to.bin"

EPS = 1e-10
BATCH = 24   # two minutes at a time: 25 MB of memory, however long the recording


@lru_cache(maxsize=1)
def _freqs() -> np.ndarray:
    return np.fft.rfftfreq(N_FFT, 1.0 / SAMPLE_RATE)


@lru_cache(maxsize=1)
def _mel() -> np.ndarray:
    """(bins, mels) triangles of equal area on the Slaney scale, as ``torchaudio`` draws them."""
    to_mel = lambda f: f * 3 / 200 if f < 1000 else 15 + np.log(f / 1000) * 27 / np.log(6.4)
    m = np.linspace(to_mel(F_MIN), to_mel(F_MAX), N_MELS + 2)
    hz = np.where(m < 15, m * 200 / 3, 1000 * np.exp((m - 15) * np.log(6.4) / 27))
    slope = hz[None, :] - _freqs()[:, None]
    step = np.diff(hz)
    return np.clip(np.minimum(-slope[:, :-2] / step[:-1], slope[:, 2:] / step[1:]), 0, None) * 2 / (hz[2:] - hz[:-2])


@lru_cache(maxsize=1)
def _dct() -> np.ndarray:
    """(mels, coefficients) of the orthonormal cosine transform."""
    k = np.sqrt(2 / N_MELS) * np.cos(np.pi / N_MELS * (np.arange(N_MELS)[:, None] + 0.5) * np.arange(N_MFCC))
    k[:, 0] /= np.sqrt(2)
    return k


@lru_cache(maxsize=4)
def _hann(n: int) -> np.ndarray:
    return 0.5 - 0.5 * np.cos(2 * np.pi * np.arange(n) / n)


def spectrum(waves: np.ndarray) -> np.ndarray:
    """(windows, frames, bins) power of every 20 ms."""
    y = np.pad(np.asarray(waves, np.float64), ((0, 0), (N_FFT // 2, N_FFT // 2)), mode="reflect")
    frames = np.lib.stride_tricks.sliding_window_view(y, N_FFT, axis=1)[:, ::HOP_LENGTH]
    z = np.fft.rfft(frames * _hann(N_FFT), axis=2)
    return z.real**2 + z.imag**2


def log_mel(waves: np.ndarray) -> np.ndarray:
    """(windows, 64, frames) dB below the loudest spot of each window, not less than -80: what the picture shows."""
    out = []
    for i in range(0, len(waves), BATCH):
        db = 10 * np.log10(np.maximum(spectrum(waves[i : i + BATCH]) @ _mel(), EPS)).transpose(0, 2, 1)
        out.append(np.maximum(db - db.max(axis=(1, 2), keepdims=True), -TOP_DB).astype(np.float32))
    return np.concatenate(out)


def picture(waves: np.ndarray, colours: np.ndarray, width: int = 1200) -> str:
    """The drawing of a whole recording as an image address: time across, the 64 bands upward, 80 dB from dark to bright."""
    db = np.concatenate(list(log_mel(waves)), axis=1)[::-1]
    if db.shape[1] > width:
        cuts = np.arange(width) * db.shape[1] // width
        db = np.add.reduceat(db, cuts, axis=1) / np.diff(np.append(cuts, db.shape[1]))
    rgb = colours[np.clip((db + TOP_DB) / TOP_DB * 255, 0, 255).astype(np.uint8)]
    lines = np.hstack([np.zeros((len(rgb), 1), np.uint8), rgb.reshape(len(rgb), -1)]).tobytes()
    part = lambda kind, data: struct.pack(">I", len(data)) + kind + data + struct.pack(">I", zlib.crc32(kind + data))
    png = (b"\x89PNG\r\n\x1a\n" + part(b"IHDR", struct.pack(">IIBBBBB", rgb.shape[1], len(rgb), 8, 2, 0, 0, 0))
           + part(b"IDAT", zlib.compress(lines)) + part(b"IEND", b""))
    return "data:image/png;base64," + base64.b64encode(png).decode("ascii")


def _read(wave: np.ndarray) -> np.ndarray:
    spec = spectrum(wave)
    db = 10 * np.log10(np.maximum(spec @ _mel(), EPS))                          # (windows, frames, mels)
    level = db.mean(axis=(1, 2))
    shape = db - db.mean(axis=2, keepdims=True)
    mfcc = (db - level[:, None, None]) @ _dct()

    freqs = _freqs()
    region = spec @ np.stack([(freqs >= lo) & (freqs < hi) for lo, hi in REGIONS], axis=1).astype(float)   # (windows, frames, regions)
    env = np.log(np.maximum(region, EPS))
    env -= env.mean(axis=1, keepdims=True)
    n = env.shape[1]
    slow = np.abs(np.fft.rfft(env * _hann(n)[:, None], axis=1)) ** 2
    beat = np.fft.rfftfreq(n, HOP_LENGTH / SAMPLE_RATE)
    mod = np.stack([np.log(np.maximum(slow[:, (beat >= a) & (beat < b)].mean(axis=1), EPS)) for a, b in zip(MOD_EDGES[:-1], MOD_EDGES[1:])], axis=2)
    ratio = np.log(np.maximum(region.sum(axis=1) / np.maximum(region.sum(axis=(1, 2)), EPS)[:, None], 1e-8))

    inside, hum = (freqs >= F_MIN) & (freqs <= F_MAX), (freqs >= 100) & (freqs <= 600)
    avg = spec.mean(axis=1) * inside
    p = avg / np.maximum(avg.sum(axis=1, keepdims=True), EPS)
    centre = (p * freqs).sum(axis=1)
    spread = np.sqrt(np.maximum((p * (freqs - centre[:, None]) ** 2).sum(axis=1), EPS))
    z = (freqs - centre[:, None]) / spread[:, None]
    band = avg[:, inside]
    flat = np.exp(np.log(np.maximum(band, EPS)).mean(axis=1)) / np.maximum(band.mean(axis=1), EPS)
    upto = np.cumsum(p, axis=1)
    roll = [freqs[np.minimum((upto < q).sum(axis=1), len(freqs) - 1)] for q in (0.85, 0.95)]
    low = avg[:, hum]
    sharp = 10 * np.log10(np.maximum(low.max(axis=1) / np.maximum(low.mean(axis=1), EPS), EPS))
    wave = np.asarray(wave, np.float64)
    rms = np.sqrt(np.maximum((wave**2).mean(axis=1), EPS))
    crest = 20 * np.log10(np.maximum(np.abs(wave).max(axis=1) / rms, EPS))
    zcr = (wave[:, 1:] * wave[:, :-1] < 0).mean(axis=1)
    q10, q50, q90 = np.quantile(10 * np.log10(np.maximum(spec.sum(axis=2), EPS)), [0.1, 0.5, 0.9], axis=1)
    rest = np.stack([centre, spread, (p * z**3).sum(axis=1), (p * z**4).sum(axis=1), flat, *roll, freqs[hum][low.argmax(axis=1)], sharp, crest, zcr,
                     q10 - q50, q50 - level, q90 - q50, q90 - q10, level], axis=1)
    cepstrum = mfcc.mean(axis=1)
    cepstrum[:, 0] = np.nan   # zero by construction: torch leaves rounding noise there (rule 44), the model then takes its usual value
    return np.concatenate([shape.mean(axis=1), shape.std(axis=1, ddof=1), np.abs(np.diff(db, axis=1)).mean(axis=1),
                           cepstrum, mfcc.std(axis=1, ddof=1), np.abs(np.diff(mfcc, axis=1)).mean(axis=1),
                           mod.reshape(len(wave), -1), ratio, rest], axis=1)


def acoustic(waves: np.ndarray) -> np.ndarray:
    """(windows, 322) features of float waveforms (windows, samples) at 8 kHz, in the order of ``features.acoustic_names``."""
    out = np.empty((len(waves), len(acoustic_names())), np.float32)
    for i in range(0, len(waves), BATCH):
        out[i : i + BATCH] = _read(waves[i : i + BATCH])
    return out


# ---------------------------------------------------------------- the shipped model
class Trees:
    """Many trees in flat arrays: node -> the column it asks, its line, and where to go on; a leaf is written as -(leaf + 1)."""

    def __init__(self, root: np.ndarray, column: np.ndarray, line: np.ndarray, left: np.ndarray, right: np.ndarray):
        self.root, self.column, self.line, self.left, self.right = root, column.astype(np.intp), line, left, right

    def leaves(self, z: np.ndarray) -> np.ndarray:
        """(rows, trees): the leaf in which each row ends."""
        n, trees = len(z), len(self.root)
        node, row = np.tile(self.root, n), np.repeat(np.arange(n), trees)
        out, place = np.empty(n * trees, np.int32), np.arange(n * trees)
        while len(node):
            node = np.where(z[row, self.column[node]] <= self.line[node], self.left[node], self.right[node])
            end = node < 0
            out[place[end]] = -node[end] - 1
            node, row, place = node[~end], row[~end], place[~end]
        return out.reshape(n, trees)


class Steps:
    """Stands where a scikit-learn pipeline stood: fill the gaps, scale, answer. ``explain`` asks for the halves one by one."""

    def __init__(self, median: np.ndarray, mean: np.ndarray, scale: np.ndarray, answer):
        self.median, self.mean, self.scale, self.answer = median, mean, scale, answer

    def transform(self, x: np.ndarray) -> np.ndarray:
        x = np.asarray(x, np.float32)
        return ((np.where(np.isnan(x), self.median, x) - self.mean) / self.scale).astype(np.float32)

    def predict_proba(self, x: np.ndarray) -> np.ndarray:
        return self.answer(self.transform(x))

    def __getitem__(self, part) -> "Steps | Last":
        return self if isinstance(part, slice) else Last(self.answer)


class Last:
    def __init__(self, answer):
        self.predict_proba = answer


def _open(path: Path) -> tuple[dict, dict[str, np.ndarray]]:
    raw = path.read_bytes()
    if raw[:4] != b"NGTO":
        raise ValueError(f"{path} is not a model of this project")
    size = struct.unpack("<I", raw[4:8])[0]
    head = json.loads(raw[8 : 8 + size])
    kinds = {"f8": "<f8", "f4": "<f4", "i4": "<i4", "u2": "<u2", "i2": "<i2", "u1": "<u1"}
    return head, {name: np.frombuffer(raw, kinds[kind], length, 8 + size + at) for name, (kind, at, length) in head["arrays"].items()}


def _state(a: dict[str, np.ndarray]) -> Steps:
    """The queen's state of a minute: a linear model and a forest, one vote each."""
    trees, starts = np.arange(len(a["node_start"])), a["node_start"].astype(np.int32)
    of = np.repeat(trees, np.diff(np.append(starts, len(a["feature"]))))       # the tree each node belongs to
    turn = lambda c: np.where(c >= 0, c + starts[of], c.astype(np.int32) - a["leaf_start"][of])
    forest = Trees(starts, a["feature"], a["threshold"], turn(a["left"]), turn(a["right"]))
    two = a["leaf"].reshape(-1, 2) / 65535
    leaf, coef = np.column_stack([1 - two.sum(axis=1), two]), a["coef"].reshape(3, -1)

    def answer(z: np.ndarray) -> np.ndarray:
        line = z.astype(np.float64) @ coef.T + a["intercept"]
        line = np.exp(line - line.max(axis=1, keepdims=True))
        grown = np.concatenate([leaf[forest.leaves(z[i : i + 256])].mean(axis=1) for i in range(0, len(z), 256)])
        return (line / line.sum(axis=1, keepdims=True) + grown) / 2

    return Steps(a["median"], a["mean"], a["scale"], answer)


def _bee(a: dict[str, np.ndarray]) -> Steps:
    """Whether a window holds the sound of bees: boosted trees."""
    whole = lambda name: a[f"bee_{name}"].astype(np.int32)
    trees = Trees(whole("root"), whole("feature"), a["bee_threshold"], whole("left"), whole("right"))

    def answer(z: np.ndarray) -> np.ndarray:
        p = 1 / (1 + np.exp(-a["bee_value"][trees.leaves(z)].sum(axis=1)))
        return np.column_stack([1 - p, p])

    return Steps(a["bee_median"], a["bee_mean"], a["bee_scale"], answer)


def analyzer(path: Path = MODEL) -> HiveAnalyzer:
    """The shipped model, ready to hear; ``HiveAnalyzer.load`` gives the same one with the libraries it was trained with."""
    head, arrays = _open(Path(path))
    card = json.loads((BUNDLE_DIR / "card.json").read_text(encoding="utf-8"))
    if (head["model"], head["version"]) != (card["public"]["name"], card["public"]["version"]):
        raise ValueError(f"{path} holds {head['model']} {head['version']}, the card speaks of {card['public']['version']}: run python scripts/09_web_model.py")
    return HiveAnalyzer(card=card, gbm={"state": _state(arrays), "bee": _bee(arrays), "unit": "clip", "family": "motion"},
                        hears=acoustic, draws=partial(picture, colours=arrays["magma"].reshape(-1, 3)))
