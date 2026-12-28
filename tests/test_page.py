"""The keeper's part of the page (web/static/field.js and its pieces), its offline copy and the files it stands on."""

from __future__ import annotations

import csv
import hashlib
import json
import re
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pytest

from beehive import keeper
from beehive.inference import monitor
from beehive.station import said

ROOT = Path(__file__).resolve().parents[1]
STATIC = ROOT / "web" / "static"
NODE = shutil.which("node")
sys.path.insert(0, str(ROOT / "web"))

import build_page  # noqa: E402

PAGE = (STATIC / "index.html").read_text(encoding="utf-8")
STYLE = "\n".join(p.read_text(encoding="utf-8") for p in sorted((STATIC / "css").glob("*.css")))
SECTIONS = {re.search(r'id="([\w-]+)"', x).group(1): x for x in re.split(r"(?=<section class=\"(?:sec|fd-hero)\b)", PAGE.split("</main>")[0])[1:]}
DATA = json.loads(re.search(r'<script type="application/json" id="hv-data">(.*?)</script>', PAGE, re.S).group(1))


def kept_files() -> list[str]:
    return json.loads(re.search(r"const FILES = (\[.*?\]);", (STATIC / "sw.js").read_text(encoding="utf-8"), re.S).group(1))


def test_everything_kept_for_no_network_is_really_there():
    for name in kept_files():
        path = STATIC / name.split("?")[0]
        assert path.exists(), name


def test_everything_the_page_opens_with_is_kept():
    """A phone without a signal must find each file the page asks for, under the very address the page uses."""
    kept = set(kept_files())
    asked = {u for u in re.findall(r'(?:src|href)="([^"#:]+\.(?:css|js|webp|png|svg|woff2|webmanifest)(?:\?v=\w+)?)"', PAGE)}
    asked |= {v for k, v in DATA["files"].items() if k != "hive"}
    asked |= {f"fonts/{n}" for n in re.findall(r"url\(\.\./fonts/([\w.-]+\.woff2)\)", STYLE)}
    asked |= {f"hive/{n}{DATA['files']['hive']}" for n in ("hive.glb", "bees.glb", "hands.glb", "hive.json", "wood.webp", "wood_n.webp", "end.webp", "comb.webp", "comb_n.webp", "wing.webp", "light.webp")}
    assert asked <= kept, sorted(asked - kept)


def test_the_installed_page_has_its_icons():
    m = json.loads((STATIC / "manifest.webmanifest").read_text(encoding="utf-8"))
    for icon in m["icons"]:
        data = (STATIC / icon["src"]).read_bytes()
        w, h = int.from_bytes(data[16:20], "big"), int.from_bytes(data[20:24], "big")
        assert f"{w}x{h}" == icon["sizes"]
    assert m["start_url"].startswith("./") and m["scope"] == "./"  # it also lives under a folder on GitHub Pages
    ids = set(re.findall(r'id="([\w-]+)"', PAGE))
    assert all(s["url"].split("#")[1] in ids for s in m["shortcuts"])


def test_links_inside_the_page_have_a_place_to_go():
    ids = set(re.findall(r'\bid="([\w-]+)"', PAGE))
    assert {a for a in re.findall(r'href="#([\w-]+)"', PAGE)} <= ids


def test_the_page_is_two_parts_and_every_address_opens_the_right_one():
    """A keeper never meets the technical part unless he asks for it; a link into it finds it on show."""
    part = {k: re.search(r'data-part="(\w+)"', x).group(1) for k, x in SECTIONS.items()}
    assert [k for k, v in part.items() if v == "keeper"] == ["noi-dung", "hom-nay", "mo-to", "dat-may", "so-to", "thong-bao", "do-cong"]
    assert [k for k, v in part.items() if v == "tech"] == ["ky-thuat", "ket-qua", "vi-sao", "soi", "gioi-han"]
    told = json.loads(re.search(r"dataset\.show = (\[.*?\])\.includes", PAGE).group(1))
    inside = {i for k, x in SECTIONS.items() if part[k] == "tech" for i in re.findall(r'\bid="([\w-]+)"', x)}
    assert set(told) == inside and {"vi-du", "nhat-ky", "tieu-chi", "muc-tieu"} <= inside   # the addresses of the older page still lead somewhere
    for name in re.findall(r'<a data-part="(\w+)" href="#([\w-]+)"', PAGE):
        assert part[name[1]] == name[0], name


def test_every_section_opens_with_its_goal_and_its_highlight():
    for name, x in SECTIONS.items():
        if name == "noi-dung":   # the first screen is the question itself
            continue
        text = re.search(r'<dl class="brief">(.*?)</dl>', x, re.S).group(1)
        assert re.findall(r"<dt>(.*?)</dt>", text) == ["Mục tiêu", "Điểm nhấn"], name
        for words in re.findall(r"<dd[^>]*>(.*?)</dd>", text, re.S):
            assert 10 < len(re.sub(r"<[^>]+>", "", words)) < 190, (name, words)


def test_no_style_is_left_over():
    """Every class in the stylesheets is one that the page or its scripts still write."""
    written = PAGE + "".join((STATIC / n).read_text(encoding="utf-8") for n in (*sorted(p.name for p in STATIC.glob("*.js")), "hive/hive3d.js"))
    names = set(re.findall(r"\.([a-z][\w-]*[a-z\d])(?![\w-]*\()", re.sub(r"/\*.*?\*/|url\([^)]*\)|\"[^\"]*\"", "", STYLE, flags=re.S)))
    built = set(re.findall(r"([\w-]+--)\$\{", written))   # names finished in the script: hv-key--${...}
    left = sorted(n for n in names if n not in written and not any(n.startswith(b) for b in built))
    assert not left


def day_of(sample: dict) -> dict:
    """The notebook's own verdict on a sample hive at the hour of its recording, by the shipped rule."""
    h = next(x for x in DATA["hives"] if x["id"] == sample["hive"])
    heard = [{"t": t, "score_raw": z, "mark": bool(m)} for t, z, m in zip(h["t"], h["hourly"], h["baseline"]) if m or t <= sample["time"]]
    return monitor(heard, DATA["rules"])


def test_a_lamp_goes_green_again_by_itself_after_a_new_queen():
    """Question 28 and the keeper's cards: how long the lamp stays lit once the colony has accepted its new queen."""
    rules, days = DATA["rules"], {}
    for h in json.loads((STATIC / "data" / "hives.json").read_text(encoding="utf-8"))["hives"]:
        series = {s["t"]: s for s in monitor([{"t": t, "score_raw": z, "mark": bool(m)} for t, z, m in zip(h["t"], h["hourly"], h["baseline"])], rules)["series"]}
        after = [t for t, st in zip(h["t"], h["status"]) if st == 3 and t in series]
        if after:
            began = datetime.fromisoformat(after[0])
            lit = [t for t in after if series[t]["level"] != "queenright" and series[t]["recordings"] >= rules["monitor_min_recordings"] and (datetime.fromisoformat(t) - began).days < 7]
            days[h["id"]] = (len(lit), (datetime.fromisoformat(lit[-1]) - began).days + 1 if lit else 0)
    assert days["S5"] == (0, 0) and days["S1"] == (9, 4) and days["S4"][1] == 5, days
    assert "ở S5 đèn xanh luôn; ở S1 đèn chỉ sáng lại 9 giờ trong bốn ngày đầu; ở S4 đèn còn sáng tới ngày thứ năm" in (ROOT / "docs" / "phan_bien.md").read_text(encoding="utf-8")


def test_the_page_and_the_station_close_a_list_with_the_same_words():
    assert f"l.push('{keeper.MAYBE}');" in (STATIC / "round.js").read_text(encoding="utf-8")


def test_the_example_yard_leaves_nothing_out_and_its_lamps_are_the_shipped_rules():
    """29 recordings, 29 hives: each wears the lamp its real hive had at that hour, right or wrong."""
    yard, samples, least = DATA["yard"], {s["id"]: s for s in DATA["samples"]}, DATA["rules"]["monitor_min_recordings"]
    assert sorted(y["id"] for y in yard["hives"]) == sorted(samples) and [y["n"] for y in yard["hives"]] == list(range(1, len(samples) + 1))
    for y in yard["hives"]:
        v = day_of(samples[y["id"]])
        lamp = {"queenright": "ok", "watch": "watch", "alarm": "alarm"}[v["status"]] if v["recordings"] >= least else "none"
        assert (y["st"], y["fact"]) == (lamp, samples[y["id"]]["notes"]["status"]), y
        if lamp in ("watch", "alarm"):
            assert y["score"] == pytest.approx(v["score"], abs=1e-3) and y["since"] == keeper.lit_for(v["series"], least), y
        squares = json.loads((STATIC / "data" / "samples" / f"{y['id']}.json").read_text(encoding="utf-8"))["analysis"]["why"]["squares"]
        assert max(row[2] for row in squares) == squares[y["at"] // 5][2], y   # the marked place is where the band behind the lamp spoke loudest
    red, green = ([y for y in yard["hives"] if y["st"] == st] for st in ("alarm", "ok"))
    right, missed = (sum(y["fact"] in (1, 2) for y in some) for some in (red, green))
    assert f"máy báo mở {len(red)} tổ thì {right} tổ có vấn đề thật, và để sót {missed} tổ." in PAGE
    assert f"trong {len(green)} tổ đèn xanh có {missed} tổ thật ra đang có vấn đề" in PAGE


def test_the_phone_on_the_page_says_what_the_station_sends():
    """Which hive in which zone, what is suspected, why, what to do: the drawn messages are the real ones."""
    rows = {y["n"]: y for y in DATA["yard"]["hives"]}
    cards = re.findall(r'<div class="fd-phone__card" data-st="(\w+)">.*?<b>(.*?)</b>.*?</p>(.*?)</div></div>', PAGE, re.S)
    assert [c[0] for c in cards] == ["alarm", "watch"]
    drawn = re.search(r'<p class="chain__msg"[^>]*>.*?<b>(.*?)</b></p>', PAGE).group(1)
    assert re.sub(r"</?em>", "", drawn) == cards[0][1]          # the strip of the whole system shows the same message
    for lamp, title, body in cards:
        y = rows[int(re.search(r"Tổ (\d+)", title).group(1))]
        why = keeper.reason(y["score"], y["since"], DATA["rules"]["monitor_threshold"])
        what, text = said(lamp, {"why": why, "hear": ""})
        assert title == f"{keeper.named('Tổ %d' % y['n'], DATA['yard']['zones'][y['zone']])}: {what}"
        assert re.findall(r"<p>(.*?)</p>", body) == text.split("\n")[:2]


def test_hours_saved_say_a_range_and_keep_the_monthly_round():
    out = build_page.labour(0.19, 0.49, hives=40, minutes=12, rounds=4)
    assert out["LAB_KEY"] == "Trại 40 tổ, mở 4 lượt mỗi tháng: đỡ khoảng 9,5 đến 17 giờ mỗi tháng."
    cards = 40 * 4 / 60   # a minute a hive before every round
    full, with_low, with_high = 32, 8 * (1 + 3 * 0.19) + cards, 8 * (1 + 3 * 0.49) + cards
    assert (round(2 * (full - with_high)) / 2, round(full - with_low)) == (9.5, 17)
    assert "12 đến 19 giờ" in build_page.labour(0.19, 0.49, card=0)["LAB_KEY"]   # a station that fetches the sound by itself
    assert "đỡ khoảng 0 giờ" in build_page.labour(0.19, 0.49, minutes=4, card=3)["LAB_KEY"]   # cards can cost all that was saved
    text = re.sub(r"<[^>]+>", " ", PAGE)
    assert "lượt mở cả trại mỗi tháng vẫn phải giữ" in text and "để sót" in text


def test_the_price_worth_paying_comes_from_those_hours():
    """Forty hives, twelve minutes, four rounds, a minute a card, 30,000 dong an hour, two years: the page, question 30 and the shops' prices agree."""
    out = build_page.labour(0.19, 0.49)
    a_year = [12 * (12 * 4 - 12 * (1 + 3 * f) - 4) / 60 for f in (0.49, 0.19)]   # hours saved at one hive
    assert [round(x, 1) for x in a_year] == [2.9, 5.0] and [round(x * 2 * 30, -1) for x in a_year] == [170, 300]
    assert out["PAY_SUM"] == "170.000 đến 300.000 đồng"
    rows = re.findall(r"<span>(.*?)</span><b>(.*?)</b>", out["PAY_BARS"])
    assert rows == [("Linh kiện để tự ráp, 307.000 đồng", "56 đến 98%"), ("Máy AudioMoth Dev mua sẵn, 2,3 triệu đồng", "7 đến 13%")]
    answer = (ROOT / "docs" / "phan_bien.md").read_text(encoding="utf-8").split("### 30. ")[1].split("### 31. ")[0]
    prices = json.loads(build_page.PRICES.read_text(encoding="utf-8"))
    shops = [part["url"] for r in prices["recorders"] for part in r["parts"]]
    for words in ("2,9 đến 5,0 giờ", out["PAY_SUM"], "307.000 đồng", "2,3 triệu đồng", "56 đến 98%", "7 đến 13%", out["PAY_DAY"], *shops):
        assert words in answer, words
    assert out["PAY_SUM"] in PAGE and "Đàn cứu được nhờ biết sớm cũng chưa tính" in PAGE
    assert out["PAY_BARS"] in PAGE and out["PAY_SHARE"] in PAGE      # the page counts with the same whole per cents that it names
    list_ = (ROOT / "docs" / "may_ghi_tu_rap.md").read_text(encoding="utf-8")
    parts = prices["recorders"][0]["parts"]
    assert sum(x["dong"] for x in parts) == 307_000 and "307.000 đồng một tổ" in list_
    for x in parts:
        assert f"[{x['dong'] // 1000}.000 đồng]({x['url']})" in list_, x["name"]


def test_a_shared_recorder_never_stands_without_its_wait():
    """Round 32: the cheap way is the slow one, so price, wait and losses without a message stand side by side, on the page and in question 30."""
    with (ROOT / "reports" / "tables" / "round32_shared_recorder.csv").open(encoding="utf-8", newline="") as f:
        rows = {int(r["served"]): r for r in csv.DictReader(f)}
    parts = json.loads(build_page.PRICES.read_text(encoding="utf-8"))["recorders"][0]["parts"]
    mic, all_ = next(x["dong"] for x in parts if x["name"] == "Micro INMP441"), sum(x["dong"] for x in parts)
    paid = ["56 đến 98%", *re.findall(r"</span><b>(.*?)</b>", build_page.labour(0.19, 0.49)["PAY_SHARE"])]
    answer = (ROOT / "docs" / "phan_bien.md").read_text(encoding="utf-8").split("### 30. ")[1].split("### 31. ")[0]
    assert [int(r["served"]) for r in rows.values() if r["kept"] == "True"] == [1, 2, 3, 4] and all(float(r["wait_h"]) <= 84 for r in rows.values())
    for (k, r), share in zip(rows.items(), paid):
        price = int((mic + (all_ - mic) / k) / 1000 + 0.5)
        assert f"{price}.000 đồng | {share} | {float(r['wait_h']):.0f} giờ | {float(r['untold']) * 100:.0f}% |" in answer, k
        if k > 1:
            days = f"{int(float(r['wait_h']) / 24 * 2 + 0.5) / 2:g}".replace(".", ",")
            row = PAGE.split(f"<span>Một hộp cho {k} tổ, {price}.000 đồng một tổ<small>")[1].split("</li>")[0]
            assert f"khoảng {days} ngày mới biết" in row and f"100 lần thì {float(r['untold']) * 100:.0f} lần không có tin" in row and f"<b>{share}</b>" in row
    list_ = (ROOT / "docs" / "may_ghi_tu_rap.md").read_text(encoding="utf-8")
    assert "111.000 đồng một tổ" in list_ and "3,5 ngày mới biết" in list_ and "29 trong 100 lần không có tin" in list_


@pytest.mark.skipif(NODE is None, reason="Node is not installed")
def test_the_sliders_count_like_the_page_was_built(tmp_path):
    """The same answer twice: written into the page by Python, and drawn again in the browser by labour.js."""
    shutil.copy(STATIC / "labour.js", tmp_path / "labour.mjs")
    low = 1 - json.loads((STATIC / "data" / "index.json").read_text(encoding="utf-8"))["model"]["measured"]["monitor"]["levels"]["watch"]["specificity"]
    high = build_page.flagged_at_new_farm()
    lo, hi = round(low * 100) / 100, round(high * 100) / 100  # the page hands whole per cents to the script
    cases = [(40, 12, 4, 1, 30), (5, 4, 2, 0, 15), (290, 25, 8, 0.5, 100), (120, 10, 3, 3, 45), (30, 4, 4, 3, 60), (60, 20, 1, 0, 30)]
    (tmp_path / "go.mjs").write_text(
        "globalThis.matchMedia = () => ({ matches: false });\n"
        "const { saved, worth } = await import('./labour.mjs');\n"
        "const h = (x) => (x >= 10 ? String(Math.round(x)).replace(/\\B(?=(\\d{3})+$)/g, '.') : String(Math.round(x * 2) / 2).replace('.', ','));\n"
        "const span = (a, b) => (h(a) === h(b) ? h(a) : `${h(a)} đến ${h(b)}`);\n"
        f"const [lo, hi] = [{lo}, {hi}];\n"
        f"const kits = {json.dumps(build_page.recorders(), ensure_ascii=False)}, share = {json.dumps(build_page.shared(), ensure_ascii=False)};\n"
        f"console.log(JSON.stringify({json.dumps(cases)}.map(([n, m, r, c, wage]) => {{ const some = (f) => (n * (m * (1 + (r - 1) * f) + c * r)) / 60, had = {{ n, r, full: (n * m * r) / 60, best: some(lo), worst: some(hi) }}; return [saved({{ ...had, c, h, span }}), worth({{ ...had, wage, kits, share, card: c * r }})]; }})));\n",
        encoding="utf-8")
    drawn = json.loads(subprocess.run([NODE, "go.mjs"], cwd=tmp_path, capture_output=True, text=True, encoding="utf-8", check=True).stdout)
    assert len(drawn) == len(cases)
    for (n, m, r, c, wage), (hours, money) in zip(cases, drawn):
        built = build_page.labour(lo, hi, hives=n, minutes=m, rounds=r, card=c, wage=wage)
        assert money["sum"] == built["PAY_SUM"], (n, m, r, c, wage)
        for html, ours in ((hours, built["LAB_OUT"]), (money["bars"], built["PAY_BARS"]), (money["share"], built["PAY_SHARE"])):
            widths = [[float(w) for w in re.findall(r"--w:([\d.]+)%", side)] for side in (html, ours)]
            assert widths[0] == pytest.approx(widths[1], abs=0.11), (n, m, r)  # the last digit of a bar may round either way
            assert re.sub(r"--w:[\d.]+%|\s+", " ", html) == re.sub(r"--w:[\d.]+%|\s+", " ", ours), (n, m, r)


@pytest.mark.skipif(NODE is None, reason="Node is not installed")
def test_a_phone_can_read_the_calendar_file(tmp_path):
    """RFC 5545: 75 bytes a line at most, commas escaped, an alarm inside; an appointment comes once, the daily round every day."""
    shutil.copy(STATIC / "alerts.js", tmp_path / "alerts.mjs")
    (tmp_path / "go.mjs").write_text(
        "globalThis.matchMedia = () => ({ matches: false });\n"
        "const { invite } = await import('./alerts.mjs');\n"
        "const at = [new Date(2026, 11, 26, 6, 30), new Date(2026, 11, 26, 6, 45)];\n"
        "const title = 'Mở Tổ 4: tìm ong chúa, trứng mới, mũ chúa', note = '22 giờ nay đàn kêu khác rõ so với lúc khỏe; mở xong, vào Nghe Tổ bấm điều bạn thấy để sổ đếm máy đúng hay sai.';\n"
        "console.log(JSON.stringify([invite({ title, note, at }), invite({ title, note, at, daily: true })]));\n",
        encoding="utf-8")
    once, daily = json.loads(subprocess.run([NODE, "go.mjs"], cwd=tmp_path, capture_output=True, text=True, encoding="utf-8", check=True).stdout)
    for text in (once, daily):
        assert text.endswith("END:VCALENDAR\r\n") and max(len(x.encode("utf-8")) for x in text.split("\r\n")) <= 75
        whole = text.replace("\r\n ", "").split("\r\n")
        assert "SUMMARY:Mở Tổ 4: tìm ong chúa\\, trứng mới\\, mũ chúa" in whole
        assert "DTSTART:20261226T063000" in whole and whole.index("BEGIN:VALARM") < whole.index("END:VEVENT")
    assert "RRULE" not in once and "RRULE:FREQ=DAILY" in daily


def test_the_readme_quotes_the_page_and_the_station():
    readme, station = (ROOT / "README.md").read_text(encoding="utf-8"), (ROOT / "docs" / "tram_o_trai.md").read_text(encoding="utf-8")
    least, most = re.search(r"đỡ khoảng ([\d,]+) đến ([\d,]+) giờ mỗi tháng", re.sub(r"<[^>]+>", " ", PAGE)).groups()
    assert f"4 lượt mỗi tháng là {40 * 12 * 4 // 60} giờ" in readme and f"**{least} đến {most} giờ mỗi tháng**" in readme
    replay = [[c.strip() for c in line.strip("| ").split("|")] for line in station.split("\n") if re.match(r"\| S\d \|", line)]  # tests/test_station.py runs it again
    reminders, wrong = sum(int(r[4]) for r in replay), sum(int(r[5]) for r in replay)
    slowest = max(int(re.match(r"(\d+) giờ", r[6]).group(1)) for r in replay)
    assert len(replay) == 4 and f"**{wrong} trong {reminders}** lời nhắc là nhầm" in readme and f"chậm nhất sau **{slowest} giờ**" in readme


def test_only_its_own_button_changes_the_ground():
    """<html> carries data-sun as well: a search for the bare attribute would make every press anywhere a switch."""
    code = (STATIC / "field.js").read_text(encoding="utf-8")
    assert "$('button[data-sun]')" in code and "$('[data-sun]')" not in code


def test_the_still_wears_the_lamp_of_the_moment():
    """Before the 3D model is there, or without it, the picture's lights follow the same state as the words beside it."""
    said = re.search(r'data-play-say data-st="(\w+)"', PAGE).group(1)
    assert re.search(r'data-hive3d data-lamp="(\w+)"', PAGE).group(1) == said
    assert all(re.search(rf'\[data-lamp="{k}"\] {{\s*--glow:', STYLE) for k in ("ok", "watch", "alarm")) and "box.dataset.lamp = r.state" in (STATIC / "hero.js").read_text(encoding="utf-8")


def test_the_page_says_when_a_reminder_can_not_come():
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", PAGE))
    assert "Khi trang này đang mở" in text and "cả khi đã đóng trang" in text


def test_words_a_keeper_reads_have_no_jargon():
    """Everything above the line speaks of hives, lamps and sounds; bands, scores and models come under it."""
    above = "".join(x for x in SECTIONS.values() if 'data-part="keeper"' in x.split(">", 1)[0])
    text = re.sub(r"<[^>]+>", " ", above).lower()
    for word in ("auroc", "mô hình học", "xác suất", "ngưỡng", "kiểm định", "đặc trưng", "p =", " hz", "tần số", "phổ âm", "điểm ngày", "vạch báo động", "mốc"):
        assert word not in text, word
    opened = "\n".join((STATIC / n).read_text(encoding="utf-8") for n in ("visit.js", "acts.js", "card.js", "book.js", "paper.js"))   # what is written into the page when a hive is opened or a memory card comes in
    for words in re.findall(r"'([^'\n]*[à-ỹ][^'\n]*)'|`([^`]*[à-ỹ][^`]*)`", opened):
        assert not re.search(r"\bhz\b|auroc|ngưỡng|điểm ngày|tần số", " ".join(words).lower()), words


def test_the_page_never_names_a_disease_as_heard():
    """The model knows queen trouble only: every sign of disease carries the words that the machine does not hear it, and a source."""
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", PAGE))
    assert "Máy chỉ nghe ra chuyện ong chúa . Bệnh ấu trùng và ve thì máy chưa nghe ra" in text
    code = (STATIC / "acts.js").read_text(encoding="utf-8")
    found = code[code.index("export const FINDINGS") : code.index("export const QUEEN_TROUBLE")]
    blocks = dict(re.findall(r"\n  (\w+): \{(.*?)\n  \},", found, re.S))
    assert list(blocks) == ["queen", "none", "cells", "laying", "brood", "mite", "dead", "empty"]
    for name, body in blocks.items():
        assert re.search(r"from: \[\w+", body), name
        assert ("Máy không nghe ra" in body) == (name in ("brood", "mite", "dead")), name
    assert not re.search(r"bệnh|ve ký sinh", " ".join(" ".join(w) for w in keeper.WORDS.values()).lower())


@pytest.fixture(scope="module")
def acts(tmp_path_factory) -> dict:
    """The movements and the sheets of web/static/acts.js, as the browser reads them."""
    if NODE is None:
        pytest.skip("Node is not installed")
    here = tmp_path_factory.mktemp("acts")
    shutil.copy(STATIC / "acts.js", here / "acts.mjs")
    (here / "go.mjs").write_text(
        "const a = await import('./acts.mjs');\n"
        "console.log(JSON.stringify({ moves: a.MOVES, findings: a.FINDINGS, stung: a.STUNG, known: [...a.QUEEN_TROUBLE, ...a.OTHER_TROUBLE], mites: [0, 8, 9, ''].map((n) => a.mitesPer100(n)), line: a.MITE_LINE }));\n",
        encoding="utf-8")
    return json.loads(subprocess.run([NODE, "go.mjs"], cwd=here, capture_output=True, text=True, encoding="utf-8", check=True).stdout)


def test_every_movement_is_shown_told_and_sourced(acts):
    """The same eight movements in the 3D scene, on the page, in the still pictures and in the guide on paper."""
    source = {n: (ROOT / "web" / "scene" / "src" / "hive" / f"{n}.js").read_text(encoding="utf-8") for n in ("opening", "hive")}
    guide = (ROOT / "docs" / "huong_dan_nguoi_nuoi.md").read_text(encoding="utf-8")
    assert [m["id"] for m in acts["moves"]] == re.findall(r"'(\w+)'", re.search(r"export const MOVES = \[(.*?)\]", source["opening"], re.S).group(1))
    places = source["hive"][source["hive"].index("anchors = {") :]
    for m in acts["moves"]:
        assert (STATIC / "hive" / f"move-{m['id']}.webp").is_file(), m["id"]
        assert all(m[k] and m[k] in guide for k in ("name", "act", "good", "bad")) and all(x in guide for x in m["how"]), m["id"]
        assert m["from"] and all(url.startswith("https://") and url in guide for _, url in m["from"]), m["id"]
        assert m["pins"] and all(re.search(rf"\n\s+{k}: \[", places) for k in m["pins"]), m["id"]


def test_what_to_do_when_stung_is_the_same_everywhere(acts):
    """Whoever is taught to open a hive is told first when to call an ambulance: beside every movement, on the wall, in the guide; with its sources."""
    guide, stung = (ROOT / "docs" / "huong_dan_nguoi_nuoi.md").read_text(encoding="utf-8"), acts["stung"]
    assert stung["call"] in guide and all(f"| {when} | {what} |" in guide for when, what in stung["steps"])
    assert all("115" in said for said in (stung["call"], stung["signs"], stung["sheet"][0]))
    assert all(url.startswith("https://doi.org/") and url in guide for _, url in stung["from"])


def test_the_way_the_microphone_goes_in_is_the_same_on_the_page_and_on_paper():
    """Five movements with a picture each; what they rest on, and that nobody has tried them yet, is said in both places."""
    guide = (ROOT / "docs" / "huong_dan_nguoi_nuoi.md").read_text(encoding="utf-8")
    plain = {name: re.sub(r"\s+", " ", re.sub(r"<[^>]+>|\]\([^)]*\)|[\[*]", "", text)) for name, text in (("page", PAGE), ("guide", guide.replace("<br>", " ")))}
    part = PAGE[PAGE.index('class="fd-fit"') :]
    steps = re.findall(r'<li><img src="hive/(fit-\d)\.webp[^>]*alt="([^"]+)"><div><h4>(.*?)</h4><p>(.*?)</p>', part[: part.index("</section>")])
    assert [s[0] for s in steps] == [f"fit-{n}" for n in range(1, 6)]
    for name, alt, title, words in steps:
        words = re.sub(r"<[^>]+>", "", words)
        assert (STATIC / "hive" / f"{name}.webp").is_file() and alt in guide and f"{title} {words}" in plain["guide"], name
    for words in ("chưa làm thử trên tổ thật", "Trời lạnh hay đàn yếu thì để dịp khác", "hãy ghi tiếng lúc khỏe", "bánh tổ dính liền vách"):
        assert words in plain["page"] and words in plain["guide"], words


def test_every_finding_says_what_to_do_and_when_to_look_again(acts):
    """A sheet has steps in order, a day to come back, and for each answer of that day the sheet that follows."""
    guide, found = (ROOT / "docs" / "huong_dan_nguoi_nuoi.md").read_text(encoding="utf-8"), acts["findings"]
    assert sorted(found) == sorted(["queen", "empty", *acts["known"]])
    vi, en = {8: ("tám", "eight"), 9: ("chín", "nine"), 10: ("mười", "ten")}[len(found)]   # how many there are, wherever it is said
    said = {path: (ROOT / path).read_text(encoding="utf-8").lower() for path in ("README.md", "docs/quan_ly_van_hanh.md", "README.en.md")}
    assert f"{vi} phiếu việc" in said["README.md"] and f"{vi} phiếu việc" in said["docs/quan_ly_van_hanh.md"] and f"{en} cards" in said["README.en.md"]
    pictures = list((STATIC / "hive").glob("find-*.webp"))
    assert len(pictures) == len(found) and sum(p.stat().st_size for p in pictures) < 160_000   # they come over a weak line, eight at once
    for name, f in found.items():
        assert f["sure"] in guide and all(url in guide for _, url in f["from"]), name
        assert f["now"].endswith(".") and f"| {f['now']} |" in guide, name   # the one line for the sheet on the wall
        assert (STATIC / "hive" / f"find-{name}.webp").is_file() and f"hive/find-{name}.webp" in guide, name   # known by its look, before a word is read
        for picture, words, name in [x["pic"] for x in (f, *f["ways"]) if x.get("pic")]:
            assert name[0].isupper() and not name.endswith(".") and len(name) < 45, name     # said over the scene when the picture is pressed
            assert (STATIC / "hive" / f"{picture}.webp").is_file() and f'hive/{picture}.webp" width="420" alt="{words}"' in guide, picture   # hands at the one step that words leave in doubt
        for w in f["ways"]:
            again = w["again"]
            assert len(f["ways"]) == 1 or (w["name"] and w["when"]), name
            assert w["steps"] and all(step in guide for step in w["steps"]) and w.get("not", "Không").startswith("Không"), name
            assert again["days"] >= 1 and again["ask"].endswith("?") and again["ask"] in guide, name
            assert len(again["then"]) >= 2 and all(to in found and do in guide for _, do, to in again["then"]), name
    assert acts["line"] == 3 and acts["mites"] == [0, pytest.approx(8 / 3), 3, 0]   # of some three hundred bees; three in a hundred is where the guides treat


def test_a_code_on_a_label_is_drawn_as_the_standard_says(tmp_path):
    """Square by square the codes of another encoder (python-qrcode 8.3.1: bytes, level M, the smallest size, its own choice of mask)."""
    if NODE is None:
        pytest.skip("Node is not installed")
    site = f"{build_page.SITE}?to=khua/to12#mo-to"
    codes = {"http://192.168.1.20:8000/?to=khua/to12#mo-to": (33, "0af8fa792fafd42140026c9c"), site: (41, "0833f7475729305ca59a7848"),
             "Tổ số 12, khu A, đàn ong nội": (29, "4f3a6c3c6836fa9000b0745f"), f"{site}&{site[:58]}": (49, "048bf34935c31a622ab33eaa"),
             f"{site}&{site}&{site[:20]}": (57, "e4b512f95375e5e80dd32a1a")}
    shutil.copy(STATIC / "qr.js", tmp_path / "qr.mjs")
    (tmp_path / "go.mjs").write_text(
        f"const {{ qr }} = await import('./qr.mjs');\nconsole.log(JSON.stringify({json.dumps(list(codes))}.map((t) => qr(t).map((r) => r.join('')))));\n", encoding="utf-8")
    drawn = json.loads(subprocess.run([NODE, "go.mjs"], cwd=tmp_path, capture_output=True, text=True, encoding="utf-8", check=True).stdout)
    assert [(len(m), hashlib.sha256("\n".join(m).encode()).hexdigest()[:24]) for m in drawn] == list(codes.values())


def test_the_3d_hive_owns_up_to_being_a_drawing():
    text = re.sub(r"\s+", " ", re.sub(r"<[^>]+>", " ", PAGE))
    assert "Thùng, ong và máy ghi là hình minh họa" in text and "Máy trong hình là minh họa" in text and "mới có bản vẽ và chương trình, chưa ráp chiếc nào thật" in text


def test_the_scene_can_be_rebuilt_from_the_repo():
    scene = ROOT / "web" / "scene"
    for name in ("build.py", "README.md", "package.json", "model/hive.py", "model/bee.py", "model/textures.py", "model/export.py", "src/index.js"):
        assert (scene / name).is_file(), name
    code = (STATIC / "hive" / "hive3d.js").read_text(encoding="utf-8")
    assert "Three.js Authors" in code and "SPDX-License-Identifier: MIT" in code
    assert (STATIC / "hive" / "hive.glb").read_bytes()[:4] == b"glTF"
