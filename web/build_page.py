"""Fill the page template with the numbers this repo measured, and write web/static/index.html.

    python web/build_page.py

Reads web/static/data/index.json, hives.json, new_farm.json and the sample analyses in
web/static/data/samples/ (all written by scripts/07_web_data.py), four tables of reports/tables/,
the prices of web/page/prices.json (with the shop and the day each was read), and counts the trials
and the rules in the two logs under reports/. Nothing on the page is typed by hand: every number, every
chart and every drawn window in the template is a token filled from those files, so rerunning the
pipeline and this script keeps the page honest. A token the script does not fill stops the build.

    python web/build_page.py --check      say whether the committed page is the one this would write
"""

from __future__ import annotations

import base64
import csv
import hashlib
import html
import json
import re
import sys
from datetime import datetime, timedelta
from functools import lru_cache
from math import floor, fsum
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from beehive.hush import RULE as HUSH  # noqa: E402
from beehive.keeper import FAR, FOUND, REST, WORDS, WORKS, named, reason  # noqa: E402  the same words as the station's messages
from beehive.misleads import LIMIT, ranked  # noqa: E402

TEMPLATE = ROOT / "web" / "page" / "index.template.html"
PRICES = TEMPLATE.parent / "prices.json"
STATIC = ROOT / "web" / "static"
DATA = STATIC / "data"
OUT = STATIC / "index.html"

REPO = "https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification"
SITE = "https://giakhanh22102004abcd-cmyk.github.io/beehive-audio-classification/"  # where .github/workflows/pages.yml puts it

HERO_HIVE = "S4"  # the real hive that drives the lamp of the first screen
LEVEL = {0: ("ok", "Xanh: chưa cần mở"), 1: ("watch", "Vàng: ghi âm thêm"), 2: ("alarm", "Đỏ: mở ra xem")}  # as web/static/keeper.js words them
# tokens that are markup, not text
RAW = {"PHONE_B", "PHONE_B2", "TWO_TONGUES", "WHY_LADDER", "WHY_BANDS", "WHY_SPLIT", "AHEAD", "GOALS", "PC_METER", "DOT_AXIS", "LIMIT_DAY", "LIMIT_MARK", "RESULTS", "RESULTS_AXIS", "LAB_OUT", "PAY_SUM", "PAY_BARS", "PAY_SHARE", "DAY_LINE", "DATA", "TECH_IDS", "MISLEADS", "DOUBT", "WORKS"}
STYLES = {"BASE_CSS": "css/base.css", "APP_CSS": "css/app.css", "FIELD_CSS": "css/field.css"}
SCRIPTS = {"nav": "nav.js", "app": "app.js", "book": "book.js", "sound": "sound.js", "vorbis": "vorbis.wasm", "field": "field.js", "card": "card.js", "trial": "trial.js", "reason": "why.js", "visit": "visit.js", "acts": "acts.js", "paper": "paper.js", "qr": "qr.js", "quiz": "quiz.js", "engine": "engine.js", "worker": "engine-worker.js", "model": "model/nghe-to.bin", "why": "data/why.json"}
PIECES = {"keeper": "keeper.js", "lazy3d": "lazy3d.js", "alerts": "alerts.js", "hero": "hero.js", "notebook": "notebook.js", "rows": "rows.js", "round": "round.js",
          "today": "today.js", "loud": "loud.js", "labour": "labour.js", "station": "from-station.js"}   # of the keeper's part, put up by field.js
PARTS = {"analyst": "analyst.js", "chart": "chart.js", "analysis": "analysis.js", "shelf": "shelf.js"}   # of the notebook and the technical part, put up by app.js
SCRIPTS |= PIECES | PARTS
AHEAD = ("engine", "reason", "book", "sound", *PARTS, "field", *PIECES, "visit", "acts", "card")   # what the page needs as soon as it stands: asked for at once, not one after the other
VERSIONED = (*STYLES.values(), *SCRIPTS.values())  # asked for with ?v=, so a new page never runs old code
# what a phone keeps for the yard without a network: the page, the engine and its model, the hive, the letters. Of the sounds only the three
# that a keeper holds a test recording against, for that is done beside the hive.
OFFLINE = (*VERSIONED, "favicon.svg", "manifest.webmanifest", "icons/*.png", "hive/*", "img/*", "fonts/*.woff2", "samples/cho/*")


def vn(x: float, digits: int = 2) -> str:
    """A number the Vietnamese way: a comma for the decimals, a real minus sign."""
    return f"{round(x, digits) + 0.0:.{digits}f}".replace(".", ",").replace("-", "−")  # + 0.0: never "−0,00"


def per100(x: float) -> str:
    """A share or an AUROC as 'so many in 100'."""
    return str(round(x * 100))


def thousands(n: int) -> str:
    return f"{n:,}".replace(",", ".")


def when(iso: str) -> str:
    t = datetime.fromisoformat(iso)
    return f"{t.day:02d}/{t.month:02d} {t.hour:02d}:{t.minute:02d}"


def hero(hive: dict) -> dict:
    """What the first screen says before any script runs: one real hive, a day after its queen was taken out."""
    t = [datetime.fromisoformat(x) for x in hive["t"]]
    removed = datetime.fromisoformat(next(e["t"] for e in hive["events"] if e["kind"] == "queen_removed"))
    in_alarm = [i for i, lv in enumerate(hive["level"]) if lv == 2]
    at = min(in_alarm, key=lambda i: abs((t[i] - (removed + timedelta(hours=24))).total_seconds()))
    key, label = LEVEL[hive["level"][at]]
    return {
        "HERO_HIVE": hive["id"],
        "HERO_WHEN": when(hive["t"][at]),
        "HERO_ST": key,
        "HERO_ST_VI": label,
        "HERO_AFTER": str(round((t[at] - removed).total_seconds() / 3600)),
    }


def hours(x: float) -> str:
    """Hours as the page rounds them: whole from ten up, halves below."""
    return thousands(round(x)) if x >= 10 else f"{round(x * 2) / 2:g}".replace(".", ",")


PAY_YEARS = 2   # within how long the hours saved should have paid for a recorder: a choice of this project


def recorders() -> list[tuple[str, float]]:
    """What one hive's recorder costs, in words and in thousands of dong: web/page/prices.json, as read in the shops."""
    p = json.loads(PRICES.read_text(encoding="utf-8"))
    sums = [(r["name"], round(sum(x["dong"] if "dong" in x else x["dollar"] * p["dollar"]["dong"] for x in r["parts"]) / 1000)) for r in p["recorders"]]
    return [(f"{name}, {k}.000 đồng" if k < 1000 else f"{name}, {dong(k)}", k) for name, k in sums]


MOVE = 1   # minute to unplug a recorder at one hive and plug it in at the next


def shared() -> list[tuple[str, str, int, int]]:
    """One self-made box that goes round k hives, a day at each, while every microphone stays where it is: its price a hive, and right
    beside it how late the keeper then learns of a loss and how often not at all (round 32), for the cheap one is the slow one."""
    parts = json.loads(PRICES.read_text(encoding="utf-8"))["recorders"][0]["parts"]
    mic = sum(x["dong"] for x in parts if x["name"].startswith("Micro")) / 1000
    box = sum(x["dong"] for x in parts) / 1000 - mic
    with (ROOT / "reports" / "tables" / "round32_shared_recorder.csv").open(encoding="utf-8", newline="") as f:
        rows = {int(r["served"]): r for r in csv.DictReader(f) if r["kept"] == "True"}
    out = []
    for k, r in rows.items():
        price, days = floor(mic + box / k + 0.5), f"{floor(float(r['wait_h']) / 24 * 2 + 0.5) / 2:g}".replace(".", ",")
        out.append((f"Một hộp cho {k} tổ, {price}.000 đồng một tổ", f"Mất chúa, khoảng {days} ngày mới biết. 100 lần thì {round(float(r['untold']) * 100)} lần không có tin.", price, k))
    return out[1:]   # a box that stays at its hive is the first of recorders()


def dong(low: float, high: float | None = None) -> str:
    """Money given in thousands of dong, as the page rounds it: to ten thousand below a million, then to a hundred thousand."""
    def one(k: float) -> tuple[str, str]:
        if k < 995:
            return (f"{floor(k / 10 + 0.5) * 10}.000" if k >= 5 else "0"), "đồng"
        return f"{floor(k / 100 + 0.5) / 10:g}".replace(".", ","), "triệu đồng"

    (a, unit), (b, last) = one(low), one(low if high is None else high)
    return f"{b} {last}" if (a, unit) == (b, last) else f"{a} đến {b} {last}" if unit == last else f"{a} {unit} đến {b} {last}"


def labour(low: float, high: float, hives: int = 40, minutes: int = 12, rounds: int = 4, card: float = 1, wage: float = 30) -> dict:
    """The hours a month at the values the page opens with. One round a month still opens every hive; the other
    rounds open only the hives that were flagged. ``low`` and ``high``: how often a calm hive is flagged for
    nothing, at the four hives and at the new farm. ``card``: minutes a hive to fetch its memory card before every
    round, 0 with a station. ``wage``: thousands of dong an hour, which turns the hours into the price of a recorder
    they can pay for. web/static/labour.js counts the same way as the sliders move."""
    full = hives * minutes * rounds / 60
    best, worst = (hives * (minutes * (1 + (rounds - 1) * f) + card * rounds) / 60 for f in (low, high))

    def span(a: float, b: float) -> str:
        return hours(a) if hours(a) == hours(b) else f"{hours(a)} đến {hours(b)}"

    left = span(max(0, full - worst), max(0, full - best))
    out = (
        f'<p class="fd-save"><b>{left} giờ</b><span>đỡ được mỗi tháng cho trại {hives} tổ</span></p><ul class="fd-bars">'
        f'<li><p><span>Mở cả trại mọi lượt</span><b>{hours(full)} giờ</b></p><div class="fd-bar"><i style="--w:100%"></i></div></li>'
        f'<li><p><span>Một lượt cả trại, còn lại mở theo lời nhắc{", cộng công lấy thẻ" if card else ""}</span><b>{span(best, worst)} giờ</b></p>'
        f'<div class="fd-bar fd-bar--with"><u style="--w:{min(100, worst / full * 100):.1f}%"></u><i style="--w:{min(100, best / full * 100):.1f}%"></i></div></li></ul>'
    )
    worth = [max(0, full - x) / hives * 12 * PAY_YEARS * wage for x in (worst, best)]   # what those hours are worth at one hive after that time

    def bar(name: str, price: float, has: list[float]) -> str:
        a, b = (min(100, floor(x / price * 100 + 0.5)) for x in has)
        paid = "trả hết" if a == 100 else f"{b}%" if a == b else f"{a} đến {b}%"
        return (f'<li><p><span>{name}</span><b>{paid}</b></p><div class="fd-bar fd-bar--with">'
                f'<u style="--w:{min(100, has[1] / price * 100):.1f}%"></u><i style="--w:{min(100, has[0] / price * 100):.1f}%"></i></div></li>')

    bars = "".join(bar(name, price, worth) for name, price in recorders())
    # a box that goes round is moved every day, and with it its card: that walk takes the place of the walk for the cards
    walked = [[max(0, (full - x) / hives * 60 + card * rounds - 30 / k * MOVE) / 60 * 12 * PAY_YEARS * wage for x in (worst, best)] for *_, k in shared()]
    share = "".join(bar(f"{name}<small>{late}</small>", price, has) for (name, late, price, _), has in zip(shared(), walked))
    pay = {"PAY_SUM": dong(*worth), "PAY_BARS": bars, "PAY_KITS": json.dumps(recorders(), ensure_ascii=False), "PAY_WAGE": f"{wage:g}", "PAY_WAGE_OUT": dong(wage),
           "PAY_SHARE": share, "PAY_SHARE_KITS": json.dumps(shared(), ensure_ascii=False),
           "PAY_DAY": datetime.fromisoformat(json.loads(PRICES.read_text(encoding="utf-8"))["read"]).strftime("%d/%m/%Y")}
    return {**pay, "LAB_KEY": f"Trại {hives} tổ, mở {rounds} lượt mỗi tháng: đỡ khoảng {left} giờ mỗi tháng.", "LAB_OUT": out, "LAB_LO": str(round(low * 100)), "LAB_HI": str(round(high * 100))}


ZONES = ("Khu A", "Khu B", "Khu C")


def yard(samples: list[dict], hives: list[dict], rules: dict) -> list[dict]:
    """The example yard: every sample recording stands for one hive, with the lamp its real hive showed at that very hour
    (the notebook's rule: the mean of the last 24 hours against the hive's mark). None is left out, right or wrong; the
    order, the numbers and the zones are only an arrangement, fixed by a hash of the recording's name."""
    by = {h["id"]: h for h in hives}
    order = sorted(samples, key=lambda s: hashlib.sha1(s["id"].encode()).hexdigest())
    each, out = -(-len(order) // len(ZONES)), []
    for i, s in enumerate(order):
        h, now = by[s["hive"]], datetime.fromisoformat(s["time"])
        t = [datetime.fromisoformat(x) for x in h["t"]]
        mark = [v for v, m in zip(h["hourly"], h["baseline"]) if m]

        def lamp(at: datetime) -> tuple[str, float | None]:
            later = [(x, v) for x, v, m in zip(t, h["hourly"], h["baseline"]) if not m and x <= at]
            day = [v for x, v in later if x > later[-1][0] - timedelta(hours=rules["monitor_hours"])] if later else []
            if len(day) < rules["monitor_min_recordings"]:
                return "none", None
            z = fsum(day) / len(day) - fsum(mark) / len(mark)   # fsum: the same last digit in every version of Python
            return "alarm" if z >= rules["monitor_threshold"] else "watch" if z >= rules["monitor_watch"] else "ok", z

        state, score = lamp(now)
        one = {"id": s["id"], "n": i + 1, "zone": i // each, "st": state, "fact": s["notes"]["status"]}
        if state in ("alarm", "watch") and score is not None:
            began = now
            for x in reversed([x for x, m in zip(t, h["baseline"]) if not m and x <= now]):
                if lamp(x)[0] not in ("alarm", "watch"):
                    break
                began = x
            one.update(score=round(score, 4), since=round((now - began).total_seconds() / 3600))
        squares = json.loads((DATA / "samples" / f"{s['id']}.json").read_text(encoding="utf-8"))["analysis"]["why"]["squares"]
        lead = 2   # 300-600 Hz, the band the lamp rests on (reasons() stops the build if that changes)
        one["at"] = round(max(range(len(squares)), key=lambda w: squares[w][lead]) * s["duration_s"] / len(squares))
        out.append(one)
    return out


def yard_words(rows: list[dict], rules: dict) -> dict:
    """What the page says of the example yard, and the two reminders on the drawn phone."""
    red, green = [r for r in rows if r["st"] == "alarm"], [r for r in rows if r["st"] == "ok"]
    right, missed = (sum(r["fact"] in (1, 2) for r in group) for group in (red, green))
    first, second = max(red, key=lambda r: r["score"]), max((r for r in rows if r["st"] == "watch"), key=lambda r: r["score"])

    def card(r: dict) -> tuple[str, str]:
        what, do = WORDS[r["st"]]
        return (f"{named('Tổ ' + str(r['n']), ZONES[r['zone']])}: {what}",
                f"<p>Vì sao: {reason(r['score'], r['since'], rules['monitor_threshold'])}</p><p>Làm gì: {do[0].lower() + do[1:]}</p>")

    (t, b), (t2, b2) = card(first), card(second)
    return {"YARD_N": str(len(rows)), "YARD_OK": str(len(green)), "YARD_MISS": str(missed),
            "BOARD_KEY": f"Ở trại ví dụ này, máy báo mở {len(red)} tổ thì {right} tổ có vấn đề thật, và để sót {missed} tổ.",
            "PHONE_T": t, "PHONE_WHO": t.split(": ")[0], "PHONE_WHAT": t.split(": ")[1], "PHONE_B": b, "PHONE_T2": t2, "PHONE_B2": b2}


def quiz_words(rows: list[dict], samples: list[dict]) -> dict:
    """Over all the moments that the listening game can bring up (``moments`` in web/static/quiz.js): how often the machine is right after
    one minute, and with the lamp of the whole day."""
    by, play = {s["id"]: s for s in samples}, []
    for r in rows:
        s = by[r["id"]]
        if r["st"] != "none" and any(w["hive"] == s["hive"] and w["notes"]["status"] == 0 and w["id"] != s["id"] for w in samples):
            bad = r["fact"] in (1, 2)
            play.append((s["alarm"] == bad, (r["st"] != "ok") == bad))
    return {"QUIZ_N": str(len(play)), "QUIZ_MINUTE": str(sum(a for a, _ in play)), "QUIZ_DAY": str(sum(b for _, b in play))}


def flagged_at_new_farm() -> float:
    """At the new farm, the share of recordings on queenright days whose daily score stood at or above the watch line."""
    with (ROOT / "reports" / "tables" / "round15_urban_days.csv").open(encoding="utf-8", newline="") as f:
        days = [r for r in csv.DictReader(f) if r["label"] == "QR" and r["hive"] in ("HIVE-3690", "HIVE-3693")]
    n = [int(r["recordings"]) for r in days]
    return fsum(k * float(r["watch_share"]) for k, r in zip(n, days)) / sum(n)


def hive_tag() -> str:
    """One version for all the files of the 3D hive, so that a page never mixes an old model with new code."""
    sums = hashlib.sha1()
    for p in sorted((STATIC / "hive").glob("*")):
        sums.update(p.name.encode() + p.read_bytes())
    return f"?v={sums.hexdigest()[:10]}"


def offline_worker() -> str:
    """web/static/sw.js: the files a phone keeps so that the page opens without a network, and a name that changes with them."""
    keep = [p for g in OFFLINE for p in sorted(STATIC.glob(g)) if p.is_file() and p.suffix != ".txt"]
    sums = hashlib.sha1()
    for p in keep:
        sums.update(p.relative_to(STATIC).as_posix().encode() + p.read_bytes())
    sums.update((OUT.parent.parent / "page" / "index.template.html").read_bytes())
    own = {p: version(STATIC / p) for p in VERSIONED}
    names = ["./", *(own.get(n) or (n + hive_tag() if n.startswith("hive/") else n) for n in (p.relative_to(STATIC).as_posix() for p in keep))]
    text = (TEMPLATE.parent / "sw.template.js").read_text(encoding="utf-8")
    return text.replace("@@NAME@@", sums.hexdigest()[:12]).replace("@@FILES@@", json.dumps(names, ensure_ascii=False))


def meter(rules: dict, lo: float = -0.2, hi: float = 0.5) -> str:
    """The daily score's scale with the notebook's two lines."""
    def at(v: float) -> str:
        return f"{(v - lo) / (hi - lo) * 100:.1f}%"

    w, a = rules["monitor_watch"], rules["monitor_threshold"]
    return (
        f'<div class="hv-zones" style="--w:{at(w)};--a:{at(a)}"></div>'
        f'<div class="hv-ticks" data-n="2"><span style="left:{at(w)}">theo dõi {vn(w)}</span><span style="left:{at(a)}">báo động {vn(a)}</span></div>'
    )


def dot_rows(rows: list[tuple[str, float]], marked: str | None = None) -> str:
    """Rows of a dot plot: how many times in 100 the ranking came out right, on a scale from 50
    (a guess) to 100. ``marked`` names the row that is the notebook's own rule."""
    return "".join(
        f'<li{" data-rule" if label == marked else ""}><span>{html.escape(label)}</span>'
        f'<i style="--v:{(auroc * 100 - 50) / 50 * 100:.1f}%"></i><b>{per100(auroc)}</b></li>'
        for label, auroc in rows
    )


SCALE = (40, 100)  # the results' scale, in rankings right out of 100; 50 is a guess


def believed(ci_low: float, p_shift: float | None) -> str:
    """How far a trial can be believed, by the report figure's rule: ``yes`` when the 95 % interval lies above
    a guess and the score also follows the queen's real dates better than shifted ones (p <= 0.10, set in
    round14_claims.py before it was run), ``part`` when only one of the two holds, ``no`` when neither does."""
    return ("no", "part", "yes")[int(ci_low > 0.5) + int(p_shift is not None and p_shift <= 0.10)]


def question(n: int) -> str:
    """The address of one question of docs/phan_bien.md, by the anchor that GitHub gives its heading."""
    title = re.search(rf"^### ({n}\. .+)$", (ROOT / "docs" / "phan_bien.md").read_text(encoding="utf-8"), re.M)
    if not title:
        raise SystemExit(f"docs/phan_bien.md has no question {n}")
    return f"{REPO}/blob/main/docs/phan_bien.md#" + re.sub(r"[^\w\- ]", "", title[1].lower()).replace(" ", "-")


def misleads() -> dict:
    """What puts the lamp wrong, twice from the same trials: with the numbers for the technical part, and in a keeper's words, the
    worst first, for the yard."""
    trials, full = ranked(), 0.90
    rows = "".join(
        f'<tr{" data-ok" if s <= LIMIT else ""}><th scope="row">{t.what}</th><td><span class="wr__bar" style="--w:{100 * s / full:.1f}%"><i></i><span>{per100(s)}</span></span></td>'
        f'<td>{t.do} <a href="{question(t.question)}">câu {t.question}</a></td></tr>' for t, s in trials)
    wrong = "".join(f"<li><b>{t.keeper}</b><span>{t.do}</span></li>" for t, _ in reversed(trials) if t.keeper)
    engine = {n: float(table("round34_verdict.csv", rule=f"{n} engine, six hours{how}")["found"]) for n, how in (("N1", ""), ("N2", ", 10 dB softer"))}
    return {"ENGINE_NEAR": per100(engine["N1"]), "ENGINE_FAR": per100(engine["N2"]), "MISLEADS": rows, "DOUBT": wrong, "MISLEADS_LIMIT": per100(LIMIT), "ENGINE_MARK": per100(dict((t.what, s) for t, s in trials)["Ghi tiếng lúc khỏe khi máy nổ đang chạy"]), "MISLEADS_AT": f"{100 * LIMIT / full:.2f}%"}


def allowed(page: str) -> str:
    """What the browser may do for this page (Content-Security-Policy): everything comes from the page's own address, and nothing goes to another.
    ``wasm-unsafe-eval`` lets the unpacker of the 3D model and the reader of OGG files start; ``blob:`` is what the page itself made: sounds, pictures of
    the model. Bars in the page carry their length in a style of their own. The one script inside the page is named by its hash."""
    inside = re.findall(r"<script>(.*?)</script>", page, re.S)
    hashes = " ".join(f"'sha256-{base64.b64encode(hashlib.sha256(x.encode('utf-8')).digest()).decode()}'" for x in inside)
    rules = {"default-src": "'self'", "script-src": f"'self' 'wasm-unsafe-eval' {hashes}", "style-src": "'self' 'unsafe-inline'", "img-src": "'self' data: blob:",
             "media-src": "'self' blob:", "connect-src": "'self' blob:", "object-src": "'none'", "base-uri": "'none'", "form-action": "'none'"}
    return "; ".join(f"{k} {v}" for k, v in rules.items())


def goals(rows: list[tuple[str, str, str]]) -> tuple[str, str]:
    """The project's goals, each with what was measured and how far it got; then the count in words."""
    words = {"yes": "Đạt", "part": "Một phần", "no": "Chưa đạt"}
    items = "".join(f'<tr data-done="{done}"><th scope="row">{html.escape(name)}</th><td>{html.escape(found)}</td><td><b>{words[done]}</b></td></tr>'
                    for done, name, found in rows)
    number = ("Không", "Một", "Hai", "Ba", "Bốn", "Năm", "Sáu", "Bảy")
    count = {k: sum(done == k for done, _, _ in rows) for k in words}
    return items, f"{number[count['yes']]} việc đã đạt, {number[count['part']].lower()} việc đạt một phần, {number[count['no']].lower()} việc chưa đạt"


def day_line(hive: dict, rules: dict) -> str:
    """The real days of one hive as a small picture: its 24-hour score, the two lines, the hour the queen was taken out."""
    taken = datetime.fromisoformat(next(e["t"] for e in hive["events"] if e["kind"] == "queen_removed"))
    day = [((datetime.fromisoformat(t) - taken).total_seconds() / 3600, v) for t, v in list(zip(hive["t"], hive["score"]))[hive["baseline_hours"]:]]
    day = [(h, v) for h, v in day if h <= 40]
    left, lo, hi, w, h = day[0][0], -0.12, 0.48, 240, 180
    x = lambda t: (t - left) / (40 - left) * w  # noqa: E731
    y = lambda v: h - (v - lo) / (hi - lo) * h  # noqa: E731
    watch, alarm = y(rules["monitor_watch"]), y(rules["monitor_threshold"])
    line = "L".join(f"{x(t):.1f} {y(v):.1f}" for t, v in day)
    return (f'<svg viewBox="0 0 {w} {h}" role="img" aria-label="Điểm ngày của tổ {hive["id"]} đi qua vạch vàng rồi vạch đỏ sau khi bắt chúa ra">'
            f'<path class="red" d="M0 0H{w}V{alarm:.1f}H0z"/><path class="amber" d="M0 {alarm:.1f}H{w}V{watch:.1f}H0z"/>'
            f'<path class="cut" d="M{x(0):.1f} 0V{h}"/><path class="day" d="M{line}"/>'
            f'<text x="{x(0) + 7:.1f}" y="{h - 12}">bắt chúa ra</text></svg>')


def results(trials: list[tuple[str, str, float, float, float, float | None]]) -> tuple[str, str]:
    """The four trials on one scale, each read as far as its two tests allow."""
    def at(v: float) -> str:
        return f"{(v - SCALE[0]) / (SCALE[1] - SCALE[0]) * 100:.1f}%"

    rows = []
    for name, how, auroc, lo, hi, p_shift in trials:
        clear = believed(lo, p_shift)
        read = {"yes": "Nhận ra được", "part": "Chưa chắc", "no": "Chưa hơn đoán mò"}[clear]
        rows.append(
            f'<li data-clear="{clear}"><p class="hv-res__n">{per100(auroc)}</p>'
            f'<div class="hv-res__what"><h3>{html.escape(name)}</h3><p>{html.escape(how)}</p></div>'
            f'<div class="hv-range" style="--lo:{at(lo * 100)};--hi:{at(hi * 100)};--v:{at(auroc * 100)};--guess:{at(50)}" role="img" '
            f'aria-label="AUROC {vn(auroc)}, khoảng 95% từ {vn(lo)} đến {vn(hi)}"><i></i><b></b></div>'
            f'<p class="hv-res__read">{read}<span>AUROC {vn(auroc)} ({vn(lo)}–{vn(hi)})</span></p></li>'
        )
    axis = "".join(f'<i style="left:{at(v)}">{label}</i>' for v, label in ((50, "50 đoán mò"), (75, "75"), (100, "100")))
    return "".join(rows), axis


def diary_key(hives: list[dict]) -> str:
    """What the four diaries say at a glance: how long after the queen was taken out the watch line
    was first crossed, for the hives that were scored before that, and what it cost."""
    measurable = [h for h in hives if h["status"][h["baseline"].index(0)] == 0]  # scored while the first queen was still there
    after = sorted((round(h["summary"]["watch"]["delay_hours"]), h["id"]) for h in measurable if h["summary"]["watch"]["delay_hours"] is not None)
    worst = max(measurable, key=lambda h: h["summary"]["watch"]["false_alarm_share"])
    parts = ", ".join(f"{name} sau {hours} giờ" for hours, name in after)
    return f"Sau khi bắt chúa, tổ {parts} thì được nhắc. Đổi lại, {worst['id']} bị nhắc nhầm {per100(worst['summary']['watch']['false_alarm_share'])}% số giờ yên ổn."


@lru_cache
def measured_reason() -> dict:
    """What scripts/10_why.py found: how often a lamp is right, and what the model leans on."""
    return json.loads((ROOT / "reports" / "why.json").read_text(encoding="utf-8"))


def band_name(band: str) -> str:
    low, high = (int(x) for x in band.split("_"))
    return f"{thousands(low)}–{thousands(high)} Hz"


def rungs(rows: list[tuple[str, float]], marked: str) -> str:
    """Bars of so many in a hundred; the marked one is the number written large above them."""
    return "".join(f'<li{" data-top" if name == marked else ""}><span>{name}</span><i style="--v:{v:.3f}"></i><b>{per100(v)}</b></li>' for name, v in rows)


def reasons() -> dict:
    """What the page says about the reason of a lamp, and how many minutes of the data repeat."""
    why = measured_reason()
    with (ROOT / "reports" / "tables" / "why_bands.csv").open(encoding="utf-8", newline="") as f:
        out = {r["band"]: float(r["put_back_goes_out"]) for r in csv.DictReader(f) if r["minutes"] == "every minute"}
    main_band = max(out, key=out.__getitem__)
    if main_band != "300_600":
        raise SystemExit(f"the page names the band 300-600 Hz, the measurement now says {main_band}")
    steps = [("Chọn bừa", why["lamp"]["base"])] + [(name, why["ladder"][k]["right"]) for k, name in (("piece", "Nghe 5 giây"), ("minute", "Một phút"), ("hour", "Một giờ"), ("day", "Cả ngày"))]
    when = why["lamp"]["trouble_when"]
    wrong = table("why_bands.csv", minutes="every minute", band=main_band)
    red, same = why["lamp"]["red_wrong"] / (1 - when["alarm"]), float(wrong["largest_in_wrong_red"])
    split = [("Đúng", when["alarm"]), ("Nhầm, vì dải này", same / red), ("Nhầm, vì dải khác", (why["lamp"]["red_wrong"] - same) / red)]
    if sum(int(per100(v)) for _, v in split) != 100:
        raise SystemExit(f"the three parts of the red hours do not add up to 100 as the page rounds them: {split}")
    return {
        "WHY_OUT": per100(out[main_band]),
        "WHY_BANDS": rungs([(band_name(k), v) for k, v in out.items() if k != "whole"], band_name(main_band)),
        "WHY_SPLIT": rungs(split, split[1][0]),
        "WHY_RIGHT": per100(when["alarm"]), "WHY_GREEN": per100(when["ok"]),
        "HUSH_DAYS": str(floor(float(table("round30_verdict.csv")["days"]))),
        "NATIVE_FLIPS": str(round(100 * float(table("round31_verdict.csv", rule="P1 a) native bee: hours of another colour or dark")["found"]))),
        "REPEATS": thousands(why["repeated_minutes"]), "MINUTES": thousands(why["minutes"]),
        "WHY_WRONG": per100(1 - when["alarm"]),
        "WHY_LADDER": rungs(steps, "Cả ngày"),
    }


def two_tongues(rules: dict, hives: list[dict]) -> str:
    """Where the keeper's part ends and the technical one begins: the same things, in both ways of saying them."""
    why = measured_reason()
    red, amber = rules["monitor_threshold"], rules["monitor_watch"]
    much, clear = FAR[0], FAR[1]
    apart = [h["day_auroc"] for h in why["plain"]["apart"].values()]
    marks = [h["baseline_hours"] for h in hives]
    rows = [
        ("Đèn xanh, vàng, đỏ", f"Điểm ngày (trung bình {rules['monitor_hours']:g} giờ, đã trừ mốc của tổ) dưới {vn(amber)}, từ {vn(amber)}, từ {vn(red)}"),
        (f"Đàn kêu “{FAR[-1][1]}”, “{clear[1]}”, “{much[1]}”", f"Điểm ngày dưới vạch đỏ, từ vạch đỏ, từ {vn(much[0], 1)} lần vạch đỏ ({vn(much[0] * red)})"),
        ("“34 giờ nay”", "Số giờ liền đèn chưa về xanh, tính tới bản ghi cuối"),
        ("Tiếng rì “kém đều, lúc to lúc nhỏ”", f"Độ chênh giữa mười hai đoạn 5 giây của một phút, dải 300–600 Hz: khi có vấn đề đều cao hơn, ở cả {len(apart)} tổ (AUROC trong tổ của trung bình ngày {vn(min(apart))} đến {vn(max(apart))})"),
        ("Chỗ tô đỏ trên thanh tiếng", "Đoạn 5 giây mà dải 300–600 Hz đẩy điểm của bản ghi đó lên nhiều nhất"),
        ("“Lúc tổ khỏe”", f"Các giờ làm mốc: {max(marks)} giờ đầu, trước khi bắt chúa (tổ S5 chỉ có {min(marks)} giờ)"),
        (f"“Cứ 100 giờ đèn đỏ, {per100(why['lamp']['trouble_when']['alarm'])} giờ đúng”", f"{why['lamp']['red_right']} trong {why['lamp']['red']} giờ đèn đỏ, chấm bằng bản chưa từng nghe tổ đó"),
    ]
    body = "".join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in rows)
    return f'<thead><tr><th scope="col">Phần người nuôi viết</th><th scope="col">Số đo đứng sau</th></tr></thead><tbody>{body}</tbody>'


def technical_ids(page: str) -> list[str]:
    """The places of the technical part: an address that names one of them opens the page there (web/static/nav.js)."""
    sections = [x for x in page.split("<section")[1:] if 'data-part="tech"' in x.split(">", 1)[0]]
    return [name for x in sections for name in re.findall(r'\bid="([\w-]+)"', x.split("</section>", 1)[0])]


def table(name: str, **wanted: str) -> dict:
    """The first row of a table of the report whose columns hold ``wanted``."""
    with (ROOT / "reports" / "tables" / name).open(encoding="utf-8", newline="") as f:
        return next(r for r in csv.DictReader(f) if all(r[k] == v for k, v in wanted.items()))


def last_number(path: Path, pattern: str) -> int:
    """The highest number a log has given to one of its entries."""
    return max(int(n) for n in re.findall(pattern, path.read_text(encoding="utf-8"), re.M))


def version(path: Path) -> str:
    """A file's address with its content's fingerprint: a browser never pairs an old copy with a new page."""
    return f"{path.relative_to(STATIC).as_posix()}?v={hashlib.sha1(path.read_bytes()).hexdigest()[:10]}"


def main(check: bool = False) -> int:
    index = json.loads((DATA / "index.json").read_text(encoding="utf-8"))
    hives_file = json.loads((DATA / "hives.json").read_text(encoding="utf-8"))
    farm = json.loads((DATA / "new_farm.json").read_text(encoding="utf-8"))
    hives = hives_file["hives"]
    samples = index["samples"]
    rules, measured, trained = index["rules"], index["model"]["measured"], index["model"]["trained_on"]
    levels = measured["monitor"]["levels"]
    contrasts = measured["monitor"]["contrasts"]

    # the analysis open when the page loads ships inline; its spectrogram becomes a file of its own
    trouble = [s for s in samples if s["notes"]["state"] != "queenright"]
    first_meta = next((s for s in trouble if s["alarm"] and s["confident"]), samples[0])
    first = json.loads((DATA / "samples" / f"{first_meta['id']}.json").read_text(encoding="utf-8"))
    picture = first["analysis"].get("picture") or ""
    if picture.startswith("data:image/png;base64,"):
        img_dir = STATIC / "img"
        img_dir.mkdir(exist_ok=True)
        (img_dir / "first-spectrogram.png").write_bytes(base64.b64decode(picture.split(",", 1)[1]))
        first["analysis"]["picture"] = "img/first-spectrogram.png"

    keep = ("id", "recorder", "from", "to", "hours", "baseline_hours", "trouble_hours", "thresholds", "events", "summary", "t", "status",
            "baseline", "hourly", "score", "level", "hive_temp", "hive_humidity", "weather_temp", "weather_humidity")
    rows = yard(samples, hives, rules)
    data = {
        "yard": {"zones": ZONES, "hives": rows},
        "keeper": {**WORDS, "far": FAR, "found": FOUND, "works": {k: w._asdict() for k, w in WORKS.items()}, "rest": REST},
        "rules": rules,
        "hush": HUSH,
        "states": index["states"],
        "monitor": index["monitor"],
        "samples": samples,
        "first": first,
        "status": hives_file["status"],
        "hives": [{k: h[k] for k in keep} for h in hives],
        "demo": HERO_HIVE,
        "bands": json.loads((DATA / "why.json").read_text(encoding="utf-8"))["bands"],
        "files": {**{k: version(STATIC / p) for k, p in SCRIPTS.items() if k != "app"}, "scenes": f"hive/hive3d.js{hive_tag()}", "hive": hive_tag()},
    }
    data_json = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    one = measured["one_recording"]
    one_mark = next(m for m in one["marks"] if m["mark_recordings"] == rules["mark_min_recordings"])
    recorder, cohort = measured["other_recorder"]["contrasts"]["all"], measured["other_cohort"]["contrasts"]["all"]
    p_shift = {k: float(table("round14_claims_placebo.csv", protocol=k)["p_combined"]) for k in ("hive", "device", "cohort")}
    trials = [(name, how, m["auroc"], m["ci"][0], m["ci"][1], p) for name, how, m, p in (
        ("Tổ chưa từng nghe", f"Học {trained['hives'] - 1} tổ, chấm tổ còn lại", contrasts["all"], p_shift["hive"]),
        ("Máy ghi chưa từng nghe", "Học một máy, chấm máy kia cùng kiểu", recorder, p_shift["device"]),
        ("Đợt thay chúa chưa từng nghe", "Giấu cả hai tổ bị bắt chúa cùng ngày", cohort, p_shift["cohort"]),
        ("Trại mới ở Montréal, Canada", "Trại khác, máy ghi khác, mô hình giữ nguyên", farm, None))]
    result_rows, result_axis = results(trials)
    known, other, unseen, far = (believed(lo, p) for _, _, _, lo, _, p in trials)
    chosen, sensors = measured["selection"], float(table("env_ablation.csv", features="env", protocol="hive")["alarm_auroc"])
    goal_rows, goals_count = goals([
        (known, "Nhận ra vấn đề ở tổ chưa từng nghe",
         f"Xếp đúng {per100(contrasts['all']['auroc'])} trên 100 lần so (học {trained['hives'] - 1} tổ, chấm tổ còn lại)"),
        (other, "Vẫn đúng khi đổi máy ghi",
         f"{per100(recorder['auroc'])} trên 100, nhưng một trong {trained['hives']} tổ xếp ngược"),
        (min(unseen, far, key=("no", "part", "yes").index), "Vẫn đúng ở ngày khác, trại khác",
         f"Đợt thay chúa khác {per100(cohort['auroc'])}, trại ở Montréal {per100(farm['auroc'])}: chưa hơn đoán mò"),
        ("yes", "Chọn mô hình mà không nhìn trộm tổ đem chấm",
         f"So {chosen['candidates']} cấu hình bằng kiểm định lồng nhau; tính cả bước chọn, {per100(chosen['contrasts']['all']['auroc'])} trên 100"),
        ("yes", "Biết cảm biến có giúp không",
         f"Không: nhiệt độ và độ ẩm chỉ xếp đúng {per100(sensors)} trên 100 ở tổ lạ, nên không dùng để kết luận"),
        ("part", "Người nuôi dùng được mà không phải cài gì",
         "Mở trang là dùng được, mất mạng vẫn mở được; chưa thử với người nuôi thật"),
        ("yes", "Ai cũng kiểm lại được từng con số",
         "Một lệnh, khoảng 5 giây, tính lại mọi con số chính; học lại trên máy khác ra đúng các số đó"),
    ])
    healthy = [json.loads((DATA / "samples" / f"{next(s['id'] for s in samples if s['hive'] == h['id'])}.json").read_text(encoding="utf-8"))["analysis"]["mark"]["value"] for h in hives]
    mark_hours = round(rules["mark_hours"])
    other_marks = table("round36_other_healthy_hours.csv", recordings=str(mark_hours))
    mark_label = {k: "Không có mốc" if k == "none" else f"Mốc {k[:-1]} giờ" for k in measured["mark"]}

    tokens = {
        **reasons(),
        "N_SAMPLES": str(len(samples)),
        "N_HIVES": str(trained["hives"]),
        "N_REC": thousands(trained["recordings"]),
        "N_HOURS": str(round(trained["hours"])),
        "N_QUESTIONS": str(last_number(ROOT / "docs" / "phan_bien.md", r"^### (\d+)\. ")),
        "N_TRIALS": str(last_number(ROOT / "reports" / "nhat_ky_huan_luyen.md", r"^\| (\d+) \|")),
        "SITE": SITE,
        "REPO": REPO,
        "AUROC_ALL": per100(contrasts["all"]["auroc"]),
        "AUROC_RAW": per100(measured["monitor"]["raw_auroc"]),
        "GOALS": goal_rows,
        "GOALS_COUNT": goals_count,
        "RESULTS": result_rows,
        "RESULTS_AXIS": result_axis,
        "DIARY_KEY": diary_key(hives),
        "FARM": per100(farm["auroc"]),
        "DEVICE": per100(recorder["auroc"]),
        "COHORT": per100(cohort["auroc"]),
        "DAY_LINE": day_line(next(h for h in hives if h["id"] == HERO_HIVE), rules),
        "FARM_LO": per100(farm["ci"][0]),
        "FARM_HI": per100(farm["ci"][1]),
        "FARM_HIVES": str(farm["hives"]),
        "FARM_REC": thousands(farm["recordings"]),
        "FARM_SCORED": thousands(farm["scored"]),
        "CLEAN_HIVE": per100(float(table("round18_repeated_minutes.csv", split="hive", fitted_on="every minute", scored_on="without the repeats")["all"])),
        "FALSE": per100(float(table("round20_minutes_per_hour.csv", minutes="as published, the repeated minute too")["lit_in_calm"])),
        "BLIND_HIVE": per100(float(table("round29_number_chosen_blind.csv", test="hive")["auroc"])),
        "BLIND_DEVICE": per100(float(table("round29_number_chosen_blind.csv", test="device")["auroc"])),
        "ACCEPTED_LATER": per100(float(table("round26_hour_of_acceptance.csv", how="scored again", hives="all three", move_h="+24")["auroc"])),
        "SECOND": per100(float(table("round21_two_copies.csv", minutes="5")["other_lamp"])),
        "SECOND_TOLD": per100(float(table("round21_two_copies.csv", minutes="5")["of_those_called_not_certain"])),
        "CLEAN_FALSE": per100(float(table("round20_minutes_per_hour.csv", minutes="all real minutes")["lit_in_calm"])),
        "NOBEE_SPEC": per100(measured["bee"]["nobee_specificity"]),
        "DAY_HOURS": str(round(rules["monitor_hours"])),
        "MIN_REC": str(rules["monitor_min_recordings"]),
        "MIN_MARK": str(rules["mark_min_recordings"]),
        "MARGIN": vn(rules["monitor_margin"]),
        "WATCH_LINE": vn(rules["monitor_watch"]),
        "ALARM_LINE": vn(rules["monitor_threshold"]),
        "WATCH_SENS": per100(levels["watch"]["sensitivity"]),
        "WATCH_FALSE": per100(1 - levels["watch"]["specificity"]),
        "ALARM_SENS": per100(levels["alarm"]["sensitivity"]),
        "ALARM_FALSE": per100(1 - levels["alarm"]["specificity"]),
        # the trouble hours each line lets through, so a limit's heading can carry its own number
        "WATCH_MISS": str(100 - round(levels["watch"]["sensitivity"] * 100)),
        "ALARM_MISS": str(100 - round(levels["alarm"]["sensitivity"] * 100)),
        "MIN_LEN": str(round(rules["min_windows"] * index["model"]["window_seconds"])),
        "MARK_NONE": per100(measured["mark"]["none"]),
        "MARK_LOW": vn(min(healthy)),
        "MARK_HIGH": vn(max(healthy)),
        "HIVES_1": per100(measured["hives_needed"][0]["all"]),
        "HIVES_3": per100(measured["hives_needed"][-1]["all"]),
        "DOT_AXIS": '<p class="plot__axis" aria-hidden="true"><i>50</i><i>75</i><i>100</i></p>',
        "LIMIT_DAY": dot_rows([(f"{p['recordings']} bản ghi", p["auroc"]) for p in measured["per_day"]],
                              marked=f"{rules['monitor_min_recordings']} bản ghi"),
        "LIMIT_MARK": dot_rows([(mark_label[k], v) for k, v in measured["mark"].items()], marked=mark_label[f"{mark_hours}h"]),
        "ONE_MARK": per100(one_mark["auroc"]),
        "ONE_ABS": per100(one["absolute"]["auroc"]),
        "PC_METER": meter(rules),
        "DATA": data_json,
        **{k: version(STATIC / p) for k, p in STYLES.items()},
        "NAV_JS": version(STATIC / SCRIPTS["nav"]),
        "APP_JS": version(STATIC / SCRIPTS["app"]),
        "AHEAD": "\n".join(f'<link rel="modulepreload" href="{version(STATIC / SCRIPTS[k])}">' for k in AHEAD),
        "HIVE_V": hive_tag(),
        "MARK_HOURS": str(mark_hours),
        **{name: f"{100 * float(other_marks[column]):.0f}" for name, column in (("MARK_FIRST", "auroc_first"), ("MARK_OTHER", "auroc_median"), ("MARK_LOWEST", "auroc_low"), ("MARK_APART", "other_colour"))},
        **yard_words(rows, rules),
        **quiz_words(rows, samples),
        "TWO_TONGUES": two_tongues(rules, hives),
        **labour(round(1 - levels["watch"]["specificity"], 2), round(flagged_at_new_farm(), 2)),   # the whole per cents that the page names, so a reader can count along
        **misleads(),
        "WORKS": "".join(f"<li><b>{w.button}</b><span>{w.lamp} {w.how}</span></li>" for w in WORKS.values()),   # as the card of a yard says them (web/static/card.js)
    }
    tokens.update(hero(next(h for h in hives if h["id"] == HERO_HIVE)))

    page = TEMPLATE.read_text(encoding="utf-8")
    tokens["TECH_IDS"] = json.dumps(technical_ids(page))
    unused = sorted(k for k in tokens if f"@@{k}@@" not in page)
    if unused:
        print(f"tokens the page does not use: {unused}", file=sys.stderr)
        return 1
    for k, v in tokens.items():
        page = page.replace(f"@@{k}@@", v if k in RAW else html.escape(v, quote=False))
    page = page.replace("@@ALLOWED@@", allowed(page))   # last, for it carries the hash of a script with tokens of its own
    left = sorted(set(re.findall(r"@@([A-Z0-9_]+)@@", page)))
    if left:
        print(f"unfilled tokens: {left}", file=sys.stderr)
        return 1
    if check:
        stale = [p.name for p, text in ((OUT, page), (STATIC / "sw.js", offline_worker())) if not p.is_file() or p.read_text(encoding="utf-8") != text]
        print(f"stale: {', '.join(stale)}; run python web/build_page.py" if stale else "web/static/index.html and sw.js are up to date", file=sys.stderr if stale else sys.stdout)
        return 1 if stale else 0
    OUT.write_text(page, encoding="utf-8", newline="\n")
    (STATIC / "sw.js").write_text(offline_worker(), encoding="utf-8", newline="\n")
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e3:.0f} kB) and sw.js; first screen: {tokens['HERO_HIVE']} at {tokens['HERO_WHEN']}, first analysis {first_meta['id']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(check="--check" in sys.argv[1:]))
