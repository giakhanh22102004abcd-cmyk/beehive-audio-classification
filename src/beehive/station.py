"""A yard that sends its own reminders: one small computer hears every hive and writes to the keeper's phone.

A recorder, a phone or a memory card puts its files in one folder per hive, and the hives of one part of the
yard in one folder per zone (a yard without zones leaves that level out):

    trai/Khu A/To 1/khoe/20261216_090000.wav      made while the hive was known to be in order: its mark
    trai/Khu A/To 1/20261226_060000.wav           every recording after that

``Station.scan`` reads what is new, scores it with the shipped model, keeps the hive's notebook in
``trai/so-tram.json`` and returns the messages it sent. Of a recorder that never stops, and writes hours into one file, it
hears the first five minutes of every hour, about as much as the measurements had. The page reads a memory card by the same
rules (web/static/card.js). The verdict of a hive is ``inference.monitor``:
the same daily mean, mark and two lines that the published numbers measure. Only three things are added here,
and all three are about messages, not about the model:

* a lamp must stay the same colour for ``STEADY`` recordings in a row before anybody is told, so a score that
  wavers about a line does not ring the phone every hour;
* a day with fewer recordings than the rules ask for lights no lamp;
* a hive that falls silent is reported too: a flat battery must not look like a calm hive.

A message says four things in the keeper's words (``keeper``): which hive in which zone, what is suspected, why, what
to do now; then the recording and the seconds to listen to. With the page of the yard open (``--web``) it carries a
link to that hive. The band of sound behind the reason (``explain``) stays in the notebook, for those who check.

A message that cannot be sent (no network) stays in the notebook and goes out with the next scan.
"""

from __future__ import annotations

import json
import os
import re
import urllib.request
from collections.abc import Callable, Mapping
from datetime import datetime, timedelta, timezone
from functools import partial
from pathlib import Path
from urllib.parse import quote

from . import keeper
from .config import WINDOW_SECONDS
from .explain import leading, sentence
from .inference import MAX_SECONDS, RULES, AudioError, decode, monitor

BOOK = "so-tram.json"
MARK_FOLDER = "khoe"
SOUNDS = (".wav", ".flac", ".ogg", ".mp3")
STEADY = 3          # recordings in a row with one colour before the keeper is told
QUIET_HOURS = 36    # no recording for this long: look at the recorder
COPYING = 20        # seconds: a file this fresh may still be on its way from the card
PIECE, LEAST, HOUR = 300, 60, 3600   # seconds: of a file too long to be heard whole, five minutes of every hour; its last piece at least one
ENOUGH = 128        # kbit/s: a file pressed harder may change the lamp by itself (reports/tables/round19_compressed_files.csv)
LAMP = {"queenright": "ok", "watch": "watch", "alarm": "alarm"}
RANK = {"ok": 0, "none": 0, "watch": 1, "alarm": 2}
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
    import soundfile as sf

    try:
        return sf.info(str(path)).duration
    except Exception:  # libsndfile raises several types
        return 0.0


def piece_of(path: Path, start: int) -> tuple:
    """Five minutes of a long file, from ``start`` seconds on: samples and rate."""
    import soundfile as sf

    try:
        rate = sf.info(str(path)).samplerate
        y, _ = sf.read(str(path), start=start * rate, frames=PIECE * rate, dtype="float32", always_2d=True)
    except Exception as exc:
        raise AudioError("Không đọc được tệp âm thanh. Hãy dùng WAV, FLAC, OGG hoặc MP3.") from exc
    if not len(y):
        raise AudioError("Tệp không dài tới giây đó.")
    return y.mean(axis=1), int(rate)


# ---------------------------------------------------------------- ways to reach a phone
def _post(url: str, body: dict) -> None:
    request = urllib.request.Request(url, json.dumps(body, ensure_ascii=False).encode("utf-8"), {"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(request, timeout=15) as answer:
        answer.read()


def ntfy(address: str) -> Callable[[dict], None]:
    """``address`` is https://server/topic. Whoever knows the topic reads the messages, so its name must be hard to guess."""
    server, topic = address.rstrip("/").rsplit("/", 1)
    return lambda m: _post(server, {"topic": topic, "title": m["title"], "message": m["text"], "priority": 5 if m["lamp"] == "alarm" else 3,
                                    **({"click": m["link"]} if m.get("link") else {})})


def telegram(token: str, chat: str) -> Callable[[dict], None]:
    return lambda m: _post(f"https://api.telegram.org/bot{token}/sendMessage", {"chat_id": chat, "text": "\n".join(filter(None, (m["title"], m["text"], m.get("link"))))})


def webhook(url: str) -> Callable[[dict], None]:
    """Any other service (a home hub, a company's Zalo account): it gets title, text, hive, zone, lamp, time and link as JSON."""
    return lambda m: _post(url, m)


def screen(message: dict) -> None:
    print(f"[{message['time']}] {message['title']}\n    " + message["text"].replace("\n", "\n    "), flush=True)


def senders(env: Mapping[str, str] | None = None) -> dict[str, Callable[[dict], None]]:
    """The ways set in the environment, so that no key is ever written on a command line or in the notebook."""
    env = os.environ if env is None else env
    ways: dict[str, Callable[[dict], None]] = {}
    if env.get("NGHE_TO_NTFY"):
        ways["ntfy"] = ntfy(env["NGHE_TO_NTFY"])
    if env.get("NGHE_TO_TELEGRAM_TOKEN") and env.get("NGHE_TO_TELEGRAM_CHAT"):
        ways["telegram"] = telegram(env["NGHE_TO_TELEGRAM_TOKEN"], env["NGHE_TO_TELEGRAM_CHAT"])
    if env.get("NGHE_TO_WEBHOOK"):
        ways["webhook"] = webhook(env["NGHE_TO_WEBHOOK"])
    return ways


# ---------------------------------------------------------------- the notebook of the yard
def read_book(yard: Path) -> dict:
    try:
        book = json.loads((Path(yard) / BOOK).read_text(encoding="utf-8"))
        return book if isinstance(book.get("hives"), dict) else {"hives": {}, "waiting": []}
    except (OSError, ValueError):
        return {"hives": {}, "waiting": []}


def where_to_listen(entries: list[dict], v: dict) -> str:
    """The recording of the day, and the seconds in it, that say most clearly what moved the lamp (``v`` is ``monitor``'s
    answer). Empty for a notebook written before the station kept shares."""
    top = leading(v["why"]) if v.get("why") else None
    if top is None:
        return ""
    after = datetime.fromisoformat(v["to"]) - timedelta(hours=v["hours"])
    day = [e for e in entries if not e["mark"] and e.get("at") and datetime.fromisoformat(e["t"]) > after]
    if not day:
        return ""
    loudest = max(day, key=lambda e: (e["parts"][top], e["t"]))   # of two alike the later one, as the page does
    start = loudest.get("from", 0) + loudest["at"][top]
    return f"Nghe thử: tệp {loudest['file']}, giây {start} đến {start + WINDOW_SECONDS:g}."


def lamp_of(entries: list[dict], rules: dict, now: datetime) -> dict:
    """The lamp of one hive now, and what to do. ``steady`` is the colour that has held for STEADY recordings, or None."""
    r = {**RULES, **rules}
    v = monitor(entries, r)
    last = max((datetime.fromisoformat(e["t"]) for e in entries), default=None)
    least = r["monitor_min_recordings"]
    colours = [LAMP[s["level"]] if s["recordings"] >= least else "none" for s in v["series"]]
    lamp = colours[-1] if colours else "none"
    if v["status"] == "need_mark":
        words = ("ghi tiếng lúc khỏe", f"Mở tổ thấy chúa và trứng mới thì đậy nắp, chờ ong yên lại rồi ghi ít nhất {r['mark_min_recordings']} bản vào thư mục “{MARK_FOLDER}”.")
    elif last is not None and now - last > timedelta(hours=QUIET_HOURS):
        lamp, words = "none", ("không có bản ghi", f"Bản cuối lúc {last:%d/%m %H:%M}. Xem lại máy ghi, pin và thẻ nhớ.")
    elif lamp == "none":
        words = ("ghi cho đủ", f"24 giờ qua mới có {v['recordings']} bản, cần {least}.")
    else:
        words = keeper.WORDS[lamp]
    held = colours[-STEADY:]
    steady = held[-1] if len(held) == STEADY and len(set(held)) == 1 and held[-1] != "none" else None
    lit = RANK[lamp] > 0
    return {"lamp": lamp, "do": words[0], "how": words[1], "steady": steady, "score": v["score"], "recordings": v["recordings"], "last": last,
            "why": keeper.reason(v["score"], keeper.lit_for(v["series"], least), r["monitor_threshold"]) if lit else "",
            "hear": where_to_listen(entries, v) if lit else "", "band": sentence(v["why"]) if lit and v.get("why") else ""}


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
    lines = [state["why"] and f"Vì sao: {state['why']}", f"Làm gì: {do[0].lower()}{do[1:]}", state["hear"], keeper.MAYBE if colour == "alarm" else ""]
    return what, "\n".join(filter(None, lines))


class Station:
    """``analyzer`` needs ``analyze(samples, rate, with_picture=False)`` and ``card``; ``send`` names the ways to reach a phone."""

    def __init__(self, yard: Path, analyzer, send: dict[str, Callable[[dict], None]] | None = None, now: Callable[[], datetime] = datetime.now, morning: int | None = 6, page: str = ""):
        self.yard, self.analyzer, self.send, self.now, self.morning, self.page = Path(yard), analyzer, dict(send or {}), now, morning, page
        self.rules = {**RULES, **analyzer.card.get("rules", {})}
        self.book = read_book(self.yard)
        self.book.setdefault("waiting", [])

    def save(self) -> None:
        target = self.yard / BOOK
        part = target.with_suffix(".tam")
        text = json.dumps(self.book, ensure_ascii=False, indent=1)
        text = re.sub(r"\[[-\d.,\s]+\]", lambda m: re.sub(r"\s+", " ", m[0]), text)   # a row of numbers stays on one line
        part.write_text(text, encoding="utf-8")
        part.replace(target)   # a power cut leaves the old notebook, never half of a new one

    def folders(self) -> dict[str, Path]:
        """Every hive of the yard by its key: 'To 1', or 'Khu A/To 1' where it stands in a zone. A folder that holds
        folders and no sound, and none of them called ``khoe``, is a zone."""
        out: dict[str, Path] = {}
        inside = lambda p: sorted(q for q in p.iterdir() if q.is_dir() and not q.name.startswith((".", "_")))  # noqa: E731
        for p in inside(self.yard):
            below = inside(p)
            zone = below and MARK_FOLDER not in {q.name for q in below} and not any(q.suffix.lower() in SOUNDS for q in p.iterdir())
            out |= {f"{p.name}/{q.name}": q for q in below} if zone else {p.name: p}
        return out

    def settle(self, folders: dict[str, Path]) -> None:
        """A hive whose folder has moved into a zone, or to another one, keeps its notebook."""
        hives = self.book["hives"]
        for key in [k for k in folders if k not in hives]:
            left = [k for k in hives if k not in folders and place(k)[0] == place(key)[0]]
            if len(left) == 1:
                hives[key] = hives.pop(left[0])

    def files(self, hive: Path) -> list[tuple[Path, bool]]:
        found = [(p, False) for p in hive.iterdir()]
        if (hive / MARK_FOLDER).is_dir():
            found += [(p, True) for p in (hive / MARK_FOLDER).iterdir()]
        fresh = self.now().timestamp() - COPYING
        return sorted((p, m) for p, m in found if p.is_file() and p.suffix.lower() in SOUNDS and p.stat().st_mtime < fresh)

    def hear(self, path: Path, mark: bool) -> list[dict]:
        """One file through the model: one entry, or one for every hour of a file too long to be heard whole."""
        note, long = {"mark": mark, "file": path.name, "size": path.stat().st_size}, length_of(path)
        began = recorded_at(path)
        if long <= MAX_SECONDS:
            return [self.entry({"t": began.isoformat(timespec="minutes"), **note}, lambda: decode(path.read_bytes()))]
        if not STAMP.search(path.stem):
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
        v, why = a["verdict"], a.get("why")
        entry |= {"score_raw": None if v["status"] == "nobee" else v["score_raw"], "status": v["status"], "dur": round(len(samples) / rate, 1)}
        if why:   # what each band added, and the second at which it spoke loudest
            entry |= {"parts": why["parts"], "at": [int(a["windows"][max(range(len(why["squares"])), key=lambda i: why["squares"][i][g])]["start"]) for g in range(len(why["parts"]))]}
        return entry

    def scan(self) -> list[dict]:
        """Read what is new, light the lamps, tell the keeper. Returns the messages of this pass."""
        now, messages, folders = self.now(), [], self.folders()
        self.settle(folders)
        for key, folder in folders.items():
            hive = self.book["hives"].setdefault(key, {"entries": [], "told": "ok", "quiet": False})
            known = {(e["file"], e["size"], bool(e["mark"])) for e in hive["entries"]}
            new = [e for p, m in self.files(folder) if (p.name, p.stat().st_size, m) not in known for e in self.hear(p, m)]
            hive["entries"] = sorted(hive["entries"] + new, key=lambda e: e["t"])
            state = lamp_of([e for e in hive["entries"] if e["score_raw"] is not None], self.rules, now)
            hive["now"] = {k: state[k] for k in ("lamp", "do", "how", "why", "hear", "band", "score", "recordings")}
            silent = state["last"] is not None and now - state["last"] > timedelta(hours=QUIET_HOURS)
            if silent and not hive["quiet"]:
                messages.append(self.message(key, "none", state["do"], state["how"], now))
            hive["quiet"] = silent
            colour = state["steady"]
            if colour and not silent and colour != hive["told"]:
                if RANK[colour] > RANK[hive["told"]] or colour == "ok":   # from red to amber says nothing new: the hive is still to be watched
                    messages.append(self.message(key, colour, *said(colour, state), now))
                hive["told"] = colour
        day = now.date().isoformat()
        if self.morning is not None and now.hour >= self.morning and self.book["hives"] and self.book.get("morning") != day:
            self.book["morning"] = day
            red = [k for k, h in self.book["hives"].items() if h.get("now", {}).get("lamp") == "alarm"]
            where = ", ".join(dict.fromkeys(place(k)[1] for k in red if place(k)[1])).replace("Khu ", "khu ")
            title = f"Trại hôm nay, {now:%d/%m}: {f'{len(red)} tổ cần mở' if red else 'chưa tổ nào phải mở'}{f' ({where})' if where else ''}"
            messages.append({"title": title, "text": self.letter(), "hive": None, "lamp": self.worst(), "time": now.isoformat(timespec="minutes"), **self.link()})
        self.book["waiting"] = self.deliver(self.book["waiting"] + messages)
        self.save()
        return messages

    def link(self, key: str = "") -> dict:
        """Where a tap on the message leads: to this very hive on the yard's own page, when that page is open."""
        if not self.page:
            return {}
        return {"link": f"{self.page}/?to={quote('tram:' + key, safe='')}#mo-to" if key else f"{self.page}/#hom-nay"}

    def message(self, key: str, lamp: str, what: str, text: str, now: datetime) -> dict:
        name, zone = place(key)
        return {"title": f"{keeper.named(name, zone)}: {what}", "text": text, "hive": name, "zone": zone, "lamp": lamp, "time": now.isoformat(timespec="minutes"), **self.link(key)}

    def worst(self) -> str:
        return max((h["now"]["lamp"] for h in self.book["hives"].values() if "now" in h), key=RANK.__getitem__, default="none")

    def letter(self) -> str:
        """The whole yard in a few lines: the hives to open first, each with its zone and its reason."""
        by = {k: [(key, h["now"]) for key, h in self.book["hives"].items() if h.get("now", {}).get("lamp") == k] for k in ("alarm", "watch", "none", "ok")}
        names = lambda k: ", ".join(place(key)[0] for key, _ in by[k])  # noqa: E731
        lines = []
        if by["alarm"]:
            lines.append("MỞ TỔ hôm nay hoặc ngày mai, nghi ong chúa có vấn đề:")
            lines += [f"- {keeper.named(*place(key))}: {n['why']}" for key, n in sorted(by["alarm"], key=lambda x: -x[1]["score"])]
            lines.append("Tìm ong chúa, trứng mới, mũ chúa.")
        if by["watch"]:
            lines.append(f"GHI ÂM THÊM 1–2 ngày: {'; '.join(keeper.named(*place(key)) for key, _ in by['watch'])}.")
        if by["none"]:
            lines.append(f"Chưa đủ bản ghi: {names('none')}.")
        if by["ok"]:
            lines.append(f"Chưa cần mở: {names('ok')}.")
        hard = [place(key)[0] for key, h in self.book["hives"].items() if pressed_now(h["entries"])]
        if hard:
            lines.append(f"Tệp nén mạnh quá, đèn kém chắc: {', '.join(hard)}. Đặt máy ghi lưu tệp WAV, hoặc MP3 từ {ENOUGH} kbps.")
        return "\n".join([*lines, keeper.MAYBE])

    def deliver(self, messages: list[dict]) -> list[dict]:
        """Send each message every way. A way that fails keeps its own copy for the next pass (at most the last 50)."""
        left = []
        for m in messages:
            plain = {k: v for k, v in m.items() if k != "to"}
            missed = []
            for name in m.get("to", list(self.send)):
                try:
                    if name in self.send:
                        self.send[name](plain)
                except (OSError, ValueError):   # no network, a wrong address, a service that is down
                    missed.append(name)
            if missed:
                left.append({**plain, "to": missed})
        return left[-50:]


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
    """The yard as the web page keeps a notebook: name and zone; time, score, mark and shares of every recording, and
    the second at which each band spoke loudest; ``from`` is where in a long file that piece begins."""
    return [{"id": f"tram:{key}", "name": place(key)[0], "zone": place(key)[1], "entries": [
        {"id": f"{key}/{e['file']}" + (f"@{e['from']}" if "from" in e else ""), "t": e["t"], "score_raw": e["score_raw"], "mark": bool(e["mark"]), "file": e["file"],
         **{k: e[k] for k in ("size", "dur", "parts", "at", "from") if e.get(k) is not None}}
        for e in h["entries"] if e["score_raw"] is not None]} for key, h in sorted(read_book(yard)["hives"].items())]


def sound_of(yard: Path, hive: str, file: str) -> Path | None:
    """The file of a recording that is written in the notebook, and of nothing else in the yard's folder."""
    for e in read_book(yard)["hives"].get(hive, {}).get("entries", []):
        if e["file"] == file:
            path = Path(yard) / hive / (MARK_FOLDER if e["mark"] else "") / file
            return path if path.is_file() and path.resolve().is_relative_to(Path(yard).resolve()) else None
    return None
