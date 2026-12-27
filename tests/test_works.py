"""What a keeper does to a hive besides looking into it (keeper.WORKS): what its lamp does then, and that its healthy sound can be taken from the phone.
The page follows the same rules; tests/test_in_browser.py holds the two together."""

from __future__ import annotations

import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "tests"))
from test_station import NOW, RULES, fill, record, station  # noqa: E402

from beehive import keeper, openings  # noqa: E402
from beehive.station import for_page, lamp_of, sound_of  # noqa: E402

at = lambda **k: (NOW + timedelta(**k)).isoformat(timespec="minutes")   # noqa: E731


def done(what: str, t: str, lamp: str = "ok") -> dict:
    """The entry that the page writes for a work (did() in web/static/notebook.js)."""
    w = keeper.WORKS[what]
    day = (datetime.fromisoformat(t) + timedelta(days=w.days)).date().isoformat()
    c = openings.opening({"t": t, "found": what, "st": lamp, "score": None, **({"way": 0, "again": day, "ask": w.ask} if w.days else {})})
    assert c
    return c


def seen(t: str, **more) -> dict:
    c = openings.opening({"t": t, "found": "queen", "st": "none", "score": None, **more})
    assert c
    return c


def hourly(yard: Path, hive: str, start: datetime, scores: list[float]) -> None:
    for k, score in enumerate(scores):
        t = start + timedelta(hours=k)
        record(yard / hive / f"{t:%Y%m%d_%H%M%S}.wav", score, when=t)


def test_the_page_names_the_same_works():
    """The kinds are written once more in the page's own notebook, for it has to know a good file from a damaged one."""
    js = (ROOT / "web" / "static" / "book.js").read_text(encoding="utf-8")
    listed = lambda name: re.findall(r"'(\w+)'", re.search(rf"\b{name} = \[(.*?)\]", js, re.S)[1])   # noqa: E731
    assert listed("ANEW") == [k for k, w in keeper.WORKS.items() if w.anew]
    assert listed("RESTS") == [k for k, w in keeper.WORKS.items() if not w.anew and not w.days]
    assert set(listed("WORKS")) | set(listed("ANEW")) | set(listed("RESTS")) == set(keeper.WORKS) and not set(keeper.WORKS) & set(keeper.FOUND)


def test_a_station_takes_what_the_page_writes_and_nothing_else():
    assert openings.opening({"t": at(), "found": "gold", "st": "ok"}) is None
    assert "well" not in openings.opening({"t": at(), "found": "none", "st": "ok", "well": 1})        # no queen, no healthy sound
    assert seen(at(), well=1)["well"] == 1 and "well" not in seen(at())


def test_after_honey_was_taken_the_lamp_rests_for_a_day_and_then_calls(tmp_path):
    """The hive is red, and nobody is called while its bees are still upset; a day later the same red calls. Silence would have called at once (next test)."""
    fill(tmp_path, "Tổ 4", [0.2] * 2 + [0.9] * 12)
    fill(tmp_path, "Tổ 5", [0.2] * 14)
    openings.add(tmp_path, "Tổ 4", done("honey", at(hours=-1)))
    sent: list = []
    s = station(tmp_path, sent, morning=6)
    s.scan()
    title, text = sent[-1]["title"], sent[-1]["text"]
    assert len(sent) == 1 and title == "Trại hôm nay, 10/07: chưa tổ nào phải mở" and "MỞ TỔ hôm nay" not in text
    assert "Đèn nghỉ một ngày, vừa quay mật, cho ăn, thêm cầu hay đặt thuốc: Tổ 4." in text and "Chưa cần mở: Tổ 5." in text
    now = s.book["hives"]["Tổ 4"]["now"]
    assert (now["lamp"], now["do"], now["rest"]) == ("none", "đèn nghỉ một ngày", True) and "Từ 08:30 ngày 11/07 đèn mới đáng tin." in now["how"]
    hourly(tmp_path, "Tổ 4", NOW + timedelta(minutes=30), [0.9] * 23)
    s.now = lambda: NOW + timedelta(hours=23)
    s.morning = None
    assert "ong chúa có vấn đề" in s.scan()[0]["title"] and s.book["hives"]["Tổ 4"]["now"]["lamp"] == "alarm"


def test_nothing_hides_that_a_hive_has_fallen_silent():
    """Whatever was done to a hive, and whatever day is agreed: a hum that is gone calls, as long as its healthy sound is its own."""
    entry = lambda h, loud, mark=False: {"t": at(hours=-h), "score_raw": 0.1, "loud": loud, "mark": mark, "file": "x.wav"}   # noqa: E731
    entries = [*(entry(200 + i, -30.0, True) for i in range(12)), *(entry(h, -50.0) for h in range(6, 0, -1))]
    for what in ("honey", "drug", "requeened"):
        them = [done(what, at(hours=-8))]
        state = lamp_of(entries, RULES, NOW, them=them)
        assert state["hush"] and state["steady"] == "hush" and not openings.waits(openings.agreed(them), "hush", at()[:10]), what


def test_a_new_queen_is_given_her_week(tmp_path):
    """The lamp is red while the colony has not taken her, as it must be: nobody is sent there before the day agreed, and on that day somebody is."""
    fill(tmp_path, "Khu A/Tổ 4", [0.2] * 2 + [0.9] * 12)
    openings.add(tmp_path, "Khu A/Tổ 4", done("requeened", at(hours=-20)))
    sent: list = []
    s = station(tmp_path, sent, morning=6)
    s.scan()
    assert len(sent) == 1 and s.book["hives"]["Khu A/Tổ 4"]["now"]["lamp"] == "alarm"                # the lamp hides nothing; the message waits
    assert "CHỜ NGÀY HẸN:\n- Tổ 4: vừa thay chúa, xem lại 16/07." in sent[0]["text"]
    s.now = lambda: NOW + timedelta(days=6, hours=2)
    hourly(tmp_path, "Khu A/Tổ 4", NOW + timedelta(days=6, hours=-12), [0.9] * 14)
    s.scan()
    assert [m["title"] for m in sent[1:]] == ["Trại hôm nay, 16/07: 1 tổ cần mở (khu A)"]   # the list asks for it; the phone does not ring once more, least of all at midnight
    assert "TỚI HẸN XEM LẠI:\n- Tổ 4, khu A: Chúa mới đã đẻ chưa? Tìm trứng mới." in sent[-1]["text"]


def test_taking_honey_puts_off_no_appointment():
    due = openings.opening({"t": at(days=-3), "found": "cells", "st": "alarm", "way": 0, "again": at()[:10], "ask": "Tìm trứng mới."})
    assert due and openings.agreed([due, done("honey", at(hours=-2))]) == due
    assert openings.agreed([due, done("moved", at(hours=-2))])["found"] == "moved"                    # a later day, agreed for a stronger reason


def test_a_yard_that_moved_takes_its_healthy_sound_from_the_phone(tmp_path):
    """Nobody goes to the station's computer to change files. The old healthy sound counts no more; three days later the keeper opens the hive, sees
    the queen and presses one button; the twelve recordings from an hour later on are what the lamp is held against from then on."""
    fill(tmp_path, "Tổ 1", [0.9] * 14)                                                                 # red against the healthy sound of the old place
    sent: list = []
    s = station(tmp_path, sent)
    s.scan()
    assert "ong chúa có vấn đề" in sent.pop()["title"]
    openings.add(tmp_path, "Tổ 1", done("moved", at(), "alarm"))
    s.scan()
    now = s.book["hives"]["Tổ 1"]["now"]
    assert not sent and (now["lamp"], now["do"]) == ("none", "lấy tiếng lúc khỏe") and "trên điện thoại" in now["how"] and s.today()["wait"] == ["Tổ 1"]
    assert not any(e["mark"] for e in for_page(tmp_path)[0]["entries"])                                # and the page is told the same

    opened = NOW + timedelta(days=3)
    openings.add(tmp_path, "Tổ 1", seen(opened.isoformat(timespec="minutes"), well=1))
    hourly(tmp_path, "Tổ 1", opened - timedelta(hours=9), [0.5] * 9 + [1.4])                           # before the opening, and one while the bees were still upset
    hourly(tmp_path, "Tổ 1", opened + timedelta(hours=1), [0.9] * 5)
    s.now = lambda: opened + timedelta(hours=5, minutes=30)
    s.scan()
    now = s.book["hives"]["Tổ 1"]["now"]
    assert not sent and now["do"] == "đang lấy tiếng lúc khỏe" and "đã có 5 trong 12 bản" in now["how"] and now["how"].startswith("Từ 10:30 ngày 13/07")
    hourly(tmp_path, "Tổ 1", opened + timedelta(hours=6), [0.9] * 7 + [0.92] * 8)
    s.now = lambda: opened + timedelta(hours=21)
    s.scan()
    told = sent.pop(0)
    assert told["title"] == "Tổ 1: đã có tiếng lúc khỏe" and "12 bản, từ 10:30 đến 21:30 ngày 13/07." in told["text"] and "khoe" not in told["text"]
    now, page = s.book["hives"]["Tổ 1"]["now"], for_page(tmp_path)[0]
    assert not sent and (now["lamp"], now["recordings"], now["score"]) == ("ok", 8, pytest.approx(0.02, abs=0.001))
    marks = [e for e in page["entries"] if e["mark"]]
    assert len(marks) == 12 and all(sound_of(tmp_path, "Tổ 1", e["file"]) for e in marks)              # their sound is found where it lies
    hourly(tmp_path, "Tổ 1", opened + timedelta(hours=21), [1.6] * 12)                                 # and now something is wrong
    s.now = lambda: opened + timedelta(hours=33)
    assert "ong chúa có vấn đề" in s.scan()[0]["title"]


def test_what_is_put_into_the_folder_later_comes_first(tmp_path):
    """A technician who changes the microphone still puts files into ``khoe``: they were made after what the phone began, and count instead of it."""
    entry = lambda h, z, mark=False: {"t": at(hours=h), "score_raw": z, "mark": mark, "file": f"{h}.wav"}   # noqa: E731
    them = [done("moved", at(hours=0)), seen(at(hours=70), well=1)]
    phone = [entry(-200, 0.1, True), *(entry(71 + i, 0.5) for i in range(20))]
    healthy = lambda entries: [e["score_raw"] for e in openings.counted(entries, them) if e["mark"]]   # noqa: E731
    assert healthy(phone) == [0.5] * 12
    assert healthy([*phone, entry(300, 0.7, True), entry(301, 0.7, True)]) == [0.7, 0.7]
    assert healthy([{**e, "score_raw": None} if i % 2 else e for i, e in enumerate(phone)]) == [0.5] * 10   # a recording without bees is no healthy sound
    assert openings.counted(phone, []) is phone                                                         # nothing was done: nothing changes


def test_a_split_without_a_queen_waits_for_her_eggs(tmp_path):
    """The box that got no queen is asked about after a week; "no queen" then leads on as it does for every hive, and its lamp stays dark until she lays."""
    fill(tmp_path, "Tổ 9", [0.2] * 14)
    openings.add(tmp_path, "Tổ 9", done("split", at(days=-7)))
    s = station(tmp_path, [], morning=6)
    s.scan()
    assert s.today()["due"] == ["Tổ 9"] and "Thùng này đã có chúa, có trứng mới chưa?" in s.letter()
    c = openings.opening({"t": at(), "found": "none", "st": "none", "score": None, "way": 0, "again": at(days=3)[:10], "ask": "Có mũ chúa mới không?"})
    openings.add(tmp_path, "Tổ 9", c)
    s.scan()
    assert s.book["hives"]["Tổ 9"]["now"]["lamp"] == "none" and not s.today()["due"]
