"""Round 27 (lần 51): would one number of one band do as well as the whole model?

WHY. The shipped model reads 522 numbers of every minute and lets two learners vote. Yet 97 of 100 red hours go out when a single band,
300 to 600 Hz, is put back as it was in healthy days (scripts/10_why.py; docs/phan_bien.md, question 7). Whoever reads that will ask
what the other numbers are for. Loudness was tried as the simplest listener (lần 32: 0.51 for a lost queen); the band the model
leans on never was.

WHAT IS TRIED. Three numbers, nothing fitted. Each is the mean, over the minutes of a recording, of features the repository already
holds, for the band from 300 to 600 Hz only:
    unsteady   band_std     how much the level of the band goes up and down within five seconds, dB
    restless   band_flux    how much it changes from one 20 ms step to the next, dB
    rhythm     mod_300_600  how strongly it swells and fades 0.5 to 25 times a second, log energy
Each is treated exactly like the score of the model: minus its own mean over the healthy hours of the hive, then the mean of the last
24 hours. Whether more or less of it means trouble is read from the hives that are not being scored; nothing else is learned.

JUDGED BY the four published tests and their published AUROC: an unheard hive (0.81), recorder (0.69), round of requeening (0.59), and the
farm in Montréal (0.56, model and marks as in round 15; the direction comes from the four hives of California).
With the model's own scores put in the place of a number, the script must give those four back, or it stops.

RULES, FIXED BEFORE ANY OF THESE NUMBERS WAS SEEN (2026-12-27).
  O1 "One number is enough", if one of the three comes within 0.03 of the model, or above it, in all four tests. 0.03 is the noise this
     project allows for (reports/chung_cat/quy_tac.md, rule 4). Three are tried, so this favours the numbers, not the model.
  O2 If O1 holds, question 7 says so at once, the README says that a far simpler listener does as well on these hives, and the number
     goes into the queue of ideas for the day on which a model may be changed (rule 40). The shipped model stays.
  O3 If O1 fails, question 7 says by how much the best number falls short in each of the four tests, and where it does not.
  O4 The hives one by one and the intervals are reported and decide nothing. No fourth number is tried after this.
One run. (27/12/2026, 01:18: that run printed the numbers but left out the intervals O4 asks for. They were added after it, by the
bootstrap over days that every published interval uses; no number of the first run moved.)

    python scripts/experiments/round27_one_number.py           # a minute; Montréal needs the windows kept by round 22 (audio)
    python scripts/experiments/round27_one_number.py nothing   # only: do the model's own scores give the published numbers?
"""

from __future__ import annotations

import json
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts"), str(ROOT / "scripts" / "experiments")]
DATA = Path(os.environ.get("BEEHIVE_DATA_DIR", ROOT / "data"))
TABLES = ROOT / "reports" / "tables"
FARM = TABLES / "round27_one_number_urban_scores.csv"
SPLITS, NOISE = ("hive", "device", "cohort"), 0.03
NUMBERS = {"unsteady": "band_std_", "restless": "band_flux_", "rhythm": "mod_300_600_"}


def bands(lo: float, hi: float) -> np.ndarray:
    """The Mel bands whose centre lies between two frequencies."""
    import torch
    import torchaudio

    from beehive.config import F_MAX, F_MIN, N_MELS

    hz = lambda m: torchaudio.functional.functional._mel_to_hz(m, "slaney")  # noqa: E731
    mel = lambda f: torchaudio.functional.functional._hz_to_mel(f, "slaney")  # noqa: E731
    centre = hz(torch.linspace(mel(F_MIN), mel(F_MAX), N_MELS + 2))[1:-1].numpy()
    return np.flatnonzero((centre >= lo) & (centre < hi))


def columns() -> dict[str, np.ndarray]:
    """Which of the 322 numbers of a window belong to each of the three."""
    from beehive.features import acoustic_names

    names, inside = acoustic_names(), bands(300, 600)
    out = {k: np.array([names.index(f"{start}{b}") for b in inside]) for k, start in list(NUMBERS.items())[:2]}
    out["rhythm"] = np.array([i for i, n in enumerate(names) if n.startswith(NUMBERS["rhythm"])])
    assert len(out["rhythm"]) == 8 and len(inside) >= 4
    return out


def auroc(y: np.ndarray, s: np.ndarray) -> float:
    from beehive.evaluation import auroc as one

    return float(one(np.asarray(y), np.asarray(s)))


def by_day(rec: pd.DataFrame, raw: np.ndarray) -> np.ndarray:
    """The product's reading of any raw score: minus the hive's own healthy hours, then the mean of the last 24 hours (beehive.experiment.add_scores)."""
    from beehive.experiment import SMOOTH_HOURS, smooth_by_hive

    healthy = pd.Series(np.where(rec["baseline"], raw, np.nan)).groupby(rec["hive"].to_numpy()).transform("mean").to_numpy()
    return smooth_by_hive(rec, raw - healthy, SMOOTH_HOURS)


def california(raw: np.ndarray, rec: pd.DataFrame, split: str, turn: bool) -> tuple[float, dict[str, float], np.ndarray]:
    """AUROC of the day's score, all hives together and inside each, and the score; the direction is that of the hives not being scored."""
    day, y, use = by_day(rec, raw), rec["y_alarm"].to_numpy(), ~rec["baseline"].to_numpy()
    if turn:
        for g in rec[split].unique():
            here = (rec[split] == g).to_numpy()
            if auroc(y[use & ~here], day[use & ~here]) < 0.5:
                day = np.where(here, -day, day)
    return auroc(y[use], day[use]), {h: auroc(y[use & (rec["hive"] == h)], day[use & (rec["hive"] == h)]) for h in sorted(rec["hive"].unique())}, day


def spread(days: np.ndarray, y: np.ndarray, new: np.ndarray, old: np.ndarray) -> dict[str, float]:
    """95 % intervals of one score and of its lead over another: whole days are drawn, as for every published interval."""
    from beehive.evaluation import bootstrap_ci

    lead = lambda y, a, b: auroc(y, a) - auroc(y, b)  # noqa: E731
    (lo, hi), (dlo, dhi) = bootstrap_ci(auroc, days, y, new, n=1000), bootstrap_ci(lead, days, y, new, old, n=1000)
    return {"auroc": auroc(y, new), "ci_low": lo, "ci_high": hi, "lead": lead(y, new, old), "lead_low": dlo, "lead_high": dhi}


def montreal(farm: pd.DataFrame, raw: np.ndarray) -> tuple[float, float, pd.DataFrame]:
    """The same at the farm in Montréal, with the marks and the days of round 15: all hives, the mean inside a hive, and the hours."""
    import round17_shelf_candidate as r17

    t = r17.daily(farm, raw)
    t = t[t["label"].isin(["QL", "QR", "NQ"]) & ~t["is_mark"]].assign(y=lambda d: (d["label"] == "QL").astype(int))
    return auroc(t["y"], t["new_day"]), float(np.mean([auroc(g["y"], g["new_day"]) for _, g in t.groupby("hive")])), t


def model() -> dict:
    """The model's own scores in the place of a number must give back what is published; what they give is what a number is held against."""
    report = json.loads((ROOT / "reports" / "final.json").read_text(encoding="utf-8"))
    published = {k: report["protocols"][k]["contrasts"]["all"]["auroc"] for k in SPLITS}
    farm = pd.read_csv(TABLES / "round15_urban_recordings.csv", parse_dates=["time"])
    published["farm"] = float(pd.read_csv(TABLES / "round15_urban_summary.csv")["auroc"].iloc[0])
    day: dict[str, np.ndarray] = {}
    for split in SPLITS:
        own = pd.read_csv(ROOT / "reports" / "predictions" / f"final_{split}.csv", parse_dates=["time"])
        a, _, day[split] = california(own["score_raw"].to_numpy(), own, split, False)
        print(f"model, {split:7s} {a:.4f}   published {published[split]:.4f}")
        assert abs(a - published[split]) < 0.002
    a, inside, there = montreal(farm, farm["score_raw"].to_numpy())
    print(f"model, farm    {a:.4f}   published {published['farm']:.4f}")
    assert abs(a - published["farm"]) < 0.002
    return {"published": published, "farm": farm, "day": day, "farm_inside": inside, "farm_hours": there}


def recordings() -> pd.DataFrame:
    from beehive.experiment import baseline_mask

    rec = pd.read_csv(ROOT / "reports" / "predictions" / "final_hive.csv", parse_dates=["time"])
    assert (baseline_mask(rec) == rec["baseline"].to_numpy()).all()
    return rec


def hourly(rec: pd.DataFrame, table: pd.DataFrame, minutes: np.ndarray) -> np.ndarray:
    """One number per recording of ``rec``: the mean over its minutes."""
    return pd.Series(minutes).groupby(table["recording"].to_numpy()).mean().reindex(rec["recording"]).to_numpy()


def judge(m: dict, rec: pd.DataFrame, value: dict[str, np.ndarray], there: pd.DataFrame, stem: str) -> pd.DataFrame:
    """The table of the four tests, the intervals and the verdict for every number in ``value`` (California) and ``there`` (Montréal)."""
    rows = [{"number": "model", **m["published"], "farm_inside": m["farm_inside"], **{f"hive_{h}": v for h, v in california(rec["score_raw"].to_numpy(), rec, "hive", False)[1].items()}}]
    y, use, intervals = rec["y_alarm"].to_numpy(), ~rec["baseline"].to_numpy(), []
    for k in value:
        got = {s: california(value[k], rec, s, True) for s in SPLITS}
        sign = 1 if auroc(y[use], by_day(rec, value[k])[use]) >= 0.5 else -1
        pooled, inside, hours = montreal(m["farm"], sign * there[k].to_numpy())
        intervals += [{"number": k, "test": s, **spread(rec["day"].to_numpy()[use], y[use], got[s][2][use], m["day"][s][use])} for s in SPLITS]
        assert (hours[["hive", "time"]].to_numpy() == m["farm_hours"][["hive", "time"]].to_numpy()).all()
        days = (hours["hive"] + hours["day"].astype(str)).to_numpy()
        intervals.append({"number": k, "test": "farm", **spread(days, hours["y"].to_numpy(), hours["new_day"].to_numpy(), m["farm_hours"]["new_day"].to_numpy())})
        rows.append({"number": k, "more_means": "trouble" if sign > 0 else "calm", **{s: got[s][0] for s in SPLITS}, "farm": pooled, "farm_inside": inside, **{f"hive_{h}": v for h, v in got["hive"][1].items()}})
    out = pd.DataFrame(rows)[["number", "more_means", *SPLITS, "farm", "farm_inside", *[f"hive_{h}" for h in ("S1", "S3", "S4", "S5")]]]
    out.to_csv(TABLES / f"{stem}.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\n" + out.round(3).to_string(index=False))

    spreads = pd.DataFrame(intervals)
    spreads.to_csv(TABLES / f"{stem.split('_')[0]}_intervals.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\n" + spreads.round(3).to_string(index=False))

    tests = [*SPLITS, "farm"]
    short = out.set_index("number")[tests]
    verdict = pd.DataFrame([{"number": k, **{f"{t}_behind": short.loc["model", t] - short.loc[k, t] for t in tests}} for k in value])
    verdict["enough"] = (verdict[[f"{t}_behind" for t in tests]] <= NOISE).all(axis=1)
    verdict.to_csv(TABLES / f"{stem.split('_')[0]}_verdict.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\n" + verdict.round(3).to_string(index=False))
    print("\none number " + ("is enough here" if verdict["enough"].any() else "is not enough"))
    return verdict


def main() -> None:
    from beehive.features import clip_columns
    from check_training import load

    m = model()
    if sys.argv[1:] == ["nothing"]:
        return
    # the mean of the windows of a minute is the first half of its clip vector; "motion" keeps its columns in order
    x, table = load()
    at, cols, rec = {c: i for i, c in enumerate(clip_columns("motion"))}, columns(), recordings()
    value = {k: hourly(rec, table, x[:, [at[c] for c in cols[k]]].mean(1)) for k in NUMBERS}
    windows = DATA / "tmp" / "round22_urban_windows.npy"
    if windows.is_file():
        w = np.load(windows, mmap_mode="r")
        m["farm"][["hive", "time"]].assign(**{k: np.asarray(w[:, :, cols[k]]).mean((1, 2)) for k in NUMBERS}).to_csv(FARM, index=False, float_format="%.5f", lineterminator="\n")
    judge(m, rec, value, pd.read_csv(FARM), "round27_one_number")


if __name__ == "__main__":
    main()
