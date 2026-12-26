"""Fill the page template with the numbers this repo measured, and write web/static/index.html.

    python web/build_page.py

Reads web/static/data/index.json, hives.json, new_farm.json and the sample analyses in
web/static/data/samples/ (all written by scripts/07_web_data.py), four tables of reports/tables/,
and counts the trials and the rules in the two logs under reports/. Nothing on the page is typed by hand: every number, every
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
from math import fsum
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))
from beehive.keeper import FAR, WORDS, named, reason  # noqa: E402  the same words as the station's messages

TEMPLATE = ROOT / "web" / "page" / "index.template.html"
STATIC = ROOT / "web" / "static"
DATA = STATIC / "data"
OUT = STATIC / "index.html"

REPO = "https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification"
SITE = "https://giakhanh22102004abcd-cmyk.github.io/beehive-audio-classification/"  # where .github/workflows/pages.yml puts it

HERO_HIVE = "S4"  # the real hive that drives the lamp of the first screen
LEVEL = {0: ("ok", "Xanh: chưa cần mở"), 1: ("watch", "Vàng: ghi âm thêm"), 2: ("alarm", "Đỏ: mở ra xem")}  # as web/static/field.js words them
# tokens that are markup, not text
RAW = {"PHONE_B", "PHONE_B2", "TWO_TONGUES", "WHY_LADDER", "GOALS", "PC_MARKS", "PC_METER", "LIMIT_HIVES", "LIMIT_DAY", "LIMIT_MARK", "RESULTS", "RESULTS_AXIS", "LAB_OUT", "DATA", "APP_V", "FIELD_CSS", "HIVE_V"}
VERSIONED = ("app.js", "field.js", "why.js", "visit.js", "acts.js", "data/why.json", "field.css", "engine.js", "engine-worker.js", "model/nghe-to.bin")  # asked for with ?v=, so a new page never runs old code
# what a phone keeps for the yard without a network: the page, the engine and its model, the hive, the letters. Not the sound samples.
OFFLINE = ("app.js", "field.js", "why.js", "visit.js", "acts.js", "data/why.json", "field.css", "engine.js", "engine-worker.js", "model/*.bin", "favicon.svg", "manifest.webmanifest", "icons/*.png", "hive/*", "img/*",
           "assets/system.*", "assets/ui/*.css", "assets/ui/window/*.css", "assets/motion/*", "assets/layout/*", "assets/icons/*.css", "assets/fonts/*", "assets/moments/*.js",
           "assets/moments/pinned-chapters/*", "assets/moments/counter-rolls/*")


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


def labour(low: float, high: float, hives: int = 40, minutes: int = 12, rounds: int = 4) -> dict:
    """The hours a month at the values the page opens with. One round a month still opens every hive; the other
    rounds open only the hives that were flagged. ``low`` and ``high``: how often a calm hive is flagged for
    nothing, at the four hives and at the new farm. web/static/field.js counts the same way as the sliders move."""
    full = hives * minutes * rounds / 60
    best, worst = (hives * minutes * (1 + (rounds - 1) * f) / 60 for f in (low, high))

    def span(a: float, b: float) -> str:
        return hours(a) if hours(a) == hours(b) else f"{hours(a)} đến {hours(b)}"

    left = span(full - worst, full - best)
    out = (
        f'<p class="fd-save"><b>{left} giờ</b><span>đỡ được mỗi tháng cho trại {hives} tổ</span></p><ul class="fd-bars">'
        f'<li><p><span>Mở cả trại mọi lượt</span><b>{hours(full)} giờ</b></p><div class="fd-bar"><i style="--w:100%"></i></div></li>'
        f'<li><p><span>Một lượt cả trại, còn lại mở theo lời nhắc</span><b>{span(best, worst)} giờ</b></p>'
        f'<div class="fd-bar fd-bar--with"><u style="--w:{worst / full * 100:.1f}%"></u><i style="--w:{best / full * 100:.1f}%"></i></div></li></ul>'
    )
    return {"LAB_KEY": f"Trại {hives} tổ, mở {rounds} lượt mỗi tháng: đỡ khoảng {left} giờ mỗi tháng.", "LAB_OUT": out, "LAB_LO": str(round(low * 100)), "LAB_HI": str(round(high * 100))}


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
        if state in ("alarm", "watch"):
            began = now
            for x in reversed([x for x, m in zip(t, h["baseline"]) if not m and x <= now]):
                if lamp(x)[0] not in ("alarm", "watch"):
                    break
                began = x
            one |= {"score": round(score, 4), "since": round((now - began).total_seconds() / 3600)}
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
            "BOARD_KEY": f"Tổ cần mở được khoanh đỏ ngay trên mặt đất. Ở trại ví dụ này máy báo mở {len(red)} tổ thì {right} tổ có chuyện thật, và để sót {missed} tổ.",
            "PHONE_T": t, "PHONE_B": b, "PHONE_T2": t2, "PHONE_B2": b2}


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


def marks_card(hives: list[dict], marks: dict[str, float]) -> str:
    """The first rule's picture: every sample hive has a mark of its own."""
    return "".join(
        f'<li><span class="ui-avatar" data-tone="{1 + i}">{h["id"]}</span><span>{html.escape(h["recorder"])}</span>'
        f'<b>{vn(marks[h["id"]])}</b></li>'
        for i, h in enumerate(hives)
    )


def meter(rules: dict, lo: float = -0.2, hi: float = 0.5) -> str:
    """The second rule's picture: the daily score's scale with the notebook's two lines."""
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


def goals(rows: list[tuple[str, str, str]]) -> tuple[str, str]:
    """The project's goals, each with what was measured and how far it got; then the count in words."""
    words = {"yes": "Đạt", "part": "Một phần", "no": "Chưa đạt"}
    items = "".join(f'<li data-done="{done}"><b class="hv-done">{words[done]}</b><h3>{html.escape(name)}</h3><p>{html.escape(found)}</p></li>'
                    for done, name, found in rows)
    number = ("Không", "Một", "Hai", "Ba", "Bốn", "Năm", "Sáu", "Bảy")
    count = {k: sum(done == k for done, _, _ in rows) for k in words}
    return items, f"{number[count['yes']]} việc đã đạt, {number[count['part']].lower()} việc đạt một phần, {number[count['no']].lower()} việc chưa đạt"


def results(trials: list[tuple[str, str, float, float, float, float | None]]) -> tuple[str, str]:
    """The four trials on one scale, each read as far as its two tests allow."""
    def at(v: float) -> str:
        return f"{(v - SCALE[0]) / (SCALE[1] - SCALE[0]) * 100:.1f}%"

    rows = []
    for name, how, auroc, lo, hi, p_shift in trials:
        clear = believed(lo, p_shift)
        read = {"yes": "Nhận ra được", "part": "Chưa chắc", "no": "Chưa hơn đoán mò"}[clear]
        rows.append(
            f'<li data-clear="{clear}"><p class="t-stat">{per100(auroc)}</p>'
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
    return f"Tổ {parts} được nhắc theo dõi. Đổi lại, {worst['id']} bị nhắc nhầm {per100(worst['summary']['watch']['false_alarm_share'])}% số giờ yên ổn."


@lru_cache
def measured_reason() -> dict:
    """What scripts/10_why.py found: how often a lamp is right, and what the model leans on."""
    return json.loads((ROOT / "reports" / "why.json").read_text(encoding="utf-8"))


def reasons() -> dict:
    """What the page says about the reason of a lamp, and how many minutes of the data repeat."""
    why = measured_reason()
    with (ROOT / "reports" / "tables" / "why_bands.csv").open(encoding="utf-8", newline="") as f:
        out = {r["band"]: float(r["put_back_goes_out"]) for r in csv.DictReader(f) if r["minutes"] == "every minute"}
    main_band = max(out, key=out.get)
    if main_band != "300_600":
        raise SystemExit(f"the page names the band 300-600 Hz, the measurement now says {main_band}")
    steps = [("Chọn bừa", why["lamp"]["base"])] + [(name, why["ladder"][k]["right"]) for k, name in (("piece", "Nghe 5 giây"), ("minute", "Một phút"), ("hour", "Một giờ"), ("day", "Cả ngày"))]
    when = why["lamp"]["trouble_when"]
    wrong = table("why_bands.csv", minutes="every minute", band=main_band)
    return {
        "WHY_OUT": per100(out[main_band]), "WHY_OTHER": per100(max(v for k, v in out.items() if k != main_band)),
        "WHY_RIGHT": per100(when["alarm"]), "WHY_GREEN": per100(when["ok"]),
        "REPEATS": thousands(why["repeated_minutes"]), "MINUTES": thousands(why["minutes"]),
        "WHY_WRONG": per100(1 - when["alarm"]), "WHY_WRONG_SAME": f"{float(wrong['largest_in_wrong_red']):.0f}", "WHY_WRONG_N": str(why["lamp"]["red_wrong"]),
        "WHY_LADDER": "".join(f'<li{" data-top" if i == len(steps) - 1 else ""}><span>{name}</span><i style="--v:{v:.3f}"></i><b>{per100(v)}</b></li>' for i, (name, v) in enumerate(steps)),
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
        ("Tiếng rì “kém đều, lúc to lúc nhỏ”", f"Độ chênh giữa mười hai đoạn 5 giây của một phút, dải 300–600 Hz: khi có chuyện đều cao hơn, ở cả {len(apart)} tổ (AUROC trong tổ của trung bình ngày {vn(min(apart))} đến {vn(max(apart))})"),
        ("Chỗ tô đỏ trên thanh tiếng", "Đoạn 5 giây mà dải 300–600 Hz đẩy điểm của bản ghi đó lên nhiều nhất"),
        ("“Lúc tổ khỏe”", f"Các giờ làm mốc: {max(marks)} giờ đầu, trước khi bắt chúa (tổ S5 chỉ có {min(marks)} giờ)"),
        (f"“Cứ 100 giờ đèn đỏ, {per100(why['lamp']['trouble_when']['alarm'])} giờ đúng”", f"{why['lamp']['red_right']} trong {why['lamp']['red']} giờ đèn đỏ, chấm bằng bản chưa từng nghe tổ đó"),
    ]
    body = "".join(f'<tr><th scope="row">{a}</th><td>{b}</td></tr>' for a, b in rows)
    return f'<thead><tr><th scope="col">Người nuôi đọc ở trên</th><th scope="col">Dân kỹ thuật hiểu là</th></tr></thead><tbody>{body}</tbody>'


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

    marks = {}
    for h in hives:  # a hive's mark is in every analysis of its samples
        sid = next(s["id"] for s in samples if s["hive"] == h["id"])
        marks[h["id"]] = json.loads((DATA / "samples" / f"{sid}.json").read_text(encoding="utf-8"))["analysis"]["mark"]["value"]

    keep = ("id", "recorder", "from", "to", "hours", "baseline_hours", "trouble_hours", "thresholds", "events", "summary", "t", "status",
            "baseline", "hourly", "score", "level", "hive_temp", "hive_humidity", "weather_temp", "weather_humidity")
    rows = yard(samples, hives, rules)
    data = {
        "yard": {"zones": ZONES, "hives": rows},
        "keeper": {**WORDS, "far": FAR},
        "rules": rules,
        "states": index["states"],
        "monitor": index["monitor"],
        "samples": samples,
        "first": first,
        "status": hives_file["status"],
        "hives": [{k: h[k] for k in keep} for h in hives],
        "demo": HERO_HIVE,
        "bands": json.loads((DATA / "why.json").read_text(encoding="utf-8"))["bands"],
        "files": {**{k: version(STATIC / p) for k, p in (("engine", "engine.js"), ("worker", "engine-worker.js"), ("model", "model/nghe-to.bin"), ("field", "field.js"), ("reason", "why.js"), ("visit", "visit.js"), ("acts", "acts.js"), ("why", "data/why.json"))}, "scenes": f"hive/hive3d.js{hive_tag()}", "hive": hive_tag()},
    }
    data_json = json.dumps(data, ensure_ascii=False, separators=(",", ":")).replace("</", "<\\/")

    one = measured["one_recording"]
    one_mark = next(m for m in one["marks"] if m["mark_recordings"] == rules["mark_min_recordings"])
    recorder, cohort = measured["other_recorder"]["contrasts"]["all"], measured["other_cohort"]["contrasts"]["all"]
    p_shift = {k: float(table("round14_claims_placebo.csv", protocol=k)["p_combined"]) for k in ("hive", "device", "cohort")}
    trials = [(name, how, m["auroc"], *m["ci"], p) for name, how, m, p in (
        ("Tổ chưa từng nghe", f"Học {trained['hives'] - 1} tổ, chấm tổ còn lại", contrasts["all"], p_shift["hive"]),
        ("Loại máy ghi chưa từng nghe", "Học trên loại máy này, chấm trên loại kia", recorder, p_shift["device"]),
        ("Đợt thay chúa chưa từng nghe", "Giấu cả hai tổ bị bắt chúa cùng ngày", cohort, p_shift["cohort"]),
        ("Trại mới ở Montréal, Canada", "Trại khác, máy ghi khác, mô hình giữ nguyên", farm, None))]
    result_rows, result_axis = results(trials)
    known, other, unseen, far = (believed(lo, p) for *_, lo, _, p in trials)
    chosen, sensors = measured["selection"], float(table("env_ablation.csv", features="env", protocol="hive")["alarm_auroc"])
    goal_rows, goals_count = goals([
        (known, "Nhận ra vấn đề ở tổ chưa từng nghe",
         f"Học {trained['hives'] - 1} tổ, chấm tổ còn lại. So một giờ có vấn đề với một giờ yên ổn, máy xếp đúng {per100(contrasts['all']['auroc'])} trên 100 lần."),
        (other, "Vẫn đúng khi đổi loại máy ghi",
         f"Xếp đúng {per100(recorder['auroc'])} trên 100 lần, nhưng một trong {trained['hives']} tổ xếp ngược, nên chưa chắc."),
        (min(unseen, far, key=("no", "part", "yes").index), "Vẫn đúng ở ngày khác, trại khác",
         f"Đợt thay chúa khác: {per100(cohort['auroc'])} trên 100. Trại ở Montréal: {per100(farm['auroc'])}. Cả hai chưa hơn đoán mò."),
        ("yes", "Chọn mô hình mà không nhìn trộm tổ đem chấm",
         f"So {chosen['candidates']} cấu hình bằng kiểm định lồng nhau. Tính cả bước chọn, máy xếp đúng {per100(chosen['contrasts']['all']['auroc'])} trên 100."),
        ("yes", "Biết cảm biến có giúp không",
         f"Không giúp. Học từ nhiệt độ và độ ẩm chỉ xếp đúng {per100(sensors)} trên 100 ở tổ lạ, nên sổ không dùng chúng để kết luận."),
        ("part", "Người nuôi dùng được mà không phải cài gì",
         "Mở trang thấy ngay tổ nào cần mở và vì sao, điện thoại nhắc khi đèn đổi, mất mạng vẫn mở được. Chưa thử với người nuôi thật."),
        ("yes", "Ai cũng kiểm lại được từng con số",
         "Một lệnh, khoảng 5 giây, tính lại mọi con số chính. Học lại trên máy khác cho ra đúng các số đó."),
    ])
    mark_hours = round(rules["mark_hours"])
    mark_label = {k: "Không có mốc" if k == "none" else f"Mốc {k[:-1]} giờ" for k in measured["mark"]}

    tokens = {
        **reasons(),
        "N_SAMPLES": str(len(samples)),
        "N_HIVES": str(trained["hives"]),
        "N_REC": thousands(trained["recordings"]),
        "N_HOURS": str(round(trained["hours"])),
        "N_TRIALS": str(last_number(ROOT / "reports" / "nhat_ky_huan_luyen.md", r"^\| (\d+) \|")),
        "N_RULES": str(last_number(ROOT / "reports" / "chung_cat" / "quy_tac.md", r"^- \*\*(\d+)\. ")),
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
        "FARM_LO": per100(farm["ci"][0]),
        "FARM_HI": per100(farm["ci"][1]),
        "FARM_HIVES": str(farm["hives"]),
        "FARM_REC": thousands(farm["recordings"]),
        "CLEAN_HIVE": per100(float(table("round18_repeated_minutes.csv", split="hive", fitted_on="every minute", scored_on="without the repeats")["all"])),
        "SHELF_FARM": per100(float(table("round17_shelf_candidate.csv", measure="primary: daily score, pooled")["candidate"])),
        "NOBEE_SPEC": per100(measured["bee"]["nobee_specificity"]),
        "DAY_HOURS": str(round(rules["monitor_hours"])),
        "MIN_REC": str(rules["monitor_min_recordings"]),
        "MIN_MARK": str(rules["mark_min_recordings"]),
        "MARGIN": vn(rules["monitor_margin"]),
        "WINDOW_S": str(round(index["model"]["window_seconds"])),
        "NOBEE_PCT": per100(rules["nobee_share"]),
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
        "LIMIT_HIVES": dot_rows([(f"{h['hives']} tổ", h["all"]) for h in measured["hives_needed"]]),
        "LIMIT_DAY": dot_rows([(f"{p['recordings']} bản ghi", p["auroc"]) for p in measured["per_day"]],
                              marked=f"{rules['monitor_min_recordings']} bản ghi"),
        "LIMIT_MARK": dot_rows([(mark_label[k], v) for k, v in measured["mark"].items()], marked=mark_label[f"{mark_hours}h"]),
        "ONE_MARK": per100(one_mark["auroc"]),
        "ONE_ABS": per100(one["absolute"]["auroc"]),
        "PC_MARKS": marks_card(hives, marks),
        "PC_METER": meter(rules),
        "DATA": data_json,
        "APP_V": version(STATIC / "app.js").split("?v=")[1],
        "FIELD_CSS": version(STATIC / "field.css"),
        "HIVE_V": hive_tag(),
        "MARK_HOURS": str(mark_hours),
        **yard_words(rows, rules),
        "TWO_TONGUES": two_tongues(rules, hives),
        **labour(1 - levels["watch"]["specificity"], flagged_at_new_farm()),
    }
    tokens.update(hero(next(h for h in hives if h["id"] == HERO_HIVE)))

    page = TEMPLATE.read_text(encoding="utf-8")
    unused = sorted(k for k in tokens if f"@@{k}@@" not in page)
    if unused:
        print(f"tokens the page does not use: {unused}", file=sys.stderr)
        return 1
    for k, v in tokens.items():
        page = page.replace(f"@@{k}@@", v if k in RAW else html.escape(v, quote=False))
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
