"""A yard that sends its own reminders: one small computer hears every hive and writes to the keeper's phone.

A recorder, a phone or a memory card puts its files in one folder per hive, and the hives of one part of the
yard in one folder per zone (a yard without zones leaves that level out):

    trai/Khu A/To 1/khoe/20261216_090000.wav      made while the hive was known to be in order: its mark
    trai/Khu A/To 1/20261226_060000.wav           every recording after that

``Station.scan`` reads what is new, scores it with the shipped model, keeps the hive's notebook in
``trai/so-tram.json`` and returns the messages it sent. Of a recorder that never stops, and writes hours into one file, it
hears the first five minutes of every hour, about as much as the measurements had. The page reads a memory card by the same
rules (web/static/card.js). The verdict of a hive is ``inference.monitor``:
the same daily mean, mark and two lines that the published numbers measure. Only these are added here, and
all of them are about messages, not about the model:

* a lamp must stay the same colour for ``STEADY`` recordings in a row before anybody is told, so a score that
  wavers about a line does not ring the phone every hour;
* a day with fewer recordings than the rules ask for lights no lamp;
* a hive that sends nothing is reported too: a flat battery must not look like a calm hive. So is one whose recorder goes on while
  the hum of its bees is gone (hush.py): they may have left the box. So is a microphone that gives
  no sound, a recorder that has stopped, a clock that runs ahead, a disk that is nearly full, a folder that is gone.

A message says four things in the keeper's words (``keeper``): which hive in which zone, what is suspected, why, what
to do now; then the recording and the seconds to listen to. With the page of the yard open (``--web``) it carries a
link to that hive. The band of sound behind the reason (``explain``) stays in the notebook, for those who check. More than
three hives with the same news at once make one message. Where the keeper has asked for it, ten seconds to hear follow the
words: the hive when it was well, then the place the lamp rests on.

A message that cannot be sent (no network) stays in the notebook and goes out with the next scan. A station that has no
power or no network cannot say so itself, so it leaves word beforehand (``still_here``): silence must never look like a calm yard.

The station is left alone for months. ``Station.turn`` is a scan that nothing can stop: what goes wrong is told, and the
next pass begins as if nothing had happened. A pass costs what is new in it, not what was heard in the years before.
"""

from __future__ import annotations

import errno
import io
import json
import os
import platform
import re
import shutil
import traceback
import urllib.error
from collections.abc import Callable, Iterable
from contextlib import suppress
from datetime import date, datetime, time, timedelta, timezone
from functools import lru_cache, partial
from pathlib import Path
from urllib.parse import quote
from zlib import crc32

import numpy as np

from . import keeper, openings
from .audio import MAX_SECONDS, UNREADABLE, AudioError, check_rate, decode, resample, seconds_in
from .config import WINDOW_SECONDS
from .explain import leading, sentence
from .hush import hushed
from .inference import RULES, monitor

BOOK = "so-tram.json"
SPARE = "so-tram.du-phong.json"   # the first notebook of the day, for the morning on which the other one cannot be read
RECORDER = "so-ghi*.json"         # what each recorder says of its microphones every hour (micro.py)
MARK_FOLDER = "khoe"
SOUNDS = (".wav", ".flac", ".ogg", ".mp3")
CLIP_RATE = 16_000   # of the sound that follows a message: all that a hive says lies below half of it
STEADY = 3          # recordings in a row with one colour before the keeper is told
QUIET_HOURS = 36    # no recording for this long: look at the recorder
COPYING = 20        # seconds: a file this fresh may still be on its way from the card
DETAIL = 45         # days of a hive that its lamp is worked out from and the page is given; the notebook itself keeps every recording
ASKED = 3           # days: a healthy sound no older than this is asked about once, whether it was recorded in quiet: the keeper still remembers
TOGETHER = 3        # more hives than this with the same news in one pass make one message
STANDS = 3          # passes in a row that must fail, or without a hive's folder, before the keeper is told
MISSED = 2          # recordings in a row that a microphone must miss before the keeper is told
RECORDER_LATE = 3   # hours without a word from a recorder that writes every hour: it has stopped
ROOM, ROOM_SOON = 3, 10   # days of recording that the disk still holds: told at once, told in the morning
NEVER = (400, 410, 413, 422, 423)   # refusals that no second try will change: a message that is wrong or too long; in Zalo's own numbers a phone that is gone or has blocked the bot, and a word it does not let through
SILENT, SIGN = 12, 1      # hours without a sign from the station after which the phone tells of it by itself; hours between two signs
MORNING, EVENING = (6, 15), 21   # that word may wait for the morning: nobody mends a station at night
AHEAD = 24          # hours: a recording from further in the future than this comes from a clock that is wrong
PROGRESS = 200      # recordings after which a long first pass writes down what it has heard
LONGEST = 25        # hives named one by one in a message; a phone shows no more
PIECE, LEAST, HOUR = 300, 60, 3600   # seconds: of a file too long to be heard whole, five minutes of every hour; its last piece at least one
ENOUGH = 128        # kbit/s: a file pressed harder may change the lamp by itself (reports/tables/round19_compressed_files.csv)
LAMP = {"queenright": "ok", "watch": "watch", "alarm": "alarm"}
RANK = {"ok": 0, "none": 0, "watch": 1, "alarm": 2, "hush": 3}   # hush: the lamp is red as well, for another reason
STAMP = re.compile(r"(20\d\d)[-_.]?(\d\d)[-_.]?(\d\d)[ T_-]*(\d\d)[-_:.h]?(\d\d)")
CLOCK = re.compile(rb"Recorded at [\d:]+ [\d/]+ \(UTC(?:([+-])(\d{1,2})(?::?(\d{2}))?)?\)")   # what an AudioMoth writes into its files


def clock_of(path: Path) -> timezone | None:
    """The clock a recorder was set to, where its file says so: an AudioMoth keeps Greenwich time unless told otherwise."""
    if path.suffix.lower() != ".wav":
        return None
    with path.open("rb") as f:
        m = CLOCK.search(f.read(1024))
    if not m:
        return None
    sign, hours, minutes = m.groups()
    return timezone((-1 if sign == b"-" else 1) * timedelta(hours=int(hours or 0), minutes=int(minutes or 0)))


def recorded_at(path: Path) -> datetime:
    """When a recording was made: from its name (20261226_060000, 2026-12-26 06h00, ...), else from the file's own date.
    In the time of this computer, whatever clock the recorder kept."""
    m = STAMP.search(path.stem)
    if m:
        try:
            year, month, day, hour, minute = map(int, m.groups())
            t, clock = datetime(year, month, day, hour, minute), clock_of(path)
            return t if clock is None else t.replace(tzinfo=clock).astimezone().replace(tzinfo=None)
        except ValueError:
            pass
    return datetime.fromtimestamp(path.stat().st_mtime).replace(second=0, microsecond=0)


def length_of(path: Path) -> float:
    """Seconds of sound in a file, without opening it all; 0 when it cannot be read, which ``decode`` then puts into words."""
    try:
        return seconds_in(path)
    except Exception:  # libsndfile raises several types
        return 0.0


def piece_of(path: Path, start: int) -> tuple:
    """Five minutes of a long file, from ``start`` seconds on: samples and rate."""
    import soundfile as sf

    try:
        rate = sf.info(str(path)).samplerate
        check_rate(rate)
        y, _ = sf.read(str(path), start=start * rate, frames=PIECE * rate, dtype="float32", always_2d=True)
    except AudioError:
        raise
    except Exception as exc:
        raise AudioError(UNREADABLE) from exc
    if not len(y):
        raise AudioError("Tệp không dài tới giây đó.")
    return y.mean(axis=1), int(rate)


def clip(places: list[tuple[Path, float]], alike: bool = True) -> bytes | None:
    """Five seconds from each place, a pause between them, as one small MP3; None when a file is gone. All are made equally
    loud, so that the ear compares the manner of the sound and not how near the microphone lay (as web/static/why.js does);
    without ``alike`` all are raised as much as the first, so that it hears how little is left."""
    import soundfile as sf

    parts: list[np.ndarray] = []
    gain = None
    try:
        for path, start in places:
            rate = sf.info(str(path)).samplerate
            y = sf.read(str(path), start=int(start * rate), frames=int(WINDOW_SECONDS * rate), dtype="float32", always_2d=True)[0].mean(axis=1)
            y = resample(y, rate, CLIP_RATE)
            if len(y) and (alike or gain is None):
                gain = min(6.0, 0.12 / max(float(np.sqrt(np.mean(y**2))), 1e-4))
            y = y * (gain or 1.0)
            parts += [np.zeros(CLIP_RATE // 2, np.float32)] * bool(parts) + [y]
        out = io.BytesIO()
        sf.write(out, np.clip(np.concatenate(parts), -1, 1), CLIP_RATE, format="MP3")
    except Exception:  # libsndfile raises several types; the words have gone out already
        return None
    return out.getvalue()


# ---------------------------------------------------------------- the notebook of the yard
def book_in(path: Path) -> dict | None:
    """The notebook in that file, None where there is none or it is spoiled. One that cannot be read now raises ``OSError``: with an older one in
    its place the keeper would be told everything again, and the phones would show the lamps of yesterday."""
    try:
        book = json.loads(openings.text_of(path) or "")
    except ValueError:
        return None
    return book if isinstance(book, dict) and isinstance(book.get("hives"), dict) else None


def read_book(yard: Path) -> dict:
    """The notebook; where a bad disk has spoiled it, the copy of the day before; else an empty one."""
    return book_in(Path(yard) / BOOK) or book_in(Path(yard) / SPARE) or {"hives": {}, "waiting": []}


@lru_cache(maxsize=2)
def _seen(yard: Path, stamp: str) -> dict:
    return read_book(yard)


def stamp_of(yard: Path) -> str:
    """Changes whenever the notebook does, or what was found in a hive: a page that has this one already need not be sent it again."""
    out = []
    for name in (BOOK, openings.FILE):
        try:
            about = (Path(yard) / name).stat()
        except OSError:
            continue
        out.append(f"{about.st_mtime_ns:x}-{about.st_size:x}")
    return f'"{"-".join(out)}"' if out else ""


def written(book: dict) -> str:
    """The notebook as text, a line for every recording: a person can still read it, and a year of it is written in seconds."""
    line = json.JSONEncoder(ensure_ascii=False).encode
    hives = ",\n".join(f'{line(key)}: {{"entries": [\n' + ",\n".join(map(line, h["entries"])) + "\n]" + "".join(f",\n{line(k)}: {line(v)}" for k, v in h.items() if k != "entries") + "}"
                       for key, h in book["hives"].items())
    return '{"hives": {\n' + hives + "\n}" + "".join(f",\n{line(k)}: {line(v)}" for k, v in book.items() if k != "hives") + "}\n"


def lately(entries: list[dict], days: int = DETAIL) -> list[dict]:
    """The healthy recordings, and of the others those of the last ``days`` days: all that a lamp and its reason rest on."""
    if not entries:
        return []
    since = (datetime.fromisoformat(entries[-1]["t"]) - timedelta(days=days)).isoformat(timespec="minutes")
    return [e for e in entries if e["mark"] or e["t"] >= since]


def where_to_listen(entries: list[dict], v: dict) -> list[dict]:
    """Two places to hear one after the other. The second is the recording of the day, and the second in it, that say most
    clearly what moved the lamp (``v`` is ``monitor``'s answer); the first is the same band of the healthy recording in the
    middle, neither the calmest nor the wildest. Empty for a notebook written before the station kept shares."""
    top = leading(v["why"]) if v.get("why") else None
    if top is None:
        return []
    after = datetime.fromisoformat(v["to"]) - timedelta(hours=v["hours"])
    day = [e for e in entries if not e["mark"] and e.get("at") and datetime.fromisoformat(e["t"]) > after]
    if not day:
        return []
    well = sorted((e for e in entries if e["mark"] and e.get("at")), key=lambda e: (e["parts"][top], e["t"]))
    loudest = max(day, key=lambda e: (e["parts"][top], e["t"]))   # of two alike the later one, as the page does
    return [{"file": e["file"], "mark": lies(e), "from": e.get("from", 0) + e["at"][top]} for e in (*well[len(well) // 2 :][:1], loudest)]


def lies(e: dict) -> bool:
    """Is the file in the folder ``khoe``? A healthy sound taken from the phone is not (openings.counted)."""
    return bool(e.get("box", e["mark"]))


def compared(readable: list[dict]) -> list[dict]:
    """Two places to hear how little of a hive's hum is left: the middle one of its healthy recordings, and the last one."""
    loud = [e for e in sorted(readable, key=lambda e: e["t"]) if e.get("loud") is not None]
    well = sorted((e for e in loud if e["mark"]), key=lambda e: e["loud"])
    return [{"file": e["file"], "mark": lies(e), "from": e.get("from", 0)} for e in (well[len(well) // 2], loud[-1]) if e.get("file")]


def lamp_of(entries: list[dict], rules: dict, now: datetime, native: bool = False, them: list[dict] | None = None) -> dict:
    """The lamp of one hive now, and what to do. ``steady`` is the colour that has held for STEADY recordings, or None; ``last`` its last
    recording that could be read, with bees in it or not. ``hush``: the hum is gone while the recorder goes on (hush.py). ``blind``:
    recordings come, and for long none of them has let the bees be heard clearly. ``deaf``: that, or no recordings any more. ``native``: a colony of native bees, for which the model
    lights no lamp (round 31); that it has fallen silent is still told. ``them``: what was found in it and done to it (openings.py). Within a day
    of a work that disturbed it the lamp rests, and silence is told all the same; a healthy sound begun on the phone is waited for."""
    r = {**RULES, **rules}
    rest, (since, begun), whole = openings.resting(them or [], now), openings.renewed(them or []), int(r.get("mark_hours", 12))
    readable = [e for e in entries if e.get("score_raw") is not None or e.get("status") == "nobee"]
    entries = [e for e in readable if e.get("score_raw") is not None]
    v = monitor(entries, r)
    scored, last = (max((datetime.fromisoformat(e["t"]) for e in them), default=None) for them in (entries, readable))
    quiet = timedelta(hours=QUIET_HOURS)
    blind = v["status"] != "need_mark" and scored is not None and last is not None and now - scored > quiet >= now - last
    least = r["monitor_min_recordings"]
    colours = [LAMP[s["level"]] if s["recordings"] >= least else "none" for s in v["series"]]
    lamp, deaf = colours[-1] if colours else "none", ""
    if begun and v["mark_recordings"] < whole and not (last is not None and now - last > quiet):
        lamp, words = "none", keeper.taking(datetime.fromisoformat(since), v["mark_recordings"], whole)
    elif v["status"] == "need_mark":
        words = ("lấy tiếng lúc khỏe", "Chọn ngày khô ráo, tắt máy nổ và loa ở gần. Mở tổ, thấy chúa hoặc trứng mới thì ghi vào sổ trên điện thoại rồi bấm “Lưu, lấy tiếng khỏe từ giờ”: "
                 f"trạm tự lấy {whole} bản sau đó, mỗi giờ một bản. Không dùng điện thoại thì chép {whole} bản ấy vào thư mục “{MARK_FOLDER}” của tổ.")
    elif last is not None and now - last > quiet:
        lamp, words, deaf = "none", ("không có bản ghi", f"Bản cuối lúc {last:%d/%m %H:%M}. Xem lại máy ghi, pin và thẻ nhớ."), f"Không có bản ghi mới từ {last:%H:%M ngày %d/%m}."
    elif last is not None and (soft := hushed(readable)):
        hours = round((last - datetime.fromisoformat(soft["since"])).total_seconds() / 3600)
        places = compared(readable)
        return {"lamp": "alarm", "do": keeper.WORDS["hush"][0], "how": keeper.WORDS["hush"][1], "steady": "hush", "score": v["score"], "recordings": v["recordings"],
                "last": last, "why": keeper.silence(hours, soft["softer"]), "hear": f"Nghe thử: tệp {places[-1]['file']}." if places else "", "places": places, "band": "",
                "hush": True, "blind": False}
    elif rest and not native:
        lamp, words, colours = "none", keeper.resting(*rest), []
    elif blind:
        lamp, deaf = "none", f"Máy vẫn ghi, mà từ {scored:%H:%M ngày %d/%m} không bản nào nghe rõ tiếng ong."
        words = ("không nghe rõ ong", f"{deaf} Ra xem ong còn ra vào cửa tổ không, micro có bị rơi, bị bít không.")
    elif lamp == "none":
        words = ("ghi cho đủ", f"24 giờ qua mới có {v['recordings']} bản, cần {least}.")
    else:
        words = keeper.WORDS[lamp]
    if native:
        lamp, colours = "none", []
        if v["status"] != "need_mark" and not blind and not (last is not None and now - last > quiet):
            words = keeper.WORDS["native"]
    held = colours[-STEADY:]
    steady = held[-1] if len(held) == STEADY and len(set(held)) == 1 and held[-1] != "none" else None
    lit = RANK[lamp] > 0
    places = where_to_listen(entries, v) if lit else []
    return {"lamp": lamp, "do": words[0], "how": words[1], "steady": steady, "score": v["score"], "recordings": v["recordings"], "last": last,
            "why": keeper.reason(v["score"], keeper.lit_for(v["series"], least), r["monitor_threshold"]) if lit else deaf,
            "hear": f"Nghe thử: tệp {places[-1]['file']}, giây {places[-1]['from']} đến {places[-1]['from'] + WINDOW_SECONDS:g}." if places else "", "places": places, "band": sentence(v["why"]) if lit and v.get("why") else "",
            "thin": f"Đèn chưa chắc lắm: tiếng lúc khỏe mới có {v['mark_recordings']} trong {whole} bản." if lit and v["mark_recordings"] * 2 < whole else "",
            "hush": False, "blind": blind and not rest, **({"deaf": True} if deaf else {}), **({"native": True} if words is keeper.WORDS["native"] else {}), **({"rest": True} if rest and words == keeper.resting(*rest) else {})}


def pressed(e: dict) -> bool:
    """A recording pressed too hard to be sure of the lamp, by the rule of the page (web/static/book.js): files set to 128 kbit/s
    really held 113 to 137 when they were weighed, hence the margin. Sound kept whole, and an old notebook that does not say, are not."""
    if not e.get("size") or not e.get("dur") or Path(e.get("file", "")).suffix.lower() in (".wav", ".flac"):
        return False
    return e["size"] * 8 / e["dur"] / 1000 < 0.85 * ENOUGH


def pressed_now(entries: list[dict]) -> bool:
    """Does the lamp rest on such a file: a healthy recording, or one of the last day?"""
    after = max((datetime.fromisoformat(e["t"]) for e in entries), default=datetime.min + timedelta(days=1)) - timedelta(hours=24)
    return any(pressed(e) for e in entries if e["mark"] or datetime.fromisoformat(e["t"]) > after)


def place(key: str) -> tuple[str, str]:
    """Name and zone of a hive from its key, as a keeper would write them: 'khu a/To_01' is ('Tổ 1', 'Khu A')."""
    zone, _, name = key.rpartition("/")
    return keeper.nice(name), keeper.nice(zone)


def said(colour: str, state: dict) -> tuple[str, str]:
    """What a message says when a lamp has changed: the suspicion for its title; why, what to do and where to listen below."""
    if colour == "ok":
        return "đèn đã xanh lại", keeper.WORDS["ok"][1]
    what, do = keeper.WORDS[colour]
    lines = [state["why"] and f"Vì sao: {state['why']}", f"Làm gì: {do[0].lower()}{do[1:]}", state["hear"], state.get("thin"), keeper.MAYBE if colour == "alarm" else ""]
    return what, "\n".join(filter(None, lines))


def told_together(names: list[str]) -> str:
    """'3 tổ (khu A, khu B)' of hives named 'Khu A/To 1': how many, and where to go."""
    zones = dict.fromkeys(z for z in (place(k)[1] for k in names) if z)
    return f"{len(names)} tổ{' (' + ', '.join(zones).replace('Khu ', 'khu ') + ')' if zones else ''}"


def listed(names: Iterable[str], between: str = ", ") -> str:
    """Hives in one line; of a very large yard the first ones, and how many more."""
    names = list(names)
    return between.join(names[:LONGEST]) + (f" và {len(names) - LONGEST} tổ nữa" if len(names) > LONGEST else "")


class Shut(Exception):
    """The folder of one hive that cannot be opened: no reason to hear none of the others."""


class Station:
    """``analyzer`` needs ``analyze(samples, rate, with_picture=False)`` and ``card``; ``send`` names the ways to reach a phone."""

    def __init__(self, yard: Path, analyzer, send: dict[str, Callable[[dict], None]] | None = None, now: Callable[[], datetime] = datetime.now, morning: int | None = 6, page: str = "", native: bool = False):
        self.yard, self.analyzer, self.send, self.now, self.morning, self.page = Path(yard), analyzer, dict(send or {}), now, morning, page
        self.native = native             # native bees in every hive; else only where the name of the hive or its zone says so
        self.rules = {**RULES, **analyzer.card.get("rules", {})}
        whole = book_in(self.yard / BOOK)
        self.book = whole or read_book(self.yard)
        self.book.setdefault("waiting", [])
        self.sound = whole is not None   # is the notebook on the disk one that may be copied over the spare?
        self.kept = self.state() if whole else ""
        self.heard = False               # a recording since the notebook was last written?
        self.stuck = 0                   # passes in a row that have failed
        self.mute: set[str] = set()      # ways that cannot keep a message for later
        self.refused: dict[str, int] = {}   # ways that refuse the station's messages, and with what number (0: out of reach): told once
        self.signed: datetime | None = None   # when the station last left word of itself
        self.name = f"tram-{crc32(f'{platform.node()}|{self.yard.resolve()}'.encode()):08x}"   # of that word: two yards may share a channel

    # ------------------------------------------------------------ the notebook on the disk
    def state(self) -> str:
        """All of the notebook but its recordings."""
        return written({**self.book, "hives": {key: {**h, "entries": []} for key, h in self.book["hives"].items()}})

    def save(self) -> None:
        """Written only when there is news: a memory card in a small computer lasts longer. A power cut leaves the old
        notebook, never half of a new one, and the notebook of the day before lies beside it."""
        state = self.state()
        if state == self.kept and not self.heard:
            return
        target, spare = self.yard / BOOK, self.yard / SPARE
        if self.sound and target.is_file() and not (spare.is_file() and datetime.fromtimestamp(spare.stat().st_mtime).date() == self.now().date()):
            self.put(spare, openings.text_of(target) or "")
        self.put(target, written(self.book))
        self.kept, self.heard, self.sound = state, False, True

    @staticmethod
    def put(path: Path, text: str) -> None:
        openings.whole(path, text)

    # ------------------------------------------------------------ the folders of the yard
    def folders(self) -> dict[str, Path]:
        """Every hive of the yard by its key: 'To 1', or 'Khu A/To 1' where it stands in a zone. A folder that holds
        folders and no sound, and none of them called ``khoe``, is a zone; so is an empty one that is called so."""
        out: dict[str, Path] = {}
        inside = lambda p: sorted(q for q in p.iterdir() if q.is_dir() and not q.name.startswith((".", "_")))  # noqa: E731
        for p in inside(self.yard):
            try:
                below = inside(p)
            except OSError:   # what is known of it stays, and one that was never open counts as a hive; ``look`` tells that it cannot be opened
                out |= {key: self.yard / key for key in self.book["hives"] if key == p.name or key.startswith(f"{p.name}/")} or {p.name: p}
                continue
            bare = MARK_FOLDER not in {q.name for q in below} and not any(q.suffix.lower() in SOUNDS for q in p.iterdir())
            zone = bare and (below or keeper.nice(p.name).startswith("Khu "))
            out |= {f"{p.name}/{q.name}": q for q in below} if zone else {p.name: p}
        return out

    def settle(self, folders: dict[str, Path]) -> None:
        """A hive whose folder has moved into a zone, or to another one, keeps its notebook."""
        hives = self.book["hives"]
        for key in [k for k in folders if k not in hives]:
            left = [k for k in hives if k not in folders and place(k)[0] == place(key)[0]]
            if len(left) == 1:
                openings.moved(self.yard, left[0], key)   # first: should it fail, the next pass does both
                hives[key] = hives.pop(left[0])

    def unheard(self, hive: Path, entries: list[dict]) -> list[tuple[Path, bool]]:
        """The sound files that the notebook does not have, or has with another size: one that was still on its way from a
        card. A file with its date in its name is looked at for two days and then left in peace, so years of them cost nothing."""
        now = self.now()
        old, fresh = (now - timedelta(days=2)).isoformat(timespec="minutes"), now.timestamp() - COPYING
        known = {(e["file"], bool(e["mark"])): e for e in entries}
        out = []
        for folder, mark in ((hive, False), (hive / MARK_FOLDER, True)):
            if not folder.is_dir():
                continue
            with os.scandir(folder) as found:
                for f in found:
                    if Path(f.name).suffix.lower() not in SOUNDS:
                        continue
                    was, dated = known.get((f.name, mark)), STAMP.search(Path(f.name).stem)
                    if was and mark and not {"loud", "fault"} & was.keys():   # a notebook begun before loudness was written down
                        was = None
                    if was and dated and was["t"] < old:
                        continue
                    about = f.stat()
                    if not f.is_file() or about.st_mtime >= fresh:
                        continue
                    if was and was["size"] == about.st_size and (dated or was.get("closed", int(about.st_mtime)) == int(about.st_mtime)):
                        continue
                    out.append((Path(f.path), mark))
        return sorted(out)

    # ------------------------------------------------------------ one recording
    def hear(self, path: Path, mark: bool) -> list[dict]:
        """One file through the model: one entry, or one for every hour of a file too long to be heard whole."""
        about, long, began = path.stat(), length_of(path), recorded_at(path)
        note = {"mark": mark, "file": path.name, "size": about.st_size}
        if not STAMP.search(path.stem):
            note["closed"] = int(about.st_mtime)   # a recorder that gives every file the same name writes another one under it
        if long <= MAX_SECONDS:
            return [self.entry({"t": began.isoformat(timespec="minutes"), **note}, lambda: decode(path))]
        if "closed" in note:
            began -= timedelta(seconds=long)   # the file's own date is when the recorder closed it
        return [self.entry({"t": (began + timedelta(seconds=s)).isoformat(timespec="minutes"), **note, "from": s}, partial(piece_of, path, s))
                for s in range(0, int(long) - LEAST + 1, HOUR)]

    def entry(self, entry: dict, sound: Callable[[], tuple]) -> dict:
        """What the model says of one sound. One that cannot be read is written down as such and not tried again."""
        try:
            samples, rate = sound()
            a = self.analyzer.analyze(samples, rate, with_picture=False)
        except AudioError as fault:
            return {**entry, "score_raw": None, "fault": str(fault)}
        except OSError:
            raise   # the disk or the network: the file may be heard in the next pass
        except Exception as fault:   # one file that nobody foresaw must not stop the hearing of all the others
            return {**entry, "score_raw": None, "fault": f"Máy không chấm được tệp này ({type(fault).__name__}: {fault})."}
        v, why = a["verdict"], a.get("why")
        entry |= {"score_raw": None if v["status"] == "nobee" else v["score_raw"], "status": v["status"], "dur": round(len(samples) / rate, 1)}
        entry["loud"] = a.get("loudness")
        if why:   # what each band added, and the second at which it spoke loudest
            entry |= {"parts": why["parts"], "at": [int(a["windows"][max(range(len(why["squares"])), key=lambda i: why["squares"][i][g])]["start"]) for g in range(len(why["parts"]))]}
        return entry

    def listen(self, hive: dict, folder: Path) -> None:
        """Hear what is new of one hive. A first pass over a whole season takes long, so what was heard is kept on the way.

        The healthy sound is what lies in ``khoe`` now: whoever changes the microphone takes the old files out and puts new
        ones in. An empty ``khoe`` changes nothing, so making room on the disk does not put the lamp out."""
        healthy = folder / MARK_FOLDER
        try:
            here = {p.name for p in healthy.iterdir() if p.suffix.lower() in SOUNDS} if healthy.is_dir() else set()
            new = self.unheard(folder, hive["entries"])
        except OSError as fault:
            raise Shut(fault.strerror or str(fault)) from fault
        for e in hive["entries"]:
            if here and e["mark"] and e["file"] not in here:
                e["mark"], self.heard = False, True
        for n, (path, mark) in enumerate(new, 1):
            try:
                heard = self.hear(path, mark)
            except OSError:   # gone again, or a disk that stutters: the next pass tries once more
                continue
            self.heard, again = True, {(e["file"], e["mark"], e["t"]) for e in heard}
            hive["entries"] = [e for e in hive["entries"] if (e["file"], e["mark"], e["t"]) not in again] + heard
            if n % PROGRESS == 0:
                hive["entries"].sort(key=lambda e: e["t"])
                self.save()
        hive["entries"].sort(key=lambda e: e["t"])

    def healthy(self, entries: list[dict]) -> dict:
        """The healthy sound of a hive once it is whole: enough recordings, and half a day of them or already one that came after. The
        keeper is told of it once, for this is the moment to throw it away: with an engine or heavy rain in it, the lamp is wrong ever after.
        One taken from the phone (``box``) is told when all of it is there: every recording that comes in still joins it."""
        well = [e for e in entries if e["mark"] and e.get("score_raw") is not None]
        phone = any(not lies(e) for e in well)
        if len(well) < self.rules["mark_min_recordings"] or (len(well) < self.rules.get("mark_hours", 12) and (phone or not any(e["t"] > well[-1]["t"] for e in entries))):
            return {}
        a, b = (datetime.fromisoformat(well[k]["t"]) for k in (0, -1))
        whole = self.rules.get("mark_hours", 12)
        more = f" Mới {len(well)} trong {whole} bản nên đèn chưa chắc: tổ còn khỏe thì ghi thêm cho đủ." if len(well) * 2 < whole else ""
        return {"from": well[0]["t"], "to": b, "how": f"{len(well)} bản, từ {a:%H:%M}{'' if a.date() == b.date() else f' ngày {a:%d/%m}'} đến {b:%H:%M ngày %d/%m}.{more}",
                "then": "Từ nay mọi ngày sau đều so với tiếng này. Lúc đó có mưa to, máy nổ hay loa chạy gần, dù chỉ một giờ, thì " + (
                    "lấy lại: vào sổ của tổ trên điện thoại, ghi một lần “Thấy chúa hoặc trứng mới” nữa vào ngày khô ráo, yên tiếng" if phone else
                    f"xóa các bản ấy trong thư mục “{MARK_FOLDER}”, ghi lại vào ngày khô ráo, yên tiếng") + ": tiếng để so mà lẫn tiếng ồn thì đèn sai mãi."}

    # ------------------------------------------------------------ one pass
    def scan(self) -> list[dict]:
        """Read what is new, light the lamps, tell the keeper. Returns the messages of this pass. One that breaks off half way has told nobody
        anything yet, so of all that it has written down it keeps only the recordings it has heard: the next one finds the same news again."""
        now, folders = self.now(), self.folders()
        self.settle(folders)
        if self.book["hives"] and not folders:   # a disk that has come loose leaves an empty folder behind
            raise FileNotFoundError(errno.ENOENT, "Thư mục của trại trống", str(self.yard))
        before = self.state()
        try:
            messages = self.look(folders, now)
        except BaseException:
            self.back_to(json.loads(before))
            raise
        self.book["waiting"] = self.deliver(self.book["waiting"] + messages)
        self.save()
        return messages

    def back_to(self, before: dict) -> None:
        """Everything but the recordings as it was. A hive that is called told, and has not been told of, would never be."""
        hives = self.book["hives"]
        for key, h in hives.items():
            hives[key] = {**before["hives"].get(key, {"told": "ok", "quiet": False}), "entries": h["entries"]}
        self.book = {**before, "hives": hives}

    def look(self, folders: dict[str, Path], now: datetime) -> list[dict]:
        """Every hive heard and its lamp lit; the messages that follow from it."""
        hives = self.book["hives"]
        news: list[tuple[str, str, dict]] = []   # hive, what kind of news, its state
        shut: dict[str, Shut] = {}
        opened, day = openings.read(self.yard), now.date().isoformat()
        for key, folder in folders.items():
            hive, them = hives.setdefault(key, {"entries": [], "told": "ok", "quiet": False}), opened.get(key, [])
            as_counted = partial(openings.counted, them=them, hours=self.rules.get("mark_hours", 12))
            hive.pop("away", None)
            hive.setdefault("marked", self.healthy(as_counted(hive["entries"])).get("from", ""))   # a notebook from before this was told
            if (since := openings.renewed(them)[0]) and hive.get("renewed", "") != since:   # another colony or place, another healthy sound: nothing has been told of it yet
                hive["renewed"], hive["told"] = since, "ok"
            try:
                self.listen(hive, folder)
                if hive.pop("shut", 0) >= STANDS:
                    news.append((key, "open", {"how": "Bản ghi trong lúc đó, tệp nào còn thì đã được nghe bù."}))
            except Shut as fault:
                shut[key], hive["shut"] = fault, hive.get("shut", 0) + 1
                if hive["shut"] == STANDS:
                    news.append((key, "shut", {"how": f"Máy trạm không mở được thư mục của tổ này ({fault}), nên không nghe được bản ghi mới. Xem lại ổ đĩa hay thẻ nhớ. Các tổ khác vẫn được nghe."}))
            entries = [e for e in as_counted(hive["entries"]) if e["t"] >= since]   # what was heard before belongs to another colony, or another place
            whole = self.healthy(entries)
            if whole and whole["from"] != hive["marked"]:
                hive["marked"] = whole["from"]
                if now - whole["to"] <= timedelta(days=ASKED):
                    news.append((key, "mark", whole))
            ahead = (now + timedelta(hours=AHEAD)).isoformat(timespec="minutes")
            wrong = [e for e in entries if e["t"] > ahead]
            hive["bee"] = "noi" if self.native or keeper.is_native(key) else ""
            state = lamp_of(lately([e for e in entries if e["t"] <= ahead]), self.rules, now, native=hive["bee"] == "noi", them=them)
            hive["now"] = {**{k: state[k] for k in ("lamp", "do", "how", "why", "hear", "band", "score", "recordings")}, **{k: True for k in ("hush", "native", "rest", "deaf") if state.get(k)}}
            if wrong and not hive.get("clock"):
                news.append((key, "clock", {"how": f"Có bản ghi mang ngày {datetime.fromisoformat(wrong[-1]['t']):%d/%m/%Y}, tệp {wrong[-1]['file']}. Chỉnh lại ngày giờ của máy ghi; trạm bỏ qua bản đó."}))
            hive["clock"] = bool(wrong)
            silent = state["last"] is not None and now - state["last"] > timedelta(hours=QUIET_HOURS)
            if silent and not hive["quiet"]:
                news.append((key, "silent", state))
            hive["quiet"] = silent
            if state["blind"] and not hive.get("blind"):
                news.append((key, "blind", state))
            hive["blind"] = state["blind"]
            colour, was, last = state["steady"], hive["told"], openings.agreed(them)
            # queen cells that need four weeks of peace, a new queen not accepted yet: the lamp is red as it must be, and nobody is sent there before the day
            # agreed. From that day on the morning's list asks for the hive, so the phone does not ring for it at midnight
            if openings.waits(last, "hush" if state["hush"] else state["lamp"], day if self.morning is None else ""):
                hive["told"], colour = (colour or was) if self.morning is not None else was, None
            if colour and not silent and colour != was:
                if RANK[colour] > RANK[was] or colour == "ok" or was == "hush":   # from red to amber says nothing new: the hive is still to be watched
                    news.append((key, colour, state))
                hive["told"] = colour
        if shut and len(shut) == len(folders):   # the disk, or the way to it
            raise next(iter(shut.values())).__cause__ or OSError(errno.EIO, "Không mở được thư mục nào")
        for key in [k for k in hives if k not in folders]:   # sold, thrown away, or on a disk that is not there
            if hives[key].get("shut") and not hives[key]["entries"]:   # it can be opened now, and was a zone all along
                if hives.pop(key)["shut"] >= STANDS:
                    news.append((key, "open", {"how": "Đó là một khu; các tổ trong khu nay đã được nghe."}))
                continue
            hives[key]["away"] = hives[key].get("away", 0) + 1
            if hives[key]["away"] == STANDS:
                hives[key].pop("now", None)
                news.append((key, "gone", {"how": "Thư mục của tổ không còn, trạm thôi theo dõi tổ này. Nếu không phải bạn xóa, xem lại ổ đĩa hoặc đường mạng."}))
        messages = [*self.messages(news + self.microphones(), now), *self.recorders(now), *self.room(now)]
        if self.morning is not None and now.hour >= self.morning and hives and self.book.get("morning") != now.date().isoformat():
            self.book["morning"] = now.date().isoformat()
            today = self.today()
            red = [*today["hush"], *today["due"], *today["alarm"]]
            title = f"Trại hôm nay, {now:%d/%m}: " + (told_together(red).replace("tổ", "tổ cần mở", 1) if red else "chưa tổ nào phải mở") + (f", {len(today['deaf'])} tổ máy không nghe được" if today["deaf"] else "")
            messages.append(self.yard_message(title, self.letter(), self.worst(), now))
        return messages

    def turn(self) -> list[dict]:
        """A pass that nothing can stop. What goes wrong is on the screen at once, with all that a technician needs, and on
        the keeper's phone when it has gone wrong STANDS times running; when it is over, that is told too."""
        now, messages, told = self.now(), [], []
        try:
            messages = self.scan()
        except Exception as fault:   # whatever it is: nobody sits beside this computer
            self.stuck += 1
            print(f"[{now:%d/%m %H:%M}] Lượt này không xong, lần thứ {self.stuck} liền: {fault}", flush=True)
            if not isinstance(fault, OSError):
                traceback.print_exc()
            if self.stuck == STANDS:
                told = [self.yard_message("Trạm không nghe được trại", self.trouble(fault), "none", now)]
        else:
            if self.stuck >= STANDS:
                told = [self.yard_message("Trạm đã nghe lại được", "Bản ghi trong lúc trạm vướng, tệp nào còn thì đã được nghe bù.", "ok", now)]
            self.stuck = 0
        told += self.still_here(now)
        if told or self.stuck:
            self.book["waiting"] = self.deliver(self.book["waiting"] + told)
        return messages + told

    def still_here(self, now: datetime) -> list[dict]:
        """A sign of life that the phone never sees. Every hour the station leaves a message with the service, to be delivered
        SILENT hours later: "the station is silent". The next one takes its place, so while the station runs none is ever
        delivered. When the power, the network or the computer fails, nobody holds the last one back, and the phone is told."""
        if self.signed and now - self.signed < timedelta(hours=SIGN):
            return []
        back, before = [], self.book.get("silent")
        if before and now > datetime.fromisoformat(before["told"]):
            span = " tới ".join(f"{t:%H:%M ngày %d/%m}" for t in (datetime.fromisoformat(before["from"]), now))
            back = [self.yard_message("Trạm đã chạy lại", f"Trạm im từ {span}. Bản ghi trong lúc đó, tệp nào còn thì đã được nghe bù.", "ok", now)]
            del self.book["silent"]
        when = now + timedelta(hours=SILENT)
        if when.hour >= EVENING or (when.hour, when.minute) < MORNING:
            when = datetime.combine(when.date() + timedelta(days=when.hour >= EVENING), time(*MORNING), when.tzinfo)
        word = self.yard_message(f"Trạm im từ {now:%H:%M ngày %d/%m}", f"Hơn {SILENT} giờ rồi điện thoại không nghe gì từ trạm: mất điện, mất mạng hoặc máy trạm đã tắt. "
                                 "Lúc này tổ có chuyện cũng không có tin. Xem máy trạm có điện không, có mạng không, cửa sổ Nghe Tổ còn mở không. Có lại là trạm tự nghe bù.", "none", now)
        for name, way in self.send.items():
            leave = getattr(way, "leave", None)
            if leave is None or name in self.mute:
                continue
            try:
                leave(self.name, word, round((when - now).total_seconds() / 60))
            except urllib.error.HTTPError as answer:
                if answer.code in (404, 405):   # a server of one's own from before that version
                    self.mute.add(name)
                    print(f"Máy chủ {name} này đời cũ, không giữ được tin “Trạm im”. Sáng nào không thấy tin của trạm thì ra xem máy.", flush=True)
            except (OSError, ValueError):
                pass   # tried again with the next pass
            else:
                self.signed, self.book["silent"] = now, {"from": now.isoformat(timespec="minutes"), "told": when.isoformat(timespec="minutes")}
                with suppress(OSError):   # a full disk has been told of already
                    self.save()           # now: the next pass may never come
        return back

    def leave(self) -> None:
        """Stopped by hand: the message that waits is taken back."""
        for name, way in self.send.items():
            leave = getattr(way, "leave", None)
            if leave and name not in self.mute and self.book.get("silent"):
                try:
                    leave(self.name)
                except (OSError, ValueError):
                    print(f"Chưa rút lại được tin “Trạm im” ở {name}: khoảng {SILENT} giờ nữa điện thoại sẽ nhận tin đó.", flush=True)
        if self.book.pop("silent", None):
            self.save()

    def trouble(self, fault: Exception) -> str:
        """What the keeper can do about a pass that fails again and again."""
        if isinstance(fault, OSError) and fault.errno in (errno.ENOSPC, getattr(errno, "EDQUOT", errno.ENOSPC)):
            return "Ổ đĩa đã đầy nên trạm không ghi được sổ. Chép bớt bản ghi cũ sang ổ khác rồi xóa ở đây."
        if isinstance(fault, OSError):
            return "Không đọc hoặc không ghi được thư mục của trại. Xem ổ đĩa, dây cắm và đường mạng. Có lại là trạm tự nghe tiếp."
        return f"Chương trình gặp lỗi lạ ({type(fault).__name__}). Chụp màn hình máy trạm gửi cho người lắp máy. Trạm vẫn thử lại mỗi lượt."

    # ------------------------------------------------------------ messages
    def link(self, key: str = "") -> dict:
        """Where a tap on the message leads: to this very hive on the yard's own page, when that page is open."""
        if not self.page:
            return {}
        return {"link": f"{self.page}/?to={quote('tram:' + key, safe='')}#mo-to" if key else f"{self.page}/#hom-nay"}

    def message(self, key: str, lamp: str, what: str, text: str, now: datetime) -> dict:
        name, zone = place(key)
        return {"title": f"{keeper.named(name, zone)}: {what}", "text": text, "hive": name, "zone": zone, "lamp": lamp, "time": now.isoformat(timespec="minutes"), **self.link(key)}

    def yard_message(self, title: str, text: str, lamp: str, now: datetime) -> dict:
        return {"title": title, "text": text, "hive": None, "lamp": lamp, "time": now.isoformat(timespec="minutes"), **self.link()}

    def messages(self, news: list[tuple[str, str, dict]], now: datetime) -> list[dict]:
        """One message for every hive with news; one for all of them where more than ``TOGETHER`` have the same."""
        titles = {"silent": "không có bản ghi", "blind": "không nghe rõ ong", "clock": "ngày giờ của máy ghi bị sai", "gone": "không thấy thư mục", "shut": "không mở được thư mục", "open": "đã mở lại được thư mục", "micro": "cần xem lại micro", "mark": "đã có tiếng lúc khỏe"}
        out = []
        for kind in dict.fromkeys(k for _, k, _ in news):
            these = [(key, state) for key, k, state in news if k == kind]
            lamp = "alarm" if kind == "hush" else kind if kind in RANK else "none"
            if len(these) <= TOGETHER:
                for key, state in these:
                    title, text = said(kind, state) if kind in RANK else (titles[kind], " ".join(filter(None, (state["how"], state.get("then")))))
                    heard = {"sound": {"hive": key, "places": state["places"], **({"as_it_is": True} if kind == "hush" else {})}} if kind in ("hush", "alarm", "watch") and len(state["places"]) == 2 else {}
                    out.append({**self.message(key, lamp, title, text, now), **heard})
                continue
            what, do = keeper.WORDS[kind] if kind in RANK else (titles[kind], "")
            lines = [f"- {keeper.named(*place(key))}: {state['why'] if kind in ('hush', 'alarm', 'watch') else state['how']}" for key, state in these[:LONGEST]] if kind != "ok" else [f"{listed(keeper.named(*place(k)) for k, _ in these)}."]
            if len(these) > LONGEST and kind != "ok":
                lines.append(f"Và {len(these) - LONGEST} tổ nữa.")
            if kind in ("alarm", "watch"):
                lines += ["Nhiều tổ đổi đèn cùng lúc: nếu vừa mưa to, gió lớn, hay có máy nổ, loa chạy sát trại thì chờ đủ 24 giờ khô ráo, yên tiếng rồi xem lại đèn.", f"Làm gì: {do[0].lower()}{do[1:]}"]
            if kind == "hush":
                lines += ["Nhiều tổ cùng im một lúc thường là do máy ghi: xem dây, nguồn và mức âm lượng trước.", f"Làm gì: {do[0].lower()}{do[1:]}"]
            if kind == "alarm":
                lines.append(keeper.MAYBE)
            if kind == "mark":
                lines.append(these[0][1]["then"])
            out.append(self.yard_message(f"{told_together([k for k, _ in these])}: {'đèn đã xanh lại' if kind == 'ok' else what}", "\n".join(lines), lamp, now))
        return out

    def notes(self) -> dict[str, dict]:
        """What the recorders of this yard wrote down at their last recording, by the name of the file (micro.py)."""
        out = {}
        for path in sorted(self.yard.glob(RECORDER)):
            try:
                note = json.loads(openings.text_of(path) or "")
                out[path.name] = {**note, "t": datetime.fromisoformat(note["t"]), "hives": dict(note["hives"])}
            except (OSError, ValueError, KeyError, TypeError):
                continue
        return out

    def microphones(self) -> list[tuple[str, str, dict]]:
        """Hives whose microphone has missed two recordings running, or given a bad sound twice: told once, until it is good again."""
        was = self.book.get("micro", {})
        bad = {key: told.get("fault") or "Hai lần liền không ghi được tiếng." for note in self.notes().values()
               for key, told in note["hives"].items() if told.get("missed", 0) >= MISSED}
        self.book["micro"] = bad
        return [(key, "micro", {"how": fault}) for key, fault in bad.items() if key not in was]

    def recorders(self, now: datetime) -> list[dict]:
        """A recorder writes every hour. One that has been still for three has stopped, and its hives with it."""
        late, notes = self.book.setdefault("late", []), self.notes()
        out = []
        for name, note in notes.items():
            stopped = now - note["t"] > timedelta(hours=RECORDER_LATE) and not note.get("stopped")
            if stopped and name not in late:
                late.append(name)
                out.append(self.yard_message(f"Máy ghi đã dừng: {told_together(list(note['hives']))}", f"Máy “{note.get('computer', name)}” im từ {note['t']:%H:%M ngày %d/%m}. Xem máy có điện không, có ngủ không, rồi chạy lại phần ghi tiếng.", "none", now))
            elif not stopped and name in late:
                late.remove(name)
        self.book["late"] = [n for n in late if n in notes]
        return out

    def days_left(self, now: datetime) -> float | None:
        """For how many days of recording the disk still has room, at the pace of the last three days; None when nothing was recorded."""
        since = (now - timedelta(days=3)).isoformat(timespec="minutes")
        here = {(key, e["file"], e["mark"]): (e["t"], e["size"]) for key, h in self.book["hives"].items() for e in h["entries"][-2000:] if e["t"] >= since}
        if not here:
            return None
        span = max((now - datetime.fromisoformat(min(t for t, _ in here.values()))).total_seconds() / 86400, 1 / 24)
        return shutil.disk_usage(self.yard).free / (sum(size for _, size in here.values()) / span)

    def room(self, now: datetime) -> list[dict]:
        """Told once when the disk has room for less than three days, and again only after there was room for ten."""
        left = self.days_left(now)
        self.book["days_left"] = None if left is None else int(left) if left < ROOM_SOON else ROOM_SOON
        if left is None or left >= ROOM_SOON:
            self.book.pop("full", None)
        elif left < ROOM and not self.book.get("full"):
            self.book["full"] = True
            return [self.yard_message("Ổ đĩa của trạm sắp đầy", f"Chỉ còn chỗ cho {self.whole(left)} ghi âm. Chép bớt bản ghi cũ sang ổ khác rồi xóa ở đây; sổ vẫn giữ điểm của những bản đã nghe.", "none", now)]
        return []

    @staticmethod
    def whole(days: float) -> str:
        return f"khoảng {int(days)} ngày" if days >= 1 else "chưa tới một ngày"

    def today(self) -> dict[str, list[str]]:
        """Every hive once, under what is to be done with it: looked at because it has fallen silent, looked into again as agreed, opened,
        looked at because the machine does not hear it, recorded for longer, left alone until its day or while its lamp rests, or nothing."""
        day, opened = self.now().date().isoformat(), openings.read(self.yard)
        out: dict[str, list[str]] = {k: [] for k in ("hush", "due", "alarm", "deaf", "watch", "wait", "rest", "none", "native", "ok")}
        for key, h in self.book["hives"].items():
            if "now" in h:
                last, lamp = openings.agreed(opened.get(key, [])), next((k for k in ("hush", "native", "rest", "deaf") if h["now"].get(k)), h["now"]["lamp"])
                news = lamp == "hush" and last is not None and last["st"] != "hush"   # silent since that opening: the day agreed then can wait
                out[lamp if news else "due" if openings.due(last, day) is not None else "wait" if openings.waits(last, lamp, day) else lamp].append(key)
        return out

    def worst(self) -> str:
        today = self.today()
        return next((lamp for lamp, them in (("alarm", ["hush", "due", "alarm"]), ("watch", ["watch", "deaf"]), ("ok", ["ok"])) if any(today[k] for k in them)), "none")

    def letter(self) -> str:
        """The whole yard in a few lines: the hives to open first, each with its zone and its reason."""
        here = {key: h for key, h in self.book["hives"].items() if "now" in h}
        by = {k: [(key, here[key]["now"]) for key in them] for k, them in self.today().items()}
        opened = openings.read(self.yard)
        last = {key: c for key, them in opened.items() if (c := openings.agreed(them))}
        names = lambda k: listed(place(key)[0] for key, _ in by[k])  # noqa: E731
        lines: list[str] = []

        def group(title: str, hives: list[tuple[str, dict]], tell: Callable[[str, dict], str]) -> None:
            lines.append(title)
            lines.extend(f"- {keeper.named(*place(key))}: {tell(key, n)}" for key, n in hives[:LONGEST])
            if len(hives) > LONGEST:
                lines.append(f"Và {len(hives) - LONGEST} tổ nữa.")

        def agreed(key: str, _: dict) -> str:
            late = openings.due(last[key], self.now().date().isoformat())
            return last[key]["ask"] + (f" Quá hẹn {late} ngày." if late else "")

        if by["hush"]:
            group("RA XEM NGAY HÔM NAY, tổ gần như im tiếng:", by["hush"], lambda _, n: n["why"])
            lines.append("Xem ong còn ra vào cửa không. Hết ong là đàn đã bỏ đi hoặc đã chết; còn ong thì xem micro.")
        if by["due"]:
            group("TỚI HẸN XEM LẠI:", by["due"], agreed)
        if by["alarm"]:
            group("MỞ TỔ hôm nay hoặc ngày mai, nghi ong chúa có vấn đề:", sorted(by["alarm"], key=lambda x: -x[1]["score"]), lambda _, n: n["why"])
            lines.append("Tìm ong chúa, trứng mới, mũ chúa.")
        if by["deaf"]:
            lines.append("MÁY KHÔNG NGHE ĐƯỢC TỔ, ra xem cửa tổ rồi xem máy ghi:")
            same: dict[str, list[str]] = {}   # one recorder that has stopped is one line, whatever number of hives it listens to
            for key, n in by["deaf"]:
                same.setdefault(n["why"], []).append(keeper.named(*place(key)))
            lines.extend(f"- {listed(them, '; ')}: {why}" for why, them in same.items())
        if by["watch"]:
            lines.append(f"GHI ÂM THÊM 1–2 ngày: {listed((keeper.named(*place(key)) for key, _ in by['watch']), '; ')}.")
        if by["wait"]:   # a yard that was moved has the same line for every hive: one for all of them
            lines.append("CHỜ NGÀY HẸN:")
            told: dict[tuple[str, str], list[str]] = {}
            for key, _ in by["wait"]:
                told.setdefault((last[key]["again"], last[key]["found"]), []).append(keeper.named(*place(key)) if last[key]["found"] in keeper.FOUND else place(key)[0])
            lines.extend(f"- {listed(them, '; ' if found in keeper.FOUND else ', ')}: {keeper.written(found)}, xem lại {date.fromisoformat(again):%d/%m}." for (again, found), them in sorted(told.items()))
        if by["rest"]:
            lines.append(f"Đèn nghỉ một ngày, vừa quay mật, cho ăn, thêm cầu hay đặt thuốc: {names('rest')}.")
        if by["none"]:
            lines.append(f"Chưa đủ bản ghi: {names('none')}.")
        if by["ok"]:
            lines.append(f"Chưa cần mở: {names('ok')}.")
        if by["native"]:
            lines.append(f"Ong nội, mở theo lịch: {names('native')}.")
        if self.book.get("micro"):
            lines.append(f"Xem lại micro: {listed(place(key)[0] for key in self.book['micro'])}.")
        hard = [place(key)[0] for key, h in here.items() if pressed_now(lately(h["entries"], 2))]
        if hard:
            lines.append(f"Tệp nén mạnh quá, đèn kém chắc: {listed(hard)}. Đặt máy ghi lưu tệp WAV, hoặc MP3 từ {ENOUGH} kbps.")
        left = self.book.get("days_left")
        if left is not None and left < ROOM_SOON:
            lines.append(f"Ổ đĩa của trạm còn chỗ cho {self.whole(left)} ghi âm.")
        return "\n".join([*lines, keeper.MAYBE])

    def deliver(self, messages: list[dict]) -> list[dict]:
        """Send each message every way. A way that fails keeps its own copy for the next pass (at most the last 50), and is
        not tried again in this one: without a network every try would take a quarter of a minute. The sound comes after the
        words and is tried once: the words are what matters."""
        left, down = [], set()
        for m in messages:
            plain = {k: v for k, v in m.items() if k not in ("to", "sound")}
            missed: list[str] = []
            told: list[str] = []
            for name in m.get("to", list(self.send)):
                if name not in self.send:
                    continue
                if name in down:
                    missed.append(name)
                    continue
                try:
                    self.send[name](plain)
                    told.append(name)
                    self.refused.pop(name, None)
                except urllib.error.HTTPError as answer:
                    if answer.code in NEVER:   # this very message is refused, and would be for ever
                        print(f"{name} không nhận tin “{plain['title']}” ({answer.code}: {answer.reason}).", flush=True)
                        continue
                    if self.refused.get(name) != answer.code:   # a key that has run out is not a network that is away: somebody has to mend it
                        self.refused[name] = answer.code
                        print(f"{name} đang từ chối trạm ({answer.code}: {answer.reason}). Tin được giữ lại, lượt sau gửi tiếp.", flush=True)
                    down.add(name)
                    missed.append(name)
                except (OSError, ValueError) as fault:   # no network, a wrong address, a service that is down
                    if self.refused.get(name) != 0:
                        self.refused[name] = 0
                        print(f"Chưa gửi được tới {name}: {fault if isinstance(fault, OSError) else 'địa chỉ không đúng'}. Tin được giữ lại, lượt sau gửi tiếp.", flush=True)
                    down.add(name)
                    missed.append(name)
            if missed:
                left.append({**{k: v for k, v in m.items() if k != "to"}, "to": missed})
            self.sing(m, [hear for name in told if (hear := getattr(self.send[name], "hear", None))])
        return left[-50:]

    def sing(self, message: dict, ways: list[Callable[[dict, bytes], None]]) -> None:
        """The ten seconds behind a message, for the ways that take them."""
        about = message.get("sound")
        if not about or not ways:
            return
        folder = self.yard / about["hive"]
        mp3 = clip([(folder / (MARK_FOLDER if p["mark"] else "") / p["file"], p["from"]) for p in about["places"]], alike=not about.get("as_it_is"))
        if not mp3:
            print(f"Không cắt được đoạn tiếng cho tin “{message['title']}”: tệp không còn, hoặc máy này không ghi được MP3.", flush=True)
            return
        for hear in ways:
            try:
                hear(message, mp3)
            except (OSError, ValueError) as fault:
                print(f"Tin “{message['title']}” đã gửi, đoạn tiếng thì chưa: {fault}", flush=True)


def flash(series: list[dict], least: int) -> list[tuple[str, str]]:
    """The messages a whole series of a hive would have caused: (time, colour). For checking the rule on old notebooks."""
    told = "ok"
    held: list[str] = []
    out: list[tuple[str, str]] = []
    for s in series:
        held = [*held, LAMP[s["level"]] if s["recordings"] >= least else "none"][-STEADY:]
        if len(held) == STEADY and len(set(held)) == 1 and held[-1] not in ("none", told):
            if RANK[held[-1]] > RANK[told] or held[-1] == "ok":
                out.append((s["t"], held[-1]))
            told = held[-1]
    return out


def for_page(yard: Path) -> list[dict]:
    """The yard as the web page keeps a notebook: name and zone; time, score, mark and shares of every recording of the last
    weeks, and the second at which each band spoke loudest; ``from`` is where in a long file that piece begins. ``checks``: what was
    found when the hive was opened, by whoever wrote it on his phone."""
    opened = openings.read(yard)
    return [{"id": f"tram:{key}", "name": place(key)[0], "zone": place(key)[1], "bee": h.get("bee", ""), **({"checks": opened[key]} if key in opened else {}), "entries": [
        {"id": f"{key}/{e['file']}" + (f"@{e['from']}" if "from" in e else "") + (f"~{e['closed']}" if "closed" in e else ""), "t": e["t"], "score_raw": e["score_raw"], "mark": bool(e["mark"]), "file": e["file"],
         **{k: e[k] for k in ("size", "dur", "parts", "at", "from", "loud") if e.get(k) is not None}, **({"st": "nobee"} if e["score_raw"] is None else {})}
        for e in lately(openings.counted(h["entries"], opened.get(key, []))) if e["score_raw"] is not None or e.get("status") == "nobee"]} for key, h in sorted(_seen(Path(yard), stamp_of(yard))["hives"].items()) if h.get("away", 0) < STANDS]


def heard_there(yard: Path, hive: str) -> bool:
    """Is this one of the hives that the yard's station hears?"""
    found = _seen(Path(yard), stamp_of(yard))["hives"].get(hive)
    return found is not None and found.get("away", 0) < STANDS


def sound_of(yard: Path, hive: str, file: str) -> Path | None:
    """The file of a recording that is written in the notebook, and of nothing else in the yard's folder."""
    for e in _seen(Path(yard), stamp_of(yard))["hives"].get(hive, {}).get("entries", []):
        if e["file"] == file:
            path = Path(yard) / hive / (MARK_FOLDER if e["mark"] else "") / file
            return path if path.is_file() and path.resolve().is_relative_to(Path(yard).resolve()) else None
    return None
