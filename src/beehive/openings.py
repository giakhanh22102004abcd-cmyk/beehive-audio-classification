"""What was found when a hive was opened, and what else was done to it, kept at the station: every phone of the yard sees it, and the
morning's message stops calling for a hive that somebody has opened already, until the day agreed for another look.

One file beside the station's notebook: ``{"Khu A/To 1": [{"t": "2026-12-27T07:40", "found": "cells", "st": "alarm", "again":
"2027-01-24", "ask": "..."}]}``. The shape of one opening is the page's own (``opening`` in web/static/book.js).

Two things written on a phone change what a lamp rests on, so that nobody has to go to the station's computer and move files:
a work after which the healthy sound of before is another colony's or another place's (``keeper.WORKS``, ``anew``), and an opening
that found the queen with ``well``: the recordings from an hour after it are the new healthy sound (``counted``).
"""

from __future__ import annotations

import json
import os
import threading
import time
from collections.abc import Callable
from contextlib import suppress
from datetime import date, datetime, timedelta
from pathlib import Path
from typing import TypeVar

from .keeper import FOUND, REST, WORKS

FILE = "so-mo-to.json"
NEED = ("alarm", "watch", "none", "ok")   # the lamps, the most urgent first, as web/static/keeper.js ranks them
ASKED = ("hush", *NEED)                   # what an opening answered: a hive that had fallen silent shows red too, and is more urgent (hush.py)
MOST = 200        # openings kept for one hive: years of them, even with one every week
FARTHEST = 60     # days: no finding of the page asks for another look later than in a month
SETTLED = timedelta(hours=1)   # the bees are left to calm down before the healthy sound begins
HEALTHY = 12      # recordings of it: ``mark_hours`` of the model's card
TRIES, PAUSE = 10, 0.1   # a second in all for a file that another program holds
_one = threading.Lock()   # two phones may write at the same moment
T = TypeVar("T")


def patiently(do: Callable[[], T]) -> T:
    """On Windows a virus scanner, a backup or the station's own page may hold a file for a moment, and whoever wants it then is refused: that is waited for, and then told."""
    for left in range(TRIES, 0, -1):
        try:
            return do()
        except PermissionError:
            if left == 1:
                raise
            time.sleep(PAUSE)
    raise AssertionError


def text_of(path: Path) -> str | None:
    """A file of the yard; None only where there is none. One that cannot be read raises ``OSError``: it must not pass for one that was never written."""
    try:
        return patiently(lambda: path.read_text(encoding="utf-8"))
    except FileNotFoundError:
        return None


def whole(path: Path, text: str) -> None:
    """On the disk whole, or not at all: a power cut leaves the old file, never half of a new one."""
    part = path.with_suffix(".tam")
    try:
        with part.open("w", encoding="utf-8") as f:
            f.write(text)
            f.flush()
            os.fsync(f.fileno())   # on the disk itself before it takes the old one's place
        patiently(lambda: part.replace(path))
    finally:
        with suppress(OSError):   # what went wrong above is what counts
            part.unlink(missing_ok=True)


def read(yard: Path, aside: bool = False) -> dict[str, list[dict]]:
    """Every opening of the yard. ``aside``, for whoever is about to write the file anew: one that is spoiled is put aside under another name, not written over."""
    path = Path(yard) / FILE
    try:
        book = json.loads(text_of(path) or "{}")
        if not isinstance(book, dict):
            raise ValueError(f"{FILE} holds no openings")
    except ValueError:
        if aside:
            path.replace(path.with_name(f"{path.stem}.hong-{datetime.now():%Y%m%d-%H%M%S}.json"))
        return {}
    kept = {key: [c for c in map(opening, them) if c] for key, them in book.items() if isinstance(them, list)}
    return {key: them for key, them in kept.items() if them}


def opening(c: object) -> dict | None:
    """One opening as a phone tells it, or None: only what the page itself writes, and no longer than it writes it."""
    if not isinstance(c, dict):
        return None
    found, lamp, score, standing = c.get("found"), c.get("st"), c.get("score"), c.get("yard")
    if not isinstance(found, str) or found not in FOUND | WORKS or not isinstance(lamp, str) or lamp not in ASKED:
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
            **({"well": 1} if c.get("well") and found == "queen" else {}),
            **({"yard": {k: standing[k] for k in NEED}} if isinstance(standing, dict) and all(number(standing.get(k)) for k in NEED) else {})}


def add(yard: Path, key: str, c: dict) -> bool:
    """Write one opening down. False where it was written before: a phone that got no answer sends it again."""
    with _one:
        book = read(yard, aside=True)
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
        book = read(yard, aside=True)
        if old in book and new not in book:
            book[new] = book.pop(old)
            whole(Path(yard) / FILE, json.dumps(book, ensure_ascii=False, indent=1) + "\n")


def agreed(them: list[dict]) -> dict | None:
    """The entry whose day counts: the last look into the hive, or a later work that asks for one. Taking honey puts off no appointment."""
    return next((c for c in reversed(them) if c["found"] in FOUND or c.get("again")), None)


def resting(them: list[dict], now: datetime) -> tuple[str, datetime, datetime] | None:
    """The hive was disturbed within the last ``REST`` hours, by a work that leaves its healthy sound as it is: which, when, and until when the lamp rests."""
    last = next((c for c in reversed(them) if c["found"] in WORKS and not WORKS[c["found"]].anew and not WORKS[c["found"]].days), None)
    if last is None:
        return None
    since = datetime.fromisoformat(last["t"])
    until = since + timedelta(hours=REST)
    return (last["found"], since, until) if now < until else None


def renewed(them: list[dict]) -> tuple[str, str]:
    """Since when a hive's recordings count for its lamp, and the opening with which its healthy sound was begun on the phone: moments as the
    notebook writes them, or ''. The bees have an hour to calm down after that opening."""
    anew = max((c["t"] for c in them if c["found"] in WORKS and WORKS[c["found"]].anew), default="")
    well = max((c["t"] for c in them if c.get("well")), default="")
    if not well or well < anew:
        return anew, ""
    return (datetime.fromisoformat(well) + SETTLED).isoformat(timespec="minutes"), well


def counted(entries: list[dict], them: list[dict], hours: int = HEALTHY) -> list[dict]:
    """The recordings of a hive with the healthy ones marked as they count now. What a keeper has put into the folder ``khoe`` since then comes
    first; else the first ``hours`` recordings with bees in them, from an hour after the opening that found the queen; else none, until
    there are some. ``box`` keeps where a file lies whose mark is not that of its folder."""
    since, well = renewed(them)
    if not since:
        return entries
    here = {id(e) for e in entries if e["mark"] and e["t"] >= since}
    if not here and well:
        after = sorted((e for e in entries if e["t"] >= since and e.get("score_raw") is not None), key=lambda e: e["t"])
        here = {id(e) for e in after[:hours]}
    return [e if bool(e["mark"]) == (id(e) in here) else {**e, "mark": id(e) in here, "box": bool(e["mark"])} for e in entries]


def due(last: dict | None, today: str) -> int | None:
    """The day agreed at the last opening has come: for how many days it has been waiting, else None."""
    if not last or not last.get("again") or last["again"] > today:
        return None
    return (date.fromisoformat(today) - date.fromisoformat(last["again"])).days


def waits(last: dict | None, lamp: str, today: str) -> bool:
    """Opened for this very lamp, and the day agreed for another look is still to come: until then nobody is sent there. A lamp
    that has turned worse since that opening is news, and calls. After a new queen, a move or another such work nothing but silence calls
    before that day. The same rule stands in web/static/rows.js."""
    if not last or last.get("again", "") <= today:
        return False
    return lamp != "hush" if last["found"] in WORKS else lamp in ASKED[:3] and ASKED.index(last["st"]) <= ASKED.index(lamp)
