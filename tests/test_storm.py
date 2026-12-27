"""The station through a storm of faults: nothing the keeper has to know is lost, and nothing is told twice.

Six days of one small yard are lived twice. Once everything works. Once the disk, the shared folder, the network and the power fail at random,
hundreds of times, in the middle of whatever the station is doing. When the storm is over and a few calm hours have passed, notebook, openings and the
last word on every phone must be the same in both lives.
"""

from __future__ import annotations

import errno
import json
import os
import random
from collections import Counter
from datetime import datetime, timedelta
from pathlib import Path

import pytest

from beehive import openings
from beehive import station as st
from beehive.station import BOOK, Station

from .test_station import Ear, record

START, HOURS, CALM = datetime(2026, 7, 1, 0, 10), 144, 8
WELL, LOST = 0.2, 0.9


class PowerCut(BaseException):
    """Nothing in the station may catch it, as nothing catches a plug that is pulled."""


class Storm:
    """``hit(name)``: does this step fail now? ``over``: the weather has cleared."""

    def __init__(self, seed: int, share: float, cuts: bool):
        self.rng, self.share, self.cuts, self.over, self.count = random.Random(seed), share, cuts, False, Counter()

    def hit(self, name: str, share: float = 1.0) -> bool:
        if self.over or self.rng.random() >= self.share * share:
            return False
        self.count[name] += 1
        return True

    def step(self, name: str, share: float = 1.0) -> None:
        """A step of the disk: it may fail, and the power may go just there."""
        if self.cuts and self.hit("power", 0.1):
            raise PowerCut
        if self.hit(name, share):
            raise self.rng.choice((OSError(errno.EIO, "disk"), PermissionError(errno.EACCES, "held"), OSError(errno.ENOSPC, "full"), OSError(errno.EHOSTDOWN, "share")))


def score_of(hive: str, h: int) -> float | None:
    """What the recorder of a hive hears in that hour; None: it does not record."""
    if hive == "Khu A/Tổ 2":
        return LOST if h >= 60 else WELL                       # loses its queen, and nobody opens it
    if hive == "Khu A/Tổ 3":
        return LOST if 40 <= h < 110 else WELL                 # loses its queen, is opened, has a new one
    if hive == "Khu B/Tổ 4":
        return None if 70 <= h < 124 else WELL                 # a battery that runs out
    if hive == "Khu B/Tổ 6":
        return WELL if h < 50 else 0.45                        # is moved: another place, another hum
    return WELL


HIVES = ("Khu A/Tổ 1", "Khu A/Tổ 2", "Khu A/Tổ 3", "Khu B/Tổ 4", "Khu B/Tổ 5", "Khu B/Tổ 6")


def told_by_phone(h: int, now: datetime) -> list[tuple[str, dict]]:
    """What the keepers write on their phones in that hour."""
    at = f"{now:%Y-%m-%dT%H:%M}"
    day = lambda n: f"{now + timedelta(days=n):%Y-%m-%d}"  # noqa: E731
    return {
        30: [("Khu B/Tổ 5", {"t": at, "found": "queen", "st": "none", "well": 1})],                       # its healthy sound is begun on the phone
        47: [("Khu A/Tổ 3", {"t": at, "found": "none", "st": "alarm", "way": 0, "again": day(2), "ask": "Có mũ chúa không?"})],
        50: [("Khu B/Tổ 6", {"t": at, "found": "moved", "st": "ok", "way": 0, "again": day(3), "ask": "Lấy tiếng khỏe."})],
        55: [("Khu B/Tổ 6", {"t": at, "found": "queen", "st": "none", "well": 1})],
        90: [("Khu A/Tổ 1", {"t": at, "found": "honey", "st": "ok"})],
    }.get(h, [])


def live(yard: Path, monkeypatch, storm: Storm) -> tuple[Station, dict[str, list[dict]]]:
    """Six days of the yard, hour by hour."""
    clock = {"now": START}
    got: dict[str, list[dict]] = {"far": [], "near": []}

    def far(m: dict) -> None:   # over the network: it may refuse, be away, or take the message and lose the answer with the power
        if storm.hit("network", 3):
            raise storm.rng.choice((OSError(errno.ETIMEDOUT, "away"), OSError("no HTTP"), ValueError("address")))
        got["far"].append(m)
        if storm.cuts and storm.hit("power", 0.1):
            raise PowerCut

    def near(m: dict) -> None:
        got["near"].append(m)

    text_of, whole, scandir, iterdir, decode, usage = openings.text_of, openings.whole, os.scandir, Path.iterdir, st.decode, st.shutil.disk_usage

    def whole_(path: Path, text: str) -> None:
        storm.step("write", 2)
        whole(path, text)
        storm.step("written", 0.3)

    def of_the_yard(name: str, do):
        def f(*a, **k):
            storm.step(name)
            return do(*a, **k)
        return f

    with monkeypatch.context() as m:
        m.setattr(openings, "whole", whole_)
        m.setattr(openings, "text_of", of_the_yard("read", text_of))
        m.setattr(st.os, "scandir", of_the_yard("folder", scandir))
        m.setattr(st, "decode", of_the_yard("sound", decode))
        m.setattr(st.shutil, "disk_usage", of_the_yard("room", usage))
        m.setattr(Path, "iterdir", lambda self: of_the_yard("yard", iterdir)(self) if self == yard else iterdir(self))

        def begin() -> Station:
            while True:
                try:
                    return Station(yard, Ear(), {"far": far, "near": near}, now=lambda: clock["now"], morning=6)
                except (OSError, PowerCut):
                    storm.count["start"] += 1

        s, unsent = begin(), []
        for h in range(HOURS + CALM):
            storm.over = h >= HOURS
            now = clock["now"] = START + timedelta(hours=h)
            for hive in HIVES:
                if (score := score_of(hive, h)) is not None:
                    first = h < 12 and hive not in ("Khu B/Tổ 5",)
                    record(yard / hive / ("khoe" if first else "") / f"{now - timedelta(minutes=9):%Y%m%d_%H%M%S}.wav", score, now)
            unsent += told_by_phone(h, now)
            while unsent:   # a phone that got no answer keeps it, and tries again the next minute
                try:
                    openings.add(yard, *unsent[0])
                except (OSError, PowerCut):
                    if storm.hit("phone", 5):
                        break
                    continue
                unsent.pop(0)
            try:
                s.turn()
            except PowerCut:
                s = begin()
    assert not unsent
    return s, got


def last_words(messages: list[dict]) -> dict[str, str]:
    """The last thing a phone was told of each hive. Left out: that the healthy sound is whole, told of many hives in one message or of each, as they
    come; and that a folder could not be opened, and could be again, which only the storm has to tell."""
    return {m["title"].split(":")[0]: m["title"] for m in messages if m.get("hive") and not any(w in m["title"] for w in ("đã có tiếng lúc khỏe", "được thư mục"))}


@pytest.fixture(scope="module")
def calm(tmp_path_factory):
    yard = tmp_path_factory.mktemp("yen")
    with pytest.MonkeyPatch.context() as m:
        s, got = live(yard, m, Storm(0, 0, False))
    return s, got, openings.read(yard)


def test_the_calm_life_has_something_to_tell(calm):
    s, got, seen = calm
    titles = Counter(m["title"] for m in got["near"])
    assert titles["Tổ 2, khu A: ong chúa có vấn đề"] == 1 and titles["Tổ 4, khu B: không có bản ghi"] == 1 and got["far"] == got["near"] and len(seen) == 4
    assert s.stuck == 0 and {k: h["now"]["lamp"] for k, h in s.book["hives"].items()} == {**dict.fromkeys(HIVES, "ok"), "Khu A/Tổ 2": "alarm"}


@pytest.mark.parametrize("seed, cuts", [(1, False), (2, False), (3, True), (4, True)])
def test_after_the_storm_everything_is_as_if_there_had_been_none(calm, tmp_path, monkeypatch, seed, cuts):
    quiet, heard, seen = calm
    storm = Storm(seed, 0.06, cuts)
    s, got = live(tmp_path, monkeypatch, storm)
    assert sum(storm.count.values()) > 100 and (storm.count["power"] > 10) == cuts, storm.count
    assert s.stuck == 0 and s.book["waiting"] == [] and openings.read(tmp_path) == seen
    for key, h in quiet.book["hives"].items():
        assert s.book["hives"][key] == h, key
    assert json.loads((tmp_path / BOOK).read_text(encoding="utf-8")) == s.book
    for way in ("far", "near"):
        assert last_words(got[way]) == last_words(heard[way]), way
        twice = [k for k, n in Counter((m["title"], m["time"]) for m in got[way]).items() if n > 1]
        assert not twice or cuts, twice   # only a power cut between the sending and the writing down can do that
