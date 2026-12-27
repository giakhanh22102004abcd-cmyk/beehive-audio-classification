"""Round 37 (lần 61): which lamps would stay as they are had the healthy sound been recorded at another time?

WHY. Round 36: two healthy sounds of the same hive light different colours in 36 of 100 hours. A keeper with seven red hives wants to know which of them
would be red anyway, and so which to open first. The notebook holds the scores of the healthy recordings, so how much they go up and down is known for
every hive, and with it how far its mark may be off.

HOW. The published scores again (reports/predictions/final_hive.csv); nothing is heard or learned. A healthy sound is any twelve healthy recordings in a
row; its mark is their mean, and the mark may be off by the standard error, their standard deviation over the square root of twelve. A lamp is called
FIRM when the score of the day lies more than C = 2 standard errors from every line that would change its colour: a red one above the red line, a green one
below the yellow line, a yellow one from both. Hours that follow each other are not independent, so nothing promises that two standard errors are enough:
that is what is tried. Hives, pairs of healthy sounds and hours are those of round 36 (S1, S3, S4; S5 has only two healthy recordings).

RULES, FIXED BEFORE ANY OF THIS WAS WORKED OUT (2026-12-27).
  U1 "stays": of the hours whose lamp is firm by one healthy sound, the other healthy sound lights another colour in at most 10 of 100.
  U2 "is of use": at least 30 of 100 hours are firm.
  U3 "is right": with the published mark, the first twelve hours, red hours that are firm are in trouble more often than red hours that are not.
  If all three hold, the page and the station tell the keeper of every lamp that is not firm that it is not sure yet, and why, and the round of the day
  opens firm red hives first. If one fails, nothing changes and it is written down as tried. C is not tuned afterwards: four hives would only choose it
  by luck.
  U4 Over all hours the two healthy sounds must disagree as in round 36 (35.5 %, within 0.1), else the run counts for nothing (rule 55).
One run. The model, its two lines and the twelve hours stay whatever comes out.

    python scripts/experiments/round37_firm_lamps.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src")]
TABLES, SCORES = ROOT / "reports" / "tables", ROOT / "reports" / "predictions" / "final_hive.csv"
TWELVE, C, STAYS, OF_USE = 12, 2.0, 0.10, 0.30


def main() -> None:
    from beehive.experiment import add_scores, smooth_by_hive

    rules = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
    rec = add_scores(pd.read_csv(SCORES, parse_dates=["time"]))
    rec["day_mean"] = smooth_by_hive(rec, rec["score_raw"].to_numpy(), rules["monitor_hours"])
    yellow, red = rules["monitor_watch"], rules["monitor_threshold"]

    def read(day: np.ndarray, healthy: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
        """Colour of every hour (0 green, 1 yellow, 2 red), and whether it is firm."""
        s, off = day - healthy.mean(), C * healthy.std(ddof=1) / np.sqrt(len(healthy))
        lamp = (s >= yellow).astype(int) + (s >= red)
        return lamp, np.where(lamp == 2, s - red > off, np.where(lamp == 0, yellow - s > off, (s - yellow > off) & (red - s > off)))

    rows, right = [], []
    for name, g in rec.groupby("hive"):
        alarm, z, day = g["y_alarm"].to_numpy().astype(bool), g["score_raw"].to_numpy(), g["day_mean"].to_numpy()
        n = int(np.argmax(alarm))
        if n >= TWELVE:
            lamp, firm = read(day[TWELVE:], z[:TWELVE])
            right += [{"hive": name, "colour": int(a), "firm": bool(b), "trouble": bool(c)} for a, b, c in zip(lamp, firm, alarm[TWELVE:])]
        if n < 2 * TWELVE:
            continue
        seen = [read(day[n:], z[a : a + TWELVE]) for a in range(n - TWELVE + 1)]
        pairs = [(i, j) for i in range(len(seen)) for j in range(len(seen)) if abs(i - j) >= TWELVE]
        other = np.array([seen[i][0] != seen[j][0] for i, j in pairs])
        firm = np.array([seen[i][1] for i, _ in pairs])
        lamp = np.array([seen[i][0] for i, _ in pairs])
        for what, m in (("all", np.ones_like(firm)), ("firm", firm), ("not firm", ~firm), ("firm red", firm & (lamp == 2)), ("firm green", firm & (lamp == 0)), ("firm yellow", firm & (lamp == 1))):
            rows.append({"hive": name, "lamps": what, "hours": len(day) - n, "share": m.mean(), "other_colour": other[m].mean() if m.any() else np.nan})
    r = pd.DataFrame(rows)
    pooled = []
    for what, g in r.groupby("lamps", sort=False):
        w = g["hours"] * g["share"]
        pooled.append({"hive": "all three", "lamps": what, "hours": g["hours"].sum(), "share": w.sum() / g["hours"].sum(), "other_colour": (g["other_colour"].fillna(0) * w).sum() / w.sum() if w.sum() else np.nan})
    r = pd.concat([r, pd.DataFrame(pooled)])
    r.to_csv(TABLES / "round37_firm_lamps.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(r.round(3).to_string(index=False))
    t = pd.DataFrame(right).groupby(["colour", "firm"])["trouble"].agg(["size", "mean"]).reset_index().rename(columns={"size": "hours", "mean": "in_trouble"})
    t.to_csv(TABLES / "round37_right.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(t.round(3).to_string(index=False))

    of = r[r["hive"] == "all three"].set_index("lamps")
    assert abs(of.loc["all", "other_colour"] - 0.3553) <= 0.001, "nothing here counts"
    sure, unsure = (float(t[(t["colour"] == 2) & (t["firm"] == f)]["in_trouble"].mean()) for f in (True, False))
    verdict = pd.DataFrame([{"rule": "U1 firm lamps that another healthy sound changes", "found": of.loc["firm", "other_colour"], "holds": bool(of.loc["firm", "other_colour"] <= STAYS)},
                            {"rule": "U2 hours whose lamp is firm", "found": of.loc["firm", "share"], "holds": bool(of.loc["firm", "share"] >= OF_USE)},
                            {"rule": "U3 firm red hours in trouble, more than the other red hours", "found": sure - unsure, "holds": bool(sure > unsure)}])
    verdict.to_csv(TABLES / "round37_verdict.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(verdict.round(4).to_string(index=False))
    print("the keeper is told which lamps are firm" if verdict["holds"].all() else "nothing changes")


if __name__ == "__main__":
    main()
