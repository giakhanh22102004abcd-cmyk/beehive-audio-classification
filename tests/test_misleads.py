"""What misleads the lamp is told alike in the figure, both READMEs and both parts of the page, and as each trial's own table measured it."""

from __future__ import annotations

import csv
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from beehive.misleads import LIMIT, TRIALS, ranked  # noqa: E402


def text(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


SAID = [(t, round(100 * s), s <= LIMIT) for t, s in ranked()]


def test_all_trials_had_the_same_limit_beforehand():
    """The verdict tables carry the 10 % that each round wrote down; round 19, 33 and 38 keep it in their scripts."""
    for name, rule in (("round21", "median share of hours with another lamp"), ("round22", "R1 rain"), ("round22", "R1 wind"), ("round22", "R2 mark in rain"),
                       ("round24", "a) worst share after 6 hours of rain"), ("round25", "A1 a) slow"), ("round25", "A1 a) quick"), ("round31", "P1 a) native bee"), ("round34", "N1 engine"), ("round34", "N3 road"), ("round34", "N4 engine")):
        with (ROOT / "reports" / "tables" / f"{name}_verdict.csv").open(encoding="utf-8", newline="") as f:
            rows = [r for r in csv.DictReader(f) if any(v.startswith(rule) for v in r.values())]
        assert rows and {float(r["at_most"]) for r in rows} == {LIMIT}, rule
    assert "(now != lamp)[scored].mean() <= 0.10" in text("scripts/experiments/round19_compressed_files.py")
    assert re.search(r"10 % of the scored hours", text("scripts/experiments/round33_sealed_microphone.py"))
    assert re.search(r"more than 10 % of the scored hours", text("scripts/experiments/round38_another_microphone.py"))


def test_every_answer_gives_the_number_of_its_trial():
    answers = {int(n): body for n, body in re.findall(r"^### (\d+)\. .+?\n(.*?)(?=^##)", text("docs/phan_bien.md") + "\n##", re.M | re.S)}
    for trial, share, _ in SAID:
        assert re.search(rf"(?<!\d){share}(?!\d)", answers[trial.question]), (trial.what, share, trial.question)


def test_the_readme_describes_its_figure_trial_by_trial():
    said = re.search(r"!\[([^\]]*)\]\(reports/figures/misleads\.png\)", text("README.md"))[1]
    allowed, over = said.split("cho phép 10: ")[1].split("Vượt mức: ")
    last = lambda part: [int(re.findall(r"\d+", x)[-1]) for x in part.strip(" .").split(", ")]  # noqa: E731
    assert last(allowed) == [n for _, n, ok in SAID if ok] and last(over) == [n for _, n, ok in SAID if not ok]


def test_the_list_of_figures_counts_the_same():
    number = "không một hai ba bốn năm sáu bảy tám chín mười".split() + ["mười một", "mười hai", "mười ba", "mười bốn", "mười lăm"]
    good, bad = (number[sum(ok is x for *_, ok in SAID)] for x in (True, False))
    assert f"{good.capitalize()} thứ không hại, {bad} thứ làm đèn sai" in text("reports/README.md")


def test_the_english_table_is_the_same():
    table = text("README.en.md").split("| Changed | Hours in 100 with a wrong lamp")[1].split("\n\n")[0]
    rows = re.findall(r"^\| ([^|]+) \| (\d+) \| ([^|]+) \|$", table, re.M)
    assert [int(n) for _, n, _ in rows] == [n for _, n, _ in SAID]
    assert [do == "Fine to use" for *_, do in rows] == [ok for *_, ok in SAID] == [t.do == "Dùng được" for t, *_ in SAID]


def test_both_parts_of_the_page_tell_the_same_trials():
    page = text("web/static/index.html")
    table = page.split('id="den-sai"')[1].split("</table>")[0]
    rows = re.findall(r'<tr( data-ok)?><th scope="row">([^<]+)</th><td>.*?<span>(\d+)</span></span></td><td>([^<]+) <a href="[^"]+#(\d+)-', table)
    assert [(bool(ok), what, int(n), do, int(q)) for ok, what, n, do, q in rows] == [(ok, t.what, n, t.do, t.question) for t, n, ok in SAID]
    fold = page.split('class="fd-doubt"')[1].split("</details>")[0]
    assert re.findall(r"<li><b>([^<]+)</b><span>([^<]+)</span></li>", fold) == [(t.keeper, t.do) for t, *_ in reversed(SAID) if t.keeper]
    told = {t.what for t in TRIALS if t.keeper} | {"Sáu giờ gió lớn", "Sáu giờ mưa to"}         # these two have the line above the list
    assert told == {t.what for t, _, ok in SAID if not ok} and "Vừa mưa to hay gió lớn?" in page
