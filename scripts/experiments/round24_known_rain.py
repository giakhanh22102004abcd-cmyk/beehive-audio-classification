"""Round 24 (lần 48): if the yard knows when it rained, can the lamp do without those hours?

WHY. Round 22: six hours of rain as loud as the bees change the lamp in 53 % of the hours, and no rule that listens for the rain
itself was good enough. So the guides say: trust the lamp again after 24 dry hours. In the rainy season of Viet Nam it rains on
most afternoons for weeks, and nobody would ever see such a day. But somebody knows when it rained: the keeper, or a weather
service. If the recordings of those hours are left out, is what remains enough for a lamp?

KNOWN BEFORE THIS WAS WRITTEN. Round 22's guard left out every rainy minute; after six hours of rain 16 % of the hours still showed
another colour, but 7.8 % did without any rain, because it left out dry ones as well, and it was played on one minute an hour.
Nothing of what follows has been computed.

WHAT IS PLAYED. The four hives of SBCM, hour by hour: the published scores of models that never heard the hive
(reports/predictions/final_hive.csv, the whole recording), the first 12 hours, dry, as the healthy sound, the two shipped lines, at
least 8 recordings. No sound is heard again and nothing is fitted. Rain is a list of hours; a recording made in them does not exist.

    W1  as the product does today with a recording that is missing: the mean of the 24 hours before the last one that counts
    W2  the mean of the last 24 dry hours before it: the window grows by as long as it rained in it, to 48 hours at most

    a spell      6 hours of rain and none before or after. Every scored hour is read once at the end of a spell, and once 6, 12 and
                 18 hours after one. The same for spells of 3 and 12 hours.
    a season     rain from 14:00 to 18:00 on every day of the whole record; and a hard one, from 13:00 to 21:00.

COUNTED against the dry lamp of the same hour: the share of the scored hours that show another colour, and that have gone dark. For a
season: the AUROC of the day's score over its readings; the station's messages (three recordings in a row of one colour, of those
that count): the reminders, how many of them at an hour that was in order, and the hours from the loss of the queen to the first
one that was right.

RULES, FIXED BEFORE ANY OF THIS WAS COMPUTED (2026-12-26).
  M1 A way is good enough if all four hold:
       a) a spell of 6 hours leaves at most 10 % of the scored hours with another colour or dark, at its end and 6, 12 and 18 hours
          after it: the worst of the four counts (the bar of round 22);
       b) in the season of afternoons, 14:00 to 18:00, the AUROC is at most 0.02 lower than in the dry one;
       c) in it all four losses are told, none more than 12 hours later than in the dry one;
       d) in it there are at most 2 more wrong reminders than in the dry one.
  M2 If both ways are good enough, the one with the smaller share in a) goes into the product: page and station leave out the hours of
     rain that the keeper names or a weather service gives, and say so. If one is, that one. If none is, nothing goes in and the
     guides keep their 24 dry hours.
  M3 The spells of 3 and 12 hours and the hard season decide nothing. The guides quote them.
  M4 This measures hours that are missing, not rain. How the bees themselves sound in the rain and after it stays unknown, and that is
     said wherever the result is. The model, its lines and the healthy sound do not change.
One run. No setting is changed after it.

    python scripts/experiments/round24_known_rain.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
from beehive.evaluation import auroc  # noqa: E402
from beehive.inference import monitor  # noqa: E402
from beehive.station import flash  # noqa: E402

TABLES = ROOT / "reports" / "tables"
HOUR, DAY, MOST = 3600, 24 * 3600, 48 * 3600
WAYS, SPELLS, AFTER = ("W1", "W2"), (3, 6, 12), (0, 6, 12, 18)
SEASONS = {"dry": None, "14:00-18:00": (14, 18), "13:00-21:00": (13, 21)}
LEVEL = ("queenright", "watch", "alarm")


def rained(begins: np.ndarray, ends: np.ndarray, a: float, b: float) -> float:
    """Seconds of rain between a and b."""
    return float(np.clip(np.minimum(ends, b) - np.maximum(begins, a), 0, None).sum())


def read(t: np.ndarray, z: np.ndarray, own: float, counts: np.ndarray, now: float, begins: np.ndarray, ends: np.ndarray, way: str, rules: dict) -> tuple[int, float]:
    """The lamp of one hive at ``now`` (-1 dark, 0 green, 1 amber, 2 red) and the day's score, from the recordings that count."""
    heard = np.flatnonzero(counts & (t <= now))
    if not len(heard):
        return -1, np.nan
    last, back = t[heard[-1]], float(DAY)
    if way == "W2":
        for _ in range(50):                 # the window grows by the rain in it, which may lie in the part just added
            grown = min(MOST, DAY + rained(begins, ends, last - back, last))
            if grown == back:
                break
            back = grown
    day = heard[t[heard] > last - back]
    if len(day) < rules["monitor_min_recordings"]:
        return -1, np.nan
    score = z[day].mean() - own
    return int(score >= rules["monitor_watch"]) + int(score >= rules["monitor_threshold"]), score


def season(t: np.ndarray, hours: tuple[int, int] | None) -> tuple[np.ndarray, np.ndarray]:
    """Rain at the same hours of every day of the record."""
    if hours is None:
        return np.empty(0), np.empty(0)
    days = np.arange(t.min() // DAY - 1, t.max() // DAY + 2) * DAY
    return days + hours[0] * HOUR, days + hours[1] * HOUR


def main() -> None:
    rules = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
    rec = pd.read_csv(ROOT / "reports" / "predictions" / "final_hive.csv", parse_dates=["time"]).sort_values(["hive", "time"]).reset_index(drop=True)
    lost = {h["id"]: next(pd.Timestamp(e["t"]).value // 10**9 for e in h["events"] if e["kind"] == "queen_removed")
            for h in json.loads((ROOT / "web" / "static" / "data" / "hives.json").read_text(encoding="utf-8"))["hives"]}
    hives = {}
    for name, g in rec.groupby("hive"):
        t, z, mark = g["time"].to_numpy().astype("datetime64[s]").astype(np.int64), g["score_raw"].to_numpy(), g["baseline"].to_numpy().astype(bool)
        dry = [read(t, z, z[mark].mean(), ~mark, x, np.empty(0), np.empty(0), "W1", rules) for x in t[~mark]]
        product = monitor([{"t": str(x), "score_raw": s, "mark": bool(m)} for x, s, m in zip(g["time"], z, mark)], rules)["series"]
        shown = [LEVEL.index(s["level"]) if s["recordings"] >= rules["monitor_min_recordings"] else -1 for s in product]
        assert [d[0] for d in dry] == shown, f"{name}: this is not the product's lamp"
        hives[name] = {"t": t, "z": z, "mark": mark, "own": z[mark].mean(), "trouble": g["status"].isin([1, 2]).to_numpy(), "dry": np.array(shown)}
    print("the dry lamp is the product's own, hour by hour")
    if sys.argv[1:] == ["check"]:
        return

    rows = []
    for way in WAYS:
        for spell in SPELLS:
            for after in AFTER:
                changed = dark = scored = 0
                for h in hives.values():
                    t, later = h["t"], np.flatnonzero(~h["mark"])
                    for k, i in enumerate(later):
                        if h["dry"][k] < 0:
                            continue
                        end = float(t[i] - after * HOUR)
                        begins, ends = np.array([end - spell * HOUR]), np.array([end])
                        wet = (t > begins[0]) & (t <= end)
                        lamp, _ = read(t, h["z"], h["own"], ~h["mark"] & ~wet, t[i], begins, ends, way, rules)
                        scored, dark, changed = scored + 1, dark + (lamp < 0), changed + (lamp >= 0 and lamp != h["dry"][k])
                rows.append({"way": way, "spell_h": spell, "after_h": after, "scored_hours": scored, "other_colour": changed / scored, "gone_dark": dark / scored})
    spells = pd.DataFrame(rows)
    spells.to_csv(TABLES / "round24_spells.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\n" + spells.round(3).to_string(index=False))

    rows, told = [], {}
    for way in WAYS:
        for name, hours in SEASONS.items():
            y, s, reminders, wrong, dark, out, readings, waits = [], [], 0, 0, 0, 0, 0, {}
            for hive, h in hives.items():
                t, mark = h["t"], h["mark"]
                begins, ends = season(t, hours)
                wet = np.array([((x >= begins) & (x < ends)).any() for x in t], bool) if len(begins) else np.zeros(len(t), bool)
                counts = ~mark & ~wet
                out += int((~mark & wet).sum())
                series, trouble_at = [], {}
                for i in np.flatnonzero(counts):
                    lamp, day = read(t, h["z"], h["own"], counts, t[i], begins, ends, way, rules)
                    readings, dark = readings + 1, dark + (lamp < 0)
                    if lamp >= 0:
                        y.append(h["trouble"][i])
                        s.append(day)
                    at = str(t[i])
                    trouble_at[at] = h["trouble"][i]
                    series.append({"t": at, "level": LEVEL[max(lamp, 0)], "recordings": 0 if lamp < 0 else rules["monitor_min_recordings"]})
                rung = [(x, c) for x, c in flash(series, rules["monitor_min_recordings"]) if c != "ok"]
                right = [int(x) for x, _ in rung if trouble_at[x]]
                reminders, wrong = reminders + len(rung), wrong + sum(not trouble_at[x] for x, _ in rung)
                waits[hive] = (right[0] - lost[hive]) / HOUR if right else np.inf
            told[way, name] = waits
            rows.append({"way": way, "rain": name, "recordings_left_out": out, "readings": readings, "dark": dark, "auroc": auroc(np.array(y, int), np.array(s)),
                         "reminders": reminders, "wrong": wrong, "losses_told": sum(np.isfinite(x) for x in waits.values()),
                         "slowest_h": max(waits.values()), **{f"first_{k}_h": v for k, v in waits.items()}})
    seasons = pd.DataFrame(rows)
    seasons.to_csv(TABLES / "round24_seasons.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\n" + seasons.round(3).to_string(index=False))
    now = seasons[(seasons["way"] == "W1") & (seasons["rain"] == "dry")].iloc[0]
    assert (now["reminders"], now["wrong"]) == (16, 6), "this is not the station of docs/tram_o_trai.md"

    checks = []
    for way in WAYS:
        worst = (lambda x: (x["other_colour"] + x["gone_dark"]).max())(spells[(spells["way"] == way) & (spells["spell_h"] == 6)])
        wet, dry = (seasons[(seasons["way"] == way) & (seasons["rain"] == k)].iloc[0] for k in ("14:00-18:00", "dry"))
        later = max(told[way, "14:00-18:00"][h] - told[way, "dry"][h] for h in hives)
        checks += [{"way": way, "rule": "a) worst share after 6 hours of rain", "found": worst, "at_most": 0.10},
                   {"way": way, "rule": "b) AUROC lost with rain every afternoon", "found": dry["auroc"] - wet["auroc"], "at_most": 0.02},
                   {"way": way, "rule": "c) a loss told later, hours", "found": later, "at_most": 12.0},
                   {"way": way, "rule": "d) more wrong reminders", "found": float(wet["wrong"] - dry["wrong"]), "at_most": 2.0}]
    v = pd.DataFrame(checks)
    v["kept"] = v["found"] <= v["at_most"]
    v.to_csv(TABLES / "round24_verdict.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\n" + v.round(4).to_string(index=False))
    good = [w for w in WAYS if v[v["way"] == w]["kept"].all()]
    best = min(good, key=lambda w: v[v["way"] == w]["found"].iloc[0]) if good else None
    print(f"\n{best} goes into the product" if best else "\nneither is good enough: the guides keep their 24 dry hours")


if __name__ == "__main__":
    main()
