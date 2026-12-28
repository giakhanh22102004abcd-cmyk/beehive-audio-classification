"""Microphones on one small computer (src/beehive/micro.py): the right sound in the right folder, and every fault said.

A made-up PortAudio stands in for the sound card, so these tests need no microphone. What they cannot show is a real one."""

from __future__ import annotations

import errno
import json
import os
import random
import re
import subprocess
import sys
import threading
import wave
from array import array
from datetime import datetime, timedelta
from pathlib import Path
from types import SimpleNamespace

import pytest

from beehive import micro, station
from beehive.micro import HEALTHY, Micro, MicroError, Recorder, call, find, home, microphones, next_hour, port_of, read_pairs, record, said

ROOT = Path(__file__).resolve().parents[1]
RULES = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
NOW = datetime(2026, 12, 26, 14, 37, 5)


class Stream:
    """Puts blocks of one steady tone into the callback from another thread, as a sound card does."""

    def __init__(self, card, device, samplerate, channels, dtype, callback):
        assert (channels, dtype) == (1, "int16")
        self.card, self.d, self.rate, self.callback, self.off = card, card.devices[device], samplerate, callback, threading.Event()

    def start(self):
        self.card.open += 1
        threading.Thread(target=self.run, daemon=True).start()

    def run(self):
        if self.card.together:
            self.card.together.wait(5)   # no sound before all of them listen: raises when they are opened one after the other
        frames = self.rate // 10
        for k in range(self.d.get("blocks", 60)):
            if self.off.is_set():
                return
            loud = 30000 if k < 4 else self.d["loud"]   # every microphone thumps when it is switched on, 0.4 s here
            self.callback(array("h", [loud, -loud] * (frames // 2)).tobytes(), frames, None, None)

    def close(self):
        self.off.set()
        self.card.open -= 1


class Card:
    """Stands in for the module ``sounddevice``."""

    PortAudioError = type("PortAudioError", (Exception,), {})

    def __init__(self, *devices, ways=("ALSA",), way=0, together=0):
        self.devices = [{"max_input_channels": 1, "hostapi": way, "default_samplerate": 48000.0, "loud": 5000, **d} for d in devices]
        self.ways, self.default, self.open = ways, SimpleNamespace(hostapi=0), 0
        self.together = threading.Barrier(together) if together else None

    def query_hostapis(self):
        return [{"name": w} for w in self.ways]

    def query_devices(self):
        return self.devices

    def check_input_settings(self, device, channels, dtype, samplerate):
        if samplerate not in self.devices[device].get("rates", (16000, 48000)):
            raise self.PortAudioError("Invalid sample rate")

    def RawInputStream(self, **k):  # noqa: N802
        return Stream(self, **k)


@pytest.fixture
def ports(tmp_path):
    """/sys/class/sound of a computer with two alike USB microphones and one of its own."""
    links = {"card0": "devices/pci0000:00/0000:00:1f.3", "card1": "devices/usb1/1-1/1-1.2/1-1.2:1.0", "card2": "devices/usb1/1-1/1-1.3/1-1.3:1.0"}
    system = tmp_path / "sys" / "class" / "sound"
    for card, where in links.items():
        (tmp_path / "sys" / where).mkdir(parents=True)
        (system / card).mkdir(parents=True)
        try:
            (system / card / "device").symlink_to(tmp_path / "sys" / where, target_is_directory=True)
        except OSError:
            pytest.skip("this system makes no links")
    return system


def alike():
    return [{"name": "USB PnP Sound Device: Audio (hw:1,0)", "loud": 3000}, {"name": "USB PnP Sound Device: Audio (hw:2,0)", "loud": 9000}]


def loudness(path: Path) -> int:
    with wave.open(str(path)) as w:
        assert (w.getnchannels(), w.getsampwidth()) == (1, 2)
        return max(array("h", w.readframes(w.getnframes())))


# ------------------------------------------------------------------ which microphone hears which hive
def test_a_microphone_is_known_by_its_usb_port(ports):
    found = microphones(Card(*alike(), {"name": "HDA Intel PCH: ALC257 (hw:0,0)"}, {"name": "default"}, {"name": "Loa", "max_input_channels": 0}), ports)
    assert [(m.no, m.port) for m in found] == [(0, "1-1.2"), (1, "1-1.3"), (2, "")]
    assert find("1-1.3", found).no == 1 and find("0", found).no == 0 and find("hda intel", found).no == 2
    assert port_of("USB PnP Sound Device: Audio (hw:7,0)", ports) == "" == port_of("Micro lạ", ports)


def test_two_alike_microphones_are_never_guessed_at(ports):
    found = microphones(Card(*alike()), ports)
    with pytest.raises(MicroError, match=r"Có 2 micro cùng tên .*cổng USB 1-1\.2.*cổng USB 1-1\.3"):
        find("USB PnP", found)
    with pytest.raises(MicroError, match="Không thấy micro “1-1.4”"):
        find("1-1.4", found)


def test_what_the_command_calls_a_microphone_finds_it_again(ports):
    for card in (Card(*alike()), Card(*alike(), {"name": "Micro cài áo"}), Card({"name": "Micro"}, {"name": "Micro 2"}, {"name": "Micro"})):
        found = microphones(card, ports)
        assert [find(call(m, found), found) for m in found] == found
    assert [call(m, found) for m in found] == ["0", "Micro 2", "2"]   # the last yard: two of one name


def test_the_hive_keeps_its_microphone_when_the_numbers_change(tmp_path, ports):
    """After a restart Linux may give the cards other numbers. The port stays, and with it the hive."""
    hives, folder = {"To 1": "1-1.2", "To 2": "1-1.3"}, tmp_path / "trai"
    for turn, cards in enumerate((alike(), alike()[::-1])):
        got = Recorder(folder, hives, Card(*cards), now=lambda t=turn: NOW.replace(hour=14 + t), seconds=1, system=ports).once()
        assert [loudness(got[k][0]) for k in hives] == [3000, 9000]
    swapped = Recorder(tmp_path / "so", {"To 1": "0", "To 2": "1"}, Card(*alike()[::-1]), now=lambda: NOW, seconds=1, system=ports).once()
    assert loudness(swapped["To 1"][0]) == 9000   # what a bare number does; the command warns about it


def test_windows_lists_each_microphone_once():
    names = ["Microphone (USB PnP Sound Devic", "Primary Sound Capture Driver", "Microphone (USB PnP Sound Device)", "Microphone (2- USB PnP Sound Device)"]
    card = Card(*[{"name": n, "hostapi": int(i > 0)} for i, n in enumerate(names)], ways=("MME", "Windows DirectSound"))
    found = microphones(card)
    assert [m.no for m in found] == [2, 3] and find("2- USB", found).no == 3


@pytest.mark.parametrize("text", ["To 1", "=3", "To 1=", "../x=1", "Khu A/../To 1=1", "a/b/c=1", "To:1=1", ".an=1", "_tam=1", "Khu A/khoe=1", "Khu A/=1"])
def test_a_pair_that_names_no_hive_is_refused(text):
    with pytest.raises(MicroError):
        read_pairs([text])


def test_pairs_are_read_and_said_like_a_keeper_does():
    assert read_pairs(["Khu A/to_1 = 1-1.2", r"Khu B\To 2=hw=3"]) == {"Khu A/to_1": "1-1.2", "Khu B/To 2": "hw=3"}
    assert (said("Khu A/to_1"), said("thùng vàng")) == ("Tổ 1, khu A", "thùng vàng")
    with pytest.raises(MicroError, match="nhắc hai lần"):
        read_pairs(["To 1=1", "Tổ 01=2"])


def test_a_hive_keeps_the_folder_it_has(tmp_path):
    (tmp_path / "Khu A" / "to_01").mkdir(parents=True)
    assert home(tmp_path, "Khu a/Tổ 1") == tmp_path / "Khu A" / "to_01"
    assert home(tmp_path, "Khu B/Tổ 2") == tmp_path / "Khu B" / "Tổ 2"


# ------------------------------------------------------------------ what lies in the folder afterwards
def test_the_station_finds_what_was_recorded(tmp_path):
    card = Card({"name": "A"}, {"name": "B"}, {"name": "C"}, together=3)
    got = Recorder(tmp_path, {"Khu A/To 1": "a", "Khu A/To 2": "b", "Khu B/To 3": "c"}, card, now=lambda: NOW, seconds=2).once()
    assert {k: (p.relative_to(tmp_path).as_posix(), fault) for k, (p, fault) in got.items()} == {k: (f"{k}/20261226_143705.wav", "") for k in got}
    assert card.open == 0        # all three heard at the same time (the card gives no sound otherwise), and all three closed again
    for path, _ in got.values():
        with wave.open(str(path)) as w:
            assert (w.getframerate(), w.getnframes()) == (16000, 32000)
        os.utime(path, (NOW.timestamp(), NOW.timestamp()))
    ear = SimpleNamespace(card={"rules": {}}, analyze=lambda *a, **k: {"verdict": {"score_raw": 0.1, "status": "queenright"}})
    s = station.Station(tmp_path, ear, now=lambda: NOW.replace(hour=16), morning=None)
    s.scan()
    assert {k: [e["t"] for e in h["entries"]] for k, h in s.book["hives"].items()} == {k: ["2026-12-26T14:37"] for k in got}


def test_the_healthy_sound_is_gathered_first(tmp_path):
    for k in range(HEALTHY + 2):
        Recorder(tmp_path, {"To 1": "0"}, Card({"name": "A"}), now=lambda k=k: NOW.replace(hour=k), healthy=True, seconds=1).once()
    assert len(list((tmp_path / "To 1" / "khoe").glob("*.wav"))) == HEALTHY and len(list((tmp_path / "To 1").glob("*.wav"))) == 2


def test_it_records_what_the_measurements_had():
    assert (micro.PIECE, micro.MARK_FOLDER) == (station.PIECE, station.MARK_FOLDER) and HEALTHY == RULES["mark_hours"]
    assert next_hour(NOW) == datetime(2026, 12, 26, 15) and next_hour(datetime(2026, 12, 31, 23, 0)) == datetime(2027, 1, 1)


def test_a_microphone_without_the_usual_rate_records_at_its_own(tmp_path):
    take = record(Card({"name": "A", "rates": (48000,)}), Micro(0, "A", rate=48000), 1, tmp_path / "x.wav")
    with wave.open(str(tmp_path / "x.wav")) as w:
        assert (w.getframerate(), w.getnframes(), take.rate) == (48000, 48000, 48000)
    with pytest.raises(MicroError, match="không cho ghi"):
        record(Card({"name": "A", "rates": ()}), Micro(0, "A"), 1, tmp_path / "y.wav")


def test_the_thump_of_switching_on_is_left_out(tmp_path):
    """The recordings the model learned from all open with one (reports/tables/round21_switch_on.csv); a new one need not."""
    record(Card({"name": "A", "loud": 5000}), Micro(0, "A"), 1, tmp_path / "x.wav")
    assert loudness(tmp_path / "x.wav") == 5000


# ------------------------------------------------------------------ every fault is said, and spoils nothing else
@pytest.mark.parametrize("loud, word", [(0, "im lặng hoàn toàn"), (40, "rất nhỏ"), (32767, "quá to"), (5000, "")])
def test_a_bad_sound_is_told(tmp_path, loud, word):
    fault = record(Card({"name": "A", "loud": loud}), Micro(0, "A"), 1, tmp_path / "x.wav").fault()
    assert word in fault and bool(word) == bool(fault)


def test_one_dead_microphone_does_not_stop_the_others(tmp_path, monkeypatch):
    monkeypatch.setattr(micro, "STALL", 0.2)
    card = Card({"name": "A"}, {"name": "B", "blocks": 13})   # B is pulled out after 1.3 seconds
    got = Recorder(tmp_path, {"To 1": "A", "To 2": "B", "To 3": "Z"}, card, now=lambda: NOW, seconds=1).once()
    assert got["To 1"][0].is_file() and got["To 1"][1] == ""
    assert got["To 2"] == (None, "Micro không đưa tiếng về nữa. Xem lại dây và cổng cắm.") and "Không thấy micro" in got["To 3"][1]
    assert [p.name for p in tmp_path.rglob("*") if p.is_file()] == ["20261226_143705.wav"] and card.open == 0   # no half of a file is left


def test_one_microphone_serves_one_hive(tmp_path):
    got = Recorder(tmp_path, {"To 1": "A", "To 2": "0"}, Card({"name": "A"}), now=lambda: NOW, seconds=1).once()
    assert [p for p, _ in got.values()] == [None, None] and "đang được gán cho cả Tổ 2" in got["To 1"][1]


def test_a_clock_that_runs_behind_is_told(tmp_path):
    """A Raspberry Pi has no clock of its own: without a network it wakes up in the past."""
    for hour, word in ((14, ""), (9, "Đồng hồ của máy tính đang chậm")):
        got = Recorder(tmp_path, {"To 1": "0"}, Card({"name": "A"}), now=lambda h=hour: NOW.replace(hour=h), seconds=1).once()
        assert word in got["To 1"][1] and got["To 1"][0].is_file()


def notes(yard: Path) -> dict:
    (path,) = yard.glob("so-ghi-*.json")
    return json.loads(path.read_text(encoding="utf-8"))


def test_the_station_is_told_what_became_of_every_microphone(tmp_path):
    """Nobody sits at this computer: what it prints is read by no one."""
    (tmp_path / "Khu A" / "Tổ 1").mkdir(parents=True)
    r = Recorder(tmp_path, {"Khu A/To 1": "bee", "Khu A/To 2": "gone"}, Card({"name": "bee: Mono (hw:1,0)"}, {"name": "other: Mono (hw:2,0)"}), lambda: NOW, seconds=0.2, system=tmp_path)
    for n in (1, 2):
        r.hour()
        note = notes(tmp_path)
        assert note["t"] == "2026-12-26T14:37" and not note["stopped"] and set(note["hives"]) == {"Khu A/Tổ 1", "Khu A/To 2"}   # the folder that is there keeps its spelling
        assert note["hives"]["Khu A/Tổ 1"] == {"missed": 0, "fault": ""} and note["hives"]["Khu A/To 2"]["missed"] == n and "gone" in note["hives"]["Khu A/To 2"]["fault"]
    assert station.Station(tmp_path, SimpleNamespace(card={"rules": RULES}), {}, now=lambda: NOW).microphones()[0][:2] == ("Khu A/To 2", "micro")
    r.tell()
    assert notes(tmp_path)["stopped"] is True


def test_a_folder_that_is_away_costs_its_hour_and_no_more(tmp_path, monkeypatch):
    """The folder of the yard lies on another computer. Forty hours with a line that fails at any step: the recorder goes on, a hive whose folder is there is
    recorded, and the first good hour has everything."""
    rng, storm = random.Random(5), {"share": 0.05, "hit": 0}

    def shaken(real):
        def f(self, *a, **k):
            if tmp_path in self.parents and rng.random() < storm["share"]:
                storm["hit"] += 1
                raise rng.choice((OSError(errno.EHOSTDOWN, "Host is down"), OSError(errno.EIO, "Input/output error"), PermissionError(errno.EACCES, "held")))
            return real(self, *a, **k)
        return f

    card = Card({"name": "one: Mono (hw:1,0)"}, {"name": "two: Mono (hw:2,0)"})
    clock = {"now": NOW}
    r = Recorder(tmp_path / "trai", {"To 1": "one", "Khu A/To 2": "two"}, card, lambda: clock["now"], seconds=0.1, system=tmp_path)
    (tmp_path / "trai").mkdir()
    monkeypatch.setattr("beehive.openings.PAUSE", 0)
    whole = half = 0
    with monkeypatch.context() as m:
        for name in ("stat", "iterdir", "mkdir", "replace", "unlink", "open"):
            m.setattr(Path, name, shaken(getattr(Path, name)))
        for h in range(40):
            clock["now"] = NOW + timedelta(hours=h)
            got = [path for path, _ in r.hour().values() if path]
            whole, half = whole + (len(got) == 2), half + (len(got) == 1)
        storm["share"] = 0
        assert storm["hit"] > 15 and whole and half, (storm, whole, half)
        clock["now"] = NOW + timedelta(hours=41)
        assert all(path and path.is_file() and not fault for path, fault in r.hour().values())
    note = notes(tmp_path / "trai")
    assert note["t"] == f"{clock['now']:%Y-%m-%dT%H:%M}" and [h["missed"] for h in note["hives"].values()] == [0, 0]


def test_an_hour_without_a_sound_system_is_not_the_last_one(tmp_path):
    card = Card({"name": "bee: Mono (hw:1,0)"})
    r = Recorder(tmp_path, {"To 1": "bee"}, card, lambda: NOW, seconds=0.2, system=tmp_path)
    works, card.query_devices = card.query_devices, lambda: 1 / 0
    path, fault = r.hour()["To 1"]
    assert path is None and "ZeroDivisionError" in fault and notes(tmp_path)["hives"]["To 1"]["missed"] == 1
    card.query_devices = works
    assert r.hour()["To 1"][0].is_file() and notes(tmp_path)["hives"]["To 1"]["missed"] == 0


def test_the_command_says_what_to_install(tmp_path):
    (tmp_path / "sounddevice.py").write_text("raise ImportError('no such thing')", encoding="utf-8")
    env = {**{k: v for k, v in os.environ.items() if k != "PYTHONSAFEPATH"}, "PYTHONPATH": str(tmp_path)}
    r = subprocess.run([sys.executable, str(ROOT / "scripts" / "ghi_tieng.py")], capture_output=True, text=True, encoding="utf-8", env=env, timeout=60)
    assert r.returncode == 1 and "pip install sounddevice" in r.stderr
    guide = (ROOT / "docs" / "tram_o_trai.md").read_text(encoding="utf-8")
    assert "scripts/ghi_tieng.py" in guide and not re.search(r"ghi_tieng\.py[^\n]*--(?!thu|khoe|mot-lan)", guide)
