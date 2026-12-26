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
One run.

    python scripts/experiments/round27_one_number.py           # a few seconds; Montréal needs the windows kept by round 22 (audio)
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


def columns() -> dict[str, np.ndarray]:
    """Which of the 322 numbers of a window belong to each of the three."""
    import torchaudio

    from beehive.config import F_MAX, F_MIN, N_MELS
    from beehive.features import acoustic_names

    names = acoustic_names()
    hz = lambda m: torchaudio.functional.functional._mel_to_hz(m, "slaney")  # noqa: E731
    mel = lambda f: torchaudio.functional.functional._hz_to_mel(f, "slaney")  # noqa: E731
    import torch

    centre = hz(torch.linspace(mel(F_MIN), mel(F_MAX), N_MELS + 2))[1:-1].numpy()
    bands = np.flatnonzero((centre >= 300) & (centre < 600))
    out = {k: np.array([names.index(f"{start}{b}") for b in bands]) for k, start in list(NUMBERS.items())[:2]}
    out["rhythm"] = np.array([i for i, n in enumerate(names) if n.startswith(NUMBERS["rhythm"])])
    assert len(out["rhythm"]) == 8 and len(bands) >= 4
    return out


def auroc(y: np.ndarray, s: np.ndarray) -> float:
    from beehive.evaluation import auroc as one

    return float(one(np.asarray(y), np.asarray(s)))


def by_day(rec: pd.DataFrame, raw: np.ndarray) -> np.ndarray:
    """The product's reading of any raw score: minus the hive's own healthy hours, then the mean of the last 24 hours (beehive.experiment.add_scores)."""
    from beehive.experiment import SMOOTH_HOURS, smooth_by_hive

    healthy = pd.Series(np.where(rec["baseline"], raw, np.nan)).groupby(rec["hive"].to_numpy()).transform("mean").to_numpy()
    return smooth_by_hive(rec, raw - healthy, SMOOTH_HOURS)


def california(raw: np.ndarray, rec: pd.DataFrame, split: str, turn: bool) -> tuple[float, dict[str, float]]:
    """AUROC of the day's score, all hives together and inside each; the direction is that of the hives not being scored."""
    day, y, use = by_day(rec, raw), rec["y_alarm"].to_numpy(), ~rec["baseline"].to_numpy()
    if turn:
        for g in rec[split].unique():
            here = (rec[split] == g).to_numpy()
            if auroc(y[use & ~here], day[use & ~here]) < 0.5:
                day = np.where(here, -day, day)
    return auroc(y[use], day[use]), {h: auroc(y[use & (rec["hive"] == h)], day[use & (rec["hive"] == h)]) for h in sorted(rec["hive"].unique())}


def main() -> None:
    import round17_shelf_candidate as r17
    from beehive.experiment import baseline_mask
    from check_training import load

    report = json.loads((ROOT / "reports" / "final.json").read_text(encoding="utf-8"))
    published = {k: report["protocols"][k]["contrasts"]["all"]["auroc"] for k in SPLITS}
    farm = pd.read_csv(TABLES / "round15_urban_recordings.csv", parse_dates=["time"])
    published["farm"] = float(pd.read_csv(TABLES / "round15_urban_summary.csv")["auroc"].iloc[0])

    def montreal(raw: np.ndarray) -> tuple[float, float]:
        t = r17.daily(farm, raw)
        t = t[t["label"].isin(["QL", "QR", "NQ"]) & ~t["is_mark"]]
        inside = [auroc((g["label"] == "QL").astype(int), g["new_day"]) for _, g in t.groupby("hive")]
        return auroc((t["label"] == "QL").astype(int), t["new_day"]), float(np.mean(inside))

    # the model's own scores in the place of a number must give back what is published
    for split in SPLITS:
        own = pd.read_csv(ROOT / "reports" / "predictions" / f"final_{split}.csv", parse_dates=["time"])
        a, _ = california(own["score_raw"].to_numpy(), own, split, False)
        print(f"model, {split:7s} {a:.4f}   published {published[split]:.4f}")
        assert abs(a - published[split]) < 0.002
    a, _ = montreal(farm["score_raw"].to_numpy())
    print(f"model, farm    {a:.4f}   published {published['farm']:.4f}")
    assert abs(a - published["farm"]) < 0.002
    if sys.argv[1:] == ["nothing"]:
        return

    # the three numbers: the mean of the windows of a minute is the first half of its clip vector; "motion" keeps its columns in order
    from beehive.features import clip_columns

    x, table = load()
    at = {c: i for i, c in enumerate(clip_columns("motion"))}
    cols = columns()
    rec = pd.read_csv(ROOT / "reports" / "predictions" / "final_hive.csv", parse_dates=["time"])
    assert (baseline_mask(rec) == rec["baseline"].to_numpy()).all()
    value = {k: pd.Series(x[:, [at[c] for c in cols[k]]].mean(1)).groupby(table["recording"].to_numpy()).mean().loc[rec["recording"]].to_numpy() for k in NUMBERS}
    windows = DATA / "tmp" / "round22_urban_windows.npy"
    if windows.is_file():
        w = np.load(windows, mmap_mode="r")
        farm[["hive", "time"]].assign(**{k: np.asarray(w[:, :, cols[k]]).mean((1, 2)) for k in NUMBERS}).to_csv(FARM, index=False, float_format="%.5f", lineterminator="\n")
    kept = pd.read_csv(FARM)

    rows = [{"number": "model", **published, "farm_inside": montreal(farm["score_raw"].to_numpy())[1], **{f"hive_{h}": v for h, v in california(rec["score_raw"].to_numpy(), rec, "hive", False)[1].items()}}]
    for k in NUMBERS:
        got = {s: california(value[k], rec, s, True) for s in SPLITS}
        day, y, use = by_day(rec, value[k]), rec["y_alarm"].to_numpy(), ~rec["baseline"].to_numpy()
        sign = 1 if auroc(y[use], day[use]) >= 0.5 else -1
        pooled, inside = montreal(sign * kept[k].to_numpy())
        rows.append({"number": k, "more_means": "trouble" if sign > 0 else "calm", **{s: got[s][0] for s in SPLITS}, "farm": pooled, "farm_inside": inside, **{f"hive_{h}": v for h, v in got["hive"][1].items()}})
    out = pd.DataFrame(rows)[["number", "more_means", *SPLITS, "farm", "farm_inside", *[f"hive_{h}" for h in ("S1", "S3", "S4", "S5")]]]
    out.to_csv(TABLES / "round27_one_number.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\n" + out.round(3).to_string(index=False))

    tests = [*SPLITS, "farm"]
    short = out.set_index("number")[tests]
    verdict = pd.DataFrame([{"number": k, **{f"{t}_behind": short.loc["model", t] - short.loc[k, t] for t in tests}} for k in NUMBERS])
    verdict["enough"] = (verdict[[f"{t}_behind" for t in tests]] <= NOISE).all(axis=1)
    verdict.to_csv(TABLES / "round27_verdict.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\n" + verdict.round(3).to_string(index=False))
    print("\none number " + ("is enough here" if verdict["enough"].any() else "is not enough"))


if __name__ == "__main__":
    main()
