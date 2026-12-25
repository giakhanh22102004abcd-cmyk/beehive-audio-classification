"""Fill the page template with the numbers this repo measured, and write web/static/index.html.

    python web/build_page.py

Reads web/static/data/index.json, hives.json, new_farm.json and the sample analyses in
web/static/data/samples/ (all written by scripts/07_web_data.py), three tables of reports/tables/,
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
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TEMPLATE = ROOT / "web" / "page" / "index.template.html"
STATIC = ROOT / "web" / "static"
DATA = STATIC / "data"
OUT = STATIC / "index.html"

REPO = "https://github.com/giakhanh22102004abcd-cmyk/beehive-audio-classification"
SITE = "https://giakhanh22102004abcd-cmyk.github.io/beehive-audio-classification/"  # where .github/workflows/pages.yml puts it

HERO_HIVE = "S4"  # the hive whose notebook the hero window shows
LEVEL = {0: ("ok", "Ổn"), 1: ("watch", "Theo dõi"), 2: ("alarm", "Báo động")}
# tokens that are markup, not text
RAW = {"GOALS", "HERO_ROWS", "HERO_CHART", "PC_MARKS", "PC_METER", "LIMIT_HIVES", "LIMIT_DAY", "LIMIT_MARK", "RESULTS", "RESULTS_AXIS", "DATA", "APP_V"}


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


def runs(values: list, wanted) -> list[tuple[int, int]]:
    """Index ranges [a, b] over which ``values`` equals ``wanted``."""
    out, a = [], None
    for i, v in enumerate(values):
        if v == wanted and a is None:
            a = i
        if v != wanted and a is not None:
            out.append((a, i - 1))
            a = None
    if a is not None:
        out.append((a, len(values) - 1))
    return out


def day_chart(hive: dict, at: int, width: int = 1000, height: int = 260) -> str:
    """The hero's chart: the hive's daily score hour by hour, its two lines, the hours spent in
    watch and alarm, the mark hours and the events. Drawn to a 1000-wide box that the page stretches;
    strokes keep their width (vector-effect)."""
    t = [datetime.fromisoformat(x) for x in hive["t"]]
    t0, span = t[0], (t[-1] - t[0]).total_seconds()
    score, thr = hive["score"], hive["thresholds"]
    lo, hi = min(min(score), thr["watch"]), max(max(score), thr["alarm"])
    pad = (hi - lo) * 0.1
    lo, hi = lo - pad, hi + pad
    band = 8  # the strip of watch, alarm and mark hours along the top (the hero fades the frame's foot)
    top = band + 8
    plot = height - top - 4

    def x(when_: datetime) -> float:
        return round((when_ - t0).total_seconds() / span * width, 1)

    def y(v: float) -> float:
        return round(top + (hi - v) / (hi - lo) * plot, 1)

    parts = [f'<svg class="hv-spark" viewBox="0 0 {width} {height}" preserveAspectRatio="none" aria-hidden="true">']
    for key in ("watch", "alarm"):
        parts.append(f'<line class="hv-ln hv-ln--{key}" x1="0" x2="{width}" y1="{y(thr[key])}" y2="{y(thr[key])}"/>')
    for e in hive["events"]:
        ex = x(datetime.fromisoformat(e["t"]))
        parts.append(f'<line class="hv-ln hv-ln--event" x1="{ex}" x2="{ex}" y1="{top}" y2="{height}"/>')
    hour = timedelta(hours=1)
    for cls, values, wanted in (("mark", hive["baseline"], 1), ("watch", hive["level"], 1), ("alarm", hive["level"], 2)):
        for a, b in runs(values, wanted):
            xa, xb = x(t[a]), x(min(t[b] + hour, t[-1]))
            parts.append(f'<rect class="hv-band hv-band--{cls}" x="{xa}" y="0" width="{max(round(xb - xa, 1), 1.5)}" height="{band}"/>')
    d, pen = [], False
    for i, v in enumerate(score):
        gap = i > 0 and (t[i] - t[i - 1]) > timedelta(hours=2.5)  # a hole in the recordings breaks the line
        d.append(f'{"L" if pen and not gap else "M"}{x(t[i])} {y(v)}')
        pen = True
    parts.append(f'<path class="hv-ln hv-ln--day" d="{" ".join(d)}"/>')
    parts.append("</svg>")
    now_x, now_y = x(t[at]) / width * 100, y(score[at]) / height * 100
    parts.append(f'<i class="hv-now" style="left:{now_x:.2f}%;top:{now_y:.2f}%"></i>')
    return "".join(parts)


def hero(hive: dict, monitor: dict) -> dict:
    """The hero window: the notebook of one real hive, a day after its queen was taken out."""
    t = [datetime.fromisoformat(x) for x in hive["t"]]
    removed = datetime.fromisoformat(next(e["t"] for e in hive["events"] if e["kind"] == "queen_removed"))
    in_alarm = [i for i, lv in enumerate(hive["level"]) if lv == 2]
    at = min(in_alarm, key=lambda i: abs((t[i] - (removed + timedelta(hours=24))).total_seconds()))
    rows = []
    for i in range(at, max(at - 6, -1), -1):
        key, label = LEVEL[hive["level"][i]]
        rows.append(
            f'<li class="hv-hrow"><span class="hv-hrow__t">{when(hive["t"][i])}</span>'
            f'<span class="hv-hrow__v">{vn(hive["hourly"][i])}</span>'
            f'<span class="hv-chip" data-st="{key}">{label}</span></li>'
        )
    key, label = LEVEL[hive["level"][at]]
    status = {"ok": "queenright", "watch": "watch", "alarm": "alarm"}[key]
    return {
        "HERO_ROWS": "".join(rows),
        "HERO_CHART": day_chart(hive, at),
        "HERO_HIVE": hive["id"],
        "HERO_WHEN": when(hive["t"][at]),
        "HERO_ST": key,
        "HERO_ST_VI": label,
        "HERO_TITLE": monitor[status]["title"],
        "HERO_SCORE": vn(hive["score"][at]),
        "HERO_AFTER": str(round((t[at] - removed).total_seconds() / 3600)),
    }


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
    data = {
        "rules": rules,
        "states": index["states"],
        "monitor": index["monitor"],
        "samples": samples,
        "first": first,
        "status": hives_file["status"],
        "hives": [{k: h[k] for k in keep} for h in hives],
        "demo": HERO_HIVE,
        "files": {"engine": version(STATIC / "engine.js"), "worker": version(STATIC / "engine-worker.js"), "model": version(STATIC / "model" / "nghe-to.bin")},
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
         "Bản ghi được phân tích ngay trong trình duyệt, cả trên điện thoại. Chưa thử với người nuôi thật."),
        ("yes", "Ai cũng kiểm lại được từng con số",
         "Một lệnh, khoảng 5 giây, tính lại mọi con số chính. Học lại trên máy khác cho ra đúng các số đó."),
    ])
    mark_hours = round(rules["mark_hours"])
    mark_label = {k: "Không có mốc" if k == "none" else f"Mốc {k[:-1]} giờ" for k in measured["mark"]}

    tokens = {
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
    }
    tokens.update(hero(next(h for h in hives if h["id"] == HERO_HIVE), index["monitor"]))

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
        same = OUT.is_file() and OUT.read_text(encoding="utf-8") == page
        print("web/static/index.html is up to date" if same else "web/static/index.html is stale: run python web/build_page.py", file=sys.stdout if same else sys.stderr)
        return 0 if same else 1
    OUT.write_text(page, encoding="utf-8", newline="\n")
    print(f"wrote {OUT.relative_to(ROOT)} ({OUT.stat().st_size / 1e3:.0f} kB); hero {tokens['HERO_HIVE']} at {tokens['HERO_WHEN']}, "
          f"first analysis {first_meta['id']}")
    return 0


if __name__ == "__main__":
    sys.exit(main(check="--check" in sys.argv[1:]))
