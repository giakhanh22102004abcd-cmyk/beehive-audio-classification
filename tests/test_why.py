"""The reason of a lamp: src/beehive/explain.py, what scripts/10_why.py measured of it, and what the page says of both."""

from __future__ import annotations

import csv
import json
import re
import shutil
import subprocess
from datetime import datetime
from pathlib import Path

import numpy as np
import pytest

from beehive.explain import BANDS_VI, N_GROUPS, WHOLE, groups, of_day, sentence, shares
from beehive.features import REGIONS

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "web" / "static"
WHY = json.loads((ROOT / "reports" / "why.json").read_text(encoding="utf-8"))
SHOWN = json.loads((STATIC / "data" / "why.json").read_text(encoding="utf-8"))
HIVES = {h["id"]: h for h in json.loads((STATIC / "data" / "hives.json").read_text(encoding="utf-8"))["hives"]}
PAGE = (STATIC / "index.html").read_text(encoding="utf-8")


def bands_table() -> dict[str, dict]:
    with (ROOT / "reports" / "tables" / "why_bands.csv").open(encoding="utf-8", newline="") as f:
        return {r["band"]: r for r in csv.DictReader(f) if r["minutes"] == "every minute"}


def test_shares_are_fair_and_add_up():
    """On a model that can be worked out by hand: a sum gives every group its own term, a product is split evenly."""
    on = (np.arange(2**N_GROUPS)[:, None] >> np.arange(N_GROUPS)) & 1
    own = np.array([0.5, -0.2, 1.0, 0.0, 0.3, 0.0, -0.1])
    answers = on @ own + 0.6 * on[:, 0] * on[:, 2] + 2.0
    got = shares(answers[:, None])[0]
    assert got == pytest.approx(own + [0.3, 0, 0.3, 0, 0, 0, 0]) and got.sum() == pytest.approx(answers[-1] - answers[0])


def test_every_column_belongs_to_one_group():
    g = groups("motion")
    assert len(g) == 522 and set(g) == set(range(N_GROUPS)) and WHOLE == len(REGIONS) == len(BANDS_VI) - 1
    for (lo, hi), (name, _) in zip(REGIONS, BANDS_VI):
        assert name.replace(".", "") == f"{lo}–{hi} Hz"


def test_a_day_is_the_mean_minus_the_healthy_mean_and_its_sentence_names_the_band():
    day = of_day([[0, 0, 0.4, 0, 0, 0, 0], [0, 0, 0.6, 0.1, 0, 0, 0]], [[0, 0, 0.1, 0, 0, 0, 0]])
    assert day == pytest.approx([0, 0, 0.4, 0.05, 0, 0, 0])
    assert sentence(day) == "Vì sao: tiếng ở dải 300–600 Hz (cao vừa, cỡ giọng hát nữ) khác lúc khỏe nhiều nhất."
    assert sentence([-0.1] * N_GROUPS) == ""


@pytest.mark.skipif(shutil.which("node") is None, reason="Node is not installed")
def test_the_page_and_the_station_use_the_same_words(tmp_path):
    shutil.copy(STATIC / "why.js", tmp_path / "why.mjs")
    cases = [[0.0] * g + [0.3] + [0.1] * (WHOLE - g) for g in range(N_GROUPS)]
    (tmp_path / "say.mjs").write_text(
        f"const W = await import('./why.mjs'); const say = W.reasons({json.dumps(BANDS_VI, ensure_ascii=False)});"
        f"console.log(JSON.stringify({json.dumps(cases)}.map((p) => [say.line(p, 'alarm', true), say.line(p, 'ok')])));", encoding="utf-8")
    done = subprocess.run([shutil.which("node"), "say.mjs"], cwd=tmp_path, capture_output=True, text=True, encoding="utf-8")
    assert done.returncode == 0, done.stderr
    assert [(re.sub(r"</?b>", "", red), green) for red, green in json.loads(done.stdout)] == [(sentence(p), "") for p in cases]


def test_the_report_holds_together():
    lamp, table = WHY["lamp"], bands_table()
    assert lamp["red"] + lamp["amber"] + lamp["green"] == lamp["hours"] and lamp["red_right"] + lamp["red_wrong"] == lamp["red"]
    assert lamp["red_right"] / lamp["red"] == pytest.approx(lamp["trouble_when"]["alarm"], abs=1e-3)
    out = {k: float(r["put_back_goes_out"]) for k, r in table.items()}
    assert max(out, key=out.get) == "300_600" and out["300_600"] > 0.9 > 0.4 > max(v for k, v in out.items() if k != "300_600")
    steps = [WHY["ladder"][k]["right"] for k in ("piece", "minute", "hour", "day")]
    assert steps == sorted(steps) and steps[-1] == lamp["trouble_when"]["alarm"]   # the longer it listens, the more often it is right
    assert WHY["pieces"]["squares"]["1"]["marked"] > 20 * abs(WHY["pieces"]["squares"]["1"]["random"])


def test_the_section_quotes_the_report():
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", PAGE[PAGE.index('id="vi-sao"') : PAGE.index('id="soi"')]))
    lamp, table = WHY["lamp"], bands_table()
    per = lambda v: str(round(100 * v))  # noqa: E731
    wrong = table["300_600"]
    for words in (f"{per(lamp['trouble_when']['alarm'])} trên 100 giờ đèn đỏ", f"đèn xanh thì chỉ {per(lamp['trouble_when']['ok'])}.",
                  f"{per(float(wrong['put_back_goes_out']))} trên 100 giờ đèn đỏ", f"{per(1 - lamp['trouble_when']['alarm'])} trên 100 giờ đèn đỏ"):
        assert words in text, words
    # each of the three numbers has its small chart: every bar as long as its number, the one it belongs to marked
    charts = [re.findall(r'<li( data-top)?><span>([^<]+)</span><i style="--v:([\d.]+)"></i><b>(\d+)</b></li>', x) for x in re.findall(r'<ol class="fd-ladder[^>]*>(.*?)</ol>', PAGE)]
    steps = [lamp["base"], *(WHY["ladder"][k]["right"] for k in ("piece", "minute", "hour", "day"))]
    bands = {name: float(table["_".join(re.findall(r"\d+", name.replace(".", "")))]["put_back_goes_out"]) for _, name, *_ in charts[1]}
    split = [lamp["trouble_when"]["alarm"], float(wrong["largest_in_wrong_red"]) / lamp["red"], (lamp["red_wrong"] - float(wrong["largest_in_wrong_red"])) / lamp["red"]]
    for chart, parts in zip(charts, (steps, list(bands.values()), split), strict=True):
        assert [int(n) for *_, n in chart] == [round(100 * v) for v in parts] and np.allclose([float(v) for *_, v, _ in chart], parts, atol=6e-4)
    assert len(bands) == len(table) - ("whole" in table) and [[name for top, name, *_ in chart if top] for chart in charts] == [["Cả ngày"], ["300–600 Hz"], ["Nhầm, vì dải này"]]
    assert sum(int(n) for *_, n in charts[2]) == 100


def test_the_shares_of_the_sample_hives_add_up_to_their_scores():
    assert SHOWN["bands"] == [list(b) for b in BANDS_VI]
    for name, rows in SHOWN["hives"].items():
        score, healthy = np.array(HIVES[name]["hourly"], float), np.array(HIVES[name]["baseline"], bool)
        assert len(rows) == len(score)
        assert np.abs(np.sum(rows, axis=1) / 1000 - (score - score[healthy].mean())).max() < 0.01, name   # the page keeps two decimals of a score, three of a share


def test_the_sample_recordings_explain_the_score_they_show():
    for path in sorted((STATIC / "data" / "samples").glob("*.json")):
        a = json.loads(path.read_text(encoding="utf-8"))["analysis"]
        assert abs(a["why"]["base"] + sum(a["why"]["parts"]) - a["verdict"]["score_raw"]) < 0.01, path.name
        assert [len(r) for r in a["why"]["squares"]] == [N_GROUPS] * a["n_windows"], path.name


def test_the_places_to_listen_to_are_what_the_page_says_they_are():
    kinds = [s["kind"] for s in SHOWN["spots"]]
    assert kinds == ["calm", "lost", "lost", "lost", "wrong"]
    for s in SHOWN["spots"]:
        assert (STATIC / s["file"]).stat().st_size < 200_000
        lost = datetime.fromisoformat(next(e["t"] for e in HIVES[s["hive"]]["events"] if e["kind"] == "queen_removed"))
        after = (datetime.fromisoformat(s["time"]) - lost).total_seconds() / 3600
        assert s["status"] == {"calm": 0, "lost": 1, "wrong": 3}[s["kind"]] and (after < 0) == (s["kind"] == "calm")
        if s["kind"] != "calm":   # the framed square is the strongest one of its minute, and the calls lie inside it
            row, g = np.unravel_index(np.argmax([r[:WHOLE] for r in s["squares"]]), (12, WHOLE))
            assert (5 * row, g) == (s["at"], 2) and s["squares"][row][g] == pytest.approx(s["adds"], abs=0.011)
            assert s["calls"] and all(s["at"] <= t <= s["at"] + 5 and 300 <= hz <= 600 for t, _, hz in s["calls"])
