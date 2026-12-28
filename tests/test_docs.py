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
from datetime import datetime
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
PAGES = sorted([p for p in ROOT.rglob("*.md") if not {".git", ".github", "node_modules", "notion", "data"} & set(p.relative_to(ROOT).parts)] + [ROOT / "data" / "README.md"])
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
        target = (path.parent / urllib.parse.unquote(file).removesuffix("?raw=true")).resolve() if file else path   # raw: GitHub shows no film, it only hands the file out
        if not target.exists() or (fragment and target.suffix == ".md" and urllib.parse.unquote(fragment) not in anchors(target)):
            broken.append(m[1])
    assert not broken


def test_the_forms_of_the_repository_lead_somewhere():
    """GitHub shows a form instead of an empty page when somebody tells of a yard or of a fault. A form is not one of the pages above, so its ways are followed here."""
    forms = sorted((ROOT / ".github").rglob("*.*ml")) + [ROOT / ".github" / "pull_request_template.md"]
    names_, broken = {p.name for p in forms}, []
    for form in forms:
        for file, fragment in re.findall(r"blob/main/([^)#\s]+)(?:#([^)\s]+))?", form.read_text(encoding="utf-8")):
            target = ROOT / urllib.parse.unquote(file)
            if not target.exists() or (fragment and urllib.parse.unquote(fragment) not in anchors(target)):
                broken.append((form.name, file, fragment))
    asked = {m for p in PAGES for m in re.findall(r"issues/new\?template=([\w.-]+)", p.read_text(encoding="utf-8"))}
    assert not broken and asked == {n for n in names_ if re.match(r"\d-", n)}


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
    goal, highlight = ("Goal", "Highlight") if path.name.endswith(".en.md") else ("Mục tiêu", "Điểm nhấn")
    assert goal in parts[0] and highlight in parts[0]
    missing = [p.split("\n", 1)[0] for p in parts[1:] if not re.match(rf"## .+\n\n> \*\*{goal}:\*\* .+\\\n> \*\*{highlight}:\*\* .+\n", p)]  # the backslash keeps them on two lines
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
    assert [words[k] for k in re.findall(r'<tr data-done="(\w+)">', page)] == status


def test_the_english_readme_tells_the_same():
    """README.en.md is a summary: every number in it also stands in README.md, and every goal has the same status."""
    english, readme = text("README.en.md"), text("README.md")
    plain = lambda page: re.sub(r"\]\([^)]*\)", "]", FENCE.sub("", page))
    numbers = lambda page: set(re.findall(r"(?<![\w.,])\d+(?:[.,]\d+)*(?!\w)", plain(page)))
    as_vietnamese = {n: n.translate(str.maketrans(".,", ",.")) for n in numbers(english)}
    known = numbers(readme)
    assert len(as_vietnamese) > 50 and not [n for n, v in as_vietnamese.items() if v not in known and n not in known]
    words = {"● Met": "● Đạt", "◐ In part": "◐ Một phần", "○ Not met": "○ Chưa đạt"}
    status = lambda page: [line.rstrip(" |").rsplit("| ", 1)[1] for line in page.split("\n") if re.match(r"\| \d\. ", line)]
    assert [words[s] for s in status(english)] == status(readme)


def test_the_seven_minutes_point_at_things_that_are_there():
    """docs/xem_trong_7_phut.md: every button that it names stands on the page, and it tells no number of its own."""
    tour, known = text("docs/xem_trong_7_phut.md"), text("README.md") + text("docs/phan_bien.md")
    page = text("web/static/index.html") + "".join(p.read_text(encoding="utf-8") for p in (ROOT / "web" / "static").glob("*.js"))
    steps = [line for line in tour.split("\n") if re.match(r"\| \d \| ", line)]
    buttons = [b for line in steps for b in re.findall(r"\*\*([^*]+)\*\*", line.split(" | ")[1])]
    assert len(steps) == 7 and len(buttons) >= 5 and not [b for b in buttons if b not in page]
    numbers = lambda s: set(re.findall(r"(?<![\w.,])\d+(?:[.,]\d+)*(?!\w)", re.sub(r"\]\([^)]*\)", "]", FENCE.sub("", s))))
    others = numbers(tour) - numbers(known)
    asked = len(re.findall(r"^### \d+\. ", text("docs/phan_bien.md"), flags=re.M))
    assert f"Còn {asked - 4} câu nữa" in tour and others <= {str(asked - 4)}, others


def test_github_installs_the_way_the_reader_is_told():
    """The line at the top of requirements.txt for a computer without an NVIDIA card is the one GitHub runs on every push."""
    listed = (ROOT / "requirements.txt").read_text(encoding="utf-8")
    line = re.search(r"^#\s+(pip install torch==\S+ .+)$", listed, re.M).group(1)
    assert line in (ROOT / ".github" / "workflows" / "tests.yml").read_text(encoding="utf-8")
    assert all(re.search(rf"^{re.escape(package)}$", listed, re.M) for package in re.findall(r"torch\w*==[\d.]+", line))


def test_the_size_of_the_download_is_told_as_it_is():
    """The archive GitHub offers grows with every picture; in megabytes as Windows counts them."""
    if not (ROOT / ".git").exists():
        pytest.skip("a copy without its history cannot be packed the way GitHub packs it")
    pack = subprocess.run(
        ["git", "archive", "--format=zip", "HEAD"], cwd=ROOT, capture_output=True, check=True
    ).stdout
    size = len(pack) / 2**20
    for page in ("README.md", "README.en.md"):
        said = int(re.search(r"main\.zip\) \((\d+) MB\)", text(page))[1])
        assert abs(said - size) < 1, f"{page} says {said} MB, the archive has {size:.1f}"


def test_shift_test_of_the_critical_questions():
    page, saved = text("docs/phan_bien.md"), rows("round14_claims_placebo.csv")
    for split, name in (("hive", "Giữ riêng từng tổ"), ("device", "Giữ riêng máy ghi"), ("cohort", "Giữ riêng cả đợt")):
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


def test_the_score_is_told_to_be_no_percentage():
    """Question 41: what a score turned into a percentage on three hives is worth on the fourth."""
    answer, table = text("docs/phan_bien.md").split("### 41. ")[1], [{k: float(v) for k, v in r.items()} for r in rows("final_calibration.csv")]
    for row, low, high in (("Dưới 30%", 0, 0.3), ("30 đến 70%", 0.3, 0.7), ("70 đến 90%", 0.7, 0.9), ("**Từ 90%**", 0.9, 1)):
        bins = [b for b in table if b["bin_low"] > low - 1e-6 and b["bin_high"] < high + 1e-6]
        hours = sum(b["n"] for b in bins)
        assert cells(answer, row) == [f"{hours:.0f}", f"{100 * sum(b['n'] * b['observed'] for b in bins) / hours:.0f}"], row
    assert f"trung bình {100 * json.loads(text('reports/final.json'))['protocols']['hive']['ece']:.0f} điểm" in answer
    assert f"Ở đây {100 * sum(b['n'] * b['observed'] for b in table) / sum(b['n'] for b in table):.0f} trong 100 giờ được chấm là có chuyện" in answer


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


def signed(x, digits: int = 3) -> str:
    return f"{float(x):+.{digits}f}".replace(".", ",").replace("-", "−")


def test_how_long_to_record_is_told_as_measured():
    """Question 24, the operations page and the guide quote scripts/experiments/round20_minutes_per_hour.py."""
    table = {(r["recordings_a_day"], r["minutes"]): r for r in rows("round20_minutes_per_hour.csv")}
    answer, use, guide = part("docs/phan_bien.md", "### 24. "), part("docs/quan_ly_van_hanh.md", "## 2. "), part("docs/huong_dan_nguoi_nuoi.md", "## 1. ")
    lamps = lambda r: [f"{100 * float(r[k]):.0f}" for k in ("lit_in_trouble", "lit_in_calm", "red_in_calm")]  # noqa: E731
    for n in ("1", "2", "3", "5"):
        r = table["24", n]
        span = f" ({vn(r['auroc_p5'])}–{vn(r['auroc_p95'])})" if n != "5" else ""
        assert cells(answer, f"{n} phút") == [vn(r["auroc"]) + span, *lamps(r)]
        row = next(x for x in use.split("\n") if re.match(rf"\| \**{n} phút", x))
        assert [c.strip(" *") for c in row.strip("| ").split("|")][1:3] == [vn(r["auroc"]), lamps(r)[2]]
        assert f"{int(n) * 60 * 16000 * 2 * 24 / 1e6:.0f} MB" in row
    whole = table["24", "as published, the repeated minute too"]
    assert cells(answer, "Như bộ dữ liệu, kể cả phút lặp") == [vn(whole["auroc"]), *lamps(whole)]
    assert f"12 bản một ngày thì còn {vn(table['12', '5']['auroc'])}, 8 bản thì {vn(table['8', '5']['auroc'])}" in answer
    five, one = (lamps(table["24", n])[2] for n in ("5", "1"))
    assert f"ghi 5 phút thì đỏ nhầm {five} giờ, ghi 1 phút thì {one} giờ" in guide
    assert f"đỏ nhầm {one} thay vì {five} trong 100 giờ yên ổn" in text("README.md")
    clean, (_, lit, red) = lamps(table["24", "all real minutes"]), lamps(whole)   # what the fault of the source data hides
    assert f"đèn vàng hoặc đỏ sáng nhầm {clean[1]} giờ thay vì {lit}, riêng đèn đỏ {clean[2]} thay vì {red}" in part("docs/phan_bien.md", "### 19. ")
    for path in ("README.md", "web/static/index.html"):
        assert f"đèn vàng hoặc đỏ sáng nhầm {clean[1]} thay vì {lit} trong 100 giờ yên ổn" in text(path)
    assert f"thì còn {100 - int(clean[1])}% và {100 - int(clean[2])}%" in text("models/nghe_to/README.md")


def test_every_page_gives_the_same_advice_on_recording():
    """Five minutes of every hour, sound that is kept whole: said alike wherever a keeper reads it, and done alike with a long file."""
    page = text("web/page/index.template.html")
    for where in (page, part("docs/huong_dan_nguoi_nuoi.md", "## 1. "), part("docs/quan_ly_van_hanh.md", "## 2. ")):
        assert re.search(r"mỗi giờ (ghi )?năm phút", where, re.I) and "WAV" in where
    for path in ("web/page/index.template.html", "docs/huong_dan_nguoi_nuoi.md", "docs/tram_o_trai.md", "docs/quan_ly_van_hanh.md", "README.md"):
        assert not re.search(r"một phút (của )?mỗi giờ|mỗi giờ một (phút|bản dài một phút)", text(path)), path
    assert "PIECE = 5 * 60," in text("web/static/card.js") and "PIECE, LEAST, HOUR = 300, 60, 3600" in text("src/beehive/station.py")


def test_compressed_files_are_told_as_measured():
    """Question 25 and the log of round 19 quote scripts/experiments/round19_compressed_files.py."""
    answer, log = part("docs/phan_bien.md", "### 25. "), part("reports/chung_cat/nhat_ky_chung_cat.md", "## Vòng 19")
    table = {(r["format"], r["use"]): r for r in rows("round19_compressed_files.csv")}
    names = {"wav44": ("WAV 44,1 kHz (đối chứng)",) * 2, "m4a128": ("M4A 128 kbit/s", "M4A 128"), "mp3_128": ("MP3 128 kbit/s", "MP3 128"), "mp3_64": ("MP3 64 kbit/s", "MP3 64"),
             "m4a64": ("M4A 64 kbit/s", "M4A 64"), "mp3_32": ("MP3 32 kbit/s", "MP3 32"), "opus32": ("Opus 32 kbit/s, kiểu tin nhắn thoại", "Opus 32"), "vorbis8": ("OGG 8 kHz, kiểu bản mẫu của trang", "OGG Vorbis 8 kHz")}
    assert set(names) == {f for f, _ in table}
    for f, (short, long) in names.items():
        first, later = table[f, "start"], table[f, "later"]
        good = [r["as_good_as_wav"] == "True" for r in (first, later)]
        verdict, code = ("Như không nén", "K1") if all(good) else ("Đừng đổi giữa chừng", "K2") if good[0] else ("Không dùng", "K3")
        lamps = [100 * float(r["other_lamp"]) for r in (first, later)]
        assert cells(answer, short) == [signed(first["auroc_change"]), f"{lamps[0]:.0f}", signed(later["auroc_change"]), f"{lamps[1]:.0f}", verdict], f
        got = cells(log, long)
        assert got[:-1] == [vn(first["score_moves_median"], 3), signed(first["auroc_change"]), f"{vn(lamps[0], 1)}%", signed(later["auroc_change"]), f"{vn(lamps[1], 1)}%"] and got[-1].startswith(code), f
    farm = {r["format"]: vn(r["score_moves_median"], 3) for r in rows("round19_compressed_files_urban.csv")}
    assert f"M4A 64 làm điểm lệch {farm['m4a64']}, M4A 128 chỉ {farm['m4a128']}" in answer
    assert (f"WAV {farm['wav44']}; M4A 128 {farm['m4a128']}; MP3 128 {farm['mp3_128']}; MP3 64 {farm['mp3_64']}; M4A 64 {farm['m4a64']}; OGG {farm['vorbis8']}; Opus {farm['opus32']}; MP3 32 {farm['mp3_32']}.") in log


def test_the_first_second_is_told_as_measured():
    """Question 26 and everything that quotes round 21: the rule that failed, the reason, and what a keeper would notice."""
    answer, log = part("docs/phan_bien.md", "### 26. "), part("reports/chung_cat/nhat_ky_chung_cat.md", "## Vòng 21")
    auroc, lamp = rows("round21_verdict.csv")
    assert [auroc["kept"], lamp["kept"]] == ["False", "False"]      # rule B1 failed, so B2 puts it among the limits of the README
    assert cells(answer, "AUROC đổi nhiều nhất 0,02 so với đọc từ giây 0") == [vn(auroc["found"], 3), "Không đạt"]
    assert cells(answer, "Nhiều nhất 10 trong 100 giờ đổi màu đèn") == [f"{100 * float(lamp['found']):.0f}", "Không đạt"]
    assert cells(log, "AUROC đổi (trung vị)")[-1] == vn(auroc["found"], 3) and cells(log, "Số giờ đổi màu đèn (trung vị)")[-1] == f"{vn(100 * float(lamp['found']), 1)}%"
    one, five = rows("round21_two_copies.csv")
    share = lambda r, k: f"{100 * float(r[k]):.0f}"  # noqa: E731
    assert cells(answer, "Hai lần thử ra hai màu đèn, trong 100 giờ") == [share(one, "other_lamp"), share(five, "other_lamp")]
    assert cells(answer, 'Trong số đó, trang đã ghi "Chưa chắc lắm"') == [f"{share(r, 'of_those_called_not_certain')}%" for r in (one, five)]
    assert cells(answer, "Điểm ngày nhảy bao nhiêu (độ lệch chuẩn)") == [vn(r["day_score_sd"]) for r in (one, five)]
    assert cells(answer, "Trạm nhắn đủ cả bốn lần mất chúa") == [f"{share(r, 'all_four_losses_told')}% số lần thử" for r in (one, five)]
    assert cells(answer, "Lời nhắc trạm gửi ra, trong đó nhầm") == [f"{float(r['reminders']):.0f}, nhầm {float(r['for_nothing']):.0f}" for r in (one, five)]
    twice = next(r for r in rows("round21_first_second.csv") if r["how"] == "any second" and r["second"] == "quantile 0.5" and r["heard_twice"] == "True")
    assert f"chỉ đưa {100 * float(lamp['found']):.0f} giờ xuống {share(twice, 'other_lamp')};" in answer
    thump, by = rows("round21_switch_on.csv"), rows("round21_by_second.csv")
    assert f"chỗ to nhất hơn tiếng ong {max(float(r['median_db']) for r in thump):.0f} dB" in answer
    assert all(float(r["median_db"]) > 3 for r in thump[:4]) and all(abs(float(r["median_db"])) < 1 for r in thump[4:])      # 0.4 seconds
    lower = [sum(float(r[k]) for r in by[1:]) / 9 - float(by[0][k]) for k in ("calm", "trouble")]
    assert round(sum(lower) / 2, 2) == 0.08 and "điểm của phút đó thấp đi chừng 0,08" in answer
    whole, cut = (next(r for r in rows("round21_first_second.csv") if r["how"] == "the same second" and r["second"] == k)["auroc"] for k in ("s0.0", "s0.5"))
    assert f"bỏ nó ra, AUROC của phút đầu là {vn(cut)}, còn nguyên thì {vn(whole)}" in part("docs/phan_bien.md", "### 5. ")
    page, guide = text("web/static/index.html"), text("docs/tram_o_trai.md")
    assert f"ước tính {share(five, 'other_lamp')} trong 100 giờ vẫn đổi màu đèn; {share(five, 'of_those_called_not_certain')}% số giờ đó" in page
    lo, hi, wrong_lo, wrong_hi = (f"{float(five[k]):.0f}" for k in ("reminders_p5", "reminders_p95", "for_nothing_p5", "for_nothing_p95"))
    assert f"ước tính từ {lo} đến {hi} lời nhắc, trong đó {wrong_lo} đến {wrong_hi} là nhầm" in guide
    moves = {(r["farm"], r["move"]): r for r in rows("round21_first_second_moves.csv")}
    jump, far = moves["SBCM", "between second 0 and another"], moves["UrBAN", "between second 0 and another"]
    assert f"Điểm của một phút nhảy {vn(jump['median'])} (trung vị), {vn(jump['p90'])} ở một phần mười" in log and f"UrBAN: {vn(far['median'])} và {vn(far['p90'])}" in log


def test_rain_and_wind_are_told_as_measured():
    """Question 27 and everything that quotes round 22: the rules that failed, how long it lasts, and the guard that was not taken."""
    answer, log = part("docs/phan_bien.md", "### 27. "), part("reports/chung_cat/nhat_ky_chung_cat.md", "## Vòng 22")
    found = {r["rule"]: r for r in rows("round22_verdict.csv")}
    assert [found[r]["kept"] for r in ("R1 rain", "R1 wind", "G1 clean hours changed", "G2 rain+0")] == ["False"] * 4
    table = {(r["noise"], r["guard"], r["how"], r["hours"]): 100 * float(r["other_colour"]) for r in rows("round22_rain_and_wind.csv")}
    share = lambda how, hours, loud="+0", guard="False": [table[f"{kind}{loud}", guard, how, hours] for kind in ("rain", "wind")]  # noqa: E731
    for label, long, how, hours in (("Kéo dài 1 giờ", "1 giờ cuối trước lúc xem đèn", "spell", "1"), ("Kéo dài 3 giờ", "3 giờ cuối", "spell", "3"),
                                    ("Kéo dài 6 giờ (luật: nhiều nhất 10)", "6 giờ cuối", "spell", "6"), ("Kéo dài 24 giờ", "24 giờ cuối", "spell", "24"),
                                    ("Đã tạnh 18 giờ, sau một đợt 6 giờ", "6 giờ mưa gió, đã tạnh 18 giờ", "after 6 hours of it", "18"),
                                    ("Chỉ lúc ghi tiếng khỏe là có mưa gió", "Chỉ 12 giờ ghi mốc có mưa gió", "in the mark only", "0")):
        assert cells(answer, label) == [f"{x:.0f}" for x in share(how, hours)], label
        assert cells(log, long) == [f"{vn(x, 1)}%" for x in share(how, hours)], long
    assert cells(log, "12 giờ cuối") == [f"{vn(x, 1)}%" for x in share("spell", "12")] and cells(log, "6 giờ mưa gió, đã tạnh 6 giờ") == [f"{vn(x, 1)}%" for x in share("after 6 hours of it", "6")]
    rain, wind = (f"{x:.0f}" for x in share("spell", "6"))
    soft = [f"{x:.0f}" for x in share("spell", "6", "+10")]
    assert f"gió chỉ còn đổi {soft[1]} trong 100 giờ, mưa vẫn {soft[0]}" in answer
    assert f"Sáu giờ mưa vẫn còn đổi đèn ở {share('spell', '6', guard='True')[0]:.0f} trong 100 giờ" in answer and f"cũng làm {100 * float(found['G1 clean hours changed']['found']):.0f} trong 100 giờ đổi đèn" in answer
    assert cells(log, "G1: lúc khô ráo, số giờ đổi đèn hay tắt đèn")[1] == f"{vn(100 * float(found['G1 clean hours changed']['found']), 1)}%"
    assert cells(log, "G4: bản ghi bị bỏ ở Montréal, nơi có mưa gió thật")[1] == f"{vn(100 * float(found['G4 left out in Montréal']['found']), 1)}%"
    assert f"đổi đèn ở {rain} trong 100 giờ" in text("docs/tram_o_trai.md")      # README and page: tests/test_misleads.py
    dry = f"{share('in the mark only', '0')[0]:.0f}"
    assert f"ở chừng {dry} trong 100 giờ" in part("docs/huong_dan_nguoi_nuoi.md", "## 2. ") and "24 giờ khô ráo" in part("docs/huong_dan_nguoi_nuoi.md", "## 3. ")


def test_another_microphone_is_told_as_measured():
    """Question 42 and the log quote round 38, and the keeper is told the same thing wherever he may be about to record the healthy sound again."""
    table = {(r["microphone"], r["use"]): float(r["other_colour"]) + float(r["gone_dark"]) for r in rows("round38_another_microphone.csv")}
    order = {r["microphone"]: float(r["auroc"]) for r in rows("round38_another_microphone.csv") if r["use"] == "from the start"}
    says = {r["rule"]: (float(r["found"]), r["says"]) for r in rows("round38_verdict.csv")}
    answer, log = text("docs/phan_bien.md").split("### 42. ")[1], text("reports/chung_cat/nhat_ky_chung_cat.md").split("## Vòng 38 ")[1].split("\n## Vòng 37 ")[0]
    pieces = sorted(v for (name, use), v in table.items() if name.startswith("the same kind") and use == "changed midway")
    assert len(pieces) == 5 and abs(pieces[2] - says["L2 changed midway, the same kind (middle of five)"][0]) < 1e-9 and says["L2 changed midway, the same kind (middle of five)"][1] == "no new healthy sound"
    whole = lambda x: f"{100 * x:.0f}"  # noqa: E731
    first = sorted(v for (name, use), v in table.items() if name.startswith("the same kind") and use == "from the start")
    assert f"| **{whole(pieces[2])}** | {whole(first[2])} |" in answer and f"một chiếc vẫn vượt mức ({whole(pieces[-1])})" in answer
    for name, told, logged in (("from 100 Hz", "Không nghe được tiếng dưới 100 Hz", "Mất tiếng dưới 100 Hz"), ("from 200 Hz", "Không nghe được tiếng dưới 200 Hz", "Mất tiếng dưới 200 Hz"),
                               ("from 300 Hz", "Không nghe được tiếng dưới 300 Hz", "Mất tiếng dưới 300 Hz"), ("speech only", "Chỉ thu giọng nói", "Chỉ thu giọng nói"), ("brighter", "Nghe tiếng cao to hơn", "Tiếng cao to hơn"),
                               ("duller", "Nghe tiếng cao nhỏ hơn", "Tiếng cao nhỏ hơn"), ("a peak", "Tiếng quanh 2.500 Hz", "Trội 8 dB"), ("more hiss", "Tiếng xì to", "Tiếng xì chỉ nhỏ hơn")):
        midway, start = table[name, "changed midway"], table[name, "from the start"]
        assert re.search(rf"^\| {told}[^|]*\| {whole(midway)} \| {whole(start)} \|$", answer, re.M), name
        assert re.search(rf"^\| {logged}[^|]*\| {vn(100 * midway, 1)}% \| {vn(100 * start, 1)}% \| {vn(order[name], 3)} \|$", log, re.M), name
        assert (says[f"L4 from the start: {name}"][1] == "will do") == (start <= 0.10)
        assert midway > 0.10, "all eight mislead when changed midway"
    low = [order[k] for k in ("from 100 Hz", "from 200 Hz", "from 300 Hz", "speech only")]
    assert f"AUROC {vn(min(low), 2)} đến {vn(max(low), 2)}, còn micro cũ {vn(order['old microphone'], 2)}" in answer and f"{vn(order['as recorded'], 3)}" in answer
    for path in ("docs/huong_dan_nguoi_nuoi.md", "docs/tram_o_trai.md", "docs/may_ghi_tu_rap.md", "web/static/notebook.js", "web/page/index.template.html"):
        assert "loại khác" in text(path) and "đã đổi micro" not in text(path), path
    for path in ("docs/huong_dan_nguoi_nuoi.md", "docs/phan_bien.md"):
        assert "bắt đầu từ 70 Hz hay thấp hơn" in text(path), path      # the five pieces that will do from the start begin at 46 to 74 Hz
    assert "phải nghe được tiếng trầm" in text("web/page/index.template.html")


def test_a_sealed_microphone_is_told_as_measured():
    """Question 37 and the log quote round 33; and scraping the mesh stands where the keeper reads it at every opening."""
    pct = lambda x: f"{int(float(x) * 100 + 0.5)}"  # noqa: E731
    by = {r["holes"]: r for r in rows("round33_sealed_microphone.csv") if r["version"] != "as recorded"}
    answer, log = text("docs/phan_bien.md").split("### 37. ")[1], text("reports/chung_cat/nhat_ky_chung_cat.md").split("## Vòng 33 ")[1].split("\n## Vòng 32 ")[0]
    for holes, name in (("97", "97, một phần hai mươi"), ("10", "10"), ("1", "1")):
        r = by[holes]
        assert f"| {name} |" in answer and f"| **{pct(r['other_colour'])}%** | {pct(r['calm_lit'])} giờ | {float(r['auroc']):.2f} |".replace("0.", "0,") in answer, holes
        assert f"| **{pct(r['other_colour'])}%** | {float(r['auroc']):.3f} | {pct(r['calm_lit'])}% | {pct(r['trouble_lit'])}% | {pct(r['carries_sign'])}% |".replace("0.", "0,") in log, holes
        assert r["misleads"] == "True"
    assert f"(97% số giờ); lúc còn 97 lỗ được {pct(by['97']['carries_sign'])}%, lúc còn một lỗ được {pct(by['1']['carries_sign'])}%" in answer and pct(by["10"]["carries_sign"]) == "97"
    assert not any(int(r["calls"]) for r in rows("round33_false_calls.csv") if r["in_a_row"] == "3") and rows("round33_verdict.csv")[0]["verdict"].startswith("K4")
    told = f"{pct(by['97']['other_colour'])} trong 100 giờ"
    assert all(told in x for x in (answer, log, text("NHAT_KY_CAI_TIEN.md")))        # README and page: tests/test_misleads.py
    assert "Cạo sạch keo trên lưới micro" in text("web/static/acts.js") and "Cạo sạch keo trên lưới micro" in text("docs/huong_dan_nguoi_nuoi.md")


def test_known_rain_is_told_as_measured():
    """Round 24: three of its four rules held, so nothing went into the product, and nobody says otherwise."""
    answer, log = part("docs/phan_bien.md", "### 27. "), part("reports/chung_cat/nhat_ky_chung_cat.md", "## Vòng 24")
    spells = {(r["way"], r["spell_h"], r["after_h"]): 100 * (float(r["other_colour"]) + float(r["gone_dark"])) for r in rows("round24_spells.csv")}
    for way, hours in (("W1", "3"), ("W1", "6"), ("W1", "12"), ("W2", "6")):
        assert cells(log, f"{way}, mưa {hours} giờ") == [f"{vn(spells[way, hours, k], 1)}%" for k in ("0", "6", "12", "18")]
    seasons = {(r["way"], r["rain"]): r for r in rows("round24_seasons.csv")}
    for label, key in (("Khô ráo", ("W1", "dry")), ("W1, 14 đến 18 giờ", ("W1", "14:00-18:00")), ("W2, 14 đến 18 giờ", ("W2", "14:00-18:00")),
                       ("W1, 13 đến 21 giờ", ("W1", "13:00-21:00")), ("W2, 13 đến 21 giờ", ("W2", "13:00-21:00"))):
        r = seasons[key]
        assert cells(log, label) == [vn(r["auroc"], 3), f"{r['reminders']}, nhầm {r['wrong']}", r["losses_told"], f"{vn(r['slowest_h'], 1)} giờ"], label
    found = {(r["way"], r["rule"][0]): r for r in rows("round24_verdict.csv")}
    assert {k: r["kept"] for k, r in found.items()} == {(w, k): str(k != "a") for w in ("W1", "W2") for k in "abcd"}
    assert f"khác màu hoặc tắt ở {100 * float(found['W1', 'a']['found']):.0f} trong 100 giờ" in answer and f"muộn thêm nhiều nhất {float(found['W1', 'c']['found']):.0f} giờ" in answer
    for path in ("docs/huong_dan_nguoi_nuoi.md", "docs/tram_o_trai.md", "web/static/index.html", "README.md"):
        assert re.search(r"theo lịch", text(path)), path


def test_the_healthy_sound_stays_and_the_reason_is_told_as_measured():
    """Question 28 and everything that quotes round 23: a new healthy sound after an inspection harms, so nothing offers it."""
    answer, log = part("docs/phan_bien.md", "### 28. "), part("reports/chung_cat/nhat_ky_chung_cat.md", "## Vòng 23")
    total: dict = {}
    for r in rows("round23_healthy_sound_again.csv"):
        t = total.setdefault((r["policy"], r["opened_after_h"]), {"slowest": 0.0})
        for k in ("reminders", "wrong", "calm_hours", "calm_lit", "trouble_hours", "trouble_lit"):
            t[k] = t.get(k, 0) + int(r[k])
        t["slowest"] = max(t["slowest"], float(r["hours_to_first_right"]))
    stays, new = total["K0", "24"], total["K3", "24"]
    assert cells(answer, f"Giờ yên ổn mà đèn sáng, trong {stays['calm_hours']} giờ")[:2] == [str(stays["calm_lit"]), str(new["calm_lit"])]
    assert cells(answer, f"Giờ có vấn đề mà đèn sáng, trong {stays['trouble_hours']} giờ")[:2] == [str(stays["trouble_lit"]), str(new["trouble_lit"])]
    lost, late = (vn(r["found"], 1) for r in rows("round23_verdict.csv") if r["what"] in ("troubled hours lit, points lost", "a loss told later, hours"))
    assert f"đo được {lost}" in answer and f"| {late} giờ |" in answer and [r["kept"] for r in rows("round23_verdict.csv")] == ["False", "False", "True", "False"]
    for label, wait, key in (("K0: giữ mốc ban đầu", "", ("K0", "24")), ("K1: đổi mốc nếu lần mở đầu thấy ổn", "24 giờ", ("K1", "24")), ("K3: như K1, tổ có vấn đề thì bảy ngày sau mở lại", "24 giờ", ("K3", "24"))):
        t = total[key]
        assert cells(log, label) == [wait, f"{t['reminders']}, nhầm {t['wrong']}", str(t["calm_lit"]), str(t["trouble_lit"]), f"{vn(t['slowest'], 1)} giờ"], label
    for wait in ("12", "48"):
        t = total["K3", wait]
        assert f"| K3 | {wait} giờ | {t['reminders']}, nhầm {t['wrong']} | {t['calm_lit']} | {t['trouble_lit']} | {vn(t['slowest'], 1)} giờ |" in log
    s3 = {r["policy"]: r["trouble_lit"] for r in rows("round23_healthy_sound_again.csv") if r["hive"] == "S3" and r["opened_after_h"] == "24"}
    assert f"tụt từ {s3['K0']} xuống {s3['K3']} trong 123" in answer
    assert f"đèn tắt ở {stays['trouble_lit'] - new['trouble_lit']} giờ đang có vấn đề, đổi lấy {stays['calm_lit'] - new['calm_lit']} giờ bớt nhầm" in text("NHAT_KY_CAI_TIEN.md")
    # nothing on the page, in the guide or in the station offers it any more, and all of them say why
    for path in ("web/static/visit.js", "web/static/acts.js", "docs/huong_dan_nguoi_nuoi.md"):
        assert "bỏ sót nhiều hơn" in text(path) or "tắt ở nhiều giờ tổ đang có vấn đề hơn" in text(path), path
        assert not re.search(r"[Gg]hi lại tiếng lúc khỏe(?! \(bước 2\))|làm tiếng lúc khỏe mới", text(path)), path


def test_the_age_of_the_healthy_sound_is_told_as_measured():
    """Question 28, the guide, the README and the notebook on the page: nothing older than 30 days has ever been tried."""
    last = next(r for r in rows("healthy_sound_age.csv") if r["hive"] == "all" and r["from_day"] == "14")
    answer = part("docs/phan_bien.md", "### 28. ")
    assert f"đèn sáng ở {100 * float(last['lit']):.0f} trong 100 giờ yên ổn ({last['hours']} giờ, hai tổ S1 và S4" in answer
    s4 = next(r for r in rows("healthy_sound_age.csv") if r["hive"] == "S4" and r["from_day"] == "14")
    assert f"điểm của S4 thấp hơn lúc khỏe {vn(-float(s4['day_score']), 1)}" in answer
    marks, latest = {}, {}
    with (ROOT / "reports" / "predictions" / "final_hive.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            to = marks if r["baseline"] == "True" else latest
            to[r["hive"]] = max(to.get(r["hive"], ""), r["time"])
    oldest = max((datetime.fromisoformat(latest[h]) - datetime.fromisoformat(marks[h])).days for h in marks)
    assert f"const TRIED = {oldest};" in text("web/static/notebook.js") and f"tới ngày thứ {oldest}" in answer
    for path in ("README.md", "docs/huong_dan_nguoi_nuoi.md"):
        assert f"{oldest} ngày" in text(path), path


def test_automatic_volume_is_told_as_measured():
    """Question 29 and everything that quotes round 25: it did no harm by computer, and no page warns of such a recorder."""
    answer, log = part("docs/phan_bien.md", "### 29. "), part("reports/chung_cat/nhat_ky_chung_cat.md", "## Vòng 25")
    table = {r["recorder"]: r for r in rows("round25_automatic_volume.csv")}
    all_, own = [table[k] for k in ("untouched", "slow", "quick")], [table[k] for k in ("slow", "quick")]
    other = lambda r: 100 * (float(r["other_colour"]) + float(r["gone_dark"]))  # noqa: E731
    share = lambda r, k, digits=0: f"{vn(100 * float(r[k]), digits)}%"  # noqa: E731
    assert cells(answer, "Giờ đèn ra màu khác hoặc tắt, trong 100 giờ") == ["", *(vn(other(r), 1) for r in own), "Nhiều nhất 10", "Đạt"]
    assert cells(answer, "AUROC, mỗi giờ một phút")[:3] == [vn(r["auroc"], 3) for r in all_]
    for label, k in (("Giờ yên ổn mà đèn sáng", "calm_lit"), ("Giờ có vấn đề mà đèn sáng", "trouble_lit")):
        assert cells(answer, label)[:3] == [share(r, k) for r in all_] and cells(log, label) == [share(r, k, 1) for r in all_]
    assert cells(log, "Số giờ đèn khác màu hoặc tắt") == ["", *(f"{vn(other(r), 1)}%" for r in own)]
    for label, k in (("AUROC, cả bốn tổ", "auroc"), *((f"AUROC, tổ {h}", f"auroc_{h}") for h in ("S1", "S3", "S4", "S5"))):
        assert cells(log, label) == [vn(r[k], 3) for r in all_], label
    assert cells(log, "Lời nhắc của trạm") == [f"{r['reminders']}, nhầm {r['wrong']}" for r in all_]
    assert cells(log, "Mất chúa được nhắn, trong bốn lần") == [r["losses_told"] for r in all_]
    assert cells(log, "Tiếng nhấp nhô từ giây này sang giây khác (trung vị)") == [f"{vn(r['restless_median_db'])} dB" for r in all_]
    assert cells(log, 'Giờ mang dấu hiệu "máy tự chỉnh"') == [share(r, "carries_the_sign", 1) for r in all_]
    found = {r["rule"]: r for r in rows("round25_verdict.csv")}
    assert [r["kept"] for k, r in found.items() if k.startswith("A1")] == ["True"] * 4      # so A2 asks nothing of the keeper
    assert [r["kept"] for k, r in found.items() if k.startswith("A3")] == ["True", "False", "False"]      # so no page warns
    for path in ("docs/huong_dan_nguoi_nuoi.md", "docs/tram_o_trai.md", "web/page/index.template.html"):      # the README: tests/test_misleads.py
        assert re.search(r"tự chỉnh âm lượng[^|\n]*(không hại|trong mức cho phép)", text(path)), path


def test_the_hour_of_acceptance_is_told_as_measured():
    """Question 5 and everything that quotes round 26: a label set by a person, what it is worth, and the hours that are missing before it."""
    answer, log = part("docs/phan_bien.md", "### 5. "), part("reports/chung_cat/nhat_ky_chung_cat.md", "## Vòng 26")
    table = {(r["how"], r["split"], r["hives"], r["move_h"]): r["auroc"] for r in rows("round26_hour_of_acceptance.csv")}
    both = lambda move, digits: [vn(table[how, "hive", "all three", move], digits) for how in ("scored again", "learned again")]  # noqa: E731
    for label, move in (("Sớm hơn sổ ghi 24 giờ", "-24"), ("Muộn hơn 12 giờ", "+12"), ("Muộn hơn 24 giờ", "+24")):
        assert cells(answer, label) == both(move, 2), label
    for label, move in (("Sớm hơn 24 giờ", "-24"), ("Sớm hơn 12 giờ", "-12"), ("Muộn hơn 12 giờ", "+12"), ("Muộn hơn 24 giờ", "+24"), ("Bỏ hẳn 24 giờ quanh giờ đó", "left out")):
        assert cells(log, label) == both(move, 3), label
    for hive in ("S1", "S4", "S5"):
        assert cells(log, f"Riêng {hive}, chấm lại") == [vn(table["scored again", "hive", hive, "+24"], 3)]
    for label, split in (("Máy ghi lạ, học lại (công bố 0,691)", "device"), ("Đợt lạ, học lại (công bố 0,594)", "cohort")):
        assert cells(log, label) == [vn(table["learned again", split, "all three", "+24"], 3)]
    assert [r["kept"] for r in rows("round26_verdict.csv")] == ["False", "False"]      # so rule L2 puts it among the limits of the README
    late, again = both("+24", 2)
    assert f"thì 0,81 còn {late}, học lại từ đầu thì còn {again}" in text("README.md") and f"0.81 becomes {late.replace(',', '.')}, and {again.replace(',', '.')} when" in text("README.en.md")
    assert f"thì 81 còn {late[-2:]}" in text("web/static/index.html") and f"thì 0,81 còn {late}, học lại còn {again}" in text("models/nghe_to/README.md")
    # the hours without a recording before it, and how the hive sounds in the day after it
    hours: dict = {}
    with (ROOT / "reports" / "predictions" / "final_hive.csv").open(encoding="utf-8") as f:
        for r in csv.DictReader(f):
            hours.setdefault((r["hive"], r["status"]), []).append((datetime.fromisoformat(r["time"]), float(r["score_smooth"])))
    first = {h: min(hours[h, "3"])[0] for h in ("S1", "S4", "S5")}
    gap = {h: (t - max(hours[h, "2"])[0]).total_seconds() / 3600 for h, t in first.items()}
    assert f"từ {min(gap.values()):.0f} đến {max(gap.values()):.0f} giờ ngay trước giờ đó" in answer
    assert f"bỏ trống {vn(gap['S1'], 1)} giờ trước giờ đó ở S1, {vn(gap['S4'], 1)} giờ ở S4 và {vn(gap['S5'], 1)} giờ ở S5" in log
    day = {h: [z for t, z in hours[h, "3"] if (t - first[h]).total_seconds() < 24 * 3600] for h in first}
    s1, s4, s5 = (signed(sum(day[h]) / len(day[h]), 2).replace("+", "") for h in ("S1", "S4", "S5"))
    assert f"điểm trung bình {s1} và {s5}, dưới vạch 0,12. S4 thì chưa: {s4}." in answer


def test_one_number_against_the_model_is_told_as_measured():
    """Question 7 and everything that quotes rounds 27 to 29: a single number, picked after looking and picked blind, beside the model."""
    answer, readme, page = part("docs/phan_bien.md", "### 7. "), part("README.md", "## Giới hạn"), text("web/static/index.html")
    log = {n: part("reports/chung_cat/nhat_ky_chung_cat.md", f"## Vòng {n}") for n in (27, 28, 29)}
    tests = ("hive", "device", "cohort", "farm")
    first = {r["number"]: r for r in rows("round27_one_number.csv")}
    model, looked = first["model"], {r["number"]: r for r in rows("round28_known_number.csv")}["apart"]
    blind = {r["test"]: r for r in rows("round29_number_chosen_blind.csv")}
    unseen = {t: blind[t]["auroc"] for t in tests}
    assert cells(answer, "Mô hình phát hành, 522 số") == [vn(model[t]) for t in tests]
    assert cells(answer, "Một con số, chọn *sau khi* nhìn cả bốn tổ") == [vn(looked[t]) for t in tests]
    assert cells(answer, "Một con số, chọn *không nhìn* tổ đem chấm") == [vn(unseen[t]) for t in tests]
    for label, k in (("Mức lên xuống trong năm giây", "unsteady"), ("Mức đổi giữa hai khoảnh khắc", "restless"), ("Nhịp phồng xẹp", "rhythm")):
        assert cells(log[27], label) == [vn(first[k][t], 3) for t in tests]
    assert cells(log[29], "Một con số, chọn không nhìn") == [vn(unseen[t], 3) for t in tests]
    for r in rows("round29_choices.csv"):
        label = {"hive": "", "device": "Máy ghi ", "cohort": "Đợt ", "farm": ""}[r["test"]] + r["left_out"]
        assert cells(log[29], label)[1:] == [vn(r["auroc_where_chosen"]), vn(r["auroc_left_out"])], label
    # what the rules decided, and the three sentences that rest on it
    assert not [r for r in rows("round27_verdict.csv") + rows("round28_verdict.csv") if r["enough"] == "True"]
    behind = blind["hive"]
    assert float(behind["behind"]) > 0.03 >= max(float(blind[t]["behind"]) for t in ("device", "cohort"))
    assert f"kém mô hình {vn(behind['behind'])} (khoảng 95%: {vn(-float(behind['lead_high']))} đến {vn(-float(behind['lead_low']))})" in answer
    assert f"thổi điểm của con số đơn giản lên {vn(float(looked['hive']) - float(unseen['hive']))}" in answer
    hive, device, seen = vn(unseen["hive"]), vn(unseen["device"]), vn(looked["hive"])
    assert device == vn(model["device"]) and f"ở tổ lạ được {hive}, kém mô hình; ở máy ghi lạ được {device}, ngang mô hình" in readme and f"nhìn cả bốn tổ thì được {seen}" in readme
    dot = lambda x: x.replace(",", ".")  # noqa: E731
    assert f"reaches {dot(hive)} at an unheard hive, less than the model, and {dot(device)} at an unheard recorder" in text("README.en.md") and f"one number reaches {dot(seen)}" in text("README.en.md")
    assert f"ở tổ lạ nó xếp đúng {hive[-2:]} trên 100 lần so, mô hình 81; ở máy ghi lạ cả hai cùng {device[-2:]}" in page
    # picking among columns of noise
    noise = {(r["test"], float(r["quantile"])): r for r in rows("round29_noise.csv")}
    best = {q: vn(noise["looked at all four hives", q]["where_chosen"]) for q in (0.5, 0.95)}
    assert f"trên bốn tổ này cũng được {best[0.5]}, một phần hai mươi số lần được từ {best[0.95]} trở lên" in answer
    low, high = (noise["hive", q]["left_out"] for q in (0.05, 0.95))
    assert f"trải từ {vn(low)} đến {vn(high)}" in log[29] and float(unseen["hive"]) < float(high) < float(model["hive"])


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
    log = text("reports/nhat_ky_huan_luyen.md")
    asked = log.split("| Câu hỏi | Lần thử | Câu trả lời |\n| --- | --- | --- |\n")[1].split("\n\n")[0].count("\n") + 1
    assert f"trả lời {({10: 'mười', 11: 'mười một', 12: 'mười hai', 13: 'mười ba'})[asked]} câu hỏi\n" in log
    for path in ("README.md", "NHAT_KY_CAI_TIEN.md", "reports/nhat_ky_huan_luyen.md"):
        assert f"{len(trials)} lần thử" in text(path)
    assert f"{len(rules)} quy tắc" in text("README.md") and f"{len(rules)} quy tắc" in text("reports/chung_cat/quy_tac.md")
    assert f"{len(questions)} câu" in text("README.md")
    assert f"{len(trials)} experiments" in text("README.en.md") and f"{len(questions)} hard questions" in text("README.en.md")


def test_the_detailed_log_counts_its_rounds():
    log = text("reports/chung_cat/nhat_ky_chung_cat.md")
    numbers = [int(n) for n in re.findall(r"^## Vòng (\d+) ", log, re.M)]
    assert numbers == sorted(numbers, reverse=True) == list(range(numbers[0], 6, -1)) and f"**Điểm nhấn:** {len(numbers)} vòng" in log


def test_every_folder_says_what_is_in_it():
    """Whoever opens a folder on GitHub reads there what it holds: its page names every file, and no file that is gone."""
    for folder, files in {"scripts": "*.py", "src": "beehive/*.py", "tests": "*.py", "docs": "*.*", "web": "*.py", "may_ghi": "*.*"}.items():
        page = text(f"{folder}/README.md")
        there = {f.name for f in (ROOT / folder).glob(files)} - {"README.md", "__init__.py"}
        missing = sorted(n for n in there if n not in page)
        assert not missing, (folder, missing)
        named = set(re.findall(r"`([\w-]+\.(?:py|txt|ps1))`", page))
        gone = sorted(n for n in named if not list((ROOT / folder).rglob(n)))
        assert not gone, (folder, gone)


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


@pytest.mark.parametrize("command", (["scripts/check_report.py"], ["web/build_page.py", "--check"], ["web/build_summary.py", "--check"]), ids=("report", "page", "one page to print"))
def test_published_numbers_and_page_are_current(command, tmp_path):
    done = subprocess.run([sys.executable, "-I", "-S", str(ROOT / command[0]), *command[1:]], cwd=tmp_path, capture_output=True)
    assert done.returncode == 0, (done.stdout + done.stderr).decode("utf-8", "replace")[-1500:]


def test_noises_that_people_make_are_told_as_measured():
    """Question 38, the log and the guide quote round 34; and "switch the engine off" stands wherever the healthy sound is asked for."""
    found = {(r["noise"], r["how"], r["hours"], r["softer_db"]): float(r["other_colour"]) + float(r["gone_dark"]) for r in rows("round34_noise_of_people.csv")}
    answer, log = text("docs/phan_bien.md").split("### 38. ")[1], text("reports/chung_cat/nhat_ky_chung_cat.md").split("## Vòng 34 ")[1].split("\n## Vòng 33 ")[0]
    cells = lambda body, name: [c.strip("* %") for c in re.search(rf"^\| {re.escape(name)} \| (.+) \|$", body, re.M)[1].split(" | ")]  # noqa: E731
    for told, logged, how, hours, softer in (("To ngang tiếng ong, sáu giờ liền", "N1: sáu giờ, to ngang tiếng ong", "spell", "6", "0"),
                                             ("Nhỏ hơn 10 dB, sáu giờ liền", "N2: sáu giờ, nhỏ hơn 10 dB", "spell", "6", "10"),
                                             ("Nhỏ hơn 20 dB, sáu giờ liền", "N2: sáu giờ, nhỏ hơn 20 dB", "spell", "6", "20"),
                                             ("To ngang tiếng ong, tối nào cũng ba giờ", "N3: ba giờ mỗi tối, cả lúc ghi tiếng khỏe", "every evening", "3", "0"),
                                             ("To ngang tiếng ong, suốt ngày đêm", "N3: suốt ngày đêm, cả lúc ghi tiếng khỏe", "always", "24", "0"),
                                             ("To ngang tiếng ong, chỉ lúc ghi tiếng khỏe", "N4: chỉ lúc ghi tiếng khỏe", "in the mark only", "0", "0")):
        shares = [100 * found[k, how, hours, softer] for k in ("engine", "road", "voices")]
        assert cells(answer, told) == [f"{s:.0f}" for s in shares], told
        assert cells(log, logged) == [f"{s:.1f}".replace(".", ",") for s in shares], logged
    # three times as far is enough for an engine, ten times for a road and for voices, by the rule written beforehand
    assert found["engine", "spell", "6", "10"] <= 0.10 < min(found[k, "spell", "6", "10"] for k in ("road", "voices"))
    assert max(found[k, "spell", "6", "20"] for k in ("engine", "road", "voices")) <= 0.05
    guide = text("docs/huong_dan_nguoi_nuoi.md")
    assert "máy nổ xa gấp ba, loa và đường xe xa gấp mười" in guide and "Dời máy nổ ra xa gấp ba" in answer
    worst = f"{100 * found['engine', 'in the mark only', '0', '0']:.0f}"
    assert f"thì tới {worst}." in guide and f"về sau đèn sai ở {worst} trong 100 giờ" in text("web/static/index.html") and f"ở {worst} trong 100 giờ" in text("NHAT_KY_CAI_TIEN.md")
    for path in ("docs/huong_dan_nguoi_nuoi.md", "docs/tram_o_trai.md", "web/static/index.html", "web/static/keeper.js", "src/beehive/station.py", "scripts/mo_tram.py"):
        assert re.search(r"[Tt]ắt máy nổ", text(path)), path


def test_a_noisy_hour_in_the_healthy_sound_and_the_median_are_told_as_measured():
    """Question 39, the log, the guide and the station quote round 35, and the slip in its rule is owned up to."""
    found = {(r["mark"], r["noise"], r["hours"]): 100 * float(r["other_colour"]) for r in rows("round35_few_noisy_hours.csv")}
    later = {(r["mark"], r["noise"], r["hours"]): 100 * float(r["other_colour"]) for r in rows("round35_by_hive.csv") if r["hive"] == "the three with twelve"}
    verdict = {r["rule"]: float(r["found"]) for r in rows("round35_verdict.csv")}
    answer, log = text("docs/phan_bien.md").split("### 39. ")[1], text("reports/chung_cat/nhat_ky_chung_cat.md").split("## Vòng 35 ")[1].split("\n## Vòng 34 ")[0]
    cells = lambda body, name: [c.strip("* %") for c in re.search(rf"^\| {re.escape(name)} \| (.+) \|$", body, re.M)[1].split(" | ")]  # noqa: E731
    noises, marks = {"engine": "máy nổ", "road": "xe chạy", "voices": "người nói, loa", "rain": "mưa to", "wind": "gió lớn"}, {"mean": "Trung bình", "median": "Trung vị"}
    for how, name in marks.items():
        for noise, said in noises.items():
            assert all(abs(float(c.replace(",", ".")) - found[how, noise, h]) < 0.06 for c, h in zip(cells(log, f"{name}, {said}"), "12346", strict=True)), (how, noise)
    span = lambda by, how, h: [f(by[how, n, h] for n in noises) for f in (min, max)]  # noqa: E731
    for told, h in (("Lẫn một giờ ồn", "1"), ("Lẫn ba giờ ồn", "3"), ("Lẫn sáu giờ ồn", "6")):
        assert cells(answer, told) == [" đến ".join(f"{x:.0f}" for x in span(found, how, h)) for how in marks], told
    assert sum(found["mean", n, "1"] > 10 for n in noises) == 3 and "Ba trong năm thứ tiếng" in answer
    assert not any(v for r, v in verdict.items() if r.startswith("M1") or "kept in mind" in r)
    mean, median = (verdict[f"M2 AUROC on clean recordings, {how}"] for how in marks)
    assert f"AUROC {median:.2f} thay vì {mean:.2f}".replace("0.", "0,") in answer
    assert " đến ".join(f"{x:.0f}" for x in span(later, "mean", "1")) + " trong 100 giờ: kết luận không đổi" in answer
    assert f"đổi màu ở {later['mean', 'left out, no noise', '1']:.0f} trong 100 giờ" in answer
    assert {r["healthy_hours"] for r in rows("round35_by_hive.csv") if r["hive"] == "S5"} == {"2"} and "tổ S5 mất chúa sau hai giờ" in answer
    assert "dù chỉ một giờ" in text("docs/huong_dan_nguoi_nuoi.md") and "dù chỉ một giờ" in text("src/beehive/station.py") and "Lỡ lẫn một giờ ồn cũng ghi lại" in text("web/static/index.html")


def test_the_published_number_is_told_with_its_other_healthy_hours():
    """0.81 rests on the first twelve hours of each hive: round 36 says what other twelve give, and three recordings are called a beginning."""
    r = {x["recordings"]: {k: float(v) for k, v in x.items()} for x in rows("round36_other_healthy_hours.csv")}
    each = {(x["recordings"], x["hive"]): {k: float(v) for k, v in x.items() if k != "hive"} for x in rows("round36_by_hive.csv")}
    answer, log = text("docs/phan_bien.md").split("### 40. ")[1], text("reports/chung_cat/nhat_ky_chung_cat.md").split("## Vòng 36 ")[1].split("\n## Vòng 35 ")[0]
    said = lambda x, n: f"{x:.{n}f}".replace(".", ",")  # noqa: E731
    for k, name in (("3", "3"), ("6", "6"), ("12", "**12, đang dùng**")):
        line = re.search(rf"^\| {re.escape(name)} \| (.+) \|$", answer, re.M)[1].replace("*", "").split(" | ")
        assert line == [said(r[k]["auroc_median"], 2), f"{said(r[k]['auroc_low'], 2)}–{said(r[k]['auroc_high'], 2)}", said(100 * r[k]["other_colour"], 0)], k
    for k, name in (("3", "3"), ("6", "6"), ("12", "12"), ("24", "24 (màu đèn: chỉ S1 và S3)")):
        line = re.search(rf"^\| {re.escape(name)} \| (.+) \|$", log, re.M)[1].split(" | ")
        assert line == [*(said(r[k][c], 3) for c in ("auroc_first", "auroc_median")), f"{said(r[k]['auroc_low'], 3)}–{said(r[k]['auroc_high'], 3)}", said(100 * r[k]["other_colour"], 1) + "%"], k
    assert r["12"]["auroc_first"] <= r["12"]["auroc_high"] and r["12"]["auroc_median"] >= 0.75    # T1: the rule itself did not call for it
    assert f"{r['12']['choices']:,.0f}".replace(",", ".") in answer and f"{100 * r['12']['below_the_first']:.0f} trong 100 cách" in answer
    assert 100 * (r["3"]["other_colour"] - r["12"]["other_colour"]) >= 5 and "đo được 12" in answer                # T2
    assert f"S3 chỉ còn khác màu {100 * each['24', 'S3']['other_colour']:.0f} trong 100 giờ, S1 vẫn {100 * each['24', 'S1']['other_colour']:.0f}" in answer
    assert f"ban ngày cao hơn ban đêm {said(each['12', 'S3']['day_minus_night'], 2)}" in answer
    for path in ("README.md", "models/nghe_to/README.md", "NHAT_KY_CAI_TIEN.md"):
        assert re.search(r"0,76, chín phần mười (số cách )?nằm giữa 0,64 và 0,84", text(path)) and "khác màu ở 36 trong 100 giờ" in text(path), path
    assert "the median is 0.76" in text("README.en.md") and "36 of 100 hours" in text("README.en.md")
    asks = ("docs/huong_dan_nguoi_nuoi.md", "docs/tram_o_trai.md", "src/beehive/station.py", "web/static/keeper.js", "web/static/index.html")
    for path in asks:
        assert "mỗi giờ một bản" in text(path) and not re.search(r"[Gg]hi ít nhất (3|\$\{R\.mark_min_recordings\}|\{r\['mark_min_recordings'\]\}) bản", text(path)), path


def test_no_lamp_is_called_firm_and_the_failed_trial_says_why():
    """Round 37 lost by its own rule: its numbers stand in question 40 and in the log, and no page promises a firm lamp."""
    r = {(x["hive"], x["lamps"]): x for x in rows("round37_firm_lamps.csv")}
    right = {(x["colour"], x["firm"]): x for x in rows("round37_right.csv")}
    holds = {x["rule"][:2]: x["holds"] for x in rows("round37_verdict.csv")}
    answer, log = text("docs/phan_bien.md").split("### 40. ")[1], text("reports/chung_cat/nhat_ky_chung_cat.md").split("## Vòng 37 ")[1].split("\n## Vòng 36 ")[0]
    per = lambda x: f"{100 * float(x):.1f}%".replace(".", ",")  # noqa: E731
    for name, hive in (("S1", "S1"), ("S3", "S3"), ("S4", "S4"), ("Cả ba tổ", "all three")):
        line = re.search(rf"^\| {name} \| (.+) \|$", log, re.M)[1].replace("*", "").split(" | ")
        assert line == [per(r[hive, "firm"]["share"]), per(r[hive, "firm"]["other_colour"]), per(r[hive, "not firm"]["other_colour"])], name
    assert holds == {"U1": "False", "U2": "True", "U3": "False"}
    red, rest = right["2", "True"], right["2", "False"]
    assert f"{round(float(red['in_trouble']) * int(red['hours']))} trong {red['hours']} giờ, so với {100 * float(rest['in_trouble']):.0f} trong 100 giờ" in answer
    assert f"đổi màu {100 * float(r['all three', 'firm']['other_colour']):.0f} trong 100 giờ" in answer
    assert per(right["0", "True"]["in_trouble"]) in log and per(right["0", "False"]["in_trouble"]) in log


def test_program_and_model_each_carry_one_version_everywhere():
    """The program moves on while the model stays: both numbers stand in several files, and a new one must reach them all."""
    program = re.search(r'^version = "([\d.]+)"', text("pyproject.toml"), re.M)[1]
    model = json.loads(text("models/nghe_to/card.json"))["public"]["version"]
    assert f'__version__ = "{program}"' in text("src/beehive/__init__.py") and f"\nversion: {program}\n" in text("CITATION.cff")
    assert f"Phiên bản {program}, mô hình {model}" in text("README.md") and f"Version {program}, model {model}" in text("README.en.md")
    assert f'MODEL_VERSION = "{model}"' in text("scripts/06_export.py") and f"# Thẻ mô hình: Nghe Tổ {model}" in text("models/nghe_to/README.md")
    assert f"[{model}](models/nghe_to/README.md)" in text("NHAT_KY_CAI_TIEN.md") and f"phần mềm quanh nó: {program}" in text("NHAT_KY_CAI_TIEN.md")
    assert f"cho mô hình {model}" in text("docs/quan_ly_van_hanh.md")
