"""Round 26 (lần 50): how much of 0.81 hangs on the hour at which a colony is said to have accepted its new queen?

WHY. The hours of a hive are "trouble" from the removal of its queen until the colony has accepted the new one. The log of the data
set gives that hour to the second, but by its author's own account it was judged once a day, from a film of the caged queen
(docs/phan_bien.md, question 5). So the true hour may lie a day earlier, and a judgement can also come too soon. The hours around it
are called trouble or calm on a date that is only good to about a day, in what the model learned from and in what it is scored by.
Nobody has said how much that matters.

WHAT IS DONE. Three of the four hives have such an hour (S1, S4, S5; S3 never accepted its queen while it was recorded). It is moved
by -24, -12, +12 and +24 hours, in all three together and in each alone, and once the hours within 24 of it are left out altogether.
    scored again    the published scores of every hour, of models that never heard the hive, judged by the moved labels
    learned again   the shipped recipe fitted on the moved labels, each hive held out in turn, judged by the moved labels
The measure is the published one: the AUROC of the day's score, over the hours after the healthy sound; the same hours for every move.
Learned again also for the two harder splits (a recorder, a round of requeening held out), for -24 and +24 in all three hives.
Moving by nothing must give the published numbers, or the script stops.

RULES, FIXED BEFORE ANY OF THESE NUMBERS WAS SEEN (2026-12-27).
  L1 "0.81 does not hang on that hour", if none of the four moves of all three hives together changes the AUROC on an unheard hive by
     more than 0.03, scored again and learned again. 0.03 is the noise this project allows for (reports/chung_cat/quy_tac.md, rule 4).
  L2 If L1 fails, question 5 and the limits of the README say by how much. If it holds, question 5 says so, with the largest change.
  L3 The moves in one hive alone, the hours left out and the two harder splits are reported and decide nothing.
  L4 The model, its labels and its two lines stay as they are in any case. To take over an hour because it scores better would be to
     choose the label by the answer.
One run. No setting is changed after it.

    python scripts/experiments/round26_hour_of_acceptance.py           # about ten minutes on two cores, no audio needed
    python scripts/experiments/round26_hour_of_acceptance.py nothing   # only the move by nothing: does it give the published numbers?
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts")]
TABLES = ROOT / "reports" / "tables"
MOVES, NOISE = (-24, -12, 12, 24), 0.03            # hours; the most the AUROC may change
NEW_QUEEN, ACCEPTED = 2, 3                         # the two states on either side of that hour


def accepted_at() -> dict[str, pd.Timestamp]:
    hives = json.loads((ROOT / "web" / "static" / "data" / "hives.json").read_text(encoding="utf-8"))["hives"]
    return {h["id"]: pd.Timestamp(e["t"]) for h in hives for e in h["events"] if e["kind"] == "queen_accepted"}


def moved(rows: pd.DataFrame, hours: float, hives: list[str]) -> pd.DataFrame:
    """The same rows with the hour of acceptance moved in ``hives``: recordings that change sides change their labels."""
    out = rows.copy()
    for hive in hives:
        t = accepted_at()[hive] + pd.Timedelta(hours=hours)
        here = (out["hive"] == hive) & out["status"].isin([NEW_QUEEN, ACCEPTED])
        out.loc[here, "status"] = np.where(out.loc[here, "time"] < t, NEW_QUEEN, ACCEPTED)
    out["y_state"] = out["status"].map({0: 0, 1: 1, NEW_QUEEN: 2, ACCEPTED: 0}).astype(int)
    out["y_alarm"] = (out["y_state"] != 0).astype(int)
    return out


def near(rows: pd.DataFrame, hours: float = 24) -> np.ndarray:
    """The rows within ``hours`` of the acceptance in their hive."""
    out = np.zeros(len(rows), bool)
    for hive, t in accepted_at().items():
        out |= ((rows["hive"] == hive) & ((rows["time"] - t).abs() < pd.Timedelta(hours=hours))).to_numpy()
    return out


def main() -> None:
    from beehive.config import STATE_KEYS
    from beehive.experiment import add_scores, per_recording, ranking
    from beehive.ml import cross_validate
    from check_training import load

    report = json.loads((ROOT / "reports" / "final.json").read_text(encoding="utf-8"))
    published = {k: report["protocols"][k]["contrasts"]["all"]["auroc"] for k in ("hive", "device", "cohort")}
    x, table = load()
    rec = pd.read_csv(ROOT / "reports" / "predictions" / "final_hive.csv", parse_dates=["time"])
    three = sorted(accepted_at())
    auroc = lambda r: ranking(r, "score_smooth", ci=False)["auroc"]  # noqa: E731

    def learn(rows: pd.DataFrame, split: str, keep: np.ndarray | None = None) -> pd.DataFrame:
        t = rows.assign(y_state_rec=rows["y_state"])
        proba, _ = cross_validate(x, t["y_state"].to_numpy(), t, split, report["setting"]["model"], params=report["setting"]["params"], n_classes=len(STATE_KEYS), train_mask=keep)
        return add_scores(per_recording(t, proba))

    rows: list[dict] = []

    def put(how: str, split: str, hives: str, move: str, r: pd.DataFrame) -> None:
        a = auroc(r)
        rows.append({"how": how, "split": split, "hives": hives, "move_h": move, "hours": int((~r["baseline"]).sum()), "trouble": int(r.loc[~r["baseline"], "y_alarm"].sum()), "auroc": a, "change": a - published[split]})
        print(f"{how:14s} {split:7s} {hives:9s} {move:>9s}  {rows[-1]['hours']} hours, {rows[-1]['trouble']} trouble  AUROC {a:.4f}  {rows[-1]['change']:+.4f}", flush=True)

    put("scored again", "hive", "none", "0", moved(rec, 0, three))
    put("learned again", "hive", "none", "0", learn(moved(table, 0, three), "hive"))
    assert all(abs(r["change"]) < 0.005 for r in rows), "the move by nothing does not give the published numbers"
    if sys.argv[1:] == ["nothing"]:
        return

    for h in MOVES:
        put("scored again", "hive", "all three", f"{h:+d}", moved(rec, h, three))
        put("learned again", "hive", "all three", f"{h:+d}", learn(moved(table, h, three), "hive"))
        for hive in three:
            put("scored again", "hive", hive, f"{h:+d}", moved(rec, h, [hive]))
    r = learn(table, "hive", keep=~near(table))
    put("scored again", "hive", "all three", "left out", rec[~near(rec)])
    put("learned again", "hive", "all three", "left out", r[~near(r)])
    for split in ("device", "cohort"):
        for h in (-24, 24):
            put("learned again", split, "all three", f"{h:+d}", learn(moved(table, h, three), split))

    out = pd.DataFrame(rows)
    out.to_csv(TABLES / "round26_hour_of_acceptance.csv", index=False, float_format="%.4f", lineterminator="\n")
    ours = out[(out["split"] == "hive") & (out["hives"] == "all three") & (out["move_h"] != "left out")]
    verdict = pd.DataFrame([{"rule": f"L1 {how}: largest change of the AUROC", "found": g["change"].abs().max(), "at_most": NOISE} for how, g in ours.groupby("how", sort=False)])
    verdict["kept"] = verdict["found"] <= NOISE
    verdict.to_csv(TABLES / "round26_verdict.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\n" + verdict.round(4).to_string(index=False))
    print("\n0.81 " + ("does not hang on that hour" if verdict["kept"].all() else "hangs on that hour: say by how much"))


if __name__ == "__main__":
    main()
