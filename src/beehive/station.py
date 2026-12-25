"""A yard that sends its own reminders: one small computer hears every hive and writes to the keeper's phone.

A recorder, a phone or a memory card puts its files in one folder per hive:

    trai/To 1/khoe/20261216_090000.wav      made while the hive was known to be in order: its mark
    trai/To 1/20261226_060000.wav           every recording after that

``Station.scan`` reads what is new, scores it with the shipped model, keeps the hive's notebook in
``trai/so-tram.json`` and returns the messages it sent. The verdict of a hive is ``inference.monitor``:
the same daily mean, mark and two lines that the published numbers measure. Only three things are added here,
and all three are about messages, not about the model:

* a lamp must stay the same colour for ``STEADY`` recordings in a row before anybody is told, so a score that
  wavers about a line does not ring the phone every hour;
* a day with fewer recordings than the rules ask for lights no lamp;
* a hive that falls silent is reported too: a flat battery must not look like a calm hive.

A message that cannot be sent (no network) stays in the notebook and goes out with the next scan.
"""

from __future__ import annotations

import json
import os
import re
import urllib.request
from datetime import datetime, timedelta
from pathlib import Path
from typing import Callable

from .inference import RULES, AudioError, decode, monitor

BOOK = "so-tram.json"
MARK_FOLDER = "khoe"
SOUNDS = (".wav", ".flac", ".ogg", ".mp3")
STEADY = 3          # recordings in a row with one colour before the keeper is told
QUIET_HOURS = 36    # no recording for this long: look at the recorder
COPYING = 20        # seconds: a file this fresh may still be on its way from the card
LAMP = {"queenright": "ok", "watch": "watch", "alarm": "alarm"}
RANK = {"ok": 0, "none": 0, "watch": 1, "alarm": 2}
SAY = {
    "alarm": ("mở ra xem", "Trong 1-2 ngày tới. Tìm ong chúa, trứng mới, mũ chúa. Lời nhắc có thể sai; mở tổ mới biết chắc."),
    "watch": ("ghi âm thêm", "Tiếng đã lệch so với lúc khỏe. Ghi thêm 1-2 ngày; đèn chuyển đỏ thì mở."),
    "ok": ("đèn đã xanh lại", "Tiếng đã trở về như lúc khỏe. Giữ lịch mở định kỳ."),
}
STAMP = re.compile(r"(20\d\d)[-_.]?(\d\d)[-_.]?(\d\d)[ T_-]*(\d\d)[-_:.h]?(\d\d)")


def recorded_at(path: Path) -> datetime:
    """When a recording was made: from its name (20261226_060000, 2026-12-26 06h00, ...), else from the file's own date."""
    m = STAMP.search(path.stem)
    if m:
        try:
            return datetime(*map(int, m.groups()))
        except ValueError:
            pass
    return datetime.fromtimestamp(path.stat().st_mtime).replace(second=0, microsecond=0)


# ---------------------------------------------------------------- ways to reach a phone
def _post(url: str, body: dict) -> None:
    request = urllib.request.Request(url, json.dumps(body, ensure_ascii=False).encode("utf-8"), {"Content-Type": "application/json; charset=utf-8"})
    with urllib.request.urlopen(request, timeout=15) as answer:
        answer.read()


def ntfy(address: str) -> Callable[[dict], None]:
    """``address`` is https://server/topic. Whoever knows the topic reads the messages, so its name must be hard to guess."""
    server, topic = address.rstrip("/").rsplit("/", 1)
    return lambda m: _post(server, {"topic": topic, "title": m["title"], "message": m["text"], "priority": 5 if m["lamp"] == "alarm" else 3})


def telegram(token: str, chat: str) -> Callable[[dict], None]:
    return lambda m: _post(f"https://api.telegram.org/bot{token}/sendMessage", {"chat_id": chat, "text": f"{m['title']}\n{m['text']}"})


def webhook(url: str) -> Callable[[dict], None]:
    """Any other service (a home hub, a company's Zalo account): it gets title, text, hive, lamp and time as JSON."""
    return lambda m: _post(url, m)


def screen(message: dict) -> None:
    print(f"[{message['time']}] {message['title']}\n    " + message["text"].replace("\n", "\n    "), flush=True)


def senders(env: dict | None = None) -> dict[str, Callable[[dict], None]]:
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
        words = SAY[lamp] if lamp != "ok" else ("chưa cần mở", "Tiếng vẫn giống lúc khỏe. Giữ lịch mở định kỳ.")
    held = colours[-STEADY:]
    steady = held[-1] if len(held) == STEADY and len(set(held)) == 1 and held[-1] != "none" else None
    return {"lamp": lamp, "do": words[0], "how": words[1], "steady": steady, "score": v["score"], "recordings": v["recordings"], "last": last}


class Station:
    """``analyzer`` needs ``analyze(samples, rate, with_picture=False)`` and ``card``; ``send`` names the ways to reach a phone."""

    def __init__(self, yard: Path, analyzer, send: dict[str, Callable[[dict], None]] | None = None, now: Callable[[], datetime] = datetime.now, morning: int | None = 6):
        self.yard, self.analyzer, self.send, self.now, self.morning = Path(yard), analyzer, dict(send or {}), now, morning
        self.rules = {**RULES, **analyzer.card.get("rules", {})}
        self.book = read_book(self.yard)
        self.book.setdefault("waiting", [])

    def save(self) -> None:
        target = self.yard / BOOK
        part = target.with_suffix(".tam")
        part.write_text(json.dumps(self.book, ensure_ascii=False, indent=1), encoding="utf-8")
        part.replace(target)   # a power cut leaves the old notebook, never half of a new one

    def files(self, hive: Path) -> list[tuple[Path, bool]]:
        found = [(p, False) for p in hive.iterdir()]
        if (hive / MARK_FOLDER).is_dir():
            found += [(p, True) for p in (hive / MARK_FOLDER).iterdir()]
        fresh = self.now().timestamp() - COPYING
        return sorted((p, m) for p, m in found if p.is_file() and p.suffix.lower() in SOUNDS and p.stat().st_mtime < fresh)

    def hear(self, path: Path, mark: bool) -> dict:
        """One recording through the model. A file that cannot be read is written down as such and not tried again."""
        entry = {"t": recorded_at(path).isoformat(timespec="minutes"), "mark": mark, "file": path.name, "size": path.stat().st_size}
        try:
            samples, rate = decode(path.read_bytes())
            v = self.analyzer.analyze(samples, rate, with_picture=False)["verdict"]
        except AudioError as fault:
            return {**entry, "score_raw": None, "fault": str(fault)}
        return {**entry, "score_raw": None if v["status"] == "nobee" else v["score_raw"], "status": v["status"]}

    def scan(self) -> list[dict]:
        """Read what is new, light the lamps, tell the keeper. Returns the messages of this pass."""
        now, messages = self.now(), []
        for folder in sorted(p for p in self.yard.iterdir() if p.is_dir() and not p.name.startswith((".", "_"))):
            hive = self.book["hives"].setdefault(folder.name, {"entries": [], "told": "ok", "quiet": False})
            known = {(e["file"], e["size"], bool(e["mark"])) for e in hive["entries"]}
            new = [self.hear(p, m) for p, m in self.files(folder) if (p.name, p.stat().st_size, m) not in known]
            hive["entries"] = sorted(hive["entries"] + new, key=lambda e: e["t"])
            state = lamp_of([e for e in hive["entries"] if e["score_raw"] is not None], self.rules, now)
            hive["now"] = {k: state[k] for k in ("lamp", "do", "how", "score", "recordings")}
            silent = state["last"] is not None and now - state["last"] > timedelta(hours=QUIET_HOURS)
            if silent and not hive["quiet"]:
                messages.append(self.message(folder.name, "none", state["do"], state["how"], now))
            hive["quiet"] = silent
            colour = state["steady"]
            if colour and not silent and colour != hive["told"]:
                if RANK[colour] > RANK[hive["told"]] or colour == "ok":   # from red to amber says nothing new: the hive is still to be watched
                    messages.append(self.message(folder.name, colour, *SAY[colour], now))
                hive["told"] = colour
        day = now.date().isoformat()
        if self.morning is not None and now.hour >= self.morning and self.book["hives"] and self.book.get("morning") != day:
            self.book["morning"] = day
            messages.append({"title": f"Việc hôm nay ở trại, {now:%d/%m}", "text": self.letter(), "hive": None, "lamp": self.worst(), "time": now.isoformat(timespec="minutes")})
        self.book["waiting"] = self.deliver(self.book["waiting"] + messages)
        self.save()
        return messages

    @staticmethod
    def message(hive: str, lamp: str, what: str, how: str, now: datetime) -> dict:
        return {"title": f"{hive}: {what}", "text": how, "hive": hive, "lamp": lamp, "time": now.isoformat(timespec="minutes")}

    def worst(self) -> str:
        return max((h["now"]["lamp"] for h in self.book["hives"].values() if "now" in h), key=RANK.__getitem__, default="none")

    def letter(self) -> str:
        """The whole yard in a few lines, the hives to open first."""
        by: dict[str, list[str]] = {k: [name for name, h in self.book["hives"].items() if h.get("now", {}).get("lamp") == k] for k in ("alarm", "watch", "none", "ok")}
        lines = [f"{head}: {', '.join(by[k])}." for k, head in (("alarm", "MỞ RA XEM trong 1-2 ngày"), ("watch", "GHI ÂM THÊM 1-2 ngày"), ("none", "Chưa đủ bản ghi"), ("ok", "Chưa cần mở")) if by[k]]
        return "\n".join([*lines, "Đây là lời nhắc, có thể sai. Mở tổ mới biết chắc."])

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
    told, held, out = "ok", [], []
    for s in series:
        held = [*held, LAMP[s["level"]] if s["recordings"] >= least else "none"][-STEADY:]
        if len(held) == STEADY and len(set(held)) == 1 and held[-1] not in ("none", told):
            if RANK[held[-1]] > RANK[told] or held[-1] == "ok":
                out.append((s["t"], held[-1]))
            told = held[-1]
    return out


def for_page(yard: Path) -> list[dict]:
    """The yard as the web page keeps a notebook: name, and time, score and mark of every recording."""
    return [{"id": f"tram:{name}", "name": name, "entries": [{"id": f"{name}/{e['file']}", "t": e["t"], "score_raw": e["score_raw"], "mark": bool(e["mark"]), "file": e["file"]}
             for e in h["entries"] if e["score_raw"] is not None]} for name, h in sorted(read_book(yard)["hives"].items())]
