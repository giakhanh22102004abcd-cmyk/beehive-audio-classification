"""The yard's station (src/beehive/station.py): when it speaks, when it keeps quiet, and that nothing is lost."""

from __future__ import annotations

import json
import os
import re
import threading
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from beehive import keeper
from beehive.inference import monitor
from beehive.station import BOOK, Station, flash, for_page, lamp_of, ntfy, recorded_at, senders, sound_of

ROOT = Path(__file__).resolve().parents[1]
NOW = datetime(2026, 7, 10, 9, 30)
RULES = json.loads((ROOT / "web" / "static" / "data" / "index.json").read_text(encoding="utf-8"))["rules"]  # the shipped lines


class Ear:
    """Stands in for the model: the loudness written into a file is its score."""

    card = {"rules": RULES}

    def analyze(self, y, sr, with_picture=False):
        return {"verdict": {"score_raw": round(float(np.sqrt(np.mean(np.square(y)))) * 10, 3), "status": "queenright"}}


class Reasoning(Ear):
    """The same, with a reason: the band 300-600 Hz carries the whole score, and speaks loudest in the third window."""

    def analyze(self, y, sr, with_picture=False):
        a = super().analyze(y, sr)
        z = a["verdict"]["score_raw"]
        squares = [[0.0] * 7 for _ in range(4)]
        squares[2][2] = z
        return {**a, "why": {"base": 0.0, "parts": [0, 0, z, 0, 0, 0, 0], "squares": squares}, "windows": [{"start": 5.0 * i} for i in range(4)]}


def record(path: Path, score: float, when: datetime | None = None) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    y = np.full(8000, score / 10, np.float32) * np.where(np.arange(8000) % 2, 1, -1)
    sf.write(path, y, 8000, subtype="FLOAT")
    old = ((when or NOW) - timedelta(minutes=5)).timestamp()
    os.utime(path, (old, old))


def fill(yard: Path, hive: str, scores: list[float], last: datetime = NOW, mark: float = 0.2) -> None:
    for k in range(3):
        record(yard / hive / "khoe" / f"{NOW - timedelta(days=9, hours=k):%Y%m%d_%H%M%S}.wav", mark)
    for k, score in enumerate(reversed(scores)):
        record(yard / hive / f"{last - timedelta(hours=k, minutes=10):%Y%m%d_%H%M%S}.wav", score)


@pytest.fixture
def yard(tmp_path):
    fill(tmp_path, "Tổ 1", [0.2] * 12)
    fill(tmp_path, "Tổ 4", [0.2] * 2 + [0.9] * 12)
    return tmp_path


def station(folder: Path, sent: list, now: datetime = NOW, morning: int | None = None) -> Station:
    return Station(folder, Ear(), {"test": sent.append}, now=lambda: now, morning=morning)


@pytest.mark.parametrize("name, when", [
    ("20260710_060000.wav", datetime(2026, 7, 10, 6, 0)),
    ("2026-07-10_06h05.ogg", datetime(2026, 7, 10, 6, 5)),
    ("REC 2026.07.10 18-45-02.flac", datetime(2026, 7, 10, 18, 45)),
])
def test_time_is_read_from_the_file_name(tmp_path, name, when):
    (tmp_path / name).write_bytes(b"x")
    assert recorded_at(tmp_path / name) == when


def test_time_falls_back_to_the_file_itself(tmp_path):
    f = tmp_path / "20269910_990000.wav"  # digits that are no date
    f.write_bytes(b"x")
    os.utime(f, (NOW.timestamp(), NOW.timestamp()))
    assert recorded_at(f) == NOW


def test_the_red_hive_is_told_once_and_the_calm_one_not_at_all(yard):
    sent: list = []
    station(yard, sent).scan()
    assert [(m["hive"], m["lamp"]) for m in sent] == [("Tổ 4", "alarm")]
    assert sent[0]["title"] == "Tổ 4: ong chúa có vấn đề" and "có thể nhầm" in sent[0]["text"]
    station(yard, sent).scan()  # a new process, the same yard: the notebook remembers
    assert len(sent) == 1


def test_a_red_message_says_the_four_things_and_where_to_listen(yard):
    """Which hive, what is suspected, why, what to do; then the recording and the seconds. The band stays in the notebook."""
    loud = NOW - timedelta(hours=4, minutes=10)
    record(yard / "Tổ 4" / f"{loud:%Y%m%d_%H%M%S}.wav", 1.4)   # the recording that says it most clearly
    sent: list = []
    s = Station(yard, Reasoning(), {"test": sent.append}, now=lambda: NOW, morning=None)
    s.scan()
    assert sent[0]["title"] == "Tổ 4: ong chúa có vấn đề"
    why, do, where, maybe = sent[0]["text"].split("\n")
    assert re.fullmatch(r"Vì sao: \d+ giờ nay đàn kêu khác (rõ|nhiều) so với lúc khỏe\.", why)
    assert do == "Làm gì: mở tổ hôm nay hoặc ngày mai. Tìm ong chúa, trứng mới, mũ chúa." and maybe == keeper.MAYBE
    assert where == f"Nghe thử: tệp {loud:%Y%m%d_%H%M%S}.wav, giây 10 đến 15."
    assert "Hz" not in sent[0]["text"]
    now = s.book["hives"]["Tổ 4"]["now"]
    assert now["band"] == "Vì sao: tiếng ở dải 300–600 Hz (cao vừa, cỡ giọng hát nữ) khác lúc khỏe nhiều nhất."
    assert s.book["hives"]["Tổ 1"]["now"]["why"] == ""   # a green lamp has nothing to explain
    assert re.search(r'"parts": \[ 0, 0, [\d.]+, 0, 0, 0, 0 \]', (yard / BOOK).read_text(encoding="utf-8"))
    entries = for_page(yard)[1]["entries"]
    assert monitor(entries, RULES)["why"][2] == pytest.approx(monitor(entries, RULES)["score"], abs=1e-3)
    assert entries[-1]["at"][2] == 10


def test_the_morning_letter_names_the_hives_whose_files_were_pressed(yard):
    s = station(yard, [])
    s.scan()
    assert "nén" not in s.letter()   # sound kept whole says nothing about files
    assert {e["dur"] for h in s.book["hives"].values() for e in h["entries"]} == {1.0}   # what the page needs to tell for itself
    for e in s.book["hives"]["Tổ 4"]["entries"]:
        e.update(file="a.mp3", size=240_000, dur=60.0)   # 32 kbit/s
    assert "Tệp nén mạnh quá, đèn kém chắc: Tổ 4. Đặt máy ghi lưu tệp WAV" in s.letter()


def test_a_hive_in_a_zone_is_named_with_it_and_a_tap_leads_to_it(tmp_path):
    fill(tmp_path, "Khu B/Tổ 7", [0.2] * 2 + [0.9] * 12)
    fill(tmp_path, "Khu B/Tổ 8", [0.2] * 12)
    fill(tmp_path, "Tổ 1", [0.2] * 12)   # a hive that stands in no zone
    sent: list = []
    s = Station(tmp_path, Ear(), {"test": sent.append}, now=lambda: NOW, morning=6, page="http://192.168.1.5:8000")
    s.scan()
    red, morning = sent
    assert (red["title"], red["hive"], red["zone"]) == ("Tổ 7, khu B: ong chúa có vấn đề", "Tổ 7", "Khu B")
    assert red["link"] == "http://192.168.1.5:8000/?to=tram%3AKhu%20B%2FT%E1%BB%95%207#mo-to"
    assert morning["title"] == "Trại hôm nay, 10/07: 1 tổ cần mở (khu B)" and morning["link"].endswith("/#hom-nay")
    lines = morning["text"].split("\n")
    assert lines[1].startswith("- Tổ 7, khu B: ") and "Chưa cần mở: Tổ 8, Tổ 1." in lines and lines[-1] == keeper.MAYBE
    assert [(h["id"], h["name"], h["zone"]) for h in for_page(tmp_path)] == [("tram:Khu B/Tổ 7", "Tổ 7", "Khu B"), ("tram:Khu B/Tổ 8", "Tổ 8", "Khu B"), ("tram:Tổ 1", "Tổ 1", "")]
    known = for_page(tmp_path)[0]["entries"]
    assert all(sound_of(tmp_path, "Khu B/Tổ 7", e["file"]).is_file() for e in known)


def test_a_hive_moved_into_a_zone_keeps_its_notebook(yard):
    station(yard, []).scan()
    was = json.loads((yard / BOOK).read_text(encoding="utf-8"))["hives"]["Tổ 4"]["entries"]
    (yard / "Khu A").mkdir()
    (yard / "Tổ 4").rename(yard / "Khu A" / "Tổ 4")
    sent: list = []
    s = station(yard, sent)
    s.scan()
    assert sorted(s.book["hives"]) == ["Khu A/Tổ 4", "Tổ 1"] and s.book["hives"]["Khu A/Tổ 4"]["entries"] == was
    assert sent == []   # already told about this one: moving it is no news


def test_only_recordings_of_the_notebook_can_be_played(yard):
    station(yard, []).scan()
    known = for_page(yard)[0]["entries"]
    assert all(sound_of(yard, "Tổ 1", e["file"]).is_file() for e in known)
    (yard / "Tổ 1" / "thư.txt").write_text("riêng", encoding="utf-8")
    assert [sound_of(yard, *x) for x in (("Tổ 1", "thư.txt"), ("Tổ 1", "../so-tram.json"), ("..", "x.wav"), ("Tổ 9", known[0]["file"]))] == [None] * 4


def test_a_lamp_that_wavers_does_not_ring(tmp_path):
    fill(tmp_path, "Tổ 2", [0.2] * 10)
    sent: list = []
    station(tmp_path, sent).scan()
    base = [0.2] * 10
    for k in range(6):  # one red recording, one calm one, and again: the daily mean crosses the line, never for three in a row
        later = NOW + timedelta(hours=k + 1)
        base.append(4.0 if k % 2 == 0 else -3.4)
        record(tmp_path / "Tổ 2" / f"{later - timedelta(minutes=10):%Y%m%d_%H%M%S}.wav", abs(base[-1]), later)
        station(tmp_path, sent, later).scan()
    colours = [m["lamp"] for m in sent]
    assert colours.count("alarm") <= 1 and "ok" not in colours


def test_too_few_recordings_light_no_lamp(tmp_path):
    fill(tmp_path, "Tổ 3", [0.9] * (RULES["monitor_min_recordings"] - 1))
    sent: list = []
    s = station(tmp_path, sent)
    s.scan()
    assert sent == [] and s.book["hives"]["Tổ 3"]["now"]["lamp"] == "none"


def test_a_silent_recorder_is_reported_once(tmp_path):
    fill(tmp_path, "Tổ 5", [0.2] * 10, last=NOW - timedelta(days=2))
    sent: list = []
    station(tmp_path, sent).scan()
    station(tmp_path, sent, NOW + timedelta(hours=5)).scan()
    assert [m["title"] for m in sent] == ["Tổ 5: không có bản ghi"]


def test_a_broken_file_is_noted_and_the_rest_goes_on(yard):
    bad = yard / "Tổ 1" / "20260710_080000.wav"
    bad.write_bytes(b"not a sound")
    os.utime(bad, (NOW.timestamp() - 300,) * 2)
    s = station(yard, [])
    s.scan()
    entry = next(e for e in s.book["hives"]["Tổ 1"]["entries"] if e["file"] == bad.name)
    assert entry["score_raw"] is None and "Không đọc được" in entry["fault"]
    assert s.book["hives"]["Tổ 1"]["now"]["lamp"] == "ok"


def test_a_file_still_being_copied_waits(yard):
    fresh = yard / "Tổ 1" / "20260710_092500.wav"
    record(fresh, 0.2)
    os.utime(fresh, (NOW.timestamp() - 2,) * 2)
    s = station(yard, [])
    s.scan()
    assert fresh.name not in {e["file"] for e in s.book["hives"]["Tổ 1"]["entries"]}


def test_a_message_waits_for_the_network_on_the_way_that_failed_only(yard):
    good: list = []
    down = {"now": True}

    def shaky(m):
        if down["now"]:
            raise OSError("no network")
        good.append(("shaky", m["title"]))

    def make():
        return Station(yard, Ear(), {"screen": lambda m: good.append(("screen", m["title"])), "phone": shaky}, now=lambda: NOW, morning=None)

    make().scan()
    assert good == [("screen", "Tổ 4: ong chúa có vấn đề")]
    assert json.loads((yard / BOOK).read_text(encoding="utf-8"))["waiting"][0]["to"] == ["phone"]
    down["now"] = False
    make().scan()
    assert good == [("screen", "Tổ 4: ong chúa có vấn đề"), ("shaky", "Tổ 4: ong chúa có vấn đề")]
    assert json.loads((yard / BOOK).read_text(encoding="utf-8"))["waiting"] == []


def test_the_morning_list_comes_once_a_day_with_the_red_hives_first(yard):
    sent: list = []
    station(yard, sent, morning=6).scan()
    station(yard, sent, NOW + timedelta(hours=2), morning=6).scan()
    lists = [m for m in sent if m["hive"] is None]
    assert len(lists) == 1
    lines = lists[0]["text"].split("\n")
    assert lines[0].startswith("MỞ TỔ hôm nay hoặc ngày mai") and lines[1].startswith("- Tổ 4: ") and lines[3] == "Chưa cần mở: Tổ 1." and "có thể nhầm" in lines[-1]


def test_ntfy_gets_vietnamese_in_the_body():
    got: list = []

    class Catch(BaseHTTPRequestHandler):
        def do_POST(self):
            got.append((self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
            self.send_response(200)
            self.end_headers()

        def log_message(self, *a):
            pass

    server = HTTPServer(("127.0.0.1", 0), Catch)
    threading.Thread(target=server.handle_request, daemon=True).start()
    os.environ["NO_PROXY"] = os.environ["no_proxy"] = "127.0.0.1"
    ntfy(f"http://127.0.0.1:{server.server_port}/trai-ong-7f3k")({"title": "Tổ 4: ong chúa có vấn đề", "text": "Tìm ong chúa.", "lamp": "alarm", "link": "http://192.168.1.5:8000/#mo-to"})
    assert got == [("/", {"topic": "trai-ong-7f3k", "title": "Tổ 4: ong chúa có vấn đề", "message": "Tìm ong chúa.", "priority": 5, "click": "http://192.168.1.5:8000/#mo-to"})]


def test_senders_come_from_the_environment_only():
    assert senders({}) == {}
    assert list(senders({"NGHE_TO_NTFY": "https://ntfy.sh/a", "NGHE_TO_TELEGRAM_TOKEN": "1:x", "NGHE_TO_TELEGRAM_CHAT": "2", "NGHE_TO_WEBHOOK": "https://a.example/b"})) == ["ntfy", "telegram", "webhook"]


def test_the_page_gets_the_yard_as_a_notebook(yard):
    station(yard, []).scan()
    hives = for_page(yard)
    assert [h["name"] for h in hives] == ["Tổ 1", "Tổ 4"]
    v = monitor(hives[1]["entries"], RULES)
    assert v["status"] == "alarm" and v["mark_recordings"] == 3


def real_hives() -> list[dict]:
    return json.loads((ROOT / "web" / "static" / "data" / "hives.json").read_text(encoding="utf-8"))["hives"]


def test_the_lamp_is_the_notebooks_own_verdict():
    for h in real_hives():
        entries = [{"t": t, "score_raw": z, "mark": bool(m)} for t, z, m in zip(h["t"], h["hourly"], h["baseline"])]
        v = monitor(entries, RULES)
        state = lamp_of(entries, RULES, datetime.fromisoformat(h["to"]))
        if v["recordings"] >= RULES["monitor_min_recordings"]:
            assert state["lamp"] == {"queenright": "ok", "watch": "watch", "alarm": "alarm"}[v["status"]]


def test_the_messages_told_in_the_guide():
    """docs/tram_o_trai.md says how often the phone would have rung for the four real hives, and how often for nothing."""
    guide = (ROOT / "docs" / "tram_o_trai.md").read_text(encoding="utf-8")
    all_warned = all_wrong = 0
    waits = []
    for h in real_hives():
        entries = [{"t": t, "score_raw": z, "mark": bool(m)} for t, z, m in zip(h["t"], h["hourly"], h["baseline"])]
        series = monitor(entries, RULES)["series"]
        rung = flash(series, RULES["monitor_min_recordings"])
        turns = sum(a["level"] != b["level"] for a, b in zip(series, series[1:]))
        days = (datetime.fromisoformat(series[-1]["t"]) - datetime.fromisoformat(series[0]["t"])).total_seconds() / 86400
        truth = dict(zip(h["t"], h["status"]))
        lost = datetime.fromisoformat(next(e["t"] for e in h["events"] if e["kind"] == "queen_removed"))
        warned = [(t, c) for t, c in rung if c != "ok"]
        wrong = [t for t, _ in warned if truth[t] in (0, 3)]
        first, colour = next((t, c) for t, c in warned if truth[t] in (1, 2))
        wait = round((datetime.fromisoformat(first) - lost).total_seconds() / 3600)
        words = keeper.WORDS[colour][0]
        row = f"| {h['id']} | {round(days)} ngày | {turns} | {len(rung)} | {len(warned)} | {len(wrong)} | {wait} giờ, {words} |"
        assert row in guide, row
        all_warned, all_wrong = all_warned + len(warned), all_wrong + len(wrong)
        waits.append(wait)
    assert f"chậm nhất sau {max(waits)} giờ" in guide and f"{all_wrong} trong {all_warned} lời nhắc là nhầm" in guide
