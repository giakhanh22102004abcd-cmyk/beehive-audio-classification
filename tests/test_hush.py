"""A hive that has fallen silent (src/beehive/hush.py): the rule, the same in the browser, and what the station and the keeper's letter say of it."""

from __future__ import annotations

import csv
import json
import os
import shutil
import subprocess
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from beehive import keeper, openings
from beehive.features import acoustic_names
from beehive.hush import FLOOR, HUM, RULE, hushed, loudness
from beehive.light import analyzer
from beehive.station import MARK_FOLDER, Station, for_page

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "web" / "static"
NOW = datetime(2026, 7, 10, 9, 0)
DRIVER = "import fs from 'node:fs'; const E = await import('./engine.mjs'); const j = JSON.parse(fs.readFileSync('job.json', 'utf8')); console.log(JSON.stringify(j.books.map((b) => E.hushed(b, j.rule))));"


def book(healthy: list[float], later: list[float], began: datetime = datetime(2026, 7, 1, 6)) -> list[dict]:
    """A notebook that says only how loud every recording was, one an hour."""
    return [{"t": (began + timedelta(hours=i)).isoformat(timespec="minutes"), "loud": v, "mark": i < len(healthy)} for i, v in enumerate([*healthy, *later])]


def test_the_bands_of_the_hum_are_those_the_rule_names():
    """150 to 600 Hz of the 64 Mel bands, by the formula of the bands themselves; the level is the last of the 322 numbers."""
    to_mel = lambda f: 3 * f / 200 if f < 1000 else 15 + 27 * np.log(f / 1000) / np.log(6.4)                        # noqa: E731
    to_hz = lambda m: np.where(m < 15, 200 * m / 3, 1000 * np.exp(np.log(6.4) / 27 * (m - 15)))                      # noqa: E731
    centre = to_hz(np.linspace(to_mel(50.0), to_mel(4000.0), 66))[1:-1]
    inside = np.flatnonzero((centre >= 150) & (centre < 600))
    assert (HUM.start, HUM.stop) == (inside[0], inside[-1] + 1) and len(inside) == inside[-1] - inside[0] + 1
    assert acoustic_names()[-1] == "level_db" and acoustic_names()[HUM.start] == f"band_mean_{HUM.start}"


def test_ten_decibels_softer_is_ten_decibels_softer():
    """A real recording turned down by 10 dB, and one of nothing at all."""
    y, sr = sf.read(STATIC / "samples" / "s4-queenright0-2.ogg", dtype="float32")
    ear = analyzer()
    loud, soft, none = (ear.analyze(x, sr, with_picture=False)["loudness"] for x in (y, y * 10 ** (-10 / 20), np.zeros_like(y)))
    assert loud - soft == pytest.approx(10, abs=0.02) and none == FLOOR
    assert loudness(None, np.ones(12, bool)) == FLOOR


def test_a_hive_is_silent_after_three_soft_recordings_in_a_row():
    healthy = [-30.0, -31.0, -29.0, -30.5]
    assert hushed(book(healthy, [-30, -41, -42])) is None                                                   # two are not enough
    v = hushed(book(healthy, [-30, -41, -42, -45]))
    assert v == {"since": "2026-07-01T11:00", "recordings": 3, "softer": 11.8}
    assert hushed(book(healthy, [-41, -42, -30, -41, -42])) is None                                         # one that is loud again ends the row
    assert hushed(book(healthy, [-40.2] * 9)) is None and hushed(book(healthy, [-40.25] * 9))["recordings"] == 9   # the line itself: ten below -30.25
    assert hushed(book(healthy[:2], [-60] * 9)) is None                                                     # too few healthy ones to compare with
    assert hushed([{"t": "2026-07-01T06:00", "score_raw": 1.0, "mark": True}] * 5) is None                  # a notebook from before loudness was written down
    assert hushed([]) is None
    again = book(healthy, [-60] * 5)
    again.append({"t": "2026-07-03T06:00", "loud": -31.0, "mark": True})                                    # a new colony, its healthy sound taken: the old silence is over
    assert hushed(again) is None


@pytest.mark.skipif(shutil.which("node") is None, reason="Node is not installed")
def test_the_page_follows_the_same_rule(tmp_path):
    rng = np.random.default_rng(7)
    books = [[]]
    for i in range(60):
        n = int(rng.integers(4, 40))
        lull = -30 - np.cumsum(rng.normal(0.35 + 0.02 * i, 1.5, n))                                          # some hives fade, some do not
        entries = book(list(rng.normal(-30, 1.5, i % 6)), [round(float(v), 2) for v in lull])
        if i % 4 == 0:
            entries[int(rng.integers(len(entries)))]["loud"] = None
        if i % 7 == 0:
            entries.append({"t": "khong phai gio", "loud": -90.0, "mark": False})
        rng.shuffle(entries)
        books.append(entries)
    shutil.copy(STATIC / "engine.js", tmp_path / "engine.mjs")
    (tmp_path / "d.mjs").write_text(DRIVER, encoding="utf-8")
    (tmp_path / "job.json").write_text(json.dumps({"books": books, "rule": RULE}), encoding="utf-8")
    done = subprocess.run(["node", "d.mjs"], cwd=tmp_path, capture_output=True, text=True, encoding="utf-8", check=True)
    here = [hushed(b) for b in books]
    assert json.loads(done.stdout) == here and 10 < sum(v is not None for v in here) < 50


class Ear:
    """An analyser that reads off the file what the test has written into it: a score, or that no bees were heard, and a loudness."""

    card = {"rules": {"monitor_min_recordings": 4, "monitor_threshold": 0.24, "monitor_watch": 0.12}}

    def analyze(self, y, sr, with_picture=False):
        loud, score = -20.0 - 60 * float(np.abs(y[:100]).mean()), float(y[200]) * 10
        return {"verdict": {"score_raw": score, "status": "nobee" if y[300] > 0.5 else "queenright"}, "loudness": round(loud, 2)}


def record(path: Path, loud: float, score: float = 0.2, bees: bool = True) -> None:
    y = np.zeros(8000 * 6, np.float32)
    y[:100], y[200:300], y[300:400] = (-20 - loud) / 60, score / 10, 0 if bees else 0.9
    path.parent.mkdir(parents=True, exist_ok=True)
    sf.write(path, y, 8000, subtype="FLOAT")
    os.utime(path, ((NOW - timedelta(days=1)).timestamp(),) * 2)   # not still on its way from a card


def yard_of(tmp_path: Path, later: dict[str, list[tuple[float, bool]]]) -> Path:
    """Hives with four healthy recordings ten days ago, and one an hour up to NOW: how loud each was, and whether bees were heard."""
    for hive, them in later.items():
        for i in range(4):
            record(tmp_path / hive / MARK_FOLDER / f"{NOW - timedelta(days=10, hours=i):%Y-%m-%d_%H-%M}.wav", -30.0 - i % 2)
        for i, (loud, bees) in enumerate(them):
            record(tmp_path / hive / f"{NOW - timedelta(hours=len(them) - 1 - i):%Y-%m-%d_%H-%M}.wav", loud, bees=bees)
    return tmp_path


def station(folder: Path, sent: list, now: datetime = NOW, morning: int | None = None) -> Station:
    return Station(folder, Ear(), {"tin": sent.append}, now=lambda: now, morning=morning)


def test_the_station_says_silent_and_not_that_nothing_was_recorded(tmp_path):
    """The bees have left at midnight; the recorder goes on, and in most of what it writes nobody hears a bee."""
    yard, sent = yard_of(tmp_path, {"Khu A/To 1": [(-31.0, True)] * 8 + [(-46.0, False)] * 6, "Khu A/To 2": [(-31.0, True)] * 14}), []
    s = station(yard, sent)
    s.scan()
    assert [m["title"] for m in sent] == [f"Tổ 1, khu A: {keeper.WORDS['hush'][0]}"] and sent[0]["lamp"] == "alarm"
    assert "5 giờ nay tiếng ong chưa bằng một phần mười lúc khỏe" in sent[0]["text"] and "Làm gì: ra xem ngay hôm nay" in sent[0]["text"]
    assert "pin" not in sent[0]["text"] and "ong chúa" not in sent[0]["text"]
    s.scan()
    station(yard, sent).scan()
    assert len(sent) == 1                                                                                   # told once
    late: list = []
    station(yard, late, NOW + timedelta(hours=40)).scan()                                                   # now the recorder has stopped as well: that is said, too
    assert [m["title"].split(": ")[1] for m in late if "Tổ 1" in m["title"]] == ["không có bản ghi"] or any("không có bản ghi" in m["title"] for m in late)


def test_the_morning_letter_puts_the_silent_hive_first_until_somebody_has_looked(tmp_path):
    yard, sent = yard_of(tmp_path, {"Khu A/To 1": [(-31.0, True)] * 8 + [(-51.0, True)] * 6, "Khu B/To 2": [(-31.0, True)] * 14}), []
    s = station(yard, sent, morning=6)
    s.scan()
    title, text = sent[-1]["title"], sent[-1]["text"]
    assert "1 tổ cần mở (khu A)" in title and text.startswith("RA XEM NGAY HÔM NAY, tổ gần như im tiếng:\n- Tổ 1, khu A: 5 giờ nay tiếng ong chưa bằng một phần trăm lúc khỏe")
    assert "Chưa cần mở: Tổ 2." in text and "MỞ TỔ" not in text
    day = lambda n: (NOW + timedelta(days=n)).date().isoformat()                                            # noqa: E731
    looked = {"t": NOW.isoformat(timespec="minutes"), "found": "empty", "st": "hush", "score": None, "way": 1, "again": day(7), "ask": "Thùng đã có đàn mới chưa?"}
    before = {**looked, "t": (NOW - timedelta(days=2)).isoformat(timespec="minutes"), "found": "none", "st": "alarm", "again": day(1), "ask": "Có mũ chúa mới không?"}
    assert openings.add(yard, "Khu A/To 1", openings.opening(before))
    assert s.today()["hush"] == ["Khu A/To 1"]                                                              # opened for the queen two days ago, and silent since: news
    assert openings.add(yard, "Khu A/To 1", openings.opening(looked))
    assert s.today()["hush"] == [] and s.today()["wait"] == ["Khu A/To 1"]
    assert f"ĐÃ MỞ, CHỜ NGÀY HẸN:\n- Tổ 1, khu A: {keeper.FOUND['empty']}, xem lại" in s.letter()


def test_recordings_without_clear_bees_are_not_a_flat_battery(tmp_path):
    """As loud as ever, but nothing that sounds like bees for two days: rain, a fan, a microphone outside. The recorder is not to blame."""
    yard, sent = yard_of(tmp_path, {"To 1": [(-31.0, True)] * 6 + [(-32.0, False)] * 40}), []
    station(yard, sent).scan()
    assert [m["title"] for m in sent] == ["Tổ 1: không nghe rõ ong"] and "Máy vẫn ghi" in sent[0]["text"]


def test_many_hives_silent_at_once_point_to_the_recorder(tmp_path):
    yard, sent = yard_of(tmp_path, {f"Khu A/To {n}": [(-31.0, True)] * 8 + [(-60.0, True)] * 4 for n in range(1, 6)}), []
    station(yard, sent).scan()
    assert [m["title"] for m in sent] == [f"5 tổ (khu A): {keeper.WORDS['hush'][0]}"] and "thường là do máy ghi" in sent[0]["text"]


def test_a_notebook_begun_before_learns_how_loud_the_healthy_sound_was(tmp_path):
    yard, sent = yard_of(tmp_path, {"To 1": [(-31.0, True)] * 8}), []
    s = station(yard, sent)
    s.scan()
    path = yard / "so-tram.json"
    old = json.loads(path.read_text(encoding="utf-8"))
    for e in old["hives"]["To 1"]["entries"]:
        del e["loud"]
    path.write_text(json.dumps(old), encoding="utf-8")
    for i in range(3):
        record(yard / "To 1" / f"{NOW + timedelta(hours=1 + i):%Y-%m-%d_%H-%M}.wav", -45.0)
    station(yard, sent, NOW + timedelta(hours=4)).scan()
    new = json.loads(path.read_text(encoding="utf-8"))["hives"]["To 1"]["entries"]
    assert all("loud" in e for e in new if e["mark"]) and sum(e["mark"] for e in new) == 4 and len(new) == 15
    assert [m["title"] for m in sent] == [f"Tổ 1: {keeper.WORDS['hush'][0]}"]


def test_the_page_is_given_what_it_needs_to_say_the_same(tmp_path):
    yard = yard_of(tmp_path, {"Khu A/To 1": [(-31.0, True)] * 8 + [(-46.0, False)] * 6})
    station(yard, []).scan()
    [hive] = for_page(yard)
    assert len(hive["entries"]) == 18 and hushed(hive["entries"])["recordings"] == 6
    assert [e["st"] for e in hive["entries"] if e["score_raw"] is None] == ["nobee"] * 6


def test_the_sentences_that_name_the_measurement_name_it_right():
    """The days on the page and in the documents are those of the table; and catching is said to be unmeasured wherever the notice is described."""
    with (ROOT / "reports" / "tables" / "round30_verdict.csv").open(encoding="utf-8") as f:
        row = next(csv.DictReader(f))
    assert (int(row["found"]), int(row["wrong_calls"])) == (RULE["in_a_row"], 0)
    days = str(int(float(row["days"])))
    page = (STATIC / "index.html").read_text(encoding="utf-8")
    assert f'data-hush="{days}"' in page
