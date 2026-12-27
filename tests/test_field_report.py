"""The verdict on the lamps at a real yard (scripts/field_report.py): its two tests, which openings count, and that nothing is told early."""

from __future__ import annotations

import json
import random
import re
import subprocess
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "scripts"))
import field_report as F  # noqa: E402

GUIDE = (ROOT / "docs" / "thu_o_trai.md").read_text(encoding="utf-8")


def test_the_test_and_the_interval_are_the_usual_ones():
    from scipy.stats import binomtest, fisher_exact

    dice = random.Random(3)
    for _ in range(200):
        m, n = dice.randint(3, 60), dice.randint(3, 60)
        a, b = dice.randint(0, m), dice.randint(0, n)
        assert F.fisher(a, m, b, n) == pytest.approx(fisher_exact([[a, m - a], [b, n - b]], alternative="greater")[1], abs=1e-9)
        ci = binomtest(a, m).proportion_ci(method="wilson")
        assert F.wilson(a, m) == pytest.approx((ci.low, ci.high), abs=1e-9)


def test_the_table_of_the_guide_is_the_one_the_script_works_out():
    told = [tuple(int(x) for x in re.findall(r"\d+", row)) for row in GUIDE.splitlines() if re.match(r"\| \d+ \| \d+% ", row)]
    assert told == [(round(r["rate"] * 100), round(r["red"] * 100), round(r["green"] * 100), r["n"], r["n_half"]) for r in F.plan()]
    assert f"mặc định {F.WANTED} tổ đỏ và {F.WANTED} tổ xanh" in GUIDE and f"một lần trong {F.APART} ngày" in GUIDE
    wrong = [F.power(F.WANTED, q, q) for q in (0.05, 0.10, 0.20, 0.30)]   # lamps that say nothing
    assert "chừng 1 tới 3 trong 100 lần thử" in GUIDE and round(min(wrong) * 100) == 1 and round(max(wrong) * 100) == 3


def opening(hive: str, day: int, lamp: str, found: str, lot: bool = False) -> dict:
    return {"hive": hive, "t": datetime(2027, 1, 10, 8) + timedelta(days=day), "lamp": lamp, "lot": lot, "found": found}


def test_only_fair_openings_count():
    rows = [opening("a", 0, "alarm", "none"), opening("a", 5, "alarm", "none"), opening("a", 28, "ok", "queen", True),   # the same loss is not counted twice
            opening("b", 0, "ok", "queen"), opening("c", 0, "ok", "laying", True), opening("d", 0, "watch", "none"), opening("e", 0, "none", "none"),
            opening("f", 0, "alarm", "brood"), opening("g", 0, "alarm", "unsure"), opening("h", -3, "alarm", "none")]
    kept, out = F.groups(rows, datetime(2027, 1, 10))
    assert [r["hive"] for r in kept["red"]] == ["a"] and [r["hive"] for r in kept["green"]] == ["c", "a"]
    assert list(out.values()) == [1, 0, 2, 1, 2, 1]


def yard(red: list[str], green: list[str]) -> dict:
    """A notebook as the page saves it: every opening at a hive of its own."""
    checks = [("alarm", f, False) for f in red] + [("ok", f, True) for f in green]
    return {"app": "Nghe Tổ", "form": 1, "hives": {f"Khu A/Tổ {i + 1}": {"entries": [], "checks": [
        {"t": (datetime(2027, 1, 10, 8) + timedelta(hours=i)).isoformat(timespec="minutes"), "st": st, "found": f, "score": 0.1, **({"pick": 1} if lot else {})}]} for i, (st, f, lot) in enumerate(checks)}}


def told(tmp_path, book: dict, *more: str) -> str:
    f = tmp_path / "so-trai-nghe-to-2027-03-01.json"
    f.write_text(json.dumps(book, ensure_ascii=False), encoding="utf-8")
    done = subprocess.run([sys.executable, "-I", str(ROOT / "scripts" / "field_report.py"), str(f), *more], capture_output=True, text=True, encoding="utf-8", env={"PYTHONIOENCODING": "utf-8"})
    assert done.returncode == 0, done.stderr
    return done.stdout


def test_nothing_is_told_before_there_is_enough(tmp_path):
    out = told(tmp_path, yard(["none"] * 39, ["queen"] * 12))
    assert "CHƯA CHẤM. Còn thiếu 1 lần tổ đèn đỏ và 28 lần tổ đèn xanh bốc thăm." in out
    assert "%" not in out and "39 lần không" not in out   # not even how they turned out so far


def test_the_first_openings_decide_and_later_ones_change_nothing(tmp_path):
    red, green = ["none"] * 14 + ["queen"] * 26, ["laying"] * 2 + ["queen"] * 38
    out = told(tmp_path, yard(red, green), "--tu", "2027-01-10")
    assert "CÓ ÍCH ở trại này" in out and "14 trên 40, tức 35%" in out and "2 trên 40, tức 5%" in out
    assert told(tmp_path, yard(red + ["queen"] * 30, green + ["none"] * 30), "--tu", "2027-01-10").split("Chấm 40")[1] == out.split("Chấm 40")[1]
    out = told(tmp_path, yard(["none"] * 5 + ["queen"] * 35, green))
    assert "CHƯA THẤY CÓ ÍCH ở trại này" in out


def test_two_phones_of_one_yard_count_an_opening_once(tmp_path):
    """Phones that share a station hold the same openings (web/server.py, /api/mo); a yard told twice is no second yard."""
    one = {"t": "2027-01-12T08:00", "found": "none", "st": "alarm"}
    late, else_ = {**one, "t": "2027-03-01T08:00"}, {**one, "t": "2027-01-12T09:30"}
    for name, checks in (("a", [one]), ("b", [one, late]), ("c", [else_])):   # c is another yard, whose hive has the same name
        (tmp_path / f"{name}.json").write_text(json.dumps({"hives": {"Khu A/Tổ 1": {"checks": checks}}}), encoding="utf-8")
    rows = F.once([r for name in "abc" for r in F.openings(tmp_path / f"{name}.json")])
    assert [(r["hive"], r["t"].month) for r in rows] == [("a.json: Khu A/Tổ 1", 1), ("a.json: Khu A/Tổ 1", 3), ("c.json: Khu A/Tổ 1", 1)]


RULES = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]


def restless(found: str = "queen", **more) -> dict:
    """A hive in order whose hum swings from one half day to the next: any twelve recordings are off by as much as the yellow line, any twenty-four are not."""
    t0 = datetime(2027, 1, 10, 8)
    score = lambda h: 0.2 if h >= 48 else 0.3 * (h // 12 % 2)  # noqa: E731
    return {"entries": [{"t": (t0 + timedelta(hours=h)).isoformat(timespec="minutes"), "mark": h < 12, "score_raw": score(h)} for h in range(120)],
            "checks": [{"t": (t0 + timedelta(hours=47, minutes=30)).isoformat(timespec="minutes"), "st": "ok", "found": found, "score": 0.1}], **more}


def test_what_else_was_done_is_no_opening(tmp_path):
    """Honey was taken under a red lamp: nobody looked for the queen, so nothing is graded. A yard's notebook holds such entries beside the openings."""
    from beehive.keeper import WORKS

    assert set(F.WORK) == set(WORKS)
    checks = [{"t": f"2027-01-{10 + i}T08:00", "st": "alarm", "found": what, "score": 0.4} for i, what in enumerate((*F.WORK, "none"))]
    path = tmp_path / "so.json"
    path.write_text(json.dumps({"hives": {"Khu A/Tổ 1": {"entries": [], "checks": checks}}}), encoding="utf-8")
    assert [r["found"] for r in F.openings(path)] == ["none"]
    disturbed = restless()
    disturbed["checks"].insert(0, {"t": "2027-01-11T08:00", "st": "ok", "found": "honey", "score": 0.1})
    assert F.two_sounds(disturbed, RULES, 12) is None


def test_two_healthy_sounds_are_held_against_each_other():
    """Marks of 0, 0.3, 0 and 0.3: four of the six pairs disagree about a day at 0.2, and the two whole days agree."""
    share, hours = F.two_sounds(restless(), RULES, 12)
    assert hours == 72 and 0.55 < share <= 4 / 6 and F.two_sounds(restless(), RULES, 24) == (0.0, 72)
    assert F.two_sounds(restless("none"), RULES, 12) is None                    # nobody knows how long it was in order
    assert F.two_sounds(restless(bee="noi"), RULES, 12) is None and F.two_sounds({**restless(), "checks": []}, RULES, 12) is None
    ten = {"hives": {f"Khu A/Tổ {k}": restless() for k in range(F.HIVES)}}
    r = F.longer([ten], RULES)
    assert r["enough"] and r["better"] and len(r["hives"]) == F.HIVES and r["gain"] > 50
    few = F.longer([{"hives": dict(list(ten["hives"].items())[1:])}], RULES)
    assert not few["enough"] and not few["better"]                               # however large the gain


def test_the_second_question_is_answered_by_the_rule_of_the_guide(tmp_path):
    assert f"Cần ít nhất {F.HIVES} tổ" in GUIDE and f"bớt được ít nhất {F.FEWER} giờ trong 100" in GUIDE
    book = {"app": "Nghe Tổ", "form": 1, "hives": {"Khu A/Tổ 1": restless(), "Khu A/Tổ 2": restless("cells")}}
    said = told(tmp_path, book, "--moc")
    assert "CHƯA KẾT LUẬN. Mới có 1 tổ tính được, cần 10." in said and re.search(r"Khu A/Tổ 1 +\d+ +0 +72", said) and "Tổ 2" not in said
    assert "Đèn đỏ, mở ra" not in said                                           # nothing of the first question gets out
    book["hives"] = {f"Khu A/Tổ {k}": restless() for k in range(F.HIVES)}
    assert "NÊN ĐỔI ở mô hình kế tiếp" in told(tmp_path, book, "--moc")
