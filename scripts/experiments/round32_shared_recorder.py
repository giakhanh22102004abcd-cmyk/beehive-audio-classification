"""Round 32 (lần 56): fewer recorders than hives. One recorder goes round k hives, a day at each: how late does the keeper learn of a loss?

WHY. A keeper with forty hives will not buy forty recorders. The microphone costs 45,000 dong and can stay in its hive; the box beside it
(board, clock, card reader: 262,000 dong) can go round. Every number published so far has a recorder that never leaves its hive.

WHAT IS PLAYED. The hour-by-hour scores of the four SBCM hives that the page shows (web/static/data/hives.json: every hive scored by a
model that never heard it), through the product's own rules (``inference.monitor`` and ``station.flash``: mean of the day, at least 8
recordings, the two shipped lines, a message after three recordings of one colour). A recorder that serves k hives stands 24 hours at
each and comes back after k days; recordings outside its visits are thrown away, the hive's healthy sound of the first day is kept, for
the microphone has not moved. The round is started at every hour of its k days, so nobody picks the lucky day. k = 1, 2, 3, 4: the trouble
in these recordings lasts five to seven days (then a new queen is accepted, or the recording ends), so a longer round cannot be judged.

THE MEASURE. Hours from the moment the queen was taken to the first message while the hive is still in trouble. A loss that brings no
message counts as 168 hours: the keeper who opens every hive once a week finds it by then. The mean is taken over the starts of the round,
then over the four hives, each with the same weight.

RULES, FIXED BEFORE THE REPLAY WAS WRITTEN (2026-12-27).
  P1 A round of k hives may be offered on the page and in the guides if that mean is at most 84 hours: 3.5 days, the mean wait of a keeper
     who opens every hive once a week, which is the work that the recorder is to save.
  P2 The page offers the k that keep P1, up to the first that does not, always with their wait beside the price. If only k = 1 keeps it, the
     guides say: one recorder for each hive, do not go round.
  P3 How often a loss brings no message at all, the longest wait, and the wrong reminders of a hive in thirty days are reported beside
     it and decide nothing.
  P4 k = 1 must give the published replay again: 4 losses told after 45, 20, 5 and 39 hours, 16 reminders of which 6 wrong. If it does not,
     the script is wrong and nothing counts.
  P5 Neither the model nor its lines nor the rules of the station change.
One run. No setting is changed after it.

NOT KNOWN, AND STAYS SO. Four losses at two moments, all made by hand, each ended after five to seven days. Whether a colony left alone for
two weeks sounds the same in the second as in the first is not in these recordings. That a microphone stays as it was while the box is
unplugged and plugged in again is assumed, not tried.

    python scripts/experiments/round32_shared_recorder.py
"""

from __future__ import annotations

import json
import sys
from datetime import datetime, timedelta
from pathlib import Path

import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "src"))
TABLES = ROOT / "reports" / "tables"
HIVES = (1, 2, 3, 4)      # served by one recorder
UNTOLD = 168.0            # hours: the weekly opening finds it
AT_MOST = 84.0
PUBLISHED = {"S1": 45, "S3": 20, "S4": 5, "S5": 39}


def replay(hive: dict, k: int, start: int, rules: dict) -> dict:
    """One hive heard by a recorder that comes every k days, ``start`` hours after the first recording."""
    from beehive.inference import monitor
    from beehive.station import flash

    at = [datetime.fromisoformat(t) for t in hive["t"]]
    lost = next(datetime.fromisoformat(e["t"]) for e in hive["events"] if e["kind"] == "queen_removed")
    day, round_ = timedelta(hours=24), timedelta(hours=24 * k)
    first = at[0] + timedelta(hours=start)
    here = [bool(m) or (t - first) % round_ < day for t, m in zip(at, hive["baseline"])]
    ill = {t: s in (1, 2) for t, s in zip(hive["t"], hive["status"])}
    series = monitor([{"t": t, "score_raw": z, "mark": bool(m)} for t, z, m, h in zip(hive["t"], hive["hourly"], hive["baseline"], here) if h], rules)["series"]
    rung = [t for t, colour in flash(series, rules["monitor_min_recordings"]) if colour != "ok"]
    right = [t for t in rung if ill[t]]
    calm_days = sum(h and not m and not ill[t] for t, m, h in zip(hive["t"], hive["baseline"], here)) / 24
    return {"wait_h": (datetime.fromisoformat(right[0]) - lost).total_seconds() / 3600 if right else None, "reminders": len(rung), "wrong": len(rung) - len(right), "calm_days_heard": calm_days}


def main() -> None:
    rules = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
    hives = json.loads((ROOT / "web" / "static" / "data" / "hives.json").read_text(encoding="utf-8"))["hives"]
    every = pd.DataFrame([{"served": k, "hive": h["id"], "start": s, **replay(h, k, s, rules)} for k in HIVES for h in hives for s in (range(24 * k) if k > 1 else [0])])

    alone = every[every["served"] == 1]
    got = {r.hive: int(r.wait_h + 0.5) for r in alone.itertuples()}
    assert got == PUBLISHED and (alone["reminders"].sum(), alone["wrong"].sum()) == (16, 6), f"not the published replay: {got}, {alone['reminders'].sum()} reminders, {alone['wrong'].sum()} wrong"

    every["counted_h"] = every["wait_h"].fillna(UNTOLD)
    by = every.groupby(["served", "hive"]).agg(starts=("start", "size"), wait_h=("counted_h", "mean"), untold=("wait_h", lambda x: x.isna().mean()), longest_told_h=("wait_h", "max"),
                                               wrong=("wrong", "mean"), calm_days_heard=("calm_days_heard", "mean")).reset_index()
    by.to_csv(TABLES / "round32_shared_recorder_hives.csv", index=False, float_format="%.4f", lineterminator="\n")
    out = by.groupby("served").agg(wait_h=("wait_h", "mean"), untold=("untold", "mean"), longest_told_h=("longest_told_h", "max"), wrong=("wrong", "sum"), calm=("calm_days_heard", "sum")).reset_index()
    out["wrong_in_30_days"] = out["wrong"] / out["calm"] / out["served"] * 30      # of one hive: the recorder is there one day in k
    out["at_most"], out["kept"] = AT_MOST, out["wait_h"] <= AT_MOST
    out = out.drop(columns=["wrong", "calm"])
    out.to_csv(TABLES / "round32_shared_recorder.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(by.round(2).to_string(index=False), "\n")
    print(out.round(3).to_string(index=False), "\n")
    offered = [k for i, k in enumerate(out["served"]) if out["kept"][: i + 1].all()]
    print("one recorder may go round " + (f"up to {max(offered)} hives" if max(offered, default=1) > 1 else "no more than its own hive"))


if __name__ == "__main__":
    main()
