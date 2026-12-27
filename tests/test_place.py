"""The three sounds a keeper holds a test recording against ("Chỗ này có ồn quá không?" on the page): the same bees, equally loud, with an engine as
loud as they are and with that engine 10 dB softer, as round 34 tried them; and the numbers beside them."""

from __future__ import annotations

import csv
import re
from pathlib import Path

import numpy as np
import pytest

ROOT = Path(__file__).resolve().parents[1]
sf = pytest.importorskip("soundfile")


def test_the_three_sounds_are_what_the_page_calls_them():
    heard = {}
    for name in ("yen", "gan", "xa"):
        heard[name], rate = sf.read(ROOT / "web" / "static" / "samples" / "cho" / f"{name}.ogg", dtype="float32")
        assert rate == 8000 and len(heard[name]) == 80000 and np.abs(heard[name]).max() < 1
    dB = lambda x: 20 * np.log10(x.std())  # noqa: E731
    bees, near, far = heard["yen"], heard["gan"] - heard["yen"], heard["xa"] - heard["yen"]
    assert abs(dB(near) - dB(bees)) < 0.5 and abs(dB(far) - dB(bees) + 10) < 0.8      # as loud as the bees; ten decibels softer
    for x in heard.values():      # played over and over: no step where the end meets the beginning
        assert abs(x[0] - x[-1]) < 4 * np.abs(np.diff(x)).std()


def test_the_numbers_beside_them_are_those_of_the_trial():
    with (ROOT / "reports" / "tables" / "round34_verdict.csv").open(encoding="utf-8", newline="") as f:
        found = {r["rule"]: round(100 * float(r["found"])) for r in csv.DictReader(f)}
    box = re.search(r"<div[^>]* data-loud>(.*?)</ul>", (ROOT / "web" / "static" / "index.html").read_text(encoding="utf-8"), re.S)[1]
    said = dict(re.findall(r'data-near="samples/cho/(\w+)\.ogg".*?<small>([^<]+)</small>', box))
    assert list(said) == ["yen", "gan", "xa"] and "dB" not in box
    assert f"đèn sai ở {found['N1 engine, six hours']} trong 100 giờ" in said["gan"] and f"còn {found['N2 engine, six hours, 10 dB softer']} trong 100 giờ" in said["xa"]
