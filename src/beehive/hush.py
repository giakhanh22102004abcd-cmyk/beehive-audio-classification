"""A hive that has fallen silent: how loud the hum is, against the hive's own healthy days.

When the bees leave their box or die, the recorder goes on recording, and the model, which has only learned trouble with the queen, may say
anything of what it then hears. How loud the band of the hum is needs no learning: the power of many sources that do not keep step grows
with their number, so ``SOFTER`` = 10 dB less is a tenth of the power.

Measured in round 30 (scripts/experiments/round30_silent_hive.py): seven colonies in two countries, 76 days of recordings, all with bees in
the box, never came nearer to that line than 4 dB. How surely an empty box is caught has not been measured: there is no such recording.
A recorder that sets its own volume hides the sign.

The page follows the same rule (``loudness`` and ``hushed`` in web/static/engine.js); tests/test_hush.py holds both to it.
"""

from __future__ import annotations

from datetime import datetime
from statistics import median
from typing import TYPE_CHECKING

if TYPE_CHECKING:
    import numpy as np   # the page is built without it (web/build_page.py reads only RULE)

HUM = slice(2, 15)   # of the 64 Mel bands those with their centre between 150 and 600 Hz: the wing beat and its second harmonic
FLOOR = -100.0       # dB: a window without any signal, a dead microphone
SOFTER = 10.0        # dB under the healthy sound: a tenth of the power
IN_A_ROW = 3         # recordings
OF_HEALTHY = 3       # healthy recordings, before their loudness counts as known
RULE = {"db": SOFTER, "in_a_row": IN_A_ROW, "healthy": OF_HEALTHY}   # as the page is given it (web/build_page.py)


def loudness(x: np.ndarray | None, silent: np.ndarray) -> float:
    """Loudness of one recording in dB: of every window its level plus the mean of the hum's bands, then the median, so that a car or a
    bird does not count. ``x`` holds the 322 numbers of the windows that are not ``silent``."""
    import numpy as np

    out = np.full(len(silent), FLOOR)
    if x is not None and not silent.all():
        out[~silent] = x[:, -1].astype(float) + x[:, HUM].astype(float).mean(axis=1)
    return round(float(np.median(out)), 2)


def hushed(entries: list[dict]) -> dict | None:
    """Has the hive fallen silent? Its last recordings, ``IN_A_ROW`` of them or more, all lie ``SOFTER`` dB or more below its healthy
    sound: since when, how many they are, by how many dB. None for every other hive, for one with too few healthy recordings, and for a
    notebook that does not say how loud they were (``loud``). A healthy recording taken since then ends it."""
    rows = []
    for e in entries:
        try:
            rows.append((datetime.fromisoformat(e["t"]).replace(tzinfo=None), float(e["loud"]), bool(e.get("mark"))))
        except (KeyError, TypeError, ValueError):
            continue
    rows.sort(key=lambda r: r[0])
    healthy = [v for _, v, m in rows if m]
    if len(healthy) < OF_HEALTHY:
        return None
    own, run = median(healthy), []
    for t, v, m in reversed(rows):
        if m or v > own - SOFTER:
            break
        run.append((t, v))
    if len(run) < IN_A_ROW:
        return None
    return {"since": run[-1][0].isoformat(timespec="minutes"), "recordings": len(run), "softer": round(own - median(v for _, v in run), 1)}
