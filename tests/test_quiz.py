"""The listening game (web/static/quiz.js): which moments can come up, that no fixed answer wins, and that the page's numbers are counted over all of them."""

from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path

import pytest

STATIC = Path(__file__).resolve().parents[1] / "web" / "static"
DRIVER = """import fs from 'node:fs'; const Q = await import('./quiz.mjs'), D = JSON.parse(fs.readFileSync('d.json', 'utf8')), all = Q.moments(D);
let x = 7; const dice = () => (x = (x * 48271) % 2147483647) / 2147483647;
console.log(JSON.stringify({ all: all.map((m) => ({ id: m.s.id, hive: m.s.hive, well: m.well.id, status: m.s.notes.status, bad: m.bad, minute: m.minute, day: m.day, lamp: m.lamp })),
  games: Array.from({ length: 4000 }, () => Q.draw(all, dice).map((m) => [m.s.id, m.bad])) }));"""


@pytest.fixture(scope="module")
def game(tmp_path_factory):
    if shutil.which("node") is None:
        pytest.skip("Node is not installed")
    page = (STATIC / "index.html").read_text(encoding="utf-8")
    data = json.loads(re.search(r'<script[^>]*id="hv-data"[^>]*>(.*?)</script>', page, re.S).group(1))
    here = tmp_path_factory.mktemp("quiz")
    shutil.copy(STATIC / "quiz.js", here / "quiz.mjs")
    (here / "d.json").write_text(json.dumps(data), encoding="utf-8")
    (here / "run.mjs").write_text(DRIVER, encoding="utf-8")
    done = subprocess.run(["node", "run.mjs"], cwd=here, capture_output=True, text=True, encoding="utf-8", check=True)
    return {**json.loads(done.stdout), "page": page, "data": data}


def test_every_moment_has_a_healthy_sound_of_its_own_hive_and_a_real_answer(game):
    by = {s["id"]: s for s in game["data"]["samples"]}
    assert len({m["id"] for m in game["all"]}) == len(game["all"]) >= 20
    for m in game["all"]:
        well = by[m["well"]]
        assert m["well"] != m["id"] and well["hive"] == m["hive"] and well["notes"]["status"] == 0
        assert m["bad"] == (m["status"] in (1, 2)) and m["minute"] == by[m["id"]]["alarm"] and m["lamp"] in ("ok", "watch", "alarm")
    left = {y["id"] for y in game["data"]["yard"]["hives"]} - {m["id"] for m in game["all"]}
    lamps = {y["id"]: y["st"] for y in game["data"]["yard"]["hives"]}
    healthy = [s for s in by.values() if s["notes"]["status"] == 0]
    assert all(lamps[i] == "none" or not [w for w in healthy if w["hive"] == by[i]["hive"] and w["id"] != i] for i in left)   # nothing is left out because of how it went


def test_whoever_always_says_the_same_is_right_half_the_time(game):
    ill = [sum(bad for _, bad in g) for g in game["games"]]
    assert all(len({i for i, _ in g}) == 6 for g in game["games"]) and set(ill) == {2, 3, 4}
    assert abs(sum(ill) / len(ill) - 3) < 0.05
    assert {i for g in game["games"] for i, _ in g} == {m["id"] for m in game["all"]}                  # each of them comes up


def test_the_numbers_beside_the_game_are_counted_over_all_moments(game):
    n, minute, day = len(game["all"]), sum(m["minute"] == m["bad"] for m in game["all"]), sum(m["day"] == m["bad"] for m in game["all"])
    assert f"Cả {n} lúc có trong trò này:</b> nghe một phút, máy đúng {minute}, như tung đồng xu; nghe cả ngày, máy đúng {day}." in game["page"]
    assert abs(minute - n / 2) <= 2 and day > minute + 3        # "like tossing a coin", and "so record all day": else the sentence has to change
