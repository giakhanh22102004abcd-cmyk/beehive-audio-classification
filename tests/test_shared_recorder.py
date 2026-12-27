"""Round 32: a recorder that goes round several hives, heard by the station's own rules. The tables in the repository are what the replay gives."""

from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts" / "experiments")]
import round32_shared_recorder as shared  # noqa: E402

HIVES = json.loads((ROOT / "web" / "static" / "data" / "hives.json").read_text(encoding="utf-8"))["hives"]
RULES = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]


def test_a_recorder_that_stays_gives_the_published_waits():
    waits = {h["id"]: shared.replay(h, 1, 0, RULES) for h in HIVES}
    assert {k: int(v["wait_h"] + 0.5) for k, v in waits.items()} == shared.PUBLISHED
    assert (sum(v["reminders"] for v in waits.values()), sum(v["wrong"] for v in waits.values())) == (16, 6)


@pytest.mark.parametrize("hive", HIVES, ids=lambda h: h["id"])
def test_the_table_holds_every_start_of_the_round(hive):
    """All the starts of a round of four, and the losses without a message counted as a week."""
    kept = pd.read_csv(ROOT / "reports" / "tables" / "round32_shared_recorder_hives.csv").set_index(["served", "hive"]).loc[(4, hive["id"])]
    waits = [shared.replay(hive, 4, s, RULES)["wait_h"] for s in range(96)]
    assert kept["starts"] == 96 and kept["untold"] == pytest.approx(sum(w is None for w in waits) / 96, abs=1e-4)
    assert kept["wait_h"] == pytest.approx(sum(shared.UNTOLD if w is None else w for w in waits) / 96, abs=1e-3)
    assert all(w is None or 0 < w < shared.UNTOLD for w in waits)


def test_nothing_is_heard_while_the_recorder_is_away():
    """A hive served one day in four has a quarter of its calm days left, whatever hour the round begins."""
    hive = next(h for h in HIVES if h["id"] == "S4")
    whole = shared.replay(hive, 1, 0, RULES)["calm_days_heard"]
    parts = [shared.replay(hive, 4, s, RULES)["calm_days_heard"] for s in range(0, 96, 24)]
    assert sum(parts) == pytest.approx(whole) and max(parts) < whole / 2
