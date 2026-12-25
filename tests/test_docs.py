"""The written pages: links that open, tables that render, numbers that match the tables they quote.

Standard library only, so it also runs where the audio libraries are not installed."""

from __future__ import annotations

import csv
import fnmatch
import hashlib
import json
import re
import subprocess
import sys
import unicodedata
import urllib.parse
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PAGES = sorted(p for p in ROOT.rglob("*.md") if not {".git", "node_modules", "notion", "data"} & set(p.relative_to(ROOT).parts))
names = [str(p.relative_to(ROOT)) for p in PAGES]
FENCE = re.compile(r"^```.*?^```[ \t]*$", re.M | re.S)


def text(path: str) -> str:
    return (ROOT / path).read_text(encoding="utf-8")


def rows(table: str) -> list[dict]:
    with (ROOT / "reports" / "tables" / table).open(encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def vn(x: float, digits: int = 2) -> str:
    return f"{float(x):.{digits}f}".replace(".", ",")


def pct(x: float) -> str:
    return f"{round(100 * float(x))}%"


def slug(heading: str) -> str:
    """The anchor GitHub gives a heading."""
    plain = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", heading).replace("`", "").replace("*", "").strip().lower()
    return "".join("-" if c == " " else c for c in plain if c in " -_" or unicodedata.category(c)[0] in "LNM")


def anchors(path: Path) -> set[str]:
    found: set[str] = set()
    for m in re.finditer(r"^#{1,6} (.+?)\s*$", FENCE.sub("", path.read_text(encoding="utf-8")), re.M):
        s, n = slug(m[1]), 0
        while (s if not n else f"{s}-{n}") in found:
            n += 1
        found.add(s if not n else f"{s}-{n}")
    return found


@pytest.mark.parametrize("path", PAGES, ids=names)
def test_links_open(path):
    broken = []
    for m in re.finditer(r"\]\(([^)\s]+)\)", FENCE.sub("", path.read_text(encoding="utf-8"))):
        if m[1].startswith(("http://", "https://", "mailto:")):
            continue
        file, _, fragment = m[1].partition("#")
        target = (path.parent / urllib.parse.unquote(file)).resolve() if file else path
        if not target.exists() or (fragment and target.suffix == ".md" and urllib.parse.unquote(fragment) not in anchors(target)):
            broken.append(m[1])
    assert not broken


@pytest.mark.parametrize("path", PAGES, ids=names)
def test_tables_render(path):
    lines, bad = FENCE.sub("", path.read_text(encoding="utf-8")).split("\n"), []
    cells = lambda line: len(re.split(r"(?<!\\)\|", re.sub(r"`[^`]*`", "", line.strip().strip("|"))))
    for i, line in enumerate(lines[1:], 1):
        if re.fullmatch(r"\s*\|(\s*:?-+:?\s*\|)+\s*", line):
            j = i - 1
            while j < len(lines) and lines[j].strip().startswith("|"):
                if cells(lines[j]) != cells(line):
                    bad.append(lines[j][:80])
                j += 1
    assert not bad


@pytest.mark.parametrize("path", PAGES, ids=names)
def test_every_part_opens_with_its_goal_and_its_highlight(path):
    parts = re.split(r"^(?=## )", FENCE.sub("", path.read_text(encoding="utf-8")), flags=re.M)
    opening = parts[0]
    assert "Mục tiêu" in opening and "Điểm nhấn" in opening
    missing = [p.split("\n", 1)[0] for p in parts[1:] if not re.match(r"## .+\n\n> \*\*Mục tiêu:\*\* .+\\\n> \*\*Điểm nhấn:\*\* .+\n", p)]  # the backslash keeps them on two lines
    assert not missing


def test_headline_numbers_of_the_readme():
    readme, final = text("README.md"), json.loads(text("reports/final.json"))["protocols"]
    farm = next(r for r in rows("round15_urban_summary.csv") if r["measure"].startswith("primary"))
    shelf = next(r for r in rows("round17_shelf_candidate.csv") if r["measure"].startswith("primary"))
    measured = [(a["auroc"], a["ci_low"], a["ci_high"]) for a in (final[k]["contrasts"]["all"] for k in ("hive", "device", "cohort"))]
    measured.append((farm["auroc"], farm["ci_low"], farm["ci_high"]))
    table = [line for line in readme.split("\n") if re.match(r"\| (Tổ ong|Loại máy ghi|Đợt thay chúa|Trại ở) ?", line)]
    assert len(table) == 4
    for line, (auc, low, high) in zip(table, measured):
        assert vn(auc) in line and f"{vn(low)}–{vn(high)}" in line
    assert f"**{vn(shelf['candidate'])}**" in readme


def test_reminders_table_of_the_readme():
    readme, block = text("README.md"), json.loads(text("reports/final.json"))["protocols"]["hive"]
    for watch, alarm in zip(block["watch"]["replay"], block["replay"]):
        line = next(x for x in readme.split("\n") if x.startswith(f"| {watch['hive']} |"))
        for level in (watch, alarm):
            assert pct(level["caught_share"]) in line and pct(level["false_alarm_share"]) in line
    total = next(x for x in readme.split("\n") if x.startswith("| **Cả bốn tổ**"))
    for level in (block["watch"]["operating_point"], block["operating_point"]):
        assert f"**{pct(level['sensitivity'])}**" in total and f"**{pct(1 - level['specificity'])}**" in total


def test_counts_quoted_on_the_pages():
    log = text("reports/nhat_ky_huan_luyen.md").split("\n## Bảng tổng", 1)[1].split("\n## ", 1)[0]
    trials = [int(n) for n in re.findall(r"^\| (\d+) \|", log, re.M)]
    rules = [int(n) for n in re.findall(r"^- \*\*(\d+)\. ", text("reports/chung_cat/quy_tac.md"), re.M)]
    questions = [int(n) for n in re.findall(r"^### (\d+)\. ", text("docs/phan_bien.md"), re.M)]
    for found in (trials, sorted(rules), questions):
        assert found == list(range(1, len(found) + 1))
    for path in ("README.md", "NHAT_KY_CAI_TIEN.md", "reports/nhat_ky_huan_luyen.md"):
        assert f"{len(trials)} lần thử" in text(path)
    assert f"{len(rules)} quy tắc" in text("README.md") and f"{len(rules)} quy tắc" in text("reports/chung_cat/quy_tac.md")
    assert f"{len(questions)} câu" in text("README.md")


def test_every_table_and_figure_is_indexed():
    index = text("reports/README.md")
    patterns = [Path(x).name for x in re.findall(r"`([^`]*\.(?:csv|json))`", index)]
    missing = [f.name for f in (ROOT / "reports" / "tables").iterdir() if not any(fnmatch.fnmatch(f.name, p) for p in patterns)]
    missing += [f.name for f in (ROOT / "reports" / "figures").glob("*.png") if f"(figures/{f.name})" not in index]
    assert not missing


def test_model_card_names_the_files_it_describes():
    card = text("models/nghe_to/README.md")
    for file in ("models/nghe_to/gbm.joblib", "models/nghe_to/card.json", "web/static/model/nghe-to.bin"):
        data = (ROOT / file).read_bytes()
        assert hashlib.sha256(data.replace(b"\r\n", b"\n") if file.endswith(".json") else data).hexdigest() in card


@pytest.mark.parametrize("command", (["scripts/check_report.py"], ["web/build_page.py", "--check"]), ids=("report", "page"))
def test_published_numbers_and_page_are_current(command, tmp_path):
    done = subprocess.run([sys.executable, "-I", "-S", str(ROOT / command[0]), *command[1:]], cwd=tmp_path, capture_output=True)
    assert done.returncode == 0, (done.stdout + done.stderr).decode("utf-8", "replace")[-1500:]
