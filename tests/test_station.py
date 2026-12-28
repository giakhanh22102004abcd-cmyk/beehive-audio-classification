"""The yard's station (src/beehive/station.py): when it speaks, when it keeps quiet, and that nothing is lost."""

from __future__ import annotations

import base64
import errno
import io
import json
import os
import random
import re
import shutil
import socket
import threading
import time
import urllib.error
from collections import namedtuple
from contextlib import suppress
from datetime import datetime, timedelta
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from beehive import keeper, openings
from beehive.inference import monitor
from beehive.station import BOOK, SPARE, STANDS, Station, clip, flash, for_page, lamp_of, lately, recorded_at, sound_of, stamp_of, written
from beehive.ways import ntfy, senders, telegram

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
    why, do, where, thin, maybe = sent[0]["text"].split("\n")
    assert re.fullmatch(r"Vì sao: \d+ giờ nay đàn kêu khác (rõ|nhiều) so với lúc khỏe\.", why)
    assert do == "Làm gì: mở tổ hôm nay hoặc ngày mai. Tìm ong chúa, trứng mới, mũ chúa." and maybe == keeper.MAYBE
    assert where == f"Nghe thử: tệp {loud:%Y%m%d_%H%M%S}.wav, giây 10 đến 15."
    assert "Hz" not in sent[0]["text"]
    assert thin == "Đèn chưa chắc lắm: tiếng lúc khỏe mới có 3 trong 12 bản."    # round 36; with six it says no more of it
    for k in range(3, 6):
        record(yard / "Tổ 4" / "khoe" / f"{NOW - timedelta(days=9, hours=k):%Y%m%d_%H%M%S}.wav", 0.2)
    again: list = []
    Station(yard, Reasoning(), {"test": again.append}, now=lambda: NOW, morning=None).scan()
    assert not s.book["hives"]["Tổ 1"]["now"].get("thin") and all("chưa chắc" not in m["text"] for m in again)
    now = s.book["hives"]["Tổ 4"]["now"]
    assert now["band"] == "Vì sao: tiếng ở dải 300–600 Hz (cao vừa, cỡ giọng hát nữ) khác lúc khỏe nhiều nhất."
    assert s.book["hives"]["Tổ 1"]["now"]["why"] == ""   # a green lamp has nothing to explain
    assert re.search(r'^{"t": .*"parts": \[0, 0, [\d.]+, 0, 0, 0, 0\].*},?$', (yard / BOOK).read_text(encoding="utf-8"), re.M)   # a line for every recording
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


def test_a_fresh_healthy_sound_is_asked_about_once(tmp_path):
    """With an engine or heavy rain in it the lamp is wrong ever after (round 34), so the keeper is asked while he still remembers the day."""
    healthy = lambda hive, hours, end: [record(tmp_path / hive / "khoe" / f"{end - timedelta(hours=k):%Y%m%d_%H%M%S}.wav", 0.2, end) for k in range(hours)]  # noqa: E731
    healthy("Khu A/To 1", 5, NOW - timedelta(hours=16))
    s = station(tmp_path, [])
    assert s.scan() == []                                                  # five hours and nothing after them: more may be on its way
    record(tmp_path / "Khu A" / "To 1" / f"{NOW - timedelta(hours=2):%Y%m%d_%H%M%S}.wav", 0.2)
    (told,) = s.scan()
    assert (told["title"], told["lamp"]) == ("Tổ 1, khu A: đã có tiếng lúc khỏe", "none")
    assert told["text"].startswith("5 bản, từ 13:30 đến 17:30 ngày 09/07. Mới 5 trong 12 bản nên đèn chưa chắc: tổ còn khỏe thì ghi thêm cho đủ. ") and "máy nổ" in told["text"] and "“khoe”" in told["text"]
    assert s.scan() == station(tmp_path, []).scan() == []                  # once, and not again after a power cut
    book = json.loads((tmp_path / BOOK).read_text(encoding="utf-8"))
    del book["hives"]["Khu A/To 1"]["marked"]                              # a notebook from before the station asked
    (tmp_path / BOOK).write_text(json.dumps(book), encoding="utf-8")
    assert station(tmp_path, []).scan() == []
    later = NOW + timedelta(days=1)
    shutil.rmtree(tmp_path / "Khu A" / "To 1" / "khoe")                    # it was noisy: recorded again, and asked about again
    healthy("Khu A/To 1", 12, later)
    (again,) = station(tmp_path, [], later).scan()
    assert again["text"].startswith("12 bản, từ 22:30 ngày 10/07 đến 09:30 ngày 11/07. ") and "chưa chắc" not in again["text"]
    for k in (2, 3, 4, 5):
        healthy(f"Khu A/To {k}", 12, later)
    (all_,) = station(tmp_path, [], later).scan()                          # a whole zone at once is one message, with the question once
    assert all_["title"] == "4 tổ (khu A): đã có tiếng lúc khỏe" and all_["text"].count("máy nổ") == 1 and all_["text"].count("12 bản") == 4
    healthy("Khu A/To 6", 12, later - timedelta(days=5))                   # a card from last week: nobody remembers that day any more
    assert not [m for m in station(tmp_path, [], later).scan() if "tiếng lúc khỏe" in m["title"]]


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


def test_a_hive_that_the_machine_cannot_hear_is_no_hive_that_waits_for_recordings(tmp_path):
    """The recorder of one has stopped, the other records nothing but noise. The phone rings once for each; every morning after that the list
    still sends the keeper there, with the reason, until the machine hears them again."""
    class Deaf(Ear):
        def analyze(self, y, sr, with_picture=False):
            a = super().analyze(y, sr)
            return a if a["verdict"]["score_raw"] < 3 else {"verdict": {"score_raw": None, "status": "nobee"}}

    fill(tmp_path / "Khu A", "Tổ 1", [0.2] * 12)
    fill(tmp_path / "Khu A", "Tổ 2", [0.2] * 10, last=NOW - timedelta(days=2))
    fill(tmp_path / "Khu A", "Tổ 5", [0.2] * 10, last=NOW - timedelta(days=2))
    fill(tmp_path / "Khu B", "Tổ 3", [0.2] * 10 + [5.0] * 40)
    fill(tmp_path / "Khu B", "Tổ 4", [0.2] * 3)
    sent: list = []
    s = Station(tmp_path, Deaf(), {"test": sent.append}, now=lambda: NOW, morning=6)
    s.scan()
    assert sorted(m["title"] for m in sent[:-1]) == ["Tổ 2, khu A: không có bản ghi", "Tổ 3, khu B: không nghe rõ ong", "Tổ 5, khu A: không có bản ghi"]
    for day in range(2):
        letter = sent[-1]
        assert letter["title"].endswith("chưa tổ nào phải mở, 3 tổ máy không nghe được") and letter["lamp"] == "watch", letter
        assert letter["text"].split("\n")[:3] == [
            "MÁY KHÔNG NGHE ĐƯỢC TỔ, ra xem cửa tổ rồi xem máy ghi:",
            "- Tổ 2, khu A; Tổ 5, khu A: Không có bản ghi mới từ 09:20 ngày 08/07.",
            "- Tổ 3, khu B: Máy vẫn ghi, mà từ 17:20 ngày 08/07 không bản nào nghe rõ tiếng ong."]
        assert ("Chưa đủ bản ghi: Tổ 4." in letter["text"]) == (day == 0)
        if day == 0:
            for hive in ("Khu A/Tổ 1", "Khu B/Tổ 4", "Khu B/Tổ 3"):
                for k in range(20):
                    record(tmp_path / hive / f"{NOW + timedelta(hours=23 - k):%Y%m%d_%H%M%S}.wav", 5.0 if hive.endswith("3") else 0.2, NOW + timedelta(hours=23 - k))
            again = Station(tmp_path, Deaf(), {"test": sent.append}, now=lambda: NOW + timedelta(hours=23), morning=6)
            again.scan()
    assert len(sent) == 5


def test_a_broken_file_is_noted_and_the_rest_goes_on(yard):
    bad = yard / "Tổ 1" / "20260710_080000.wav"
    bad.write_bytes(b"not a sound")
    os.utime(bad, (NOW.timestamp() - 300,) * 2)
    s = station(yard, [])
    s.scan()
    entry = next(e for e in s.book["hives"]["Tổ 1"]["entries"] if e["file"] == bad.name)
    assert entry["score_raw"] is None and "Không đọc được" in entry["fault"]
    assert s.book["hives"]["Tổ 1"]["now"]["lamp"] == "ok"


def test_a_card_full_of_broken_files_costs_the_yard_nothing(yard):
    """A failing card, a recorder that lost its power: every file is heard or noted once, and the pass comes to its end."""
    from .broken import files

    b = io.BytesIO()
    sf.write(b, np.full(8000 * 20, 0.02, np.float32), 8000, format="FLAC", subtype="PCM_16")
    lost = bytearray(b.getvalue())
    lost[21], lost[22:26] = lost[21] & 0xF0, bytes(4)          # never finished: it does not say how long it is
    broken = {**files(), "mat dien.flac": bytes(lost)}
    names = {}
    for k, (name, data) in enumerate(broken.items()):
        path = yard / "Tổ 1" / f"{NOW - timedelta(minutes=k + 10):%Y%m%d_%H%M%S}x{Path(name).suffix}"
        path.write_bytes(data)
        os.utime(path, (NOW.timestamp() - 300,) * 2)
        names[path.name] = name
    s = station(yard, [])
    s.scan()
    found = {names[e["file"]]: e for e in s.book["hives"]["Tổ 1"]["entries"] if e["file"] in names}
    assert len(found) == len(broken) == sum(e["file"] in names for e in s.book["hives"]["Tổ 1"]["entries"])   # once each, not once for every hour that a wrong header claims
    assert found["mat dien.flac"]["score_raw"] is not None and found["do dang.wav"]["score_raw"] is not None
    assert all(e["score_raw"] is not None or e["fault"] for e in found.values()) and "tệp bị hỏng" in found["tan so 100000007.wav"]["fault"]
    before = s.book["hives"]["Tổ 4"]["now"]["lamp"]
    s.scan()
    assert before == s.book["hives"]["Tổ 4"]["now"]["lamp"] == "alarm" and "thư mục khác" not in str(found)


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


def test_without_a_network_each_way_is_tried_once_a_pass(yard):
    """A try takes a quarter of a minute when nobody answers: twelve waiting messages must not hold up the hearing."""
    tries: list = []

    def dead(m):
        tries.append(m["title"])
        raise TimeoutError

    s = Station(yard, Ear(), {"phone": dead}, now=lambda: NOW, morning=6)
    s.book["waiting"] = [{"title": f"cũ {k}", "text": "", "to": ["phone"]} for k in range(12)]
    s.scan()
    assert tries == ["cũ 0"] and [m["title"] for m in s.book["waiting"]][:12] == [f"cũ {k}" for k in range(12)] and len(s.book["waiting"]) == 14


# ---------------------------------------------------------------- left alone for months
def test_a_year_of_one_hive_is_read_in_a_moment():
    """The lamp of one hive after a year of hourly recordings. It took 93 seconds when every hour looked back over the whole year."""
    random.seed(1)
    year = [{"t": (NOW - timedelta(hours=k)).isoformat(timespec="minutes"), "mark": k > 8748, "score_raw": random.gauss(0.1, 0.3)} for k in range(8760, 0, -1)]
    began = time.perf_counter()
    whole, recent = lamp_of(year, RULES, NOW), lamp_of(lately(year), RULES, NOW)
    assert time.perf_counter() - began < 10
    assert (recent["lamp"], recent["score"], recent["recordings"]) == (whole["lamp"], whole["score"], whole["recordings"])   # six weeks say the same as the year


def test_a_share_that_is_away_stops_nothing_and_is_told_once(yard):
    sent: list = []
    s = station(yard, sent)
    s.turn()
    assert len(sent) == 1
    yard.rename(yard.with_name("đi rồi"))
    for _ in range(STANDS + 2):
        s.turn()
    assert [m["title"] for m in sent[1:]] == ["Trạm không nghe được trại"] and "ổ đĩa, dây cắm và đường mạng" in sent[1]["text"]
    yard.with_name("đi rồi").rename(yard)
    s.turn()
    s.turn()
    assert [m["title"] for m in sent[2:]] == ["Trạm đã nghe lại được"]   # and the red hive, told before, is not told again


def test_a_disk_that_came_loose_is_not_a_calm_yard(yard):
    """An unplugged disk leaves an empty folder. Nothing may be written there, and no hive may stay green on it."""
    sent: list = []
    s = station(yard, sent)
    s.turn()
    away = yard.with_name("ổ đĩa")
    yard.rename(away)
    yard.mkdir()
    for _ in range(STANDS):
        s.turn()
    assert list(yard.iterdir()) == [] and sent[-1]["title"] == "Trạm không nghe được trại"


def test_a_hive_whose_folder_is_gone_is_told_and_leaves_the_list(yard):
    sent: list = []
    s = station(yard, sent)
    s.scan()
    shutil.rmtree(yard / "Tổ 4")
    for _ in range(STANDS + 1):
        s.scan()
    assert [m["title"] for m in sent[1:]] == ["Tổ 4: không thấy thư mục"]
    assert "Tổ 4" not in s.letter() and [h["name"] for h in for_page(yard)] == ["Tổ 1"] and len(s.book["hives"]["Tổ 4"]["entries"]) == 17


def test_an_empty_zone_is_no_hive(yard):
    (yard / "Khu B").mkdir()
    (yard / "To 9").mkdir()
    s = station(yard, [])
    s.scan()
    assert sorted(s.book["hives"]) == ["To 9", "Tổ 1", "Tổ 4"]


def test_one_file_that_nobody_foresaw_stops_nothing(yard):
    class Odd(Ear):
        def analyze(self, y, sr, with_picture=False):
            a = super().analyze(y, sr)
            if a["verdict"]["score_raw"] > 2:
                raise ZeroDivisionError("division by zero")
            return a

    record(yard / "Tổ 1" / "20260710_080000.wav", 3.0)
    s = Station(yard, Odd(), {}, now=lambda: NOW, morning=None)
    s.scan()
    entry = next(e for e in s.book["hives"]["Tổ 1"]["entries"] if e["file"] == "20260710_080000.wav")
    assert entry["score_raw"] is None and "ZeroDivisionError" in entry["fault"] and s.book["hives"]["Tổ 1"]["now"]["lamp"] == "ok"


def test_many_hives_with_the_same_news_are_one_message(tmp_path):
    for n in range(1, 6):
        fill(tmp_path, f"Khu {'A' if n < 4 else 'B'}/To {n}", [0.2] * 2 + [0.9] * 12)
    fill(tmp_path, "Khu B/To 6", [0.2] * 12)
    sent: list = []
    station(tmp_path, sent).scan()
    assert [m["title"] for m in sent] == ["5 tổ (khu A, khu B): ong chúa có vấn đề"] and sent[0]["lamp"] == "alarm" and sent[0]["hive"] is None
    lines = sent[0]["text"].split("\n")
    assert len(lines) == 8 and lines[0].startswith("- Tổ 1, khu A: ") and lines[4].startswith("- Tổ 5, khu B: ") and "24 giờ khô ráo" in lines[5]
    assert lines[6].startswith("Làm gì: mở tổ") and lines[7] == keeper.MAYBE


def test_a_disk_that_fills_is_told_once(yard, monkeypatch):
    left = {"free": 400_000_000}
    monkeypatch.setattr(shutil, "disk_usage", lambda p: namedtuple("Room", "total used free")(10**9, 0, left["free"]))
    sent: list = []
    s = station(yard, sent)
    s.scan()
    pace = left["free"] / s.days_left(NOW)
    left["free"] = pace * 5.5
    s.scan()
    assert len(sent) == 1 and "Ổ đĩa của trạm còn chỗ cho khoảng 5 ngày ghi âm." in s.letter()   # soon: only in the morning
    for days in (2.5, 1.5, 0.5):
        left["free"] = pace * days
        s.scan()
    assert [m["title"] for m in sent[1:]] == ["Ổ đĩa của trạm sắp đầy"] and "khoảng 2 ngày" in sent[1]["text"] and "chưa tới một ngày" in s.letter()


def test_a_full_disk_loses_no_message(yard, monkeypatch, capsys):
    def full(path, text):
        raise OSError(28, "No space left on device")

    sent: list = []
    s = station(yard, sent)
    monkeypatch.setattr(Station, "put", staticmethod(full))
    for _ in range(STANDS):
        s.turn()
    assert [m["title"] for m in sent] == ["Tổ 4: ong chúa có vấn đề", "Trạm không nghe được trại"] and "đã đầy" in sent[1]["text"]
    assert capsys.readouterr().out.count("Lượt này không xong") == STANDS


def note(yard: Path, when: datetime, computer: str = "pi-khu-a", **hives) -> None:
    (yard / f"so-ghi-{computer}.json").write_text(json.dumps({"computer": computer, "t": when.isoformat(timespec="minutes"), "stopped": False,
                                                              "hives": {k.replace("_", " "): v for k, v in hives.items()}}), encoding="utf-8")


def test_a_dead_microphone_and_a_stopped_recorder_reach_the_phone(yard):
    sent: list = []
    s = station(yard, sent)
    note(yard, NOW, Tổ_1={"missed": 1, "fault": "Micro im lặng hoàn toàn."}, Tổ_4={"missed": 0, "fault": ""}, Tổ_9={"missed": 2, "fault": "Không thấy micro “1-1.4”."})
    s.scan()
    assert [(m["title"], m["text"]) for m in sent[1:]] == [("Tổ 9: cần xem lại micro", "Không thấy micro “1-1.4”.")]   # one miss may be chance; Tổ 9 never had a recording
    note(yard, NOW, Tổ_1={"missed": 2, "fault": "Micro im lặng hoàn toàn."}, Tổ_4={"missed": 0, "fault": ""}, Tổ_9={"missed": 3, "fault": "Không thấy micro “1-1.4”."})
    s.scan()
    s.scan()
    assert [m["title"] for m in sent[2:]] == ["Tổ 1: cần xem lại micro"] and "Xem lại micro: Tổ 1, Tổ 9." in s.letter()
    note(yard, NOW - timedelta(hours=4), Tổ_1={"missed": 0, "fault": ""}, Tổ_4={"missed": 0, "fault": ""})
    s.scan()
    s.scan()
    assert [m["title"] for m in sent[3:]] == ["Máy ghi đã dừng: 2 tổ"] and "“pi-khu-a” im từ 05:30 ngày 10/07" in sent[3]["text"] and "Xem lại micro" not in s.letter()


def test_a_clock_that_runs_ahead_does_not_freeze_the_lamp(yard):
    """One file dated 2031 would be the hive's last recording for five years, and its day the only day ever judged."""
    record(yard / "Tổ 4" / "20310101_000000.wav", 0.2)
    sent: list = []
    s = station(yard, sent)
    s.scan()
    s.scan()
    assert [m["title"] for m in sent] == ["Tổ 4: ong chúa có vấn đề", "Tổ 4: ngày giờ của máy ghi bị sai"] or [m["title"] for m in sent] == ["Tổ 4: ngày giờ của máy ghi bị sai", "Tổ 4: ong chúa có vấn đề"]
    assert "01/01/2031" in next(m["text"] for m in sent if "ngày giờ" in m["title"]) and s.book["hives"]["Tổ 4"]["now"]["lamp"] == "alarm"


def test_a_file_heard_half_is_heard_again_and_counted_once(yard):
    path = yard / "Tổ 1" / f"{NOW - timedelta(minutes=10):%Y%m%d_%H%M%S}.wav"
    s = station(yard, [])
    s.scan()
    y = np.full(16000, 0.05, np.float32) * np.where(np.arange(16000) % 2, 1, -1)
    sf.write(path, y, 8000, subtype="FLOAT")   # the rest of it has come from the card
    os.utime(path, (NOW.timestamp() - 300,) * 2)
    s.scan()
    same = [e for e in s.book["hives"]["Tổ 1"]["entries"] if e["file"] == path.name]
    assert [(e["score_raw"], e["dur"]) for e in same] == [(0.5, 2.0)]


def test_a_recorder_that_uses_a_name_again_is_heard_again(tmp_path):
    for k in range(3):
        record(tmp_path / "To 1" / "REC001.wav", 0.2 + k / 10, NOW + timedelta(days=3 * k))
        s = station(tmp_path, [], NOW + timedelta(days=3 * k, hours=1))
        s.scan()
        s.scan()
    entries = s.book["hives"]["To 1"]["entries"]
    assert [(e["t"][:10], e["score_raw"]) for e in entries] == [("2026-07-10", 0.2), ("2026-07-13", 0.3), ("2026-07-16", 0.4)]
    assert len({e["id"] for e in for_page(tmp_path)[0]["entries"]}) == 3


def test_the_healthy_sound_is_what_lies_in_its_folder(yard):
    """Another microphone: the old files leave ``khoe``, new ones come in. An emptied folder is only room made on the disk."""
    s = station(yard, [])
    s.scan()
    marks = lambda: sorted(e["file"] for e in s.book["hives"]["Tổ 4"]["entries"] if e["mark"])  # noqa: E731
    healthy, first = yard / "Tổ 4" / "khoe", marks()
    for f in healthy.iterdir():
        f.unlink()
    s.scan()
    assert marks() == first and s.book["hives"]["Tổ 4"]["now"]["lamp"] == "alarm"
    for k in range(3):
        record(healthy / f"{NOW - timedelta(hours=20 + k):%Y%m%d_%H%M%S}.wav", 0.9)
    s.scan()
    assert len(marks()) == 3 and not set(marks()) & set(first) and s.book["hives"]["Tổ 4"]["now"]["lamp"] == "ok"
    assert len(s.book["hives"]["Tổ 4"]["entries"]) == 20   # what was heard before stays in the notebook


@pytest.mark.parametrize("signed, told", [("08:59", "20:59"), ("09:00", "06:15"), ("18:10", "06:15"), ("18:16", "06:16"), ("23:30", "11:30")])
def test_nobody_is_woken_because_the_station_is_silent(tmp_path, signed, told):
    """Twelve hours without a sign, and the phone tells of it by itself; what would fall into the night waits for a quarter past six."""
    (tmp_path / "Tổ 1").mkdir()
    left: list = []
    way = lambda m: None  # noqa: E731
    way.leave = lambda name, m, minutes: left.append((m["title"], minutes))
    now = datetime.combine(NOW.date(), datetime.strptime(signed, "%H:%M").time())
    Station(tmp_path, Ear(), {"phone": way}, now=lambda: now, morning=None).turn()
    [(title, minutes)] = left
    assert title == f"Trạm im từ {signed} ngày 10/07" and (now + timedelta(minutes=minutes)).strftime("%H:%M") == told and 720 <= minutes < 720 + 10 * 60


@pytest.mark.parametrize("code, again", [(400, False), (410, False), (413, False), (422, False), (423, False), (401, True), (403, True), (404, True), (429, True), (500, True), (503, True)])
def test_a_message_that_is_refused_is_no_service_that_is_away(yard, code, again):
    """Wrong, too long, or for a phone that is gone: not tried for ever. A key that has run out, a server that is down: the message waits for it."""
    def phone(message):
        raise urllib.error.HTTPError("https://dien-thoai.test", code, "không", {}, None)

    s = Station(yard, Ear(), {"phone": phone}, now=lambda: NOW, morning=None)
    s.scan()
    assert [m["title"] for m in s.book["waiting"]] == ["Tổ 4: ong chúa có vấn đề"] * again


def test_a_file_without_a_date_in_its_name_is_heard_once(tmp_path):
    """Its day is that of the file. A later pass leaves it alone, and hears it again only when another recording has taken its place."""
    heard: list = []

    class Counting(Ear):
        def analyze(self, y, sr, with_picture=False):
            heard.append(round(float(np.abs(y).mean()), 2))
            return super().analyze(y, sr)

    file = tmp_path / "Tổ 1" / "tiếng ong.wav"
    record(file, 0.2)
    for _ in range(3):
        s = Station(tmp_path, Counting(), {}, now=lambda: NOW, morning=None)
        s.scan()
    assert heard == [0.02]
    record(file, 0.9, NOW + timedelta(hours=1))
    s = Station(tmp_path, Counting(), {}, now=lambda: NOW + timedelta(hours=1), morning=None)
    s.scan()
    assert heard == [0.02, 0.09]


def test_since_when_counts_back_to_the_last_calm_hour():
    """Green, then twenty hours in which the day's score climbs over both lines: the reason counts the lit hours, not the calm ones nor the thin ones before."""
    marks = [{"t": (NOW - timedelta(days=9, hours=k)).isoformat(timespec="minutes"), "score_raw": 0.2, "mark": True} for k in range(12)]
    day = [{"t": (NOW - timedelta(hours=59 - k)).isoformat(timespec="minutes"), "score_raw": 0.2 if k < 40 else 1.2, "mark": False} for k in range(60)]
    series, least = monitor(marks + day, RULES)["series"], RULES["monitor_min_recordings"]
    lit = [s["recordings"] >= least and s["level"] != "queenright" for s in series]
    first = len(lit) - lit[::-1].index(False)
    hours = (datetime.fromisoformat(series[-1]["t"]) - datetime.fromisoformat(series[first]["t"])).total_seconds() / 3600
    assert 10 < hours < 20 and keeper.lit_for(series, least) == round(hours)


def test_since_when_is_said_in_hours_then_in_days():
    assert [keeper.since(h) for h in (0, 1, 2, 47, 48, 71, 72, 240)] == ["hôm nay", "hôm nay", "2 giờ nay", "47 giờ nay", "2 ngày nay", "2 ngày nay", "3 ngày nay", "10 ngày nay"]


def test_the_two_sounds_of_a_message_are_made_to_be_compared(tmp_path):
    """Of a red hive both are equally loud, so that the ear compares the manner; of a silent one both are raised alike, so that it hears how little is left."""
    t = np.arange(8000 * 6) / 8000
    for name, loud in (("khỏe.wav", 0.05), ("nay.wav", 0.03)):
        sf.write(tmp_path / name, (loud * np.sin(2 * np.pi * 250 * t)).astype(np.float32), 8000)

    def levels(alike: bool) -> list[float]:
        y, rate = sf.read(io.BytesIO(clip([(tmp_path / "khỏe.wav", 0.5), (tmp_path / "nay.wav", 0.5)], alike)))
        half = int((5 + 0.25) * rate)
        return [float(np.sqrt(np.mean(part[rate:4 * rate] ** 2))) for part in (y[:half], y[half + rate // 4:])]

    assert levels(True) == pytest.approx([0.12, 0.12], rel=0.05)
    assert levels(False) == pytest.approx([0.12, 0.12 * 0.03 / 0.05], rel=0.05)


def test_folders_put_aside_are_no_hives(yard):
    """What a system or a keeper puts out of the way begins with a dot or an underline: it is not heard, at the top or inside a zone, nor is a file taken for a hive."""
    for aside in (".Trash-1000", "_cu", "Khu A/_hong"):
        record(yard / aside / f"{NOW - timedelta(minutes=10):%Y%m%d_%H%M%S}.wav", 0.9)
    record(yard / "Khu A" / "Tổ 7" / f"{NOW - timedelta(minutes=10):%Y%m%d_%H%M%S}.wav", 0.2)
    (yard / "ghi chú.txt").write_text("khu A dời ngày 5", encoding="utf-8")
    s = station(yard, [])
    s.scan()
    assert set(s.book["hives"]) == {"Tổ 1", "Tổ 4", "Khu A/Tổ 7"} == set(s.folders())


def test_without_news_nothing_is_written(yard):
    s = station(yard, [], morning=6)
    s.scan()
    was, stamp = (yard / BOOK).stat().st_mtime_ns, stamp_of(yard)
    s.scan()
    station(yard, [], NOW + timedelta(minutes=5), morning=6).scan()
    assert (yard / BOOK).stat().st_mtime_ns == was and stamp_of(yard) == stamp != ""


def test_a_spoiled_notebook_is_replaced_by_the_day_before(yard):
    sent: list = []
    station(yard, sent).scan()
    tomorrow = NOW + timedelta(days=1)
    record(yard / "Tổ 4" / f"{tomorrow - timedelta(minutes=10):%Y%m%d_%H%M%S}.wav", 0.9, tomorrow)
    station(yard, sent, tomorrow).scan()
    spare = (yard / SPARE).read_bytes()
    os.utime(yard / SPARE, (tomorrow.timestamp(),) * 2)   # laid aside this morning
    record(yard / "Tổ 1" / f"{tomorrow - timedelta(minutes=9):%Y%m%d_%H%M%S}.wav", 0.2, tomorrow)
    station(yard, sent, tomorrow).scan()
    assert (yard / SPARE).read_bytes() == spare and len(json.loads(spare)["hives"]["Tổ 4"]["entries"]) == 17   # one a day: what goes wrong today does not reach it
    (yard / BOOK).write_text('{"hives": {"Tổ 4": {"entr', encoding="utf-8")
    s = station(yard, sent, tomorrow)
    assert s.book["hives"]["Tổ 4"]["told"] == "alarm" and len(s.book["hives"]["Tổ 4"]["entries"]) == 17   # what has been told is known at once
    s.scan()
    assert len(sent) == 1 and len(s.book["hives"]["Tổ 4"]["entries"]) == 18   # nothing lost, nothing told twice
    assert json.loads(written(s.book)) == s.book == json.loads((yard / BOOK).read_text(encoding="utf-8"))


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
    env = {"NGHE_TO_NTFY": "https://ntfy.sh/a", "NGHE_TO_TELEGRAM_TOKEN": "1:x", "NGHE_TO_TELEGRAM_CHAT": "2", "NGHE_TO_WEBHOOK": "https://a.example/b"}
    ways = senders(env)
    assert list(ways) == ["ntfy", "telegram", "webhook"] and not any(w.hear for w in ways.values())   # no sound leaves the yard unasked
    assert [k for k, w in senders({**env, "NGHE_TO_GUI_TIENG": "1"}).items() if w.hear] == ["ntfy", "telegram"]


class Phone(BaseHTTPRequestHandler):
    """Stands in for ntfy and for Telegram, and keeps what it is sent."""

    def take(self):
        body = self.rfile.read(int(self.headers["Content-Length"]))
        self.server.got.append((self.command, self.path, dict(self.headers), body))
        self.send_response(500 if self.server.deaf and (self.command == "PUT" or "Audio" in self.path) else 200)
        self.end_headers()

    do_POST = do_PUT = take

    def log_message(self, *a):
        pass


@pytest.fixture
def phone(monkeypatch):
    server = HTTPServer(("127.0.0.1", 0), Phone)
    server.got, server.deaf = [], False
    threading.Thread(target=server.serve_forever, daemon=True).start()
    monkeypatch.setenv("NO_PROXY", "127.0.0.1")
    monkeypatch.setenv("no_proxy", "127.0.0.1")
    yield server
    server.shutdown()


class Kept(BaseHTTPRequestHandler):
    """Stands in for ntfy from 2.16 on, by its law of 19 January 2026: a message with a name and a time to wait is kept back; the next of
    that name takes its place; DELETE throws it away; one that nobody has held back goes to the phone. ``server.clock`` is the time."""

    def do_POST(self):
        self.server.asked += 1
        body, name = self.rfile.read(int(self.headers["Content-Length"])).decode("utf-8"), self.path.count("/") == 2 and self.path
        if name and self.server.old:
            return self.answer(404)
        if name:
            title = base64.b64decode(self.headers["Title"].removeprefix("=?UTF-8?B?").removesuffix("?=")).decode("utf-8")
            self.server.kept[name] = (self.server.clock + timedelta(minutes=int(self.headers["In"].removesuffix("m"))), title, body)
        else:
            m = json.loads(body)
            self.server.phone.append((self.server.clock, m["title"], m["message"]))
        self.answer(200)

    def do_DELETE(self):
        self.answer(200 if self.server.kept.pop(self.path, None) else 404)

    def answer(self, code):
        self.send_response(code)
        self.send_header("Content-Length", "0")
        self.end_headers()

    def log_message(self, *a):
        pass


@pytest.fixture
def service(monkeypatch, tmp_path):
    """The message service and a station of an empty yard beside it; ``pass_by(minutes, runs)`` lets the time go by for both."""
    server = HTTPServer(("127.0.0.1", 0), Kept)
    server.kept, server.phone, server.old, server.asked, server.clock = {}, [], False, 0, NOW
    threading.Thread(target=server.serve_forever, daemon=True).start()
    for name in ("NO_PROXY", "no_proxy"):
        monkeypatch.setenv(name, "127.0.0.1")
    (tmp_path / "Tổ 1").mkdir()
    server.begin = lambda: Station(tmp_path, Ear(), {"ntfy": ntfy(f"http://127.0.0.1:{server.server_port}/trai-ong")}, now=lambda: server.clock, morning=None)

    def pass_by(hours: float, runs: Station | None = None, step: int = 5) -> None:
        for _ in range(round(hours * 60 / step)):
            server.clock += timedelta(minutes=step)
            for name in [n for n, (at, *_) in server.kept.items() if at <= server.clock]:
                server.phone.append(server.kept.pop(name))
            if runs:
                runs.turn()

    server.pass_by = pass_by
    yield server
    server.shutdown()


@pytest.mark.parametrize("off", [2, 6, 10.6, 14, 17.5, 23])   # hours after noon: 14:00, 18:00, 22:36, 2:00, 5:30, 11:00
def test_a_station_without_power_is_told_of_within_a_day_and_never_at_night(service, off):
    """The one thing that no program can say itself. While the station runs the phone hears nothing of it."""
    s = service.begin()
    s.turn()
    service.pass_by(24 + off, s)
    assert service.phone == [] and len(service.kept) == 1 and service.asked <= 24 + off + 1    # held back every time, one sign an hour
    cut = service.clock
    service.pass_by(48)                                                                        # the power is gone: only the service goes on
    [(at, title, text)] = service.phone
    last = datetime.strptime(f"{title} {cut.year}", "Trạm im từ %H:%M ngày %d/%m %Y")
    assert timedelta(0) <= cut - last < timedelta(minutes=65) and timedelta(hours=11) <= at - cut <= timedelta(hours=24)
    assert (6, 15) <= (at.hour, at.minute) and at.hour <= 21 and "Xem máy trạm có điện không" in text
    again = service.begin()                                                                    # and is back two days later
    again.turn()
    service.pass_by(24, again)
    [_, (_, title, text)] = service.phone
    assert title == "Trạm đã chạy lại" and text.startswith(f"Trạm im từ {last:%H:%M ngày %d/%m} tới ")


def test_a_station_stopped_by_hand_takes_its_word_back(service):
    s = service.begin()
    s.turn()
    assert len(service.kept) == 1
    s.leave()
    service.pass_by(72)
    assert service.kept == {} and service.phone == []
    service.begin().turn()
    assert service.phone == []                                                                 # nor is its return any news


def test_a_short_power_cut_is_no_news(service):
    s = service.begin()
    s.turn()
    service.pass_by(9, s)
    service.pass_by(8)
    again = service.begin()
    again.turn()
    service.pass_by(30, again)
    assert service.phone == []


def test_a_server_that_cannot_keep_a_message_is_asked_once(service, capsys):
    service.old = True
    s = service.begin()
    s.turn()
    service.pass_by(5, s)
    assert service.asked == 1 and capsys.readouterr().out.count("không giữ được tin “Trạm im”") == 1
    s.leave()
    assert service.asked == 1


def test_a_network_that_is_away_stops_nothing(tmp_path, monkeypatch):
    """The word left before stands, and the station goes on; so does one whose ways cannot keep a message."""
    for name in ("NO_PROXY", "no_proxy"):
        monkeypatch.setenv(name, "127.0.0.1")
    (tmp_path / "Tổ 1").mkdir()
    for ways in ({"ntfy": ntfy("http://127.0.0.1:9/trai-ong")}, {"telegram": telegram("1:x", "7", server="http://127.0.0.1:9")}, {"screen": print}):
        s = Station(tmp_path, Ear(), ways, now=lambda: NOW, morning=None)
        assert s.turn() == [] and "silent" not in s.book
        s.leave()


@pytest.mark.parametrize("answer", [b"xin chao\r\n\r\n", b"HTTP/1.1 200 OK\r\nContent-Length: 90\r\n\r\n{", b""], ids=["no HTTP", "cut short", "nothing"])
def test_a_network_that_answers_nonsense_does_not_stop_the_station(tmp_path, monkeypatch, capsys, answer):
    """The sign-in page of a guest network, a router that has lost its mind: ``http.client`` raises what is neither OSError nor ValueError."""
    for name in ("NO_PROXY", "no_proxy"):
        monkeypatch.setenv(name, "127.0.0.1")
    with socket.create_server(("127.0.0.1", 0)) as door:
        def talk():
            with suppress(OSError):
                while True:
                    caller, _ = door.accept()
                    with caller:
                        caller.recv(65536)
                        caller.sendall(answer)
        threading.Thread(target=talk, daemon=True).start()
        at = f"http://127.0.0.1:{door.getsockname()[1]}"
        got = []
        s = Station(tmp_path, Ear(), {"ntfy": ntfy(f"{at}/trai-ong"), "telegram": telegram("99:khoa-kin", "7", server=at), "home": got.append}, now=lambda: NOW, morning=None)
        (tmp_path / "Tổ 1").mkdir()
        assert s.turn() == [] and s.stuck == 0
        left = s.deliver([{"title": "Tổ 1: x", "text": "y", "lamp": "alarm", "time": "z"}] * 2)
        said = capsys.readouterr().out
        assert [m["to"] for m in left] == [["ntfy", "telegram"]] * 2 and len(got) == 2        # the third way is not kept waiting, and nothing is lost
        assert said.count("Chưa gửi được tới ntfy") == said.count("Chưa gửi được tới telegram") == 1 and "khoa-kin" not in said
        s.leave()


def test_a_key_copied_with_a_blank_behind_it_still_works(tmp_path, phone, capsys):
    """It used to end every pass of the station, with the key in the words of the error."""
    at = f"127.0.0.1:{phone.server_port}"
    m = {"title": "Tổ 1: x", "text": "y", "lamp": "alarm", "time": "z"}
    telegram(" 99:khoa-kin\n", "7 ", server=f"http://{at}")(m)
    ntfy(f" http://{at}/trai-ong/ \n")(m)
    assert [where for _, where, *_ in phone.got] == ["/bot99:khoa-kin/sendMessage", "/"] and json.loads(phone.got[1][3])["topic"] == "trai-ong"
    s = Station(tmp_path, Ear(), {"telegram": telegram("99:khoa kin", "7", server="http://127.0.0.1:9")}, now=lambda: NOW, morning=None)
    assert s.deliver([m]) and "khoa" not in capsys.readouterr().out
    for wrong in ("ntfy.sh", "https://ntfy.sh", "https://ntfy.sh/"):
        with pytest.raises(ValueError, match="thiếu tên kênh"):
            ntfy(wrong)


class Manner(Reasoning):
    """Real sound for real ears: a pure tone while the hive was well, noise of the same size now."""

    @staticmethod
    def fill(yard: Path, hive: str) -> None:
        t = np.arange(20 * 8000) / 8000
        for k in range(15):
            well, loud = k >= 12, 0.02 if k >= 12 else 0.09
            y = loud * (np.sqrt(2) * np.sin(2 * np.pi * 230 * t) if well else np.random.default_rng(k).normal(size=len(t)))
            path = yard / hive / ("khoe" if well else "") / f"{NOW - timedelta(days=9 * well, hours=k, minutes=10):%Y%m%d_%H%M%S}.wav"
            path.parent.mkdir(parents=True, exist_ok=True)
            sf.write(path, y.astype(np.float32), 8000, subtype="FLOAT")
            os.utime(path, ((NOW - timedelta(minutes=5)).timestamp(),) * 2)


def test_ten_seconds_to_hear_follow_the_words(tmp_path, phone):
    """First the hive when it was well, then the place the lamp rests on, equally loud; as a second, silent message."""
    Manner.fill(tmp_path, "Khu B/To 4")
    at = f"http://127.0.0.1:{phone.server_port}"
    ways = {"ntfy": ntfy(f"{at}/trai-ong", True), "telegram": telegram("1:x", "7", True, at)}
    s = Station(tmp_path, Manner(), ways, now=lambda: NOW, morning=None)
    assert [m["title"] for m in s.scan()] == ["Tổ 4, khu B: ong chúa có vấn đề"]
    assert [(how, where) for how, where, *_ in phone.got] == [("POST", "/"), ("POST", "/bot1:x/sendMessage"), ("PUT", "/trai-ong"), ("POST", "/bot1:x/sendAudio")]
    _, _, head, mp3 = phone.got[2]
    says = "Tổ 4, khu B: nghe thử, lúc khỏe rồi lúc máy báo"
    assert (head["Filename"], head["Priority"], base64.b64decode(head["Title"].removeprefix("=?UTF-8?B?").removesuffix("?=")).decode("utf-8")) == ("nghe-thu.mp3", "2", says)
    y, rate = sf.read(io.BytesIO(mp3), dtype="float32")
    assert rate == 16_000 and len(y) / rate == pytest.approx(10.5, abs=0.2) and len(mp3) < 200_000
    well, now = y[rate : 4 * rate], y[-4 * rate : -rate]
    purity = lambda z: (lambda p: p.max() / p.sum())(np.abs(np.fft.rfft(z)) ** 2)
    assert purity(well) > 0.3 > 0.01 > purity(now)                                       # the tone comes first, the noise after it
    assert np.sqrt(np.mean(well**2)) == pytest.approx(np.sqrt(np.mean(now**2)), rel=0.1)   # though one was recorded four times louder
    form = phone.got[3][3]
    for field in (b'name="chat_id"\r\n\r\n7\r\n', f'name="title"\r\n\r\n{says}\r\n'.encode(), b'name="disable_notification"\r\n\r\ntrue\r\n', b'filename="nghe-thu.mp3"'):
        assert field in form
    assert mp3 in form and form.rstrip().endswith(b"--")


def test_a_sound_that_cannot_be_sent_costs_no_message(tmp_path, phone, capsys):
    Manner.fill(tmp_path, "To 4")
    phone.deaf = True                                                                      # takes the words, refuses the sound
    s = Station(tmp_path, Manner(), {"ntfy": ntfy(f"http://127.0.0.1:{phone.server_port}/trai-ong", True)}, now=lambda: NOW, morning=None)
    s.scan()
    assert s.book["waiting"] == [] and [how for how, *_ in phone.got] == ["POST", "PUT"] and "đoạn tiếng thì chưa" in capsys.readouterr().out
    s.scan()
    assert len(phone.got) == 2                                                             # neither is sent again
    for p in (tmp_path / "To 4").rglob("*.wav"):
        p.unlink()
    s.sing({"title": "Tổ 4: x", "sound": {"hive": "To 4", "places": [{"file": "a.wav", "mark": False, "from": 0}]}}, [lambda *_: phone.got.append("sound")])
    assert len(phone.got) == 2 and "Không cắt được đoạn tiếng" in capsys.readouterr().out   # a file that is gone: nothing to hear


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


# ---------------------------------------------------------------- what was found when a hive was opened
def found(days: int, lamp: str = "alarm") -> dict:
    """Queen cells, seen yesterday under that lamp; to be looked at again so many days from today."""
    c = openings.opening({"t": f"{NOW - timedelta(days=1):%Y-%m-%dT%H:%M}", "found": "cells", "st": lamp, "score": 3.1, "way": 0,
                          "again": f"{NOW + timedelta(days=days):%Y-%m-%d}", "ask": "Tìm trứng mới."})
    assert c
    return c


def test_the_morning_message_leaves_a_hive_alone_until_its_day(yard):
    """Queen cells want four weeks of peace: until then the message names the hive and its day, and sends nobody there. On that day it
    does; and a lamp that has turned red since the opening calls all the same."""
    sent: list = []
    s = station(yard, sent, morning=6)

    def morning(c: dict) -> tuple[str, str]:
        (yard / openings.FILE).unlink(missing_ok=True)
        assert openings.add(yard, "Tổ 4", c) and not openings.add(yard, "Tổ 4", c)   # a phone that got no answer sends it twice
        s.book["morning"] = ""
        s.scan()
        return sent[-1]["title"], sent[-1]["text"]

    s.scan()
    assert sent[-1]["title"] == "Trại hôm nay, 10/07: 1 tổ cần mở" and "MỞ TỔ hôm nay" in sent[-1]["text"]
    title, text = morning(found(27))
    assert title == "Trại hôm nay, 10/07: chưa tổ nào phải mở" and "MỞ TỔ hôm nay" not in text and s.worst() == "ok"
    assert "CHỜ NGÀY HẸN:\n- Tổ 4: có mũ chúa, xem lại 06/08." in text and "Chưa cần mở: Tổ 1." in text
    title, text = morning(found(27, lamp="ok"))
    assert title == "Trại hôm nay, 10/07: 1 tổ cần mở" and "MỞ TỔ hôm nay" in text and "CHỜ NGÀY HẸN" not in text
    title, text = morning(found(0))
    assert title == "Trại hôm nay, 10/07: 1 tổ cần mở" and "TỚI HẸN XEM LẠI:\n- Tổ 4: Tìm trứng mới.\n" in text and "MỞ TỔ hôm nay" not in text
    assert "Tìm trứng mới. Quá hẹn 1 ngày." in morning(found(-1))[1]

    before = stamp_of(yard)
    (yard / "Khu B").mkdir()
    (yard / "Tổ 4").rename(yard / "Khu B" / "Tổ 4")   # what was found in it goes along
    s.scan()
    assert list(openings.read(yard)) == ["Khu B/Tổ 4"] and stamp_of(yard) != before
    assert [h.get("checks", []) for h in for_page(yard)] == [[found(-1)], []]


def test_a_lamp_that_comes_and_goes_calls_nobody_before_the_day(yard):
    """Queen cells want four weeks of peace. The page puts the hive among those that wait for their day, and the phone must not be told otherwise."""
    sent: list = []
    openings.add(yard, "Tổ 4", found(27))
    s = station(yard, sent)
    s.scan()
    assert s.book["hives"]["Tổ 4"]["now"]["lamp"] == "alarm" and not [m for m in sent if "Tổ 4" in m["title"]]
    (yard / openings.FILE).unlink()
    openings.add(yard, "Tổ 4", found(0))   # its day has come, and it is still red
    s.scan()
    assert [m["title"] for m in sent if "Tổ 4" in m["title"]] == ["Tổ 4: ong chúa có vấn đề"]


def broken(monkeypatch, bad: set[str]) -> None:
    """The folders of these names cannot be read, by whichever way this version of Python lists a folder."""
    for way in ("scandir", "listdir"):
        def refuse(path=".", real=getattr(os, way)):
            if Path(os.fsdecode(path)).name in bad:
                raise OSError(errno.EIO, "Input/output error")
            return real(path)
        monkeypatch.setattr(os, way, refuse)


def test_a_zone_that_could_not_be_opened_at_first_is_no_hive_that_has_gone(yard, monkeypatch):
    """What a folder is, a hive or a zone, only its inside tells. Once it can be read its hives are heard, and nobody is told that something is missing."""
    sent: list = []
    fill(yard, "Khu Đồi/Tổ 7", [0.2] * 12)
    s, bad = station(yard, sent), {"Khu Đồi"}
    broken(monkeypatch, bad)
    for _ in range(STANDS):
        s.turn()
    assert [m["title"] for m in sent] == ["Tổ 4: ong chúa có vấn đề", "Khu Đồi: không mở được thư mục"]
    bad.clear()
    for _ in range(STANDS + 1):
        s.turn()
    assert [m["title"] for m in sent[2:]] == ["Khu Đồi: đã mở lại được thư mục"] and "Khu Đồi" not in s.book["hives"] and "Khu Đồi/Tổ 7" in s.book["hives"]


def test_one_folder_that_cannot_be_opened_silences_no_other_hive(yard, monkeypatch):
    """A card with one bad sector: the others are heard, and after three passes the keeper is told which one is not; when all fail it is the disk."""
    sent: list = []
    s, bad = station(yard, sent), {"Tổ 1"}
    broken(monkeypatch, bad)   # from the very first pass on: the station has never seen what is in it
    for _ in range(STANDS + 2):
        s.turn()
    assert s.stuck == 0 and [m["title"] for m in sent] == ["Tổ 4: ong chúa có vấn đề", "Tổ 1: không mở được thư mục"] and "Các tổ khác vẫn được nghe" in sent[1]["text"]
    bad.clear()
    s.turn()
    assert [m["title"] for m in sent[2:]] == ["Tổ 1: đã mở lại được thư mục"] and s.book["hives"]["Tổ 1"]["now"]["lamp"] == "ok"
    bad |= {"Tổ 1", "Tổ 4"}
    s.turn()
    assert s.stuck == 1 and "shut" not in s.book["hives"]["Tổ 1"]


# ---------------------------------------------------------------- a file that another program holds, as Windows allows it
@pytest.fixture
def held(monkeypatch):
    """``held["so-mo-to.json"] = 3``: the next three who want to read or replace that file are refused."""
    times: dict[str, int] = {}
    read, replace = Path.read_text, Path.replace

    def refused(name: str) -> bool:
        times[name] = times.get(name, 0) - 1
        return times[name] >= 0

    def read_text(self, *a, **k):
        if refused(self.name):
            raise PermissionError(errno.EACCES, "another program holds it", str(self))
        return read(self, *a, **k)

    def replace_(self, target):
        if refused(Path(target).name):
            raise PermissionError(errno.EACCES, "another program holds it", str(target))
        return replace(self, target)

    monkeypatch.setattr(openings, "PAUSE", 0)
    monkeypatch.setattr(Path, "read_text", read_text)
    monkeypatch.setattr(Path, "replace", replace_)
    return times


def test_a_file_that_is_held_is_not_a_file_that_is_not_there(yard, held):
    """A virus scanner had the openings of the yard open while a phone sent one more: that one took the place of them all."""
    from beehive import door

    first, second = found(27), {**found(27), "t": f"{NOW:%Y-%m-%dT%H:%M}"}
    openings.add(yard, "Tổ 4", first)
    held[openings.FILE] = 3
    assert openings.add(yard, "Tổ 1", second) and openings.read(yard) == {"Tổ 4": [first], "Tổ 1": [second]}
    held[openings.FILE] = 99
    with pytest.raises(PermissionError):   # the phone is told that it was not written down, and sends it again
        openings.add(yard, "Tổ 1", first)
    held[openings.FILE] = 0
    assert openings.read(yard) == {"Tổ 4": [first], "Tổ 1": [second]}

    code = door.keys(yard)
    held[door.FILE] = 3
    assert door.keys(yard) == code
    held[door.FILE] = 99
    with pytest.raises(PermissionError):   # a new code would shut out every phone of the yard
        door.keys(yard)
    held[door.FILE] = 0
    assert door.keys(yard) == code


def test_nobody_is_called_while_the_openings_cannot_be_read(yard, held):
    """Hive 4 is red, has been opened and waits for its day; without the openings it would be called for again."""
    sent: list = []
    openings.add(yard, "Tổ 4", found(27))
    held[openings.FILE] = 99
    s = station(yard, sent)
    assert s.turn() == [] and s.stuck == 1 and not sent
    held[openings.FILE] = 0
    s.turn()
    assert s.stuck == 0 and [m["title"] for m in sent if "Tổ 4" in m["title"]] == []


def test_a_hive_that_moves_takes_its_openings_along_even_when_the_first_try_fails(yard, held):
    openings.add(yard, "Tổ 4", found(27))
    s = station(yard, [])
    s.scan()
    (yard / "Khu B").mkdir()
    (yard / "Tổ 4").rename(yard / "Khu B" / "Tổ 4")
    held[openings.FILE] = 99
    s.turn()
    assert s.stuck == 1
    held[openings.FILE] = 0
    s.turn()
    assert list(openings.read(yard)) == ["Khu B/Tổ 4"] and "Tổ 4" not in s.book["hives"] and s.book["hives"]["Khu B/Tổ 4"]["entries"]


def test_a_spoiled_file_of_openings_is_put_aside(yard):
    """Never written over: somebody may still read by eye what was in it."""
    (yard / openings.FILE).write_text('{"Tổ 4": [{"t": "2026-07-0', encoding="utf-8")
    assert openings.read(yard) == {} and openings.add(yard, "Tổ 1", found(27))
    (old,) = yard.glob("so-mo-to.hong-*.json")
    assert old.read_text(encoding="utf-8").startswith('{"Tổ 4"') and openings.read(yard) == {"Tổ 1": [found(27)]}

