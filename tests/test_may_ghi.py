"""The recorder one can solder together (may_ghi/main.py), on a made-up board: esp32_gia.py.

Weeks pass in seconds here. What is checked: no hour is missed, not one sample is changed, and after every fault the
board goes on by itself. That the wiring and the batteries hold in a real hive, only a real board can tell."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
import wave
from array import array
from datetime import datetime, timedelta
from pathlib import Path

import numpy as np
import pytest

from beehive import station
from beehive.inference import decode

from .esp32_gia import World, seconds_of

ROOT = Path(__file__).resolve().parents[1]
PROGRAM = (ROOT / "may_ghi" / "main.py").read_text(encoding="utf-8")
STATIC = ROOT / "web" / "static"
HUM = array("i", (np.random.default_rng(1).normal(0, 1500, 2048).astype("<i4") << 12).tobytes())


def quickly(f):
    """The same sums as the program's ``louder``, a whole block at once: for tests that run through weeks."""
    def louder(raw, out, n, seen):
        x = np.frombuffer(raw, "<i4")[:n] >> (16 - seen[2])
        y = np.clip(x, -32768, 32767)
        out[:2 * n] = y.astype("<i2").tobytes()
        seen[0], seen[1] = max(seen[0], int(np.abs(y).max())), seen[1] + int((x != y).sum())
    return louder


def board(tmp_path, settings="to = To 1\nphut = 1\n", at=(2026, 12, 27, 6, 40, 11), quick=True, **k):
    card = tmp_path / "the"
    card.mkdir()
    (card / "may-ghi.txt").write_text(settings, encoding="utf-8")
    if quick:
        k = {"viper": quickly, "sound": lambda first, n: HUM[:n], **k}
    return World(seconds_of(*at), **k), card


def names(card: Path) -> list[str]:
    return sorted(p.relative_to(card).as_posix() for p in card.rglob("*.wav"))


def notes(card: Path) -> str:
    return (card / "nhat-ky.txt").read_text(encoding="utf-8")


@pytest.mark.parametrize("drift", [0.0, 0.03, -0.03])
def test_a_week_alone_misses_no_hour(tmp_path, drift):
    """The board's own clock may run three per cent wrong while it sleeps: every hour still has its recording, named by the true time."""
    w, card = board(tmp_path, drift=drift)
    began, got = w.now, []
    while w.now < began + 7 * 86400:
        assert w.start(PROGRAM, str(card)) == "asleep"
        for p in card.rglob("*.wav"):
            with wave.open(str(p)) as f:
                assert (f.getnchannels(), f.getsampwidth(), f.getframerate(), f.getnframes()) == (1, 2, 16000, 60 * 16000)
            got.append(station.recorded_at(p))
            p.unlink()
    first = datetime(2026, 12, 27, 7)
    assert [t.replace(minute=0) for t in got] == [first + timedelta(hours=i) for i in range(len(got))] and len(got) == 168
    assert max(t.minute for t in got) <= (0 if drift >= 0 else 2) or drift   # it may begin a minute or two late, never in the wrong hour
    assert w.longest < 60 and not list(card.rglob("*.tam"))


def test_not_one_sample_is_changed(tmp_path):
    """Real bees through the made-up microphone: what the station opens is what was played, sample for sample."""
    import soundfile as sf

    y, rate = sf.read(str(STATIC / "samples" / "s1-queenless1-1.ogg"), dtype="int16", always_2d=True)
    bees = np.tile(y[:, 0], 2 + 70 * 16000 // len(y))

    def sound(first, n):
        return array("i", (bees[first:first + n].astype("<i4") << 12).tobytes())   # the program doubles it four times on the way to 16 bits

    w, card = board(tmp_path, "to = To 1\nkhu = Khu A\nphut = 1\n", quick=False, sound=sound, at=(2026, 12, 27, 6, 58, 30))
    assert w.start(PROGRAM, str(card)) == "asleep"
    assert names(card) == ["Khu A/To 1/20261227_070000.wav"]
    path = card / "Khu A" / "To 1" / "20261227_070000.wav"
    heard, at = decode(path.read_bytes())
    played = bees[w.heard - len(heard) - (-len(heard)) % 2048:][:len(heard)]
    assert at == 16000 and len(heard) == 60 * 16000
    assert np.array_equal(np.round(np.asarray(heard) * 32768).astype(int), played)
    yard = station.Station.__new__(station.Station)
    yard.yard = card
    assert list(yard.folders()) == ["Khu A/To 1"] and station.recorded_at(path) == datetime(2026, 12, 27, 7)


@pytest.mark.skipif(shutil.which("node") is None, reason="Node is not installed")
def test_the_page_takes_the_card(tmp_path):
    w, card = board(tmp_path, "to = Tổ 1\nkhu = Khu Đồi\nphut = 5\n")
    w.start(PROGRAM, str(card))
    w.start(PROGRAM, str(card))
    (name,) = names(card)
    assert name == "Khu Doi/To 1/20261227_070000.wav"
    (tmp_path / "go.mjs").write_text(
        f"import {{ stampOf, headOf }} from {json.dumps((STATIC / 'card.js').as_uri())};\n"
        f"import {{ sameName }} from {json.dumps((STATIC / 'book.js').as_uri())};\n"
        "import { readFileSync } from 'node:fs';\n"
        f"const b = readFileSync({json.dumps(str(card / name))});\n"
        "console.log(JSON.stringify([stampOf('20261227_070000.wav'), headOf(new Uint8Array(b).buffer, b.length).seconds, sameName('Tổ 1', 'To 1'), sameName('Khu Đồi', 'Khu Doi')]));\n",
        encoding="utf-8")
    run = subprocess.run(["node", str(tmp_path / "go.mjs")], capture_output=True, text=True, encoding="utf-8")
    assert json.loads(run.stdout) == ["2026-12-27T07:00", 300, True, True], run.stderr[-500:]


def test_the_first_twelve_are_the_healthy_sound(tmp_path):
    w, card = board(tmp_path, "to = To 1\nphut = 1\nkhoe = 1\n")
    w.run(PROGRAM, str(card), w.now + 15 * 3600)
    got = names(card)
    assert len(got) == 15 and sum("/khoe/" in n for n in got) == 12 == station.Station.__init__.__globals__.get("HEALTHY", 12)
    assert max(n for n in got if "/khoe/" in n).split("/")[-1] < min(n for n in got if "/khoe/" not in n).split("/")[-1]


def test_every_fault_is_said_and_outlived(tmp_path):
    """No card, no sound, no time, a full card: it is written down or blinked, nothing half-made is kept, and the next hour is recorded."""
    w, card = board(tmp_path)
    w.card = False                                     # somebody forgot the card
    assert w.start(PROGRAM, str(card)) == "asleep" and w.blinks % 2 == 1 and not names(card)   # the long light of the start, then twos
    w.card = True
    w.start(PROGRAM, str(card))
    assert len(names(card)) == 1
    w.cut_after = 5 * 16000                            # the plug is pulled five seconds into a recording
    assert w.start(PROGRAM, str(card)) == "power cut"
    assert len(names(card)) == 1 and len(list(card.rglob("*.tam"))) == 1
    w.run(PROGRAM, str(card), w.now + 2 * 3600)
    assert len(names(card)) >= 2 and not list(card.rglob("*.tam"))
    sound, w.sound = w.sound, lambda first, n: array("i", bytes(4 * n))
    w.start(PROGRAM, str(card))
    assert "Micro im lặng hoàn toàn" in notes(card).splitlines()[-1]
    w.sound, w.stall = sound, 0.01                     # a card so slow that sound is lost
    w.start(PROGRAM, str(card))
    assert "Thẻ nhớ ghi không kịp" in notes(card).splitlines()[-1]
    w.stall, w.sound = 0.0, lambda first, n: array("i", [2**31 - 1, -2**31] * (n // 2))
    w.start(PROGRAM, str(card))
    assert "Tiếng quá to" in notes(card).splitlines()[-1]


def test_a_full_card_is_not_written_over(tmp_path, monkeypatch):
    import os

    w, card = board(tmp_path)
    w.start(PROGRAM, str(card))
    w.start(PROGRAM, str(card))
    kept = names(card)
    monkeypatch.setattr(os, "statvfs", lambda path: (4096, 4096, 1000, 100, 100, 0, 0, 0, 0, 255), raising=False)
    w.start(PROGRAM, str(card))
    assert names(card) == kept and "Thẻ nhớ đầy" in notes(card).splitlines()[-1]


def test_without_a_time_it_records_nothing(tmp_path):
    """A recording with a wrong date would be judged against the wrong day. The line 'gio' sets the clock, once."""
    w, card = board(tmp_path, clock_runs=False)
    w.run(PROGRAM, str(card), w.now + 3 * 3600)
    assert not names(card) and "Máy chưa biết giờ" in notes(card)
    (card / "may-ghi.txt").write_bytes("\ufeffto = To 1\r\nphut = 1\r\ngio = 2026-12-27 21:58   # chỉnh giờ\r\n".encode())
    w.cause, w.known = 1, None                         # switched off and on again
    w.now = seconds_of(2026, 12, 27, 21, 58, 5)
    w.run(PROGRAM, str(card), w.now + 2 * 3600)
    assert names(card) == ["To 1/20261227_220000.wav", "To 1/20261227_230000.wav"]
    assert "gio" not in (card / "may-ghi.txt").read_text(encoding="utf-8") and w.clock_runs


def test_the_button_leaves_the_board_to_its_owner(tmp_path):
    w, card = board(tmp_path)
    w.pressed = True
    assert w.start(PROGRAM, str(card)) == "stopped" and not w.slept


def test_the_wiring_on_paper_is_the_wiring_in_the_program():
    page = (ROOT / "docs" / "may_ghi_tu_rap.md").read_text(encoding="utf-8")
    drawn = set(re.findall(r'data-wire="([^"]+)"', (ROOT / "docs" / "images" / "may-ghi-noi-day.svg").read_text(encoding="utf-8")))
    pin = dict(zip(("SCK", "WS", "SD"), map(int, re.search(r"^SCK, WS, SD = (\d+), (\d+), (\d+)", PROGRAM, re.M).groups())))
    card = dict(zip(("SCK", "MISO", "MOSI", "CS"), map(int, re.search(r"^CARD_PINS = (\d+), (\d+), (\d+), (\d+)", PROGRAM, re.M).groups())))
    clock = dict(zip(("SCL", "SDA"), map(int, re.search(r"^SCL, SDA = (\d+), (\d+)", PROGRAM, re.M).groups())))
    for part, legs in (("Micro INMP441", pin), ("Khe thẻ nhớ", card), ("Đồng hồ DS3231", clock)):
        for leg, no in legs.items():
            assert re.search(rf"^\| {part} \| `{leg}` \| `GPIO{no}` \|", page, re.M), (part, leg, no)
            assert f"{leg}-{no}" in drawn, (part, leg, no)
    sample = (ROOT / "may_ghi" / "may-ghi.txt").read_text(encoding="utf-8")
    for name in re.findall(r"^(\w+)\s*=", sample, re.M):
        assert f'cfg.get("{name}"' in PROGRAM and re.search(rf"^\| `{name} = ", page, re.M), name


@pytest.mark.skipif(shutil.which("micropython") is None, reason="MicroPython is not installed")
def test_micropython_itself_runs_it(tmp_path):
    """The interpreter of the board, built for a computer: a day on the made-up board, and every number comes back as it was played."""
    import soundfile as sf

    y, _ = sf.read(str(STATIC / "samples" / "s1-queenless1-1.ogg"), dtype="int16", always_2d=True)
    y[:, 0].astype("<i2").tofile(tmp_path / "bees.i16")
    (tmp_path / "the").mkdir()
    run = subprocess.run(["micropython", "-X", "heapsize=64m", str(ROOT / "tests" / "esp32_gia.py"), str(ROOT / "may_ghi" / "main.py"),
                          str(tmp_path / "the"), str(tmp_path / "bees.i16")], capture_output=True, text=True, encoding="utf-8")
    word, name, _, files, wrong, longest = run.stdout.splitlines()[-1].split()
    assert (word, name, files, wrong) == ("OUT", "micropython", "24", "0") and float(longest) < 60, run.stderr[-800:]
