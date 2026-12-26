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
    goals = [line for line in readme.split("\n") if re.match(r"\| \d\. ", line)]
    for line, found in zip(goals, (measured[:1], measured[1:2], measured[2:])):  # goal 3 has two trials: another date, another farm
        for auc, low, high in found:
            assert re.search(rf"{vn(auc)}(\*\*)? \({vn(low)}–{vn(high)}\)", line)
    nested = next(r for r in rows("ml_nested.csv") if (r["scenario"], r["criterion"], r["protocol"]) == ("known", "robust", "hive"))
    sensors = next(r for r in rows("env_ablation.csv") if (r["features"], r["protocol"]) == ("env", "hive"))
    assert vn(nested["monitor_all"]) in goals[3] and vn(sensors["alarm_auroc"]) in goals[4]
    results = readme.split("\n## Kết quả", 1)[1].split("\n## ", 1)[0]
    highlight = results.split("**Điểm nhấn:**", 1)[1].split("\n", 1)[0]
    assert all(f"**{vn(auc)}**" in highlight for auc, _, _ in measured)
    assert f"**{vn(shelf['candidate'])}**" in results


def test_goals_are_told_the_same_way_everywhere():
    """The count in the highlight is the count of the table, and the page gives every goal the same status."""
    readme, page = text("README.md"), text("web/static/index.html")
    status = [line.rstrip(" |").rsplit("| ", 1)[1] for line in readme.split("\n") if re.match(r"\| \d\. ", line)]
    assert len(status) == 7 and [status.count(s) for s in ("● Đạt", "◐ Một phần", "○ Chưa đạt")] == [4, 2, 1]
    assert "bốn trong bảy việc đã đạt, hai việc đạt một phần" in readme
    assert "Bốn việc đã đạt, hai việc đạt một phần, một việc chưa đạt" in page
    words = {"yes": "● Đạt", "part": "◐ Một phần", "no": "○ Chưa đạt"}
    assert [words[k] for k in re.findall(r'<li data-done="(\w+)">', page)] == status


def test_shift_test_of_the_critical_questions():
    page, saved = text("docs/phan_bien.md"), rows("round14_claims_placebo.csv")
    for split, name in (("hive", "Giữ riêng từng tổ"), ("device", "Giữ riêng loại máy ghi"), ("cohort", "Giữ riêng cả đợt")):
        line = next(x for x in page.split("\n") if x.startswith(f"| {name} |"))
        shown = [c.strip(" *") for c in line.strip("| ").split("|")]
        mine = {r["hive"]: r for r in saved if r["protocol"] == split}
        p = float(mine["S1"]["p_combined"])
        assert shown[1:6] == [vn(mine[h]["auroc_weaker"]) for h in ("S1", "S3", "S4", "S5")] + [vn(p, 2 if p == 1 else 3)]


def test_every_critical_question_can_be_checked():
    page = text("docs/phan_bien.md")
    questions = re.split(r"^### ", page, flags=re.M)[1:]
    assert not [q.split("\n", 1)[0] for q in questions if "*Tự kiểm:*" not in q.split("\n## ", 1)[0]]


def part(page: str, heading: str) -> str:
    """One part of a page, from its heading to the next one of the same rank."""
    mark = heading.split(" ", 1)[0]
    return text(page).split(f"\n{heading}", 1)[1].split(f"\n{mark} ", 1)[0]


def cells(block: str, first: str) -> list[str]:
    """The cells of the row of a table that opens with ``first``."""
    line = next(x for x in block.split("\n") if x.startswith(f"| {first} |"))
    return [c.strip(" *") for c in line.strip("| ").split("|")][1:]


def test_reason_of_a_lamp_is_told_as_measured():
    """README, question 7 and the false alarms of question 19 say what scripts/10_why.py wrote."""
    why = json.loads(text("reports/why.json"))
    readme, answer, alarms = part("README.md", "## Máy nghe thấy gì mà báo"), part("docs/phan_bien.md", "### 7. "), part("docs/phan_bien.md", "### 19. ")
    out = {(r["minutes"], r["band"]): r for r in rows("why_bands.csv")}
    share = {b: 100 * float(r["put_back_goes_out"]) for (m, b), r in out.items() if m == "every minute"}
    top, other = share.pop("300_600"), max(share.values())
    main = out["every minute", "300_600"]
    right, wrong = (round(float(main[k])) for k in ("largest_in_right_red", "largest_in_wrong_red"))
    assert f"**{top:.0f}** trên 100 giờ" in readme and f"nhiều nhất **{other:.0f}** giờ" in readme
    assert f"{top:.0f} trên 100 giờ đèn đỏ tắt" in answer and f"nhiều nhất {other:.0f} giờ tắt" in answer
    assert (right, wrong, why["lamp"]["red_wrong"]) == (why["lamp"]["red_right"], 74, 77)
    assert f"{wrong} trong {why['lamp']['red_wrong']} giờ" in readme and f"cả {right} giờ báo đúng, và ở {wrong} trong {why['lamp']['red_wrong']} giờ báo nhầm" in answer
    assert f"{100 * float(main['alone_still_red']):.0f} trên 100 giờ vẫn đỏ" in answer
    assert f"{100 * float(out['without the repeats', '300_600']['put_back_goes_out']):.0f} trên 100 giờ tắt" in answer
    of100 = {k: round(100 * v["right"]) for k, v in why["ladder"].items()}
    base = round(100 * why["lamp"]["base"])
    assert f"{of100['piece']} trên 100 đoạn" in readme and f"chọn bừa đã được {base}" in readme and f"Nghe một giờ được {of100['hour']}, nghe cả ngày được **{of100['day']}**" in readme
    assert f"{of100['piece']} trên 100 đoạn" in answer and f"mới được {of100['day']}" in answer
    marked = why["pieces"]["pieces"]["1"]
    assert f"Điểm giảm {vn(marked['marked'])}; bỏ một đoạn bất kỳ, giảm {vn(marked['random'], 3)}" in answer
    apart = why["plain"]["apart"]
    assert cells(answer, "AUROC từng phút") == [vn(apart[h]["auroc"]) for h in ("S1", "S3", "S4", "S5")]
    assert cells(answer, "AUROC của trung bình 24 giờ") == [vn(apart[h]["day_auroc"]) for h in ("S1", "S3", "S4", "S5")]
    rarer = why["lamp"]["right_if_trouble_is"]
    assert cells(alarms, "Trong 100 giờ đèn đỏ, số giờ đúng") == [str(of100["day"]), *(str(round(100 * rarer[k])) for k in ("0.20", "0.10", "0.05"))]


def test_fault_of_the_source_data_is_told_as_measured():
    answer, log = part("docs/phan_bien.md", "### 5. "), part("reports/chung_cat/nhat_ky_chung_cat.md", "## Vòng 18")
    table = {(r["fitted_on"], r["scored_on"], r["split"]): vn(r["all"]) for r in rows("round18_repeated_minutes.csv")}
    farm = next(r for r in rows("round18_repeated_minutes_urban.csv") if r["measure"].startswith("primary"))
    hard, every, clean = ("hive", "device", "cohort"), "every minute", "without the repeats"
    assert cells(answer, "Bản phát hành (học và chấm trên mọi phút)") == [*(table[every, every, k] for k in hard), vn(farm["shipped"])]
    assert cells(answer, "Bản phát hành, chấm khi bỏ các phút lặp")[:3] == [table[every, clean, k] for k in hard]
    assert cells(answer, "Học lại khi bỏ các phút lặp") == [*(table[clean, clean, k] for k in hard), vn(farm["candidate"])]
    for row, key in (("Mọi phút (bản phát hành) | Mọi phút", (every, every)), ("Mọi phút | Bỏ phút lặp", (every, clean)), ("Bỏ phút lặp | Mọi phút", (clean, every)), ("Bỏ phút lặp | Bỏ phút lặp", (clean, clean))):
        assert cells(log, row)[1:] == [vn(next(r for r in rows("round18_repeated_minutes.csv") if (r["fitted_on"], r["scored_on"], r["split"]) == (*key, k))["all"], 3) for k in hard]


def test_reminders_table_of_the_readme():
    readme, block = text("README.md"), json.loads(text("reports/final.json"))["protocols"]["hive"]
    for watch, alarm in zip(block["watch"]["replay"], block["replay"]):
        line = next(x for x in readme.split("\n") if x.startswith(f"| {watch['hive']} |"))
        for level in (watch, alarm):
            assert pct(level["caught_share"]) in line and pct(level["false_alarm_share"]) in line
    total = next(x for x in readme.split("\n") if x.startswith("| **Cả bốn tổ**"))
    for level in (block["watch"]["operating_point"], block["operating_point"]):
        assert f"**{pct(level['sensitivity'])}**" in total and f"**{pct(1 - level['specificity'])}**" in total
    highlight = readme.split("\n## Hai mức nhắc", 1)[1].split("**Điểm nhấn:**", 1)[1].split("\n", 1)[0]
    watch = block["watch"]["operating_point"]
    assert f"**{round(100 * watch['sensitivity'])}**" in highlight and f"**{round(100 * (1 - watch['specificity']))}**" in highlight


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
    figures = [f.name for f in (ROOT / "reports" / "figures").glob("*.png")]
    missing += [name for name in figures if f"(figures/{name})" not in index]
    assert not missing
    assert f"## {len(figures)} hình, {len(figures)} câu trả lời" in index


def test_model_card_counts_every_column():
    """The card's table of the 522 columns adds up, and names the kinds of column the model really reads."""
    card = text("models/nghe_to/README.md").split("**522 đặc trưng gồm những gì.**", 1)[1].split("**Các thông số còn lại**", 1)[0]
    table = [[c.strip(" *`") for c in line.strip("| ").split("|")] for line in card.split("\n") if line.startswith("| ")][2:]
    kinds, total = table[:-1], table[-1]
    number = lambda x: 0 if x == "bỏ" else int(x)
    assert (sum(number(r[2]) for r in kinds), sum(number(r[3]) for r in kinds)) == (int(total[2]), int(total[3])) == (216, 306)
    assert int(total[2]) + int(total[3]) == json.loads(text("models/nghe_to/card.json"))["public"]["n_features"]


def test_model_card_names_the_files_it_describes():
    card = text("models/nghe_to/README.md")
    for file in ("models/nghe_to/gbm.joblib", "models/nghe_to/card.json", "web/static/model/nghe-to.bin"):
        data = (ROOT / file).read_bytes()
        assert hashlib.sha256(data.replace(b"\r\n", b"\n") if file.endswith(".json") else data).hexdigest() in card


@pytest.mark.parametrize("command", (["scripts/check_report.py"], ["web/build_page.py", "--check"]), ids=("report", "page"))
def test_published_numbers_and_page_are_current(command, tmp_path):
    done = subprocess.run([sys.executable, "-I", "-S", str(ROOT / command[0]), *command[1:]], cwd=tmp_path, capture_output=True)
    assert done.returncode == 0, (done.stdout + done.stderr).decode("utf-8", "replace")[-1500:]
