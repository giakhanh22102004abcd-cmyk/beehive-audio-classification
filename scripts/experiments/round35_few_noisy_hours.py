"""Round 35 (lần 59): a few noisy hours in the healthy sound. How many can be borne, and would the median bear more than the mean?

WHY. Round 34 found that the healthy sound recorded in noise is the worst of all: the lamp is wrong in up to 74 of 100 hours ever after. There all
twelve healthy hours were noisy. A keeper asks the next question: the pump ran for an hour or two that day, must I record it all again? And a
statistician asks why the hive's own mark is a mean, which one bad hour can move, and not a median.

HOW. From the scores kept by rounds 22 and 34; nothing is heard again. The healthy hours of a hive are its first twelve. K of them in a row, K = 1, 2,
3, 4 or 6, are exchanged for the same hours in the noise, as loud as the bees: an engine, a road, voices (round 34), rain, wind (round 22). Every
place that K hours in a row can take is tried, so that nobody picks a lucky one; the share is the mean over all places, over all scored hours of the
four hives. The hours after the mark are always the clean ones. A lamp is wrong when it shows another colour than with the clean healthy sound read
in the same way.

RULES, FIXED BEFORE ANY OF THIS WAS WORKED OUT (2026-12-27).
  M1 The guides say how many noisy hours in twelve can be borne: the largest K at which, with the product's mean, none of the five noises puts more
     than 10 % of the scored hours wrong. If not even one hour can be borne, they say so.
  M2 The median is worth keeping in mind if it bears a larger K than the mean by the same measure, and if on clean recordings it reads as well as the
     mean: an AUROC at most 0.01 lower.
  M3 Even then nothing in the product changes now. The mark is part of what was published (0.81), and the four hives have been looked at too often to
     choose by. The median is written down for the next model, which waits for five new dated losses; else it is written down as tried.
  M4 The clean hours with the mean must give the AUROC of round 25 again (within 0.005), else the run counts for nothing (rule 55).
One run. No setting is changed after it.

NOTICED AFTERWARDS. The rules say "its first twelve", but S5 lost its queen after two. With K = 2 all of its healthy hours are noisy, and beyond that it adds
scored hours and no wrong lamp, so the shares of K > 2 stand a little low. The run is kept as it was. ``by_hive`` works the same thing out hive by hive and
for the three hives that have all twelve, and adds what leaving K clean hours out does with no noise at all. Nothing is decided by it.

    python scripts/experiments/round35_few_noisy_hours.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts"), str(ROOT / "scripts" / "experiments")]
TABLES = ROOT / "reports" / "tables"
NOISES = {"engine": ("round34_noise_of_people_scores.csv", "engine+0"), "road": ("round34_noise_of_people_scores.csv", "road+0"), "voices": ("round34_noise_of_people_scores.csv", "voices+0"),
          "rain": ("round22_rain_and_wind_scores.csv", "rain+0"), "wind": ("round22_rain_and_wind_scores.csv", "wind+0")}
HOURS, BAR = (1, 2, 3, 4, 6), 0.10
MARKS = {"mean": np.mean, "median": np.median}


def main() -> None:
    from beehive.evaluation import auroc
    from beehive.experiment import baseline_mask, logit
    from check_training import FOLDER
    from round22_rain_and_wind import read

    rules = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
    rec = pd.read_csv(FOLDER / "sbcm_recordings.csv", parse_dates=["time"]).sort_values(["hive", "time"]).reset_index(drop=True)
    y = rec["status"].isin([1, 2]).to_numpy()
    mark, hive = baseline_mask(rec.assign(y_alarm=y.astype(int))), rec["hive"].to_numpy()
    t = rec["time"].to_numpy().astype("datetime64[s]").astype(np.int64)

    def scores(table: str, version: str) -> np.ndarray:
        kept = pd.read_csv(TABLES / table).set_index(["version", "recording"]).loc[version].loc[rec["recording"]]
        return np.where(kept["nobee_share"] >= rules["nobee_share"], np.nan, logit(kept["p_trouble"].to_numpy()))

    clean = {table: scores(table, "clean") for table, _ in NOISES.values()}
    noisy = {name: scores(*where) for name, where in NOISES.items()}
    lines = np.array([rules["monitor_watch"], rules["monitor_threshold"]])
    who = [np.flatnonzero(hive == h) for h in np.unique(hive)]
    lamp = lambda day, own: (day[:, None] - own >= lines).sum(1)  # noqa: E731

    rows, found = [], {}
    for how, middle in MARKS.items():
        day, own_of = {}, {}
        for table, z in clean.items():      # the mean of every day before the hive's own mark is taken off
            raw = np.full(len(t), np.nan)
            for k, at in enumerate(who):
                _, less = read(t[at], mark[at], z[at], z[at], rules)
                raw[at] = less + np.nanmean(z[at][mark[at]])
                own_of[table, k] = middle(z[at][mark[at]])
            day[table] = raw
        z0 = next(iter(clean))
        less = np.concatenate([day[z0][at] - own_of[z0, k] for k, at in enumerate(who)])
        order = np.concatenate(who)
        seen = np.isfinite(less)
        found[how] = auroc(y[order][seen].astype(int), less[seen])
        for name, (table, _) in NOISES.items():
            for hours in HOURS:
                wrong, scored = 0.0, 0
                for k, at in enumerate(who):
                    healthy = at[mark[at]]
                    heard = day[table][at][np.isfinite(day[table][at])]
                    first = lamp(heard, own_of[table, k])
                    places = range(len(healthy) - hours + 1)
                    for s in places:
                        z = clean[table][healthy].copy()
                        z[s : s + hours] = noisy[name][healthy[s : s + hours]]
                        wrong += (lamp(heard, middle(z)) != first).sum() / len(places)
                    scored += len(heard)
                rows.append({"mark": how, "noise": name, "hours": hours, "of": int(mark[who[0]].sum()), "other_colour": wrong / scored})
    r = pd.DataFrame(rows)
    r.to_csv(TABLES / "round35_few_noisy_hours.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(r.pivot_table(index=["mark", "noise"], columns="hours", values="other_colour", sort=False).round(3).to_string())
    known = pd.read_csv(TABLES / "round25_automatic_volume.csv").iloc[0]["auroc"]
    print(f"clean AUROC: mean {found['mean']:.4f}, median {found['median']:.4f}; round 25 gave {known:.4f}")
    assert abs(found["mean"] - known) <= 0.005, "nothing here counts"
    worst = r.groupby(["mark", "hours"])["other_colour"].max()
    borne = {how: max((h for h in HOURS if all(worst[how, g] <= BAR for g in HOURS if g <= h)), default=0) for how in MARKS}
    better = borne["median"] > borne["mean"] and found["median"] >= found["mean"] - 0.01
    verdict = [{"rule": f"M1 noisy hours in twelve that can be borne, {how}", "found": borne[how]} for how in MARKS] + [{"rule": f"M2 AUROC on clean recordings, {how}", "found": found[how]} for how in MARKS]
    verdict.append({"rule": "M2 the median is kept in mind for the next model", "found": float(better)})
    pd.DataFrame(verdict).to_csv(TABLES / "round35_verdict.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(pd.DataFrame(verdict).round(4).to_string(index=False))

    # looked at afterwards: hive by hive, and what the choice of hours does by itself
    seen_later = []
    for k, at in enumerate(who):
        healthy = at[mark[at]]
        for name, (table, _) in {**NOISES, "left out, no noise": NOISES["engine"]}.items():
            z, heard = clean[table][healthy], day[table][at][np.isfinite(day[table][at])]
            for how, middle in MARKS.items():
                first = lamp(heard, middle(z))
                for hours in (h for h in HOURS if h < len(healthy)):
                    other = []
                    for s in range(len(healthy) - hours + 1):
                        some = np.arange(s, s + hours)
                        own = middle(np.delete(z, some)) if name not in NOISES else middle(np.where(np.isin(np.arange(len(z)), some), noisy[name][healthy], z))
                        other.append(np.mean(lamp(heard, own) != first))
                    seen_later.append({"mark": how, "noise": name, "hive": rec["hive"][at[0]], "healthy_hours": len(healthy), "hours": hours, "scored": len(heard), "other_colour": np.mean(other)})
    each = pd.DataFrame(seen_later)
    full = each[each["healthy_hours"] == each["healthy_hours"].max()]
    three = full.assign(w=full["other_colour"] * full["scored"]).groupby(["mark", "noise", "hours"], sort=False)[["w", "scored"]].sum().reset_index()
    three = three.assign(hive="the three with twelve", healthy_hours=12, other_colour=three["w"] / three["scored"])
    pd.concat([each, three[each.columns]]).to_csv(TABLES / "round35_by_hive.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(three.pivot_table(index=["mark", "noise"], columns="hours", values="other_colour", sort=False).round(3).to_string())


if __name__ == "__main__":
    main()
