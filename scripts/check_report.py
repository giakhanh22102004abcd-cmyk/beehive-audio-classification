"""Recompute the published numbers from the hourly scores, with Python's standard library alone.

    python scripts/check_report.py

No package, no audio, no model: this file and the tables in this repository are all it reads, so a
reader can follow every step from one score per hour to the figures in the README.

    reports/predictions/final_<split>.csv      one row per hourly recording: what a model that had
                                               not heard that hive (device, cohort) said of it
    reports/tables/round15_urban_recordings.csv   the shipped model on a farm it never heard
    reports/tables/round17_shelf_candidate_scores.csv   the best-looking other model on the same farm
    reports/final.json, reports/tables/*       what was published
"""

from __future__ import annotations

import csv
import json
import math
import random
import sys
from datetime import datetime
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parents[1]
REPORTS = ROOT / "reports"
MARK_HOURS, DAY_HOURS = 12, 24.0
CALM = {"all": (0, 3), "loss": (0,), "recovery": (3,)}  # queen states that count as "in order"; 1 and 2 are trouble
SPLIT_VI = {"hive": "Giữ riêng từng tổ", "device": "Giữ riêng máy ghi", "cohort": "Giữ riêng đợt thay chúa"}
SAME_DAY = (("S1", "S4"), ("S3", "S5"))  # the two hives of a pair lost their queens on the same day


def auroc(calm: list[float], trouble: list[float]) -> float:
    """How often a trouble hour scores above a calm one; a tie counts one half."""
    if not calm or not trouble:
        return math.nan
    ranked = sorted([(v, 0) for v in calm] + [(v, 1) for v in trouble])
    total, i = 0.0, 0
    while i < len(ranked):
        j = i
        while j < len(ranked) and ranked[j][0] == ranked[i][0]:
            j += 1
        total += sum(y for _, y in ranked[i:j]) * (i + 1 + j) / 2  # the mean rank of the tied scores
        i = j
    return (total - len(trouble) * (len(trouble) + 1) / 2) / (len(calm) * len(trouble))


def quantile(values: list[float], q: float) -> float:
    v = sorted(values)
    at = q * (len(v) - 1)
    lo = math.floor(at)
    return v[lo] + (v[min(lo + 1, len(v) - 1)] - v[lo]) * (at - lo)


def read_hours(split: str) -> dict[str, list[dict]]:
    """Hourly recordings by hive, in time order. Only the raw alarm score is taken from the file."""
    hives: dict[str, list[dict]] = {}
    with (REPORTS / "predictions" / f"final_{split}.csv").open(encoding="utf-8", newline="") as f:
        for r in csv.DictReader(f):
            t = datetime.fromisoformat(r["time"])
            hives.setdefault(r["hive"], []).append({"t": t, "day": f"{r['hive']} {t:%Y-%m-%d}", "status": int(r["status"]), "raw": float(r["score_raw"])})
    for rows in hives.values():
        rows.sort(key=lambda r: r["t"])
    return dict(sorted(hives.items()))


def score(hives: dict[str, list[dict]]) -> list[dict]:
    """The published day score: minus the hive's own first hours, then the mean of the last 24 hours.

    The mark hours themselves are never scored, but on the first day they still sit in that mean. The
    keeper's notebook leaves them out; ``book_score`` is the day score worked out its way."""
    out = []
    for hive, rows in hives.items():
        opening = 0  # the run of hours before the queen was taken out
        while opening < len(rows) and rows[opening]["status"] not in (1, 2):
            opening += 1
        mark_rows = min(MARK_HOURS, opening)
        mark = sum(r["raw"] for r in rows[:mark_rows]) / mark_rows
        for i, r in enumerate(rows):
            window = [q["raw"] - mark for q in rows[: i + 1] if (r["t"] - q["t"]).total_seconds() <= DAY_HOURS * 3600]
            r.update(hive=hive, day_score=sum(window) / len(window), scored=i >= mark_rows)
            book = [q["raw"] - mark for q in rows[mark_rows : i + 1] if (r["t"] - q["t"]).total_seconds() < DAY_HOURS * 3600]
            r["book_score"] = sum(book) / len(book) if book else math.nan
        out += [r for r in rows if r["scored"]]
    return out


def split_scores(rows: list[dict], calm: tuple[int, ...], column: str = "day_score") -> tuple[list[float], list[float]]:
    return [r[column] for r in rows if r["status"] in calm], [r[column] for r in rows if r["status"] in (1, 2)]


def interval(rows: list[dict], n: int = 1000, seed: int = 0) -> tuple[float, float]:
    """95 % interval: whole hive-days drawn again, because the hours of a day are not independent."""
    days: dict[str, list[dict]] = {}
    for r in rows:
        days.setdefault(r["day"], []).append(r)
    names, rng, values = sorted(days), random.Random(seed), []
    for _ in range(n):
        drawn = [r for name in rng.choices(names, k=len(names)) for r in days[name]]
        values.append(auroc(*split_scores(drawn, CALM["all"])))
    values = [v for v in values if not math.isnan(v)]
    return quantile(values, 0.025), quantile(values, 0.975)


def weaker_question(rows: list[dict]) -> list[float]:
    """AUROC inside one hive on the weaker of two questions: trouble against the old queen's hours, trouble
    against the new queen's. First for the diary as written, then with the diary moved round by 1, 2, 3 ...
    hours while the scores stay where they are: what the same scores earn against dates that are wrong."""
    n, status = len(rows), [r["status"] for r in rows]
    order = sorted(range(n), key=lambda i: rows[i]["day_score"])  # no two hours of a hive share a score
    sick, out = sum(s in (1, 2) for s in status), []
    for shift in range(n):
        old = new = beats_old = beats_new = 0
        for i in order:  # from the lowest score up: each trouble hour beats the calm hours already passed
            s = status[i - shift]
            if s == 0:
                old += 1
            elif s == 3:
                new += 1
            else:
                beats_old, beats_new = beats_old + old, beats_new + new
        out.append(min(beats / (sick * calm) for beats, calm in ((beats_old, old), (beats_new, new)) if calm))
    return out


def p_of(aurocs: list[float]) -> float:
    """One-sided p of the diary as written against the same diary moved round in time."""
    real, *moved = aurocs
    return (1 + sum(m >= real for m in moved)) / (len(moved) + 1)


def z_of(p: float) -> float:
    return -math.inf if p >= 1 else NormalDist().inv_cdf(1 - p)


def p_together(p: dict[str, float], pairs: tuple[tuple[str, str], ...]) -> float:
    """Hives that lost their queens on one day count as one: mean z inside a pair, then Stouffer's sum."""
    return 1 - NormalDist().cdf(sum(sum(z_of(p[h]) for h in pair) / len(pair) for pair in pairs) / math.sqrt(len(pairs)))


class Table:
    def __init__(self):
        self.bad = 0

    def title(self, text: str) -> None:
        print(f"\n{text}\n{'':46s}{'tính lại':>10s}{'công bố':>10s}   khớp")

    def row(self, name: str, mine: float, published: float, tolerance: float = 0.0006) -> None:
        ok = (math.isnan(mine) and math.isnan(published)) or abs(mine - published) <= tolerance
        self.bad += not ok
        print(f"{name:46s}{mine:10.4f}{published:10.4f}   {'có' if ok else 'KHÔNG'}")


def main() -> int:
    for stream in (sys.stdout, sys.stderr):
        if hasattr(stream, "reconfigure"):
            stream.reconfigure(encoding="utf-8")
    final = json.loads((REPORTS / "final.json").read_text(encoding="utf-8"))
    table, scored = Table(), {}
    print("Mục tiêu: tính lại các con số đã công bố từ điểm từng giờ, không cần cài gì.")

    for split, name in SPLIT_VI.items():
        rows = scored[split] = score(read_hours(split))
        published = final["protocols"][split]["contrasts"]
        trouble = sum(r["status"] in (1, 2) for r in rows)
        table.title(f"{name}: {len(rows)} giờ được chấm, {trouble} giờ có vấn đề. AUROC của điểm ngày")
        for contrast, label in (("all", "Có vấn đề so với ổn"), ("loss", "Mất chúa so với lúc còn chúa cũ"), ("recovery", "Mất chúa so với lúc đã nhận chúa mới")):
            table.row(label, auroc(*split_scores(rows, CALM[contrast])), published[contrast]["auroc"])
        inside = [auroc(*split_scores([r for r in rows if r["hive"] == h], CALM["all"])) for h in sorted({r["hive"] for r in rows})]
        table.row("Trung bình trong từng tổ", sum(inside) / len(inside), published["all"]["auroc_within_hive"])
        lo, hi = interval(rows)
        # another random generator than NumPy's, so the ends agree to about two hundredths, not to the last digit
        table.row("Cận dưới 95% (lấy mẫu lại theo ngày)", lo, published["all"]["ci_low"], 0.03)
        table.row("Cận trên 95%", hi, published["all"]["ci_high"], 0.03)
        print(f"{'Để so: tính đúng như sổ trên trang web':46s}{auroc(*split_scores(rows, CALM['all'], 'book_score')):10.4f}")

    with (REPORTS / "tables" / "round14_claims_placebo.csv").open(encoding="utf-8", newline="") as f:
        shifts = {(r["protocol"], r["hive"]): r for r in csv.DictReader(f)}
    table.title("Phép dịch thời gian: AUROC trong từng tổ ở câu yếu hơn, rồi p gộp khi trượt nhật ký ong chúa")
    for split, name in SPLIT_VI.items():
        p = {}
        for hive in ("S1", "S3", "S4", "S5"):
            aurocs = weaker_question([r for r in scored[split] if r["hive"] == hive])
            p[hive] = p_of(aurocs)
            table.row(f"{name}: {hive}", aurocs[0], float(shifts[split, hive]["auroc_weaker"]))
        table.row(f"{name}: p một phía", p_together(p, SAME_DAY), float(shifts[split, "S1"]["p_combined"]))
        if split == "hive":
            print(f"{'Để so: riêng cặp S1 và S4, p một phía':46s}{p_together(p, SAME_DAY[:1]):10.4f}")
    for name, sign in (("tăng", 1), ("giảm", -1)):  # how far a score that hears nothing and only drifts would get
        fake = {h: p_of(weaker_question([{**r, "day_score": sign * i} for i, r in enumerate(x for x in scored["hive"] if x["hive"] == h)])) for h in p}
        print(f"Để so: điểm giả chỉ {name} đều theo giờ, p của " + ", ".join(f"{h} {v:.4f}" for h, v in fake.items()))

    block, hive_rows = final["protocols"]["hive"], scored["hive"]
    for level, keep, saved in (("theo dõi", 0.80, block["watch"]), ("báo động", 0.90, block)):
        table.title(f"Mức {level}: vạch của mỗi tổ đặt từ ba tổ còn lại, sao cho {keep:.0%} giờ yên ổn không bị nhắc")
        caught = calm_on = trouble_n = calm_n = 0
        for hive in sorted({r["hive"] for r in hive_rows}):
            line = quantile([r["day_score"] for r in hive_rows if r["hive"] != hive and r["status"] in (0, 3)], keep)
            mine = [r for r in hive_rows if r["hive"] == hive]
            sick, calm = [r for r in mine if r["status"] in (1, 2)], [r for r in mine if r["status"] in (0, 3)]
            on_sick, on_calm = sum(r["day_score"] >= line for r in sick), sum(r["day_score"] >= line for r in calm)
            caught, calm_on, trouble_n, calm_n = caught + on_sick, calm_on + on_calm, trouble_n + len(sick), calm_n + len(calm)
            row = next(r for r in saved["replay"] if r["hive"] == hive)
            table.row(f"{hive}: phần giờ có vấn đề bắt được", on_sick / len(sick), row["caught_share"], 0.002)
            table.row(f"{hive}: phần giờ yên ổn bị nhắc nhầm", on_calm / len(calm), row["false_alarm_share"], 0.002)
            if mine[0] is sick[0]:
                print(f"{hive}: đã mất chúa khi bắt đầu chấm, không có độ trễ để đo")
                continue
            first = next((r["t"] for r in sick if r["day_score"] >= line), None)
            table.row(f"{hive}: số giờ từ lúc mất chúa tới lời nhắc", (first - sick[0]["t"]).total_seconds() / 3600 if first else math.nan, row["delay_hours"], 0.01)
        table.row("Cả bốn tổ: bắt được", caught / trouble_n, saved["operating_point"]["sensitivity"], 0.002)
        table.row("Cả bốn tổ: yên ổn và không bị nhắc", 1 - calm_on / calm_n, saved["operating_point"]["specificity"], 0.002)

    with (REPORTS / "tables" / "round15_urban_summary.csv").open(encoding="utf-8", newline="") as f:
        farm = {r["measure"]: r for r in csv.DictReader(f)}
    with (REPORTS / "tables" / "round15_urban_recordings.csv").open(encoding="utf-8", newline="") as f:
        every = list(csv.DictReader(f))
    rows = [r for r in every if r["label"] in ("QL", "QR", "NQ") and r["is_mark"] == "False"]
    table.title(f"Trại mới (UrBAN, Montréal): {len(rows)} bản ghi được chấm, mô hình phát hành giữ nguyên")

    def farm_auroc(part: list[dict], column: str = "day_score") -> float:
        return auroc([float(r[column]) for r in part if r["label"] != "QL"], [float(r[column]) for r in part if r["label"] == "QL"])

    table.row("Cả ba tổ", farm_auroc(rows), float(farm["primary: daily score, pooled"]["auroc"]))
    for hive in ("HIVE-3690", "HIVE-3693", "HIVE-6"):
        table.row(f"Trong tổ {hive[5:]}", farm_auroc([r for r in rows if r["hive"] == hive]), float(farm[f"S1 inside {hive}"]["auroc"]))

    with (REPORTS / "tables" / "round17_shelf_candidate_scores.csv").open(encoding="utf-8", newline="") as f:
        said = {(r["hive"], r["time"]): float(r["p_queenright"]) for r in csv.DictReader(f)}
    with (REPORTS / "tables" / "round17_shelf_candidate.csv").open(encoding="utf-8", newline="") as f:
        shelf = {r["measure"]: r for r in csv.DictReader(f)}
    for r in every:  # the other model's raw score; the mark and the 24 hours are worked out as the product does
        risk = min(max(1 - said[r["hive"], r["time"]], 1e-4), 1 - 1e-4)
        r.update(t=datetime.fromisoformat(r["time"]), raw=math.log(risk / (1 - risk)))
    for hive in {r["hive"] for r in every}:
        mine = [r for r in every if r["hive"] == hive]
        marks, later = [r["raw"] for r in mine if r["is_mark"] == "True"], [r for r in mine if r["is_mark"] == "False"]
        for r in later:
            day = [q["raw"] for q in later if 0 <= (r["t"] - q["t"]).total_seconds() < DAY_HOURS * 3600]
            r["shelf_score"] = sum(day) / len(day) - sum(marks) / len(marks)
    table.title("Mô hình đẹp nhất trên bốn tổ (CNN14 + rừng ngẫu nhiên), đem sang cùng trại mới đó")
    table.row("Cả ba tổ", farm_auroc(rows, "shelf_score"), float(shelf["primary: daily score, pooled"]["candidate"]))
    for hive in ("HIVE-3690", "HIVE-3693", "HIVE-6"):
        table.row(f"Trong tổ {hive[5:]}", farm_auroc([r for r in rows if r["hive"] == hive], "shelf_score"), float(shelf[f"inside {hive}"]["candidate"]))

    print("\nMọi con số tính lại đều khớp với báo cáo." if not table.bad else f"\n{table.bad} con số KHÔNG khớp với báo cáo.")
    return 1 if table.bad else 0


if __name__ == "__main__":
    sys.exit(main())
