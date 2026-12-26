"""Round 21, read again after its numbers were seen: what moves the score, and what a keeper would notice.

Round 21 (round21_first_second.py, rules fixed before its run) found that at one minute an hour part of the lamp hangs on
the second at which a recording begins. This file was written after that (2026-12-26). It decides nothing; it looks for the
reason and puts the finding into the keeper's terms.

    verdict       the two numbers that rule B1 asks for. The run printed them and kept only their quantiles.
    switch-on     the level of the first moments of every SBCM recording against the rest of its minute. They all open
                  with a thump of 0.4 s: the recorder being switched on. Only a recording read from second 0 holds it.
    by second     the mean score of calm and of troubled minutes, for each of the ten seconds
    two copies    the same hours recorded twice, each recording begun at a random second after the thump (0.5 to 4.5).
                  How many hours get two different lamps, how many of those the product itself calls "not certain"
                  (less than ``monitor_margin`` from a line), and what the station would have sent to the phone.

"One minute" is measured: these are the scores of round 21. "Five minutes" is an estimate, since only the first minute of
every recording was read at ten seconds: each real minute keeps its published score (round 20) and moves by as much as the
first minute of its recording moved, drawn anew for every minute. That the minutes move independently is assumed.

    python scripts/experiments/round21b_after.py          # from the scores kept in reports/tables
    python scripts/experiments/round21b_after.py level    # the switch-on table too; needs the audio of round 19
"""

from __future__ import annotations

import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts"), str(ROOT / "scripts" / "experiments")]
from round21_first_second import DATA, NAMES, SCORES, TABLES  # noqa: E402
from round21_first_second import DRAWS as R21_DRAWS  # noqa: E402
from round21_first_second import SEED as R21_SEED  # noqa: E402

DRAWS, SEED = 100, 42
expit = lambda z: 1 / (1 + np.exp(-z))  # noqa: E731


def level() -> None:
    x, step = np.load(DATA / "tmp" / "round19_first_minutes.npy", mmap_mode="r"), 800   # 0.1 s at 8 kHz
    loud = lambda a: 20 * np.log10(np.sqrt((np.asarray(a, np.float32) ** 2).mean(-1)) + 0.5)  # noqa: E731
    head, rest = loud(np.array(x[:, : 6 * step]).reshape(len(x), -1, step)), loud(x[:, 5 * 8000 :])
    rows = [{"from_s": k / 10, "to_s": (k + 1) / 10, **{n: np.quantile(head[:, k] - rest, q) for n, q in (("median_db", 0.5), ("p10_db", 0.1), ("p90_db", 0.9))}} for k in range(6)]
    t = pd.DataFrame(rows).assign(recordings=len(x))
    t.to_csv(TABLES / "round21_switch_on.csv", index=False, float_format="%.1f", lineterminator="\n")
    print("level against seconds 5 to 60 of the same minute\n" + t.round(1).to_string(index=False))


def verdict() -> None:
    """The first 200 draws of round 21 again, from the same seed, against second 0."""
    from beehive.experiment import add_scores, ranking
    from check_training import FOLDER
    from round19_compressed_files import lamps

    rules = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
    rec = pd.read_csv(FOLDER / "sbcm_recordings.csv", parse_dates=["time"])      # in the order the run had
    rec["y_alarm"] = rec["status"].isin([1, 2]).astype(int)
    p, rng = pd.read_csv(SCORES).set_index("recording").loc[rec["recording"], NAMES].to_numpy(), np.random.default_rng(R21_SEED)

    def product(now: np.ndarray) -> tuple[float, np.ndarray]:
        t = add_scores(rec.assign(p_alarm=now))
        return ranking(t, "score_smooth", ci=False)["auroc"], lamps(t["score_smooth"].to_numpy(), rules)[~t["baseline"].to_numpy()]

    left, lamp = product(p[:, 0])
    draws = [product(p[np.arange(len(p)), rng.integers(len(NAMES), size=len(p))]) for _ in range(R21_DRAWS)]
    change, other = np.median([abs(a - left) for a, _ in draws]), np.median([(c != lamp).mean() for _, c in draws])
    kept = pd.read_csv(TABLES / "round21_first_second.csv").query("how == 'any second' and second == 'quantile 0.5' and not heard_twice")["other_lamp"].item()
    assert abs(other - kept) < 1e-4, (other, kept)      # these are the draws of the run
    t = pd.DataFrame([{"rule": "B1", "what": what, "at_most": limit, "found": found, "kept": found <= limit}
                      for what, limit, found in (("median change of the AUROC", 0.02, change), ("median share of hours with another lamp", 0.10, other))])
    t.to_csv(TABLES / "round21_verdict.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(t.round(4).to_string(index=False) + "\n")


def tables() -> None:
    from beehive.experiment import add_scores, logit
    from beehive.inference import monitor
    from beehive.station import flash
    from check_training import FOLDER
    from round19_compressed_files import lamps

    rules = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
    rec = pd.read_csv(FOLDER / "sbcm_recordings.csv", parse_dates=["time"]).sort_values(["hive", "time"]).reset_index(drop=True)
    rec["y_alarm"] = rec["status"].isin([1, 2]).astype(int)
    z = logit(pd.read_csv(SCORES).set_index("recording").loc[rec["recording"], NAMES].to_numpy())
    y = rec["y_alarm"].to_numpy()
    by = pd.DataFrame({"second": NAMES, "calm": z[y == 0].mean(0), "trouble": z[y == 1].mean(0)})
    by.to_csv(TABLES / "round21_by_second.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("mean score by the second at which the minute begins\n" + by.round(3).to_string(index=False))

    s = pd.read_csv(TABLES / "round20_minutes_per_hour_scores.csv")
    real = logit(s[s["repeats"] == 0].pivot(index="recording", columns="minute", values="p_trouble").reindex(rec["recording"]).to_numpy())
    later = z[:, 1:]      # after the thump
    move, n, rng = later - later.mean(1, keepdims=True), np.arange(len(rec)), np.random.default_rng(SEED)
    none = np.isnan(real).all(1)      # two recordings hold nothing but repeats: their first minute stands in
    real[none, 0] = later[none].mean(1)

    def once(minutes: int) -> np.ndarray:
        if minutes == 1:
            return expit(later[n, rng.integers(later.shape[1], size=len(rec))])
        return np.nanmean(expit(real + move[n[:, None], rng.integers(move.shape[1], size=real.shape)]), 1)

    events = {h["id"]: next(e["t"] for e in h["events"] if e["kind"] == "queen_removed")
              for h in json.loads((ROOT / "web" / "static" / "data" / "hives.json").read_text(encoding="utf-8"))["hives"]}

    def phone(p: np.ndarray, base: np.ndarray) -> tuple[int, int, float]:
        """What the station would have sent: reminders, how many for nothing, hours to the slowest right one (nan: a loss never told)."""
        told = wrong = 0
        waits = []
        for hive, g in rec.assign(z=logit(p), base=base).groupby("hive"):
            times = g["time"].dt.strftime("%Y-%m-%dT%H:%M").tolist()
            rung = flash(monitor([{"t": t, "score_raw": v, "mark": bool(b)} for t, v, b in zip(times, g["z"], g["base"])], rules)["series"], rules["monitor_min_recordings"])
            truth, warned = dict(zip(times, g["status"])), [t for t, c in rung if c != "ok"]
            right = [t for t in warned if truth[t] in (1, 2)]
            told, wrong = told + len(warned), wrong + len(warned) - len(right)
            waits.append((datetime.fromisoformat(right[0]) - datetime.fromisoformat(events[hive])).total_seconds() / 3600 if right else np.nan)
        return told, wrong, max(waits) if not np.isnan(waits).any() else np.nan

    rows = []
    for minutes in (1, 5):
        colour, close, day, sent = [], [], [], []
        for _ in range(DRAWS):
            p = once(minutes)
            t = add_scores(rec.assign(p_alarm=p))
            use, d = ~t["baseline"].to_numpy(), t["score_smooth"].to_numpy()
            colour.append(lamps(d, rules)[use])
            close.append(np.minimum(np.abs(d - rules["monitor_watch"]), np.abs(d - rules["monitor_threshold"]))[use] < rules["monitor_margin"])
            day.append(d[use])
            sent.append(phone(p, t["baseline"].to_numpy()))
        pairs = [(colour[i] != colour[i + 1]) for i in range(0, DRAWS, 2)]      # fifty pairs, no draw used twice
        other, unsure = np.array([q.mean() for q in pairs]), [close[2 * i][q].mean() for i, q in enumerate(pairs) if q.any()]
        told, wrong, wait = np.array(sent, float).T
        rows.append({"minutes": minutes, "how": "measured" if minutes == 1 else "estimated", "other_lamp": np.median(other), "other_lamp_p5": np.quantile(other, 0.05),
                     "other_lamp_p95": np.quantile(other, 0.95), "of_those_called_not_certain": np.mean(unsure), "called_not_certain_at_all": np.mean(close),
                     "day_score_sd": np.median(np.std(day, 0)), "reminders": np.median(told), "reminders_p5": np.quantile(told, 0.05), "reminders_p95": np.quantile(told, 0.95),
                     "for_nothing": np.median(wrong), "for_nothing_p5": np.quantile(wrong, 0.05), "for_nothing_p95": np.quantile(wrong, 0.95),
                     "all_four_losses_told": np.mean(~np.isnan(wait)), "slowest_hours": np.nanmedian(wait)})
    t = pd.DataFrame(rows)
    t.to_csv(TABLES / "round21_two_copies.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\nthe same hours recorded twice, begun at two random seconds\n" + t.round(3).T.to_string(header=False))


if __name__ == "__main__":
    if sys.argv[1:] == ["level"]:
        level()
    verdict()
    tables()
