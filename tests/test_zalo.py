"""The way to Zalo (src/beehive/ways.py) and its part of the three questions (scripts/mo_tram.py), against a stand-in that answers as the
service's own pages say it does: https://bot.zapps.me/docs/, read on 27/12/2026. Nothing here has met the real Zalo: that takes a bot
of one's own, and nobody in the team has one yet.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import socket
import sys
import threading
from datetime import datetime, timedelta
from email import message_from_bytes
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from urllib.parse import unquote

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
import mo_tram  # noqa: E402

from beehive import ways  # noqa: E402
from beehive.station import BOOK, Station  # noqa: E402

KEY, LINK = "123456789:abc123xyz-Q_", "http://192.168.1.5:8000/?to=tram%3AKhu%20B%2FTo%204#mo-to"
RED = {"title": "Tổ 4, khu B: ong chúa có vấn đề", "text": "Vì sao: 2 ngày nay đàn kêu khác nhiều so với lúc khỏe.\nLàm gì: mở tổ hôm nay hoặc ngày mai.", "lamp": "alarm", "time": "2026-12-27T06:30", "link": LINK}


class Zalo(BaseHTTPRequestHandler):
    def say(self, code: int = 0, words: str = "", result: dict | None = None) -> None:
        body = json.dumps({"ok": False, "error_code": code, "description": words} if code else {"ok": True, "result": result or {"message_id": "82599fa32f56d00e8941", "date": 1749632637199}}, ensure_ascii=False)
        self.send_response(code if code and self.server.loud else 200)   # the pages do not say which HTTP code comes with a refusal
        self.end_headers()
        self.wfile.write((self.server.instead or body).encode("utf-8"))

    def do_POST(self) -> None:
        s, raw = self.server, self.rfile.read(int(self.headers["Content-Length"]))
        key, what = re.fullmatch(r"/bot([^/]+)/(\w+)", self.path).groups()
        if unquote(key) != KEY:
            return self.say(401, "Token không hợp lệ")
        if what == "getMe":
            return self.say(result={"id": "1459232241454765289", "account_name": "bot.VDKyGxQvc", "account_type": "BASIC", "can_join_groups": False})
        if what == "getUpdates":
            who = s.writers.pop(0) if s.writers else None
            if not who:
                return self.say(408, "Request timeout")
            return self.say(result={"event_name": "message.text.received", "message": {"message_id": "2d75", "date": 1750316131602, "message_type": "CHAT_TEXT", "text": "alo",
                                                                                       "from": {"id": who[0], "display_name": who[1], "is_bot": False}, "chat": {"id": who[0], "chat_type": "PRIVATE"}}})
        if self.headers["Content-Type"].startswith("multipart/form-data"):
            parts = message_from_bytes(b"Content-Type: " + self.headers["Content-Type"].encode() + b"\r\n\r\n" + raw).get_payload()
            sent = {p.get_param("name", header="content-disposition"): p.get_payload(decode=True) for p in parts}
            sent = {k: v if k == "file" else v.decode("utf-8") for k, v in sent.items()}
        else:
            sent = json.loads(raw)
        code = (400 if not isinstance(sent.get("chat_id"), str) or what == "sendMessage" and not 0 < len(sent["text"]) <= 2000
                else 432 if what == "sendFile" and not sent["file_name"].endswith(".mp3") else s.refuses.get(sent["chat_id"], 0))
        if not code:
            s.got.append((what, sent))
        return self.say(code, "Bot không được phép gửi tin nhắn tới chat_id này" if code == 422 else "Không gửi được" if code else "")

    def log_message(self, *a) -> None:
        pass


class Deaf:
    """A station's ears, for a test that hears nothing."""

    card: dict = {"rules": {}}


@pytest.fixture
def zalo(monkeypatch, tmp_path):
    server = HTTPServer(("127.0.0.1", 0), Zalo)
    server.got, server.writers, server.refuses, server.loud, server.instead = [], [], {}, False, ""
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setattr(ways, "ZALO", f"http://127.0.0.1:{server.server_port}")
    for name, value in {"NO_PROXY": "127.0.0.1", "no_proxy": "127.0.0.1", "NGHE_TO_CAI_DAT": str(tmp_path / "cai-dat"), "APPDATA": str(tmp_path / "AppData")}.items():
        monkeypatch.setenv(name, value)
    for name in ("NTFY", "KHOA", "ZALO_TOKEN", "ZALO_CHAT", "TELEGRAM_TOKEN", "WEBHOOK", "GUI_TIENG", "TRAI", "MA", "THE", "DIA_CHI"):
        monkeypatch.setenv(f"NGHE_TO_{name}", "")   # so that what the setup and the station put there is gone again after the test
        monkeypatch.delenv(f"NGHE_TO_{name}")
    yield server
    server.shutdown()


def test_the_same_words_with_the_title_in_the_colour_of_the_lamp(zalo):
    ways.zalo(KEY, "6ede")(RED)
    ways.zalo(KEY, "6ede")({**RED, "lamp": "none", "title": "Trạm im từ 09:00 🐝", "link": ""})
    (what, first), (_, second) = zalo.got
    assert what == "sendMessage" and first["chat_id"] == "6ede" and first["text"] == f"{RED['title']}\n{RED['text']}\n{LINK}"
    assert first["text_styles"] == [{"start": 0, "len": len(RED["title"]), "st": ["b", "c_db342e"]}]
    assert second["text_styles"] == [{"start": 0, "len": len("Trạm im từ 09:00 ") + 2, "st": ["b"]}] and second["text"].endswith("ngày mai.")   # a bee counts as two


def test_a_long_message_loses_whole_lines_and_never_the_way_to_the_hive(zalo):
    lines = [f"- Tổ {k}, khu A: 2 ngày nay đàn kêu khác nhiều so với lúc khỏe." for k in range(80)]
    ways.zalo(KEY, "6ede")({**RED, "text": "\n".join(lines)})
    text = zalo.got[0][1]["text"]
    kept = text.split("\n")
    assert 1900 < len(text) <= 2000 and kept[-2:] == ["…", LINK] and kept[1:-2] == lines[: len(kept) - 3]


@pytest.mark.parametrize("loud", [False, True])
def test_what_zalo_refuses(zalo, tmp_path, capsys, loud):
    """A phone that is gone or has blocked the bot loses its message and nobody else does; what may pass is kept and tried again; and the
    key is never shown, on the screen or in the notebook."""
    zalo.loud = loud
    env = {"NGHE_TO_ZALO_TOKEN": KEY, "NGHE_TO_ZALO_CHAT": "a1, b2 ,c3,a1"}
    s = Station(tmp_path, Deaf(), ways.senders(env))
    assert list(s.send) == ["zalo", "zalo 2", "zalo 3"]
    zalo.refuses = {"b2": 422, "c3": 429}
    left = s.deliver([RED])
    assert [m["chat_id"] for _, m in zalo.got] == ["a1"] and [m["to"] for m in left] == [["zalo 3"]]
    said = capsys.readouterr().out
    assert "zalo 2 không nhận tin" in said and "422: Bot không được phép gửi" in said and "zalo 3 đang từ chối trạm (429" in said
    assert s.deliver(left) == left and capsys.readouterr().out == ""      # told once
    zalo.refuses = {}
    assert s.deliver(left) == [] and [m["chat_id"] for _, m in zalo.got] == ["a1", "c3"]
    wrong = Station(tmp_path, Deaf(), ways.senders({**env, "NGHE_TO_ZALO_TOKEN": "999:khong-dung", "NGHE_TO_ZALO_CHAT": "a1"}))
    wrong.book["waiting"] = wrong.deliver([RED])
    wrong.save()
    said = capsys.readouterr().out
    assert len(wrong.book["waiting"]) == 1 and "401: Token không hợp lệ" in said and "khong-dung" not in said + (tmp_path / BOOK).read_text(encoding="utf-8")


def test_a_network_that_answers_for_zalo_or_not_at_all_costs_no_message(zalo, tmp_path, monkeypatch):
    s = Station(tmp_path, Deaf(), {"zalo": ways.zalo(KEY, "a1")})
    zalo.instead = "<html>Đăng nhập Wi-Fi</html>"
    assert len(s.deliver([RED])) == 1
    zalo.instead = ""
    monkeypatch.setattr(ways, "ZALO", "http://127.0.0.1:9")
    assert len(s.deliver([RED])) == 1 and s.still_here(datetime(2026, 12, 27, 9)) == [] and "silent" not in s.book   # Zalo keeps no message for later
    s.leave()


def test_the_sound_goes_as_a_file_and_only_when_asked_for(zalo):
    env = {"NGHE_TO_ZALO_TOKEN": KEY, "NGHE_TO_ZALO_CHAT": "a1"}
    assert ways.senders(env)["zalo"].hear is None
    ways.senders({**env, "NGHE_TO_GUI_TIENG": "1"})["zalo"].hear(RED, b"\xff\xfb\x90 sound \r\n--of-- bees")
    what, sent = zalo.got[0]
    assert what == "sendFile" and sent == {"chat_id": "a1", "caption": "Tổ 4, khu B: nghe thử, lúc khỏe rồi lúc máy báo", "file_name": "nghe-thu.mp3", "file": b"\xff\xfb\x90 sound \r\n--of-- bees"}


def free() -> str:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return str(s.getsockname()[1])


def record(hive: Path, k: int, name: str, mark: bool = False) -> None:
    at = datetime.now() - timedelta(days=5 * mark, hours=k, minutes=10)
    path = hive / ("khoe" if mark else "") / f"{at:%Y%m%d_%H%M%S}.ogg"
    shutil.copyfile(ROOT / "web" / "static" / "samples" / f"{name}.ogg", path)
    os.utime(path, (at.timestamp(),) * 2)


def test_a_keeper_with_nothing_but_zalo_sets_the_station_up(zalo, tmp_path, monkeypatch, capsys):
    """Yard, Zalo, the key (wrong first), a word from each of two phones; then a hive loses its queen and both are told."""
    pytest.importorskip("uvicorn")
    pytest.importorskip("soundfile")
    yard = tmp_path / "trại ong"
    zalo.writers = [None, ("a1", "Cô Lan"), ("b2", "Chú Tư")]        # nobody has written yet when the station first asks
    left = [str(yard), "3", "2", "123456789", f" {KEY} ", "c", "c", "c", "k", "k", *(["k"] if mo_tram.WINDOWS else [])]
    monkeypatch.setattr("builtins.input", lambda question: print(question) or left.pop(0))
    monkeypatch.setattr(sys, "argv", ["mo_tram.py", "--hoi-lai", "--mot-lan", "--cong", free()])
    assert mo_tram.main() == 0 and not left
    said = capsys.readouterr().out
    assert "Zalo không nhận mã này" in said and "Đã gửi tin thử cho Cô Lan" in said and "Chú Tư" in said and "Zalo không báo được" in said and KEY not in said
    kept = json.loads((tmp_path / "cai-dat" / "tram.json").read_text(encoding="utf-8"))
    assert kept == {"trai": str(yard), "kenh": "", "zalo": {"ma": KEY, "may": {"a1": "Cô Lan", "b2": "Chú Tư"}}}
    assert [m["text"].split("\n")[0] for _, m in zalo.got[:2]] == ["Nghe Tổ: tin thử"] * 2
    for k in range(4):
        record(yard / "To 2", k, "s3-queenright0-2", mark=True)
    for k in range(12):
        record(yard / "To 2", k, "s3-queenless1-1")
    zalo.got.clear()
    monkeypatch.setattr(sys, "argv", ["mo_tram.py", "--khong-hoi", "--mot-lan", "--cong", free()])
    assert mo_tram.main() == 0
    told = [(m["chat_id"], m["text"]) for _, m in zalo.got if m["text"].startswith("Tổ 2: ong chúa có vấn đề\n")]
    assert [chat for chat, _ in told] == ["a1", "b2"] and all("Vì sao:" in text and "Làm gì:" in text and "\nhttp://" in text for _, text in told)
    assert KEY not in (yard / BOOK).read_text(encoding="utf-8")
