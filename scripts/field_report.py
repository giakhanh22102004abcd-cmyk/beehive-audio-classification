"""Grade the lamps at a real yard against what the keeper found inside, by a rule written before any result.

    python scripts/field_report.py so-trai-nghe-to-2027-03-01.json --tu 2027-01-10
    python scripts/field_report.py --can-mo-bao-nhieu
    python scripts/field_report.py so-trai-nghe-to-2027-03-01.json --moc

The first reads the notebook a yard saved from the page ("Sao lưu sổ"); several files are several yards. The second says how
many hives have to be opened before anything can be said. The third asks a second question of the same notebooks, whether a longer
healthy sound holds the lamps steadier, and says nothing about whether they were right. Python's standard library alone.

The rule (docs/thu_o_trai.md; it was in the repository before the first yard was opened for it):

* Two groups of openings are compared: hives under a red lamp, and hives under a green lamp that were drawn by lot. Only the
  second can show what the lamps miss: nobody opens a hive that nothing speaks against.
* An opening counts when the keeper could say how it stands with the queen. A hive counts once in ``APART`` days, so that one
  loss is not counted twice.
* The number of openings of each kind is fixed beforehand, and the first so many are graded, once. Until then the script says
  how many are still missing and nothing about how they turned out.
* The lamps are of use at that yard when hives under red had trouble with the queen more often than hives under green:
  Fisher's exact test, one side, p <= ``ALPHA``.
* The second question: two healthy sounds of one hive, none of their recordings in both, taken while the hive is known to be in
  order; how many of the later hours do they light in different colours? Twenty-four recordings are better than twelve when, over
  at least ``HIVES`` hives, the median hive has at least ``FEWER`` fewer such hours in a hundred.
"""

from __future__ import annotations

import argparse
import json
import math
import sys
from datetime import datetime, timedelta
from pathlib import Path
from statistics import NormalDist

ROOT = Path(__file__).resolve().parents[1]
ALPHA, POWER = 0.05, 0.80
APART = 28  # days between two openings of one hive that both count
WANTED = 40  # openings of each kind, unless --can-moi-nhom says otherwise: see the table of --can-mo-bao-nhieu
TROUBLE = {"none": "không thấy chúa, không trứng", "cells": "có mũ chúa", "laying": "một lỗ mấy trứng"}
CALM = {"queen": "thấy chúa hoặc trứng mới"}
WORK = ("honey", "drug", "requeened", "moved", "split", "joined")   # what else was done to a hive (WORKS in src/beehive/keeper.py): nobody looked at its queen
HIVES, FEWER = 10, 5
RATES = (0.20, 0.10, 0.05)  # how many hives in a yard have trouble with the queen when they are opened


# ---------------------------------------------------------------- the two tests
def wilson(k: int, n: int, level: float = 0.95) -> tuple[float, float]:
    """The interval of a share; it stays inside 0 and 1, and is sound for a few cases too."""
    if not n:
        return 0.0, 1.0
    z = NormalDist().inv_cdf(0.5 + level / 2)
    mid, half = (k / n + z * z / (2 * n)), z * math.sqrt(k / n * (1 - k / n) / n + z * z / (4 * n * n))
    return max(0.0, (mid - half) / (1 + z * z / n)), min(1.0, (mid + half) / (1 + z * z / n))


def fisher(a: int, m: int, b: int, n: int) -> float:
    """The chance of ``a`` or more troubled hives among ``m`` red ones, when red and green (``b`` of ``n``) do not differ."""
    k, ways = a + b, math.comb(m + n, a + b)
    return sum(math.comb(m, i) * math.comb(n, k - i) for i in range(a, min(m, k) + 1) if k - i <= n) / ways


def binomial(n: int, p: float) -> list[float]:
    return [math.comb(n, k) * p**k * (1 - p) ** (n - k) for k in range(n + 1)]


def power(n: int, red: float, green: float) -> float:
    """How often the rule finds a difference that is there, with ``n`` openings of each kind."""
    below, found, b = [0.0], [], 0   # b: with ``a`` troubled hives under red, up to b - 1 under green still tell the two apart
    for q in binomial(n, green):
        below.append(below[-1] + q)
    for a, p in enumerate(binomial(n, red)):
        while b < a and fisher(a, n, b, n) <= ALPHA:
            b += 1
        found.append(p * below[b])
    return math.fsum(found)


# ---------------------------------------------------------------- how many
def lamps() -> dict:
    """What red and green showed at the four hives (reports/why.json): their share of the troubled hours and of the calm ones."""
    x = json.loads((ROOT / "reports" / "why.json").read_text(encoding="utf-8"))["lamp"]
    bad, calm = x["trouble_hours"], x["hours"] - x["trouble_hours"]
    missed = x["trouble_when"]["ok"] * x["green"]
    return {"red": (x["red_in_trouble"], x["red_in_calm"]), "green": (missed / bad, (x["green"] - missed) / calm)}


def right(share: tuple[float, float], rate: float) -> float:
    """Of the hives under a lamp, how many have trouble when ``rate`` of all hives have."""
    bad, calm = share[0] * rate, share[1] * (1 - rate)
    return bad / (bad + calm)


def halved(share: dict) -> dict:
    """Lamps that tell troubled from calm hives half as well."""
    middle = {k: (a + b) / 2 for k, (a, b) in share.items()}
    return {k: ((a + middle[k]) / 2, (b + middle[k]) / 2) for k, (a, b) in share.items()}


def needed(red: float, green: float) -> int:
    """The fewest openings of each kind that find the difference in ``POWER`` of the trials, and do not lose it again just above."""
    z, mean = [NormalDist().inv_cdf(q) for q in (1 - ALPHA, POWER)], (red + green) / 2
    rough = (z[0] * math.sqrt(2 * mean * (1 - mean)) + z[1] * math.sqrt(red * (1 - red) + green * (1 - green))) ** 2 / (red - green) ** 2
    n, held = max(5, int(rough * 0.8)), 0   # the usual formula never asks for more than Fisher's test: start below it
    while held < 5:
        held = held + 1 if power(n, red, green) >= POWER else 0
        n += 1
    return n - 5


def plan() -> list[dict]:
    share = lamps()
    return [{"rate": rate, "red": right(share["red"], rate), "green": right(share["green"], rate),
             "n": needed(right(share["red"], rate), right(share["green"], rate)),
             "n_half": needed(right(halved(share)["red"], rate), right(halved(share)["green"], rate))} for rate in RATES]


# ---------------------------------------------------------------- what the yard wrote down
def openings(path: Path) -> list[dict]:
    """Every opening in a notebook of the page: which hive, when, the lamp of that moment, by lot or not, what was found."""
    try:
        book = json.loads(path.read_text(encoding="utf-8-sig"))
    except ValueError:
        book = None
    if not isinstance(book, dict) or not isinstance(book.get("hives"), dict):
        raise SystemExit(f"{path.name}: tệp này không phải sổ của Nghe Tổ.")
    return [{"hive": f"{path.name}: {key}", "t": datetime.fromisoformat(c["t"]), "lamp": c.get("st"), "lot": bool(c.get("pick")), "found": c.get("found"), "native": h.get("bee") == "noi"}
            for key, h in book["hives"].items() for c in h.get("checks") or [] if c.get("found") not in WORK]


def once(rows: list[dict]) -> list[dict]:
    """The phones of a yard with a station all hold the same openings. Two notebooks with one in common are of one yard: its hives are
    one yard's hives, and each opening counts once."""
    first: dict[tuple, str] = {}   # an opening: the notebook it was met in first
    yard: dict[str, str] = {}      # a notebook: the first one of the same yard
    parts = [r["hive"].split(": ", 1) for r in rows]
    for r, (book, hive) in zip(rows, parts):
        yard.setdefault(book, book)
        met = first.setdefault((hive, r["t"], r["found"]), book)
        if met != book:
            yard[book] = yard[met]
    out: dict[tuple, dict] = {}
    for r, (book, hive) in zip(rows, parts):
        out.setdefault((yard[book], hive, r["t"], r["found"]), {**r, "hive": f"{yard[book]}: {hive}"})
    return list(out.values())


def groups(rows: list[dict], start: datetime | None = None) -> tuple[dict[str, list[dict]], dict[str, int]]:
    """The openings that count, in time order, under red and under green; and how many do not, by the reason."""
    kept: dict[str, list[dict]] = {"red": [], "green": []}
    out = dict.fromkeys(("trước ngày bắt đầu", "tổ ong nội, đèn không dùng cho giống này", "đèn vàng hoặc chưa sáng", "đèn xanh nhưng không phải bốc thăm", "chưa rõ ong chúa thế nào", f"tổ đó đã tính trong {APART} ngày trước"), 0)
    early, native, dim, chosen, unclear, again = out
    last: dict[str, datetime] = {}
    for r in sorted(rows, key=lambda r: r["t"]):
        if start and r["t"] < start:
            out[early] += 1
        elif r.get("native"):
            out[native] += 1
        elif r["lamp"] not in ("alarm", "ok"):
            out[dim] += 1
        elif r["lamp"] == "ok" and not r["lot"]:
            out[chosen] += 1
        elif r["found"] not in TROUBLE and r["found"] not in CALM:
            out[unclear] += 1
        elif r["hive"] in last and r["t"] - last[r["hive"]] < timedelta(days=APART):
            out[again] += 1
        else:
            last[r["hive"]] = r["t"]
            kept["red" if r["lamp"] == "alarm" else "green"].append(r)
    return kept, out


def grade(kept: dict[str, list[dict]], wanted: int = WANTED) -> dict | None:
    """The verdict on the first ``wanted`` openings of each kind; None while there are fewer."""
    if min(len(v) for v in kept.values()) < wanted:
        return None
    a, b = (sum(r["found"] in TROUBLE for r in kept[k][:wanted]) for k in ("red", "green"))
    p = fisher(a, wanted, b, wanted)
    return {"red": a, "green": b, "n": wanted, "p": p, "useful": p <= ALPHA}


# ---------------------------------------------------------------- the second question: how long a healthy sound
def two_sounds(hive: dict, rules: dict, k: int) -> tuple[float, int] | None:
    """Two healthy sounds of ``k`` recordings each: in what share of the later hours they light different colours, averaged over every two of
    them, and how many hours there were. A hive is in order from its healthy sound to the first opening that saw the queen or fresh eggs; where
    something else was done to it before that (``WORK``), its hum was not left alone, and it does not count."""
    heard = sorted((datetime.fromisoformat(e["t"]), e["score_raw"]) for e in hive.get("entries") or [] if e.get("score_raw") is not None)
    begin = min((datetime.fromisoformat(e["t"]) for e in hive.get("entries") or [] if e.get("mark")), default=None)
    first = min((c for c in hive.get("checks") or [] if begin and datetime.fromisoformat(c["t"]) > begin), key=lambda c: c["t"], default=None)
    if begin is None or first is None or first.get("found") not in CALM or hive.get("bee") == "noi":
        return None
    end = datetime.fromisoformat(first["t"])
    run = [z for t, z in heard if begin <= t <= end]
    marks = [sum(run[i : i + k]) / k for i in range(0, len(run) - k + 1, k)]
    days = []
    for t in (t for t, _ in heard if t > end):
        day = [z for s, z in heard if t - timedelta(hours=rules["monitor_hours"]) < s <= t]
        if len(day) >= rules["monitor_min_recordings"]:
            days.append(sum(day) / len(day))
    if len(marks) < 2 or not days:
        return None
    lamps_ = [[(d - own >= rules["monitor_watch"]) + (d - own >= rules["monitor_threshold"]) for d in days] for own in marks]
    pairs = [sum(x != y for x, y in zip(a, b)) / len(days) for i, a in enumerate(lamps_) for b in lamps_[i + 1 :]]
    return sum(pairs) / len(pairs), len(days)


def longer(books: list[dict], rules: dict) -> dict:
    """What twelve and twenty-four recordings give at every hive where both can be tried, and whether twenty-four are better by the rule."""
    found = {(b, key): (two_sounds(h, rules, 12), two_sounds(h, rules, 24)) for b, book in enumerate(books) for key, h in book["hives"].items()}
    both = {key: (a, b) for (_, key), (a, b) in found.items() if a and b}
    gain = sorted(100 * (a[0] - b[0]) for a, b in both.values())
    middle = (gain[(len(gain) - 1) // 2] + gain[len(gain) // 2]) / 2 if gain else 0.0
    return {"hives": both, "gain": middle, "enough": len(both) >= HIVES, "better": len(both) >= HIVES and middle >= FEWER}


def tell_longer(books: list[dict]) -> None:
    rules = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
    r = longer(books, rules)
    print("Hai lần ghi tiếng khỏe của cùng một tổ cho đèn khác màu ở bao nhiêu trong 100 giờ (câu 40, docs/phan_bien.md)")
    print(f"{'Tổ':<24}{'Mỗi lần 12 bản':>16}{'Mỗi lần 24 bản':>16}{'Số giờ chấm':>13}")
    for key, (a, b) in r["hives"].items():
        print(f"{key:<24}{vn(100 * a[0]):>16}{vn(100 * b[0]):>16}{a[1]:>13}")
    if not r["enough"]:
        print(f"\nCHƯA KẾT LUẬN. Mới có {len(r['hives'])} tổ tính được, cần {HIVES}. Tổ tính được là tổ đã mở ra thấy chúa hoặc trứng mới"
              "\nsau lúc ghi tiếng khỏe ít nhất hai ngày, rồi còn ghi tiếp.")
        return
    print(f"\nTổ ở giữa: hai mươi bốn bản bớt được {vn(r['gain'], 1)} giờ trong 100. Luật đòi ít nhất {FEWER}.")
    print("NÊN ĐỔI ở mô hình kế tiếp: lấy mốc hai mươi bốn bản." if r["better"] else "GIỮ mốc mười hai bản.")


# ---------------------------------------------------------------- said
def vn(x: float, digits: int = 0) -> str:
    return f"{x:.{digits}f}".replace(".", ",")


def share_vi(k: int, n: int) -> str:
    lo, hi = wilson(k, n)
    return f"{k} trên {n}, tức {vn(k / n * 100)}% (khoảng 95%: {vn(lo * 100)}–{vn(hi * 100)}%)"


def tell_plan() -> None:
    print("Cần mở bao nhiêu tổ mỗi nhóm (đèn đỏ, và đèn xanh bốc thăm) thì mới kết luận được")
    print(f"Tính sao cho cứ 100 lần thử có ít nhất {vn(POWER * 100)} lần thấy được khác biệt có thật; ngưỡng p {vn(ALPHA, 2)}, một phía.\n")
    print(f"{'Tổ có vấn đề về chúa':<22}{'Đúng khi đỏ':>13}{'Sót khi xanh':>14}{'Cần mỗi nhóm':>14}{'Nếu máy kém nửa':>18}")
    for r in plan():
        print(f"{vn(r['rate'] * 100) + ' trên 100 tổ':<22}{vn(r['red'] * 100) + '%':>13}{vn(r['green'] * 100) + '%':>14}{r['n']:>14}{r['n_half']:>18}")
    print("\nHai cột giữa giả định đèn ở trại mới đúng như trên bốn tổ California (reports/why.json). Điều đó chưa ai biết:"
          "\nchính nó là điều phép thử này đo. Cột cuối là khi đèn phân biệt chỉ bằng một nửa.")


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("so", nargs="*", type=Path, help="tệp sổ trại đã sao lưu từ trang; mỗi trại một tệp")
    ap.add_argument("--tu", metavar="NGÀY", type=datetime.fromisoformat, help="ngày bắt đầu thử, ví dụ 2027-01-10; lần mở trước ngày này không tính")
    ap.add_argument("--can-moi-nhom", metavar="SỐ", type=int, default=WANTED, help=f"số lần mở mỗi nhóm, định trước khi bắt đầu (mặc định {WANTED})")
    ap.add_argument("--can-mo-bao-nhieu", action="store_true", help="in bảng số lần mở cần có")
    ap.add_argument("--moc", action="store_true", help="câu hỏi thứ hai: tiếng khỏe dài gấp đôi có làm đèn vững hơn không")
    a = ap.parse_args()
    if a.can_mo_bao_nhieu:
        tell_plan()
        return 0
    if not a.so:
        ap.error("cần ít nhất một tệp sổ trại, hoặc --can-mo-bao-nhieu")
    if a.moc:
        tell_longer([json.loads(p.read_text(encoding="utf-8-sig")) for p in a.so if openings(p) is not None])
        return 0
    every = [r for p in a.so for r in openings(p)]
    rows = once(every)
    kept, out = groups(rows, a.tu)
    red, green, n = len(kept["red"]), len(kept["green"]), a.can_moi_nhom
    print(f"Tính được: {red} lần mở tổ đèn đỏ, {green} lần mở tổ đèn xanh bốc thăm. Cần mỗi nhóm {n}.")
    if len(rows) < len(every):
        print(f"  Bỏ {len(every) - len(rows)} lần ghi trùng: nhiều sổ của cùng một trại.")
    for why, k in out.items():
        if k:
            print(f"  Không tính {k} lần: {why}.")
    done = grade(kept, n)
    if done is None:
        print(f"\nCHƯA CHẤM. Còn thiếu {max(0, n - red)} lần tổ đèn đỏ và {max(0, n - green)} lần tổ đèn xanh bốc thăm."
              "\nLuật định trước: đủ số mới xem kết quả, để không dừng đúng lúc số đang đẹp.")
        return 0
    print(f"\nChấm {n} lần đầu của mỗi nhóm:")
    print(f"  Đèn đỏ, mở ra đúng là ong chúa có vấn đề: {share_vi(done['red'], n)}")
    print(f"  Đèn xanh bốc thăm, mở ra lại có vấn đề:   {share_vi(done['green'], n)}")
    print(f"  Phép kiểm Fisher, một phía: p = {vn(done['p'], 4)}\n")
    print("CÓ ÍCH ở trại này: tổ đèn đỏ có vấn đề nhiều hơn hẳn tổ đèn xanh." if done["useful"]
          else "CHƯA THẤY CÓ ÍCH ở trại này: tổ đèn đỏ không hơn hẳn tổ đèn xanh. Đừng dựa vào đèn để chọn tổ mở trước.")
    print("Kết luận này chỉ nói về những trại đã thử, với cách đặt máy và giống ong ở đó.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
