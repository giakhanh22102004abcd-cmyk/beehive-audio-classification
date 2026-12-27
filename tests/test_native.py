"""Native bees (Apis cerana): no lamp of the model for them, at the station, in the field report and in the numbers that say why (round 31)."""

from __future__ import annotations

import csv
import json
import re
import sys
from datetime import datetime, timedelta
from pathlib import Path

from beehive import keeper
from beehive.station import Station, for_page, lamp_of

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "scripts"), str(ROOT / "tests")]
import field_report as F  # noqa: E402
from test_hush import NOW, Ear, record, station, yard_of  # noqa: E402

RULES = {"monitor_min_recordings": 4, "monitor_threshold": 0.24, "monitor_watch": 0.12}


def test_a_name_says_which_bees_live_there():
    for name in ("Khu ong nội", "ONG NOI", "ong_nội A/Tổ 3", "Dãy ong-nội"):
        assert keeper.is_native(name), name
    for name in ("Khu A/Tổ 1", "Khu trong nội đồng", "Phong nội", "Ong ngoại"):
        assert not keeper.is_native(name), name


def test_native_bees_get_no_lamp_and_no_message_about_the_queen(tmp_path):
    """The same sounds in two zones: red for the western bees, and for the native ones neither colour nor message. A hive that falls silent is told in both."""
    yard, sent = yard_of(tmp_path, {f"{zone}/To {n}": [(-31.0, True)] * 14 for n, zone in enumerate(("Khu A", "Khu ong nội"), 1)}), []
    for n, zone in enumerate(("Khu A", "Khu ong nội"), 1):      # the last ten hours sound like trouble
        for i in range(10):
            record(yard / zone / f"To {n}" / f"{NOW - timedelta(hours=i):%Y-%m-%d_%H-%M}.wav", -31.0, score=2.0)
    s = station(yard, sent)
    s.scan()
    assert [m["title"] for m in sent] == [f"Tổ 1, khu A: {keeper.WORDS['alarm'][0]}"]
    now = s.book["hives"]["Khu ong nội/To 2"]["now"]
    assert (now["lamp"], now["native"], now["do"]) == ("none", True, keeper.WORDS["native"][0])
    letter = s.letter()
    assert "Ong nội, mở theo lịch: Tổ 2." in letter and "Chưa đủ bản ghi" not in letter and letter.count("Tổ 2") == 1
    assert {h["name"]: h["bee"] for h in for_page(yard)} == {"Tổ 1": "", "Tổ 2": "noi"}
    for n, zone in enumerate(("Khu A", "Khu ong nội"), 1):
        for i in range(3):
            record(yard / zone / f"To {n}" / f"{NOW + timedelta(hours=1 + i):%Y-%m-%d_%H-%M}.wav", -45.0)
    sent.clear()
    station(yard, sent, NOW + timedelta(hours=4)).scan()
    assert sorted(m["title"] for m in sent) == [f"Tổ 1, khu A: {keeper.WORDS['hush'][0]}", f"Tổ 2, khu ong nội: {keeper.WORDS['hush'][0]}"]


def test_a_whole_yard_of_native_bees_is_said_once(tmp_path):
    yard, sent = yard_of(tmp_path, {"To 1": [(-31.0, True)] * 14}), []
    s = Station(yard, Ear(), {"tin": sent.append}, now=lambda: NOW, morning=6, native=True)
    s.scan()
    assert [m["title"] for m in sent] == ["Trại hôm nay, 10/07: chưa tổ nào phải mở"] and "Ong nội, mở theo lịch: Tổ 1." in sent[0]["text"]


def test_without_healthy_sound_or_recordings_a_native_hive_hears_what_every_hive_hears():
    entry = lambda h, **k: {"t": (NOW - timedelta(hours=h)).isoformat(timespec="minutes"), "score_raw": 0.1, "loud": -30.0, "mark": False, "file": "x", **k}   # noqa: E731
    healthy = [entry(300 + i, mark=True) for i in range(4)]
    assert lamp_of([entry(1)], RULES, NOW, native=True)["do"] == "lấy tiếng lúc khỏe"
    assert lamp_of([*healthy, entry(60)], RULES, NOW, native=True)["do"] == "không có bản ghi"
    for entries in ([*healthy, entry(1)], [*healthy, *(entry(i) for i in range(12))]):
        v = lamp_of(entries, RULES, NOW, native=True)
        assert v["native"] and (v["lamp"], v["steady"], v["why"], v["places"]) == ("none", None, "", [])


def test_openings_of_native_hives_say_nothing_about_the_lamps(tmp_path):
    check = {"t": "2027-01-12T08:00", "found": "none", "st": "alarm", "score": 0.4}
    book = {"hives": {"Khu A/Tổ 1": {"entries": [], "checks": [check]}, "Khu B/Tổ 2": {"bee": "noi", "entries": [], "checks": [check]}}}
    (tmp_path / "so.json").write_text(json.dumps(book), encoding="utf-8")
    kept, out = F.groups(F.openings(tmp_path / "so.json"), datetime(2027, 1, 1))
    assert len(kept["red"]) == 1 and out["tổ ong nội, đèn không dùng cho giống này"] == 1


def test_the_reason_is_the_one_that_was_measured():
    """Page, guide, README and the answer all give the number of round 31, and its verdict still stands."""
    with (ROOT / "reports" / "tables" / "round31_verdict.csv").open(encoding="utf-8") as f:
        verdict = list(csv.DictReader(f))
    assert [r["kept"] for r in verdict] == ["False", "True"]
    share = round(100 * float(verdict[0]["found"]))
    with (ROOT / "reports" / "tables" / "round31_higher_hum.csv").open(encoding="utf-8") as f:
        highest = [r for r in csv.DictReader(f) if r["pitch"] == "native bee"][0]
    assert round(100 * (float(highest["other_colour"]) + float(highest["gone_dark"]))) == share and highest["times_as_high"] == "1.3020"
    page = (ROOT / "web" / "static" / "index.html").read_text(encoding="utf-8")
    assert f'data-native="{share}"' in page and f"đèn đổi màu ở {share} trong 100 giờ" in page
    for path in ("README.md", "docs/huong_dan_nguoi_nuoi.md", "docs/phan_bien.md", "reports/chung_cat/nhat_ky_chung_cat.md"):
        told = (ROOT / path).read_text(encoding="utf-8")
        assert re.search(rf"đổi màu ở \**{share} trong 100 giờ", told) and "306" in told, path
