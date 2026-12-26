"""Round 23 (lần 47): after an inspection that finds the colony in order, does a new healthy sound help?

WHY. The page offers it: open a hive, tap "saw the queen, fresh eggs", and it asks whether the last 24 hours shall become the
hive's new healthy sound. The guide says the same of a hive whose lamp is often wrong. Nobody has measured it (rule 48: no
advice on recording that was not measured), and the station does not know of it at all: whatever the keeper found, it goes on
comparing with the first day. It could help, since most reminders for nothing came after the colony had accepted a new queen.
It could also harm: a hive that just sounded strange for a day gets that day as its measure of health.

WHAT IS PLAYED. The four hives of SBCM, hour by hour, with the published scores of models that never heard the hive
(reports/predictions/final_hive.csv), the shipped lines, and the station's own rule for a message: three recordings in a row of
one colour. No sound is heard again and nothing is fitted. The keeper is played by the notes of the dataset: whoever opens a
hive sees its true state of that hour.

    K0  as the station does now: the first 12 hours stay the healthy sound for ever
    K1  a red message: the hive is opened 24 hours later ("today or tomorrow"). In order (first queen, or new queen accepted):
        the 24 hours before the inspection become the healthy sound, the old ones do not count any more, and the station
        starts afresh. Not in order: nothing changes.
    K3  K1, and a hive found in trouble is opened again every 7 days until it is in order, as the page's cards say; then too
        its last 24 hours become the healthy sound. This is what the page and the guide advise today.
After a new healthy sound the lamp is dark until 8 recordings have come.

COUNTED, over the same hours for all three (those after the first healthy sound): reminders (amber or red messages), how many
of them at an hour that was in order; hours in order with the lamp amber or red; hours in trouble with the lamp amber or red;
hours from the loss of the queen to the first reminder that is right.

RULES, FIXED BEFORE ANY OF THIS WAS PLAYED (2026-12-26). Compared are K3 and K0.
  N1 "worth advising": the hours in order with a lit lamp fall by at least a quarter; the share of the troubled hours with a lit
     lamp falls by at most 3 points; all four losses are still told, none more than 6 hours later than under K0. Then the
     page keeps its offer, the guide says what it is good for, and the station learns it.
  N2 If only the first of the three fails, the page keeps the offer, and the guide says that no gain was measured.
  N3 If the second or the third fails, the page stops offering it, the guide stops advising it, and both say why.
  N4 K1, and inspections 12 and 48 hours after the message, are reported and decide nothing. The model and its lines stay.
Four hives, two dates: it can show harm, and hardly prove a gain. One run. No setting is changed after it.

    python scripts/experiments/round23_healthy_sound_again.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
from beehive.station import RANK, STEADY  # noqa: E402

TABLES = ROOT / "reports" / "tables"
HOUR, DAY, WEEK = 3600, 24 * 3600, 7 * 24 * 3600
COLOUR = ("ok", "watch", "alarm")
POLICIES = {"K0": (False, False), "K1": (True, False), "K3": (True, True)}      # opens after a red message; looks again after a loss


def play(g: pd.DataFrame, rules: dict, opens: bool, again: bool, wait: int = 24) -> dict:
    """One hive through the station's rules, hour by hour, with a keeper who opens it as the policy says."""
    t = g["time"].to_numpy().astype("datetime64[s]").astype(np.int64)
    z, status, first = g["score_raw"].to_numpy(), g["status"].to_numpy(), g["baseline"].to_numpy().astype(bool)
    mark, since = first.copy(), int(np.flatnonzero(first).max()) + 1    # the healthy sound; from which recording on the others count
    lamp, told, held, visit = np.full(len(g), -1), "ok", [], None
    messages, renewed = [], []
    for i in range(since, len(g)):
        if visit is not None and t[i] >= visit:     # the keeper opens the hive before this recording is made
            visit = None
            if status[i] in (0, 3):
                fresh = (np.arange(len(g)) < i) & (t > t[i] - DAY)
                if fresh.sum() >= rules["mark_min_recordings"]:
                    mark, since, told, held = fresh, i, "ok", []
                    renewed.append(i)
            elif again:
                visit = t[i] + WEEK
        day = np.arange(since, i + 1)
        day = day[t[day] > t[i] - rules["monitor_hours"] * HOUR]
        colour = "none"
        if len(day) >= rules["monitor_min_recordings"]:
            score = z[day].mean() - z[mark].mean()
            lamp[i] = int(score >= rules["monitor_watch"]) + int(score >= rules["monitor_threshold"])
            colour = COLOUR[lamp[i]]
        held = [*held, colour][-STEADY:]
        if len(held) == STEADY and len(set(held)) == 1 and colour not in ("none", told):
            if RANK[colour] > RANK[told] or colour == "ok":
                messages.append((i, colour))
                if opens and colour == "alarm" and visit is None:
                    visit = t[i] + wait * HOUR
            told = colour
    return {"lamp": lamp, "messages": messages, "renewed": renewed, "first": first}


def main() -> None:
    rules = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
    rec = pd.read_csv(ROOT / "reports" / "predictions" / "final_hive.csv", parse_dates=["time"]).sort_values(["hive", "time"])
    lost = {h["id"]: next(pd.Timestamp(e["t"]) for e in h["events"] if e["kind"] == "queen_removed")
            for h in json.loads((ROOT / "web" / "static" / "data" / "hives.json").read_text(encoding="utf-8"))["hives"]}
    rows = []
    for name, wait in (("K0", 24), ("K1", 24), ("K3", 24), ("K3", 12), ("K3", 48)):
        for hive, g in rec.groupby("hive"):
            g = g.reset_index(drop=True)
            p, calm = play(g, rules, *POLICIES[name], wait), g["status"].isin([0, 3]).to_numpy()
            told = [(i, c) for i, c in p["messages"] if c != "ok"]
            right = [i for i, _ in told if not calm[i]]
            hours, lit = ~p["first"], p["lamp"] > 0
            rows.append({"policy": name, "opened_after_h": wait, "hive": hive, "messages": len(p["messages"]), "reminders": len(told), "wrong": sum(calm[i] for i, _ in told),
                         "calm_hours": int((hours & calm).sum()), "calm_lit": int((hours & calm & lit).sum()), "trouble_hours": int((hours & ~calm).sum()),
                         "trouble_lit": int((hours & ~calm & lit).sum()), "dark": int((hours & (p["lamp"] < 0)).sum()), "new_healthy_sounds": len(p["renewed"]),
                         "hours_to_first_right": (g["time"][right[0]] - lost[hive]).total_seconds() / HOUR if right else np.nan})
    r = pd.DataFrame(rows)
    r.to_csv(TABLES / "round23_healthy_sound_again.csv", index=False, float_format="%.2f", lineterminator="\n")
    print(r.round(1).to_string(index=False))
    now = r[(r["policy"] == "K0")]
    assert (now["reminders"].sum(), now["wrong"].sum()) == (16, 6), "K0 is not the station of docs/tram_o_trai.md"

    total = r.groupby(["policy", "opened_after_h"])[["messages", "reminders", "wrong", "calm_hours", "calm_lit", "trouble_hours", "trouble_lit", "dark", "new_healthy_sounds"]].sum()
    total["slowest_right_h"] = r.groupby(["policy", "opened_after_h"])["hours_to_first_right"].max()
    print("\n" + total.round(1).to_string())
    a, b = total.loc[("K0", 24)], total.loc[("K3", 24)]
    ta, tb = (r[(r["policy"] == k) & (r["opened_after_h"] == 24)].set_index("hive")["hours_to_first_right"] for k in ("K0", "K3"))
    checks = [("calm hours lit, against K0", b["calm_lit"] / a["calm_lit"], "at most", 0.75),
              ("troubled hours lit, points lost", 100 * (a["trouble_lit"] - b["trouble_lit"]) / a["trouble_hours"], "at most", 3.0),
              ("losses never told", float(tb.isna().sum()), "at most", 0.0),
              ("a loss told later, hours", float((tb - ta).max()), "at most", 6.0)]
    v = pd.DataFrame([{"what": w, "found": f, "limit": x, "kept": bool(f <= x)} for w, f, _, x in checks])
    v.to_csv(TABLES / "round23_verdict.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\n" + v.round(3).to_string(index=False))
    print("N1 worth advising" if v["kept"].all() else "N2 harmless, no gain measured" if v["kept"][1:].all() else "N3 the offer goes")


if __name__ == "__main__":
    main()
