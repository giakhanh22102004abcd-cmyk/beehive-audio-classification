"""What was found when a hive was opened, kept at the station: every phone of the yard sees it, and the morning's message
stops calling for a hive that somebody has opened already, until the day agreed for another look.

One file beside the station's notebook: ``{"Khu A/To 1": [{"t": "2026-12-27T07:40", "found": "cells", "st": "alarm", "again":
"2027-01-24", "ask": "..."}]}``. The shape of one opening is the page's own (``opening`` in web/static/book.js).
"""

from __future__ import annotations

import json
import os
import threading
from datetime import date, datetime
from pathlib import Path

from .keeper import FOUND

FILE = "so-mo-to.json"
NEED = ("alarm", "watch", "none", "ok")   # the lamps, the most urgent first, as web/static/field.js ranks them
ASKED = ("hush", *NEED)                   # what an opening answered: a hive that had fallen silent shows red too, and is more urgent (hush.py)
MOST = 200        # openings kept for one hive: years of them, even with one every week
FARTHEST = 60     # days: no finding of the page asks for another look later than in a month
_one = threading.Lock()   # two phones may write at the same moment


def whole(path: Path, text: str) -> None:
    """On the disk whole, or not at all: a power cut leaves the old file, never half of a new one."""
    part = path.with_suffix(".tam")
    try:
        with part.open("w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())   # on the disk itself before it takes the old one's place
        part.replace(path)
    finally:
        part.unlink(missing_ok=True)


def read(yard: Path) -> dict[str, list[dict]]:
    try:
        book = json.loads((Path(yard) / FILE).read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return {}
    kept = {key: [c for c in map(opening, them) if c] for key, them in book.items() if isinstance(them, list)} if isinstance(book, dict) else {}
    return {key: them for key, them in kept.items() if them}


def opening(c: object) -> dict | None:
    """One opening as a phone tells it, or None: only what the page itself writes, and no longer than it writes it."""
    if not isinstance(c, dict):
        return None
    found, lamp, score, standing = c.get("found"), c.get("st"), c.get("score"), c.get("yard")
    if not isinstance(found, str) or found not in FOUND or not isinstance(lamp, str) or lamp not in ASKED:
        return None
    number = lambda x: isinstance(x, (int, float)) and not isinstance(x, bool) and abs(x) < 1e6  # noqa: E731
    try:
        t = datetime.strptime(str(c.get("t")), "%Y-%m-%dT%H:%M")
        again = date.fromisoformat(str(c["again"])) if c.get("again") else None
    except ValueError:
        return None
    if again and not 0 <= (again - t.date()).days <= FARTHEST:
        return None
    return {"t": t.isoformat(timespec="minutes"), "found": found, "st": lamp, "score": score if number(score) else None,
            **({"way": int(c["way"]) if number(c.get("way")) else 0, "again": again.isoformat(), "ask": str(c.get("ask") or "")[:200]} if again else {}),
            **({"pick": 1} if c.get("pick") else {}),
            **({"yard": {k: standing[k] for k in NEED}} if isinstance(standing, dict) and all(number(standing.get(k)) for k in NEED) else {})}


def add(yard: Path, key: str, c: dict) -> bool:
    """Write one opening down. False where it was written before: a phone that got no answer sends it again."""
    with _one:
        book = read(yard)
        mine = book.setdefault(key, [])
        if any((x["t"], x["found"]) == (c["t"], c["found"]) for x in mine):
            return False
        mine.append(c)
        mine.sort(key=lambda x: x["t"])
        del mine[:-MOST]
        whole(Path(yard) / FILE, json.dumps(book, ensure_ascii=False, indent=1) + "\n")
        return True


def moved(yard: Path, old: str, new: str) -> None:
    """The hive's folder stands in another zone now: what was found in it goes along."""
    with _one:
        book = read(yard)
        if old in book and new not in book:
            book[new] = book.pop(old)
            whole(Path(yard) / FILE, json.dumps(book, ensure_ascii=False, indent=1) + "\n")


def due(last: dict | None, today: str) -> int | None:
    """The day agreed at the last opening has come: for how many days it has been waiting, else None."""
    if not last or not last.get("again") or last["again"] > today:
        return None
    return (date.fromisoformat(today) - date.fromisoformat(last["again"])).days


def waits(last: dict | None, lamp: str, today: str) -> bool:
    """Opened for this very lamp, and the day agreed for another look is still to come: until then nobody is sent there. A lamp
    that has turned worse since that opening is news, and calls. The same rule stands in web/static/field.js."""
    return bool(last and last.get("again", "") > today and lamp in ASKED[:3] and ASKED.index(last["st"]) <= ASKED.index(lamp))
