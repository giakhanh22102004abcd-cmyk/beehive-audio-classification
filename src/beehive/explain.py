"""Why the lamp changed: which band of the sound, and which five seconds, moved the answer.

What is explained is the shipped model's own answer, ``score_raw`` = logit of a recording's alarm
probability. No second model is fitted and nothing is guessed: the same model answers again with part of
the sound taken away, and the change is the reason.

``parts``    Which band? The 522 features fall into seven groups: the six frequency regions of
             ``features.REGIONS``, and those that read the whole spectrum at once. For each of the 128 choices of
             groups the model answers with those groups as heard and the others at the average training minute. The
             share of a group is what it adds, averaged over every order in which the groups can join (Shapley's
             rule). The seven shares add up to ``score_raw - base`` exactly, so the mark of the hive and the 24-hour
             mean split the day's score in the same way, exactly.
``squares``  Where in the minute? The answer of a minute, minus its answer when one band of one five-second window
             is left out (that band's features are then made from the other windows).

A reason says what the model leaned on. It is not proof that the queen is gone: false alarms lean on the
same band (``reports/why.json``). ``web/static/engine.js`` holds the browser's copy; ``scripts/10_why.py``
measures how far these reasons can be trusted.
"""

from __future__ import annotations

from math import factorial

import numpy as np

from .config import F_MAX, F_MIN, N_MELS
from .features import REGIONS, acoustic_names, clip_columns

WHOLE = len(REGIONS)            # the group that belongs to no single band
N_GROUPS = WHOLE + 1
# How a keeper would name the band: short, and with something he can compare it with.
BANDS_VI = (
    ("50–150 Hz", "rất trầm"), ("150–300 Hz", "trầm, cỡ tiếng đập cánh"), ("300–600 Hz", "cao vừa, cỡ giọng hát nữ"),
    ("600–1.200 Hz", "hơi cao"), ("1.200–2.400 Hz", "cao"), ("2.400–4.000 Hz", "rất cao, tiếng xì"), ("cả dải tiếng", "hình dạng chung của tiếng"),
)


def mel_centres() -> np.ndarray:
    """Centre frequency (Hz) of every Mel band, on the Slaney scale the features use."""
    to_mel = lambda f: f * 3 / 200 if f < 1000 else 15 + np.log(f / 1000) * 27 / np.log(6.4)  # noqa: E731
    mel = np.linspace(to_mel(F_MIN), to_mel(F_MAX), N_MELS + 2)[1:-1]
    return np.where(mel < 15, mel * 200 / 3, 1000 * np.exp((mel - 15) * np.log(6.4) / 27))


def groups(family: str = "motion") -> np.ndarray:
    """The group (0 to 6) of every column the model reads."""
    names, centre, low = acoustic_names(), mel_centres(), [lo for lo, _ in REGIONS]
    of = np.full(len(names), WHOLE)
    for i, name in enumerate(names):
        if name.startswith(("band_mean_", "band_std_", "band_flux_")):
            of[i] = np.searchsorted(low, centre[int(name.rsplit("_", 1)[1])], side="right") - 1
        elif name.startswith("mod_"):
            of[i] = low.index(int(name.split("_")[1]))
    return of[clip_columns(family) % len(names)]


def _log_odds(p: np.ndarray) -> np.ndarray:
    p = np.clip(p, 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p))


def _alarm(model, z: np.ndarray) -> np.ndarray:
    return 1.0 - model[-1].predict_proba(z.astype(np.float32))[:, 0]


def coalitions(model, clips: np.ndarray, group: np.ndarray) -> np.ndarray:
    """(128, clips) alarm probability with only the groups of coalition k as heard; bit g of k is group g."""
    z = model[:-1].transform(clips).astype(np.float32)
    keep = ((np.arange(2**N_GROUPS)[:, None] >> np.arange(N_GROUPS)) & 1).astype(np.float32)[:, group]
    step = max(1, 20_000 // len(z))   # many coalitions in one call: a forest is slow to start, not to answer
    parts = [_alarm(model, (keep[i : i + step, None, :] * z).reshape(-1, z.shape[1])) for i in range(0, len(keep), step)]
    return np.concatenate(parts).reshape(len(keep), len(z))


def shares(answers: np.ndarray) -> np.ndarray:
    """(coalitions, recordings) answers on the log-odds scale -> (recordings, groups) shares."""
    out = np.zeros((answers.shape[1], N_GROUPS))
    weight = [factorial(n) * factorial(N_GROUPS - n - 1) / factorial(N_GROUPS) for n in range(N_GROUPS)]
    for g in range(N_GROUPS):
        for k in range(2**N_GROUPS):
            if not (k >> g) & 1:
                out[:, g] += weight[k.bit_count()] * (answers[k | (1 << g)] - answers[k])
    return out


def _clip(x: np.ndarray) -> np.ndarray:
    return np.concatenate([x.mean(axis=0), x.std(axis=0)])


def why(model, x: np.ndarray, bee: np.ndarray, cuts: list[int], family: str = "motion") -> dict | None:
    """The reason of one recording. ``x`` (windows, 322) are the features of the windows that are not
    silent, ``bee`` says which of them hold bee sound, ``cuts`` where its minutes begin and end.

    ``base``    the answer to the average training minute; ``parts`` the seven shares: base + sum = score_raw
    ``squares`` per window its seven squares, in the order of ``parts``"""
    bee, minutes = np.asarray(bee, bool), list(zip(cuts[:-1], cuts[1:]))
    if not bee.any():
        return None
    x, columns, group = np.asarray(x, np.float64), clip_columns(family), groups(family)
    clips = np.stack([_clip(x[lo:hi])[columns] for lo, hi in minutes]).astype(np.float32)
    heard = np.array([bee[lo:hi].sum() for lo, hi in minutes], float)   # a recording is the mean over its windows with bee sound
    answers = _log_odds(coalitions(model, clips, group) @ heard / heard.sum())
    squares = np.zeros((len(x), N_GROUPS))
    for (lo, hi), clip in zip(minutes, clips):
        if hi - lo < 2:
            continue
        without = np.stack([_clip(np.delete(x[lo:hi], i, axis=0))[columns] for i in range(hi - lo)])
        rows = np.where(np.arange(N_GROUPS)[:, None] == group, without[:, None, :], clip)     # (windows, groups, columns)
        z = model[:-1].transform(np.vstack([clip[None], rows.reshape(-1, len(columns))]).astype(np.float32))
        p = _log_odds(_alarm(model, z))
        squares[lo:hi] = p[0] - p[1:].reshape(hi - lo, N_GROUPS)
    return {"base": round(float(answers[0]), 4), "parts": [round(float(v), 4) for v in shares(answers[:, None])[0]],
            "squares": [[round(float(v), 3) for v in row] for row in squares]}


def of_day(day: list[list[float]], marks: list[list[float]]) -> list[float]:
    """The shares of a day's score: their mean over the day minus their mean over the hive's mark."""
    return [round(float(v), 4) for v in np.mean(day, axis=0) - np.mean(marks, axis=0)]


def leading(parts: list[float]) -> int | None:
    """The group that raised the score most, or None when none raised it."""
    top = int(np.argmax(parts))
    return top if parts[top] > 0 else None


def sentence(parts: list[float]) -> str:
    """One line a keeper can read: the band that moved most away from the healthy sound (as ``reasons().line`` in web/static/why.js)."""
    top = leading(parts)
    if top is None:
        return ""
    where, like = BANDS_VI[top]
    return f"Vì sao: {like if top == WHOLE else f'tiếng ở dải {where} ({like})'} khác lúc khỏe nhiều nhất."
