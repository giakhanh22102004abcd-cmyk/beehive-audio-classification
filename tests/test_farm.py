"""A whole yard on the page (web/static/book.js, card.js): a memory card read by the station's own rules, a notebook that
grows, moves to another machine and comes back whole. Node runs the page's code; without Node these tests are skipped."""

from __future__ import annotations

import csv
import io
import json
import os
import shutil
import struct
import subprocess
import sys
import time
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pytest
import soundfile as sf

from beehive import keeper, openings
from beehive.inference import monitor
from beehive.station import ENOUGH, MARK_FOLDER, Station, clock_of, place, pressed, pressed_now, recorded_at

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "web" / "static"
NODE = shutil.which("node")
pytestmark = pytest.mark.skipif(NODE is None, reason="Node is not installed")
RULES = json.loads((STATIC / "data" / "index.json").read_text(encoding="utf-8"))["rules"]


@pytest.fixture(scope="module")
def js(tmp_path_factory):
    """``js(body, job)``: runs ``body`` with the page's modules B (book), C (card), E (engine) and ``job``; what it returns comes back."""
    folder = tmp_path_factory.mktemp("farm")
    for name in ("book", "card", "engine"):
        shutil.copy(STATIC / f"{name}.js", folder / f"{name}.mjs")

    def go(body: str, job=None):
        (folder / "job.json").write_text(json.dumps(job, ensure_ascii=False), encoding="utf-8")
        (folder / "run.mjs").write_text(
            "import fs from 'node:fs';\nconst [B, C, E] = await Promise.all(['./book.mjs', './card.mjs', './engine.mjs'].map((f) => import(f)));\n"
            "const job = JSON.parse(fs.readFileSync('job.json', 'utf8'));\n"
            f"const out = await (async () => {{ {body} }})();\nfs.writeFileSync('out.json', JSON.stringify(out ?? null));\n", encoding="utf-8")
        done = subprocess.run([NODE, "run.mjs"], cwd=folder, capture_output=True, text=True, encoding="utf-8")
        assert done.returncode == 0, done.stderr
        return json.loads((folder / "out.json").read_text(encoding="utf-8"))

    return go


@pytest.fixture
def vietnam(monkeypatch):
    """This computer's clock stands in Vietnam, for Python and for Node."""
    if not hasattr(time, "tzset"):
        pytest.skip("the clock of this system can not be moved")
    monkeypatch.setenv("TZ", "Asia/Ho_Chi_Minh")
    time.tzset()
    yield
    monkeypatch.undo()
    time.tzset()


# ---------------------------------------------------------------- names and times
def test_one_hive_has_one_name(js):
    same = [["Tổ số 03", "To 3", "to_3", "TO-003", "Tổ 3"], ["Khu A", "khu a", "KHU_A"], ["Đàn 7", "dan 7"], ["bờ ao", "Bờ Ao", "bo ao"]]
    other = [["Tổ 1", "Tổ 11"], ["Tổ 10", "Tổ 1"], ["Khu A", "Khu B"]]
    nice = {"to_01": "Tổ 1", "3": "Tổ 3", "hive 12": "Tổ 12", "khu b": "Khu B", "thung 4": "Thùng 4", "bờ  ao": "bờ ao", "WALDEN": "WALDEN",
            "KHU_B12": "Khu B12", "khu 2": "Khu 2", "Khu Đồi": "Khu Đồi", "Khu Ao": "Khu Ao"}   # a short name is no code: 'Khu Đồi' must not become 'Khu DOI'
    got = js("""return { same: job.same.map((g) => new Set(g.map((x) => B.keyOf(B.nice(x)))).size), other: job.other.map(([a, b]) => B.sameName(a, b)),
                nice: Object.fromEntries(Object.keys(job.nice).map((k) => [k, B.nice(k)])) };""", {"same": same, "other": other, "nice": nice})
    assert got == {"same": [1] * len(same), "other": [False] * len(other), "nice": nice}
    assert {k: keeper.nice(k) for k in nice} == nice and [len({keeper.key_of(keeper.nice(x)) for x in g}) for g in same] == [1] * len(same)   # the station's messages use the same names
    bees = ["Khu ong nội", "ONG NOI", "ong_nội A Tổ 3", "Dãy ong-nội", "Khu A Tổ 1", "Khu trong nội đồng", "Phong nội", "Ong ngoại"]          # and tell native bees by the same names
    assert js("return job.map((x) => B.isNative(x));", bees) == [keeper.is_native(x) for x in bees] == [True] * 4 + [False] * 4


def test_the_kind_of_bee_travels_with_the_notebook(js):
    """In one file from phone to phone, and a hive that is new there brings it along; one that the other phone knows better keeps its own."""
    got = js("""const hives = [{ id: 'haaaaa', name: 'Tổ 1', zone: 'Khu A', bee: 'noi', entries: [] }, { id: 'hbbbbb', name: 'Tổ 2', zone: 'Khu A', entries: [] }];
                const file = JSON.stringify(B.pack(hives, { made: '2026-12-27T09:00', model: 'x' })), here = [{ id: 'hccccc', name: 'Tổ 2', zone: 'Khu A', bee: 'noi', entries: [] }];
                B.join(here, B.unpack(file));
                return { back: B.unpack(file).map((h) => h.bee ?? null), here: here.map((h) => [h.name, h.bee ?? null]) };""", None)
    assert got == {"back": ["noi", None], "here": [["Tổ 2", "noi"], ["Tổ 1", "noi"]]}


def moth(path: Path, clock: str) -> Path:
    """The first bytes of a file as an AudioMoth writes them, with a second of silence."""
    words = f"Recorded at 23:00:00 25/12/2026 (UTC{clock}) by AudioMoth 24F319045F4F4C2F at medium gain while battery was greater than 4.9V.".encode()
    words += b"\0" * (384 - len(words))
    listed = b"INFOICMT" + struct.pack("<I", len(words)) + words
    body = b"WAVEfmt " + struct.pack("<IHHIIHH", 16, 1, 1, 8000, 16000, 2, 16) + b"LIST" + struct.pack("<I", len(listed)) + listed
    body += b"data" + struct.pack("<I", 16000) + b"\0" * 16000
    path.write_bytes(b"RIFF" + struct.pack("<I", len(body)) + body)
    return path


def test_the_page_and_the_station_read_the_same_time(js, tmp_path, vietnam):
    names = ["20261226_060000.wav", "2026-12-26 06h05.mp3", "REC 2026.12.26 18-45-02.flac", "WALDEN_20260601_140505.wav", "20261326_060000.wav", "20260230_060000.ogg", "ZOOM0001.WAV"]
    got = js("return job.map(C.stampOf);", names)
    for name, t in zip(names, got):
        (tmp_path / name).write_bytes(b"x")
        os.utime(tmp_path / name, (0, 0))
        there = recorded_at(tmp_path / name)
        assert t == (None if there.year == 1970 else there.isoformat(timespec="minutes")), name


@pytest.mark.parametrize("clock, here", [("", "2026-12-26T06:00"), ("+7", "2026-12-25T23:00"), ("-5", "2026-12-26T11:00"), ("+5:30", "2026-12-26T00:30")])
def test_a_recorder_that_keeps_another_clock(js, tmp_path, vietnam, clock, here):
    f = moth(tmp_path / "20261225_230000.WAV", clock)
    assert recorded_at(f).isoformat(timespec="minutes") == here
    east, about = js("""const bytes = fs.readFileSync(job), file = Object.assign(new Blob([bytes]), { name: '20261225_230000.WAV' });
                        return [C.clockOf(bytes.subarray(0, 1024).toString('latin1')), await C.aboutOf(file, B)];""", str(f))
    assert timedelta(minutes=east) == clock_of(f).utcoffset(None)
    assert (about["t"], about["how"], about["long"], about["head"]["seconds"]) == (here, "name", False, 1)


# ---------------------------------------------------------------- the folders of a card
def test_the_page_and_the_station_see_the_same_hives(js, tmp_path):
    files = ["Khu A/To 1/khoe/20261216_090000.wav", "Khu A/To 1/20261226_060000.wav", "Khu A/To 2/20261226_060000.wav", "bờ ao/To 3/khoe/20261216_090000.wav",
             "bờ ao/To 3/20261226_060000.wav", "To 4/20261226_060000.wav", "To 4/khoe/20261216_090000.wav"]
    for f in files:
        (tmp_path / f).parent.mkdir(parents=True, exist_ok=True)
        (tmp_path / f).write_bytes(b"x")
    s = Station(tmp_path, type("Ear", (), {"card": {}})(), now=lambda: datetime.now() + timedelta(days=1))
    station = sorted((*place(key), mark) for key, folder in s.folders().items() for _, mark in s.unheard(folder, []))
    page = js("return job.map((f) => C.placeOf(`the nho/${f}`, [], B));", files)
    assert sorted((p["hive"], p["zone"], p["mark"]) for p in page) == station
    assert MARK_FOLDER == "khoe"


@pytest.mark.parametrize("path, hive, zone, mark", [
    ("Khu A/To 1/20261226_060000.wav", "Tổ 1", "Khu A", False),               # the zone's own folder was chosen
    ("To 1/20261226_060000.wav", "Tổ 1", "", False),                          # the hive's own folder
    ("To 1/khoe/20261226_060000.wav", "Tổ 1", "", True),
    ("the nho/Khu A/To 1/DATA/20261226/20261226_060000.wav", "Tổ 1", "Khu A", False),   # folders a recorder makes by itself
    ("the nho/Khu A/To 1/khoe/20261226/060000.wav", "Tổ 1", "Khu A", True),
    ("20261226_060000.wav", "", "", False),                                   # a file on its own says nothing
    ("DCIM/20261226_060000.wav", "", "", False),
    ("To4_20261226_060000.wav", "Tổ 4", "", False),                           # the hive in the file's name
    ("WALDEN_20261226_060000.wav", "WALDEN", "", False),                      # a recorder that carries a name
    ("REC_20261226_060000.wav", "", "", False),
])
def test_where_a_recording_belongs(js, path, hive, zone, mark):
    assert js("return C.placeOf(job, [], B);", path) == {"hive": hive, "zone": zone, "mark": mark}


HIVES = [{"id": "h1", "name": "Tổ 1", "zone": "Khu A", "entries": [{"t": "2026-12-26T06:00", "file": "20261226_060000.wav"}]},
         {"id": "h2", "name": "Tổ 2", "zone": "Khu A", "entries": [], "bad": ["2026-12-26T06:00|20261226_060000.wav|7"]},
         {"id": "h3", "name": "Tổ 2", "zone": "Khu B", "entries": []}]


def card(*files: tuple) -> list[dict]:
    return [{"path": path, "name": path.rsplit("/", 1)[-1], "size": 7, "t": t, "how": how} for path, t, how in files]


def test_a_card_is_sorted_by_hive_and_nothing_is_heard_twice(js):
    items = card(("c/Khu A/To 1/20261226_060000.wav", "2026-12-26T06:00", "name"), ("c/Khu A/To 1/20261226_070000.wav", "2026-12-26T07:00", "name"),
                 ("c/Khu A/To 2/20261226_060000.wav", "2026-12-26T06:00", "name"), ("c/Khu A/To 9/20261226_060000.wav", "2026-12-26T06:00", "name"),
                 ("c/Khu C/To 1/20261226_060000.wav", "2026-12-26T06:00", "name"), ("c/To 2/20261226_080000.wav", "2026-12-26T08:00", "name"),
                 *[(f"c/Khu A/To 1/REC{i}.wav", f"2026-12-26T09:0{i}", "file") for i in range(4)])
    got = js("return C.sortCard(job.items, job.hives, B).map(({ id, name, zone, ask, twin, had, bad, items, blurred }) => ({ id, name, zone, ask, twin, had, bad, n: items.length, blurred: blurred.length }));",
             {"items": items, "hives": HIVES})
    by = {(g["name"], g["zone"]): g for g in got}
    assert by["Tổ 1", "Khu A"] == {"id": "h1", "name": "Tổ 1", "zone": "Khu A", "ask": False, "twin": None, "had": 1, "bad": 0, "n": 1, "blurred": 4}   # files stamped when they were copied
    assert (by["Tổ 2", "Khu A"]["id"], by["Tổ 2", "Khu A"]["bad"], by["Tổ 2", "Khu A"]["n"]) == ("h2", 1, 0)   # could not be read last time
    assert (by["Tổ 9", "Khu A"]["id"], by["Tổ 9", "Khu A"]["twin"]) == (None, None)   # a new hive
    assert (by["Tổ 1", "Khu C"]["id"], by["Tổ 1", "Khu C"]["twin"]) == (None, "h1")   # new, or Tổ 1 moved: the keeper is asked
    assert by["Tổ 2", ""]["ask"] and got[-1]["ask"]   # which of the two hives of that name? asked, and last in the list
    turned = js("return C.sortCard(job.items, [job.hives[2], ...job.hives], B).map((g) => g.zone);", {"items": card(("c/Khu A/To 1/a_20261226_0100.wav", "x", "name"), ("c/Khu B/To 2/a_20261226_0100.wav", "x", "name"), ("c/Bờ ao/To 5/a_20261226_0100.wav", "x", "name")), "hives": HIVES})
    assert turned == ["Khu B", "Khu A", "Bờ ao"]   # as the zones stand in the notebook, a new one last


# ---------------------------------------------------------------- a recorder that never stops
def test_a_long_file_gives_five_minutes_of_every_hour(js, tmp_path):
    rate, long = 200, 2 * 3600 + 100   # so slow a rate only keeps the file small
    y = np.round(np.sin(np.arange(long * rate) / 50) * 9000).astype(np.int16)
    f = tmp_path / "20261225_220000.wav"
    sf.write(f, np.stack([y, y], 1), rate, subtype="PCM_16")
    cuts = js("""const bytes = fs.readFileSync(job), file = new Blob([bytes]), head = C.headOf(bytes.buffer.slice(bytes.byteOffset, bytes.byteOffset + 4096), bytes.length);
                 const out = [];
                 for (const [s, n] of C.piecesOf(head.seconds)) { const w = E.parseWav(await C.cut(file, head, s, n).arrayBuffer()); out.push({ s, rate: w.rate, n: w.samples.length, some: [...w.samples.subarray(0, 40)] }); }
                 return { seconds: head.seconds, out, short: C.piecesOf(2 * 3600 + 59) };""", str(f))
    assert cuts["seconds"] == long and [(c["s"], c["n"] / rate) for c in cuts["out"]] == [(0, 300), (3600, 300), (7200, 100)]
    assert cuts["short"] == [[0, 300], [3600, 300]]   # less than a minute at the end is left out

    class Ear:
        card = {"rules": RULES}
        heard: list = []

        def analyze(self, samples, sr, with_picture=False):
            self.heard.append((samples, sr))
            return {"verdict": {"score_raw": 0.5, "status": "queenright"}}

    entries = Station(tmp_path, Ear()).hear(f, False)
    assert [(e["t"], e["from"]) for e in entries] == [("2026-12-25T22:00", 0), ("2026-12-25T23:00", 3600), ("2026-12-26T00:00", 7200)]
    for c, (samples, sr) in zip(cuts["out"], Ear.heard):
        assert (c["rate"], c["n"]) == (sr, len(samples)) and np.allclose(c["some"], samples[:40], atol=1e-7)


def test_the_server_plays_the_very_piece_that_was_heard(tmp_path, monkeypatch):
    """The page asks the station for ``?giay=`` of a long file and gets those five minutes alone, not hours of sound."""
    pytest.importorskip("httpx")
    from fastapi.testclient import TestClient

    from beehive.station import for_page

    sys.path.insert(0, str(ROOT / "web"))
    import server

    class Ear:
        card = {"rules": RULES}

        def analyze(self, samples, sr, with_picture=False):
            return {"verdict": {"score_raw": 0.1, "status": "queenright"}}

    yard, rate = tmp_path / "trai", 200
    (yard / "Khu A" / "To 1").mkdir(parents=True)
    f = yard / "Khu A" / "To 1" / "20261225_220000.wav"
    sf.write(f, (np.arange(2 * 3600 * rate) // (60 * rate) * 100).astype(np.int16), rate, subtype="PCM_16")   # every minute says its own number
    os.utime(f, (0, 0))
    Station(yard, Ear(), now=lambda: datetime(2026, 12, 26, 1, 0)).scan()
    [h] = for_page(yard)
    assert [(e["t"], e["from"]) for e in h["entries"]] == [("2026-12-25T22:00", 0), ("2026-12-25T23:00", 3600)] and len({e["id"] for e in h["entries"]}) == 2
    monkeypatch.setenv("NGHE_TO_TRAI", str(yard))
    ask = TestClient(server.create_app(lambda: None, STATIC, None)).get
    whole, part = ask("/api/yard/Khu A/To 1/20261225_220000.wav"), ask("/api/yard/Khu A/To 1/20261225_220000.wav?giay=3600")
    assert (whole.status_code, part.status_code, len(whole.content)) == (200, 200, f.stat().st_size)
    y, sr = sf.read(io.BytesIO(part.content), dtype="int16")
    assert (sr, len(y)) == (rate, 300 * rate) and abs(int(y[0]) - 6000) <= 1 and abs(int(y[-1]) - 6400) <= 1
    assert ask("/api/yard/Khu A/To 1/20261225_220000.wav?giay=99999").status_code == 404
    assert ask("/api/yard/Khu A/To 1/khac.wav?giay=0").status_code == 404

    # the notebook itself: asked for every minute by every phone of the yard, sent only when there is a newer one
    monkeypatch.setenv("NGHE_TO_DIA_CHI", "http://192.168.1.23:8000")
    first = ask("/api/yard")
    assert first.json() == {"hives": for_page(yard), "door": "http://192.168.1.23:8000"} and first.headers["etag"]
    again = ask("/api/yard", headers={"If-None-Match": first.headers["etag"]})
    assert (again.status_code, again.content) == (304, b"")
    sf.write(yard / "Khu A" / "To 1" / "20261226_003000.wav", np.zeros(200, np.int16), rate, subtype="PCM_16")
    os.utime(yard / "Khu A" / "To 1" / "20261226_003000.wav", (0, 0))
    Station(yard, Ear(), now=lambda: datetime(2026, 12, 26, 1, 0)).scan()
    newer = ask("/api/yard", headers={"If-None-Match": first.headers["etag"]})
    assert newer.status_code == 200 and len(newer.json()["hives"][0]["entries"]) == 3


# ---------------------------------------------------------------- what was found in a hive, told to the station
OPENING = {"t": "2026-12-26T07:40", "found": "cells", "st": "alarm", "score": 3.2, "way": 1, "again": "2027-01-02", "ask": "Tìm trứng mới.", "yard": {"alarm": 1, "watch": 0, "ok": 3, "none": 0}}


def test_an_opening_is_read_alike_by_the_page_and_the_station(js):
    """Whatever comes from another phone or out of a file: the same shape is kept, and the same nonsense is thrown away."""
    odd = [{**OPENING, **more} for more in ({}, {"pick": 1, "ask": "x" * 300}, {"again": ""}, {"score": "3"}, {"found": "ma"}, {"st": "tím"}, {"t": "hôm qua"}, {"yard": {"alarm": 1}})]
    page = js("return job.map((c) => (B.joined([], [c]) || [null])[0]);", odd)
    assert page == [openings.opening(c) for c in odd] and [c is None for c in page] == [False] * 4 + [True] * 3 + [False]
    assert all(openings.opening(x) is None for x in (None, [], {"found": []}, {**OPENING, "again": "2028-01-01"}))   # nobody quiets a hive for a year
    assert js("return [B.joined([job], [job]), B.joined([job], [{ ...job, t: '2026-12-20T08:00' }]).map((c) => c.t)];", OPENING) == [None, ["2026-12-20T08:00", OPENING["t"]]]


def test_what_one_phone_finds_every_phone_of_the_yard_sees(tmp_path, monkeypatch):
    for needed in ("fastapi", "httpx", "soundfile"):
        pytest.importorskip(needed)
    from fastapi.testclient import TestClient

    sys.path[:0] = [str(ROOT), str(ROOT / "web")]
    import server
    from tests import test_station

    test_station.fill(tmp_path, "Khu B/To 2", [0.2] * 2 + [0.9] * 12)
    Station(tmp_path, test_station.Ear(), now=lambda: test_station.NOW).scan()
    monkeypatch.setenv("NGHE_TO_TRAI", str(tmp_path))
    client = TestClient(server.create_app(lambda: None, STATIC, None))
    seen = client.get("/api/yard")
    assert "checks" not in seen.json()["hives"][0]
    tell = lambda hive, body, kind="application/json": client.put(f"/api/mo/{hive}", content=body, headers={"content-type": kind}).status_code  # noqa: E731
    good = json.dumps(OPENING)
    assert [tell("Khu B/To 2", good), tell("Khu B/To 2", good)] == [200, 200]
    assert [tell("Khu B/To 9", good), tell("To 2", good), tell("Khu B/To 2", good, "text/plain"), tell("Khu B/To 2", "{"), tell("Khu B/To 2", '{"t": 1}'), tell("Khu B/To 2", good + " " * 3000)] == [404, 404, 415, 400, 400, 413]
    then = client.get("/api/yard", headers={"If-None-Match": seen.headers["etag"]})
    assert then.status_code == 200 and then.json()["hives"][0]["checks"] == [OPENING]
    assert client.get("/api/yard", headers={"If-None-Match": then.headers["etag"]}).status_code == 304


# ---------------------------------------------------------------- files that were pressed
def test_the_page_and_the_station_doubt_the_same_files(js):
    """Below the lowest bit rate at which M4A and MP3 both did as well as WAV (round 19) a lamp is doubted, by the same line on both sides."""
    with (ROOT / "reports" / "tables" / "round19_compressed_files.csv").open(encoding="utf-8", newline="") as f:
        good: dict = {}
        for r in csv.DictReader(f):
            good.setdefault(r["format"], []).append(r["as_good_as_wav"] == "True")
    rates = {128: ("m4a128", "mp3_128"), 64: ("m4a64", "mp3_64")}
    assert ENOUGH == min(kbps for kbps, both in rates.items() if all(all(good[f]) for f in both))
    assert f"ENOUGH = {ENOUGH};" in (STATIC / "book.js").read_text(encoding="utf-8")
    minute = lambda kbps: round(kbps * 1000 * 60 / 8)  # noqa: E731
    files = [("a.mp3", minute(128), 60), ("a.m4a", minute(113.4), 60), ("a.mp3", minute(64), 60), ("a.ogg", minute(32), 60), ("a.OPUS", minute(32), 60),
             ("a.wav", minute(64), 60), ("a.FLAC", minute(64), 60), ("a.mp3", minute(64), None), ("a.mp3", None, 60)]
    notes = [{"file": f, "size": size, "dur": dur, "mark": False, "t": "2026-12-26T06:00"} for f, size, dur in files]
    assert js("return job.map((e) => B.pressed(e));", notes) == [pressed(e) for e in notes] == [False, False, True, True, True, False, False, False, False]
    old = {**notes[2], "t": "2026-12-20T06:00"}
    assert [pressed_now(x) for x in ([], [old, notes[0]], [{**old, "mark": True}, notes[0]], [notes[0], notes[2]])] == [False, False, True, True]   # only the healthy sound and the last day count


# ---------------------------------------------------------------- a notebook that grows, moves and comes back
def notebook(n: int) -> dict:
    rng, t0 = np.random.default_rng(4), datetime(2026, 11, 1)
    return {"id": "habcd12345", "name": "Tổ 1", "zone": "Khu A", "checks": [
                {"t": "2026-11-20T08:00", "found": "none", "st": "alarm", "score": 0.4, "yard": {"alarm": 1, "watch": 0, "ok": 2, "none": 0}, "way": 0, "again": "2026-11-23", "ask": "Có mũ chúa mới không?"}],
            "entries": [{"id": f"e{k}", "t": (t0 + timedelta(hours=k)).isoformat(timespec="minutes"), "mark": k < 12, "file": f"{k}.wav", "size": 9, "score_raw": round(float(rng.normal(k / n, 0.4)), 4),
                         "dur": 60, "n": 12, "parts": [round(float(v), 4) for v in rng.normal(0, 0.1, 7)], "v": {"status": "alarm"}, "w": [[1] * 7] * 12, "q": [[0.1] * 7] * 12, "m": {}, "s": {"used": False}} for k in range(n)]}


def test_older_recordings_keep_what_the_lamp_needs(js):
    book = notebook(300)
    before = monitor(book["entries"], RULES)
    thinned = js("B.thin(job); return job;", book)
    full = [e for e in thinned["entries"] if "v" in e]
    assert len(full) == 48 and min(e["t"] for e in full) > max(e["t"] for e in thinned["entries"] if "v" not in e)
    assert monitor(thinned["entries"], RULES) == before
    assert len(json.dumps([e for e in thinned["entries"] if "v" not in e])) / 252 < 330   # bytes for an older recording


def test_a_saved_notebook_opens_on_another_machine(js):
    book = notebook(60)
    got = js("""const file = JSON.stringify(B.pack([job], { made: '2026-12-26T18:00', model: '2.0.0' })), hives = [], first = B.join(hives, B.unpack(file)), again = B.join(hives, B.unpack(file));
                return { first, again, hives };""", book)
    assert got["first"] == {"hives": 1, "met": 0, "entries": 60, "checks": 1} and got["again"] == {"hives": 0, "met": 1, "entries": 0, "checks": 0}
    there = got["hives"][0]
    assert (there["id"], there["name"], there["zone"], there["checks"]) == (book["id"], book["name"], book["zone"], book["checks"])
    assert monitor(there["entries"], RULES) == monitor(book["entries"], RULES)


def test_the_page_opens_the_stations_notebook(js):
    station = {"hives": {"Khu B/To 7": {"entries": [{"t": "2026-12-26T06:00", "mark": False, "file": "a.wav", "size": 5, "score_raw": 0.31, "status": "alarm", "parts": [0.1] * 7, "at": [0] * 7},
                                                    {"t": "2026-12-26T07:00", "mark": False, "file": "b.wav", "size": 5, "score_raw": None, "fault": "Tệp rỗng."}], "told": "ok"}}, "waiting": []}
    [h] = js("return B.unpack(JSON.stringify(job));", station)
    assert (h["name"], h["zone"], h["id"], len(h["entries"]), h["entries"][0]["score_raw"], h["entries"][1]["score_raw"]) == ("Tổ 7", "Khu B", None, 2, 0.31, None)


@pytest.mark.parametrize("text", ["", "[]", '{"hives": []}', '{"a": 1}', "not json"])
def test_another_file_is_refused_in_plain_words(js, text):
    assert "không phải sổ của Nghe Tổ" in js("try { B.unpack(job); return ''; } catch (e) { return e.message; }", text)


def test_a_saved_notebook_brings_nothing_it_should_not(js):
    odd = {"hives": {"Khu A/Tổ 1": {"id": "mau:S4", "entries": [{"t": "x", "score_raw": 1}, {"t": "2026-12-26T06:00", "score_raw": "1"}, {"t": "2026-12-26T06:00", "score_raw": 1, "v": {"title": "<b>"}, "parts": [1]}],
                                    "checks": [{"t": "2026-12-26T06:00", "found": "gold", "st": "ok"}, {"t": "2026-12-26T06:00", "found": "queen", "st": "ok", "again": "soon", "more": 1}]}}}
    assert js("return B.unpack(JSON.stringify(job));", odd) == [{"id": None, "name": "Tổ 1", "zone": "Khu A", "entries": [{"t": "2026-12-26T06:00", "mark": False, "file": "", "score_raw": 1}],
                                                                "checks": [{"t": "2026-12-26T06:00", "found": "queen", "st": "ok", "score": None}]}]
