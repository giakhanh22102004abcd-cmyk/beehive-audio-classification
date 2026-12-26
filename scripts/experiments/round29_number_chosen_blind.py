"""Round 29 (lần 53): one number again, but chosen without the hives it is scored on.

WHY. In round 28 a single number, taken from the model's own strongest band, did better than the model on the four hives of California:
0.86 against 0.81 at an unheard hive, 0.69 at an unheard recorder and 0.59 in an unheard round of requeening. But that number was picked
after the group had looked at all four hives: first the band (scripts/10_why.py), then the way to measure it. A number picked by looking
is flattered by the looking, and nothing in round 28 says by how much. This round takes the looking out.

WHAT IS TRIED. A family of 24 numbers, as many as the configurations the shipped model was picked from (docs/phan_bien.md, question 16):
six frequency regions (beehive.features.REGIONS) times four ways of measuring how the sound of a region moves:
    apart      how far the twelve five-second pieces of a minute lie apart   (spread:band_mean)
    unsteady   how much the level goes up and down within five seconds       (mean:band_std)
    restless   how much it changes from one 20 ms step to the next           (mean:band_flux)
    rhythm     how strongly it swells and fades, 0.5 to 25 times a second    (mean:mod)
For every hive (recorder, round) that is left out, the number is chosen on the others alone: the one whose AUROC there lies farthest from
0.5; its direction and its unit (the spread of the calm hours) come from the others too. Everything else is the code of rounds 27 and 28:
minus the hive's own healthy hours, the mean of 24 hours, the published AUROC over all hives with one line. For Montréal the choice is
made on the four hives of California.

RULES, FIXED BEFORE ANY OF THESE FIGURES WAS SEEN (2026-12-27).
  R1 "It was not the looking", if the number chosen this way comes within 0.03 of the model, or above it, in all three tests in
     California (unheard hive, recorder, round).
  R2 If R1 holds, question 7 and the limits in the README say that one plain number, chosen without looking at the hive, does no worse
     than the model on these four hives, and it goes first into the queue of ideas for the day a model may be changed (rule 40). If R1
     fails, they say that the 0.86 of round 28 owes to the looking, and by how much.
  R3 Montréal is reported beside it and decides nothing: its own interval is too wide to tell anything (question 13).
  R4 The shipped model stays either way: four hives cannot choose between two listeners (rule 40), and P4 of round 28 holds.
  R5 Which number was chosen in each fold, the hives one by one and the intervals are reported and decide nothing. The family is not
     widened after this.
One run. (27/12/2026, 01:28. Written after it, and deciding nothing: ``noise`` asks how good a number looks that was picked from 24
columns of pure noise, on the hives it was picked on and on the hives left out.)

    python scripts/experiments/round29_number_chosen_blind.py         # a minute; Montréal needs the windows kept by round 22 (audio)
    python scripts/experiments/round29_number_chosen_blind.py noise   # a minute, no audio
"""

from __future__ import annotations

import sys

import numpy as np
import pandas as pd
import round27_one_number as r27

FARM = r27.TABLES / "round29_number_chosen_blind_urban_scores.csv"
WAYS = {"apart": ("spread", "band_mean_"), "unsteady": ("mean", "band_std_"), "restless": ("mean", "band_flux_"), "rhythm": ("mean", "mod_")}


def family() -> dict[str, tuple[str, np.ndarray]]:
    """Name of a number -> mean or spread between the windows of a minute, and its columns among the 322 of a window."""
    from beehive.features import REGIONS, acoustic_names

    names, out = acoustic_names(), {}
    for lo, hi in REGIONS:
        for way, (half, start) in WAYS.items():
            mine = [f"{start}{b}" for b in r27.bands(lo, hi)] if start != "mod_" else [n for n in names if n.startswith(f"mod_{lo}_{hi}_")]
            assert mine, (lo, hi, way)
            out[f"{way} {lo}-{hi} Hz"] = (half, np.array([names.index(n) for n in mine]))
    assert len(out) == 24
    return out


def choose(days: dict[str, np.ndarray], y: np.ndarray, on: np.ndarray) -> tuple[str, float]:
    """The number that tells the hours ``on`` apart best, and the factor that turns it into "more is trouble" in units of a calm hour."""
    far = {k: r27.auroc(y[on], d[on]) - 0.5 for k, d in days.items()}
    best = max(far, key=lambda k: abs(far[k]))
    return best, float(np.sign(far[best]) / days[best][on & (y == 0)].std())


def noise(times: int = 500) -> None:
    """The same choice among 24 columns that hold nothing: independent draws for every recording, read exactly like the real numbers."""
    rec = r27.recordings()
    y, use, rng = rec["y_alarm"].to_numpy(), ~rec["baseline"].to_numpy(), np.random.default_rng(0)
    reading = np.stack([r27.by_day(rec, one) for one in np.eye(len(rec))], axis=1)   # by_day is linear: its matrix, once
    rows = []
    for _ in range(times):
        days = dict(enumerate((reading @ rng.normal(size=(len(rec), 24))).T))
        for split in r27.SPLITS:
            score, where = np.empty(len(rec)), []
            for g in rec[split].unique():
                here = (rec[split] == g).to_numpy()
                best, factor = choose(days, y, use & ~here)
                score[here] = factor * days[best][here]
                where.append(r27.auroc(y[use & ~here], np.sign(factor) * days[best][use & ~here]))
            rows.append({"test": split, "where_chosen": float(np.mean(where)), "left_out": r27.auroc(y[use], score[use])})
        best, factor = choose(days, y, use)
        rows.append({"test": "looked at all four hives", "where_chosen": r27.auroc(y[use], factor * days[best][use]), "left_out": np.nan})
    t = pd.DataFrame(rows).groupby("test", sort=False).quantile([0.05, 0.5, 0.95]).rename_axis(["test", "quantile"]).reset_index()
    t.insert(1, "times", times)
    t.to_csv(r27.TABLES / "round29_noise.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(t.round(3).to_string(index=False))


def main() -> None:
    from beehive.features import acoustic_names, clip_columns
    from check_training import load

    m, rec, (x, table), numbers = r27.model(), r27.recordings(), load(), family()
    n, at = len(acoustic_names()), {c: i for i, c in enumerate(clip_columns("motion"))}
    days = {k: r27.by_day(rec, r27.hourly(rec, table, x[:, [at[c + n * (half == "spread")] for c in cols]].mean(1))) for k, (half, cols) in numbers.items()}
    windows = r27.DATA / "tmp" / "round22_urban_windows.npy"
    if windows.is_file():
        w = np.load(windows, mmap_mode="r")
        there = {k: (np.asarray(w[:, :, cols]).std(1) if half == "spread" else np.asarray(w[:, :, cols]).mean(1)).mean(1) for k, (half, cols) in numbers.items()}
        m["farm"][["hive", "time"]].assign(**there).to_csv(FARM, index=False, float_format="%.5f", lineterminator="\n")
    kept = pd.read_csv(FARM)

    y, use = rec["y_alarm"].to_numpy(), ~rec["baseline"].to_numpy()
    rows, chosen = [], []
    for split in r27.SPLITS:
        score = np.empty(len(rec))
        for g in rec[split].unique():
            here = (rec[split] == g).to_numpy()
            best, factor = choose(days, y, use & ~here)
            score[here] = factor * days[best][here]
            chosen.append({"test": split, "left_out": g, "number": best, "auroc_where_chosen": r27.auroc(y[use & ~here], np.sign(factor) * days[best][use & ~here]),
                           "auroc_left_out": r27.auroc(y[use & here], score[use & here])})
        inside = {f"hive_{h}": r27.auroc(y[use & (rec["hive"] == h)], score[use & (rec["hive"] == h)]) for h in sorted(rec["hive"].unique())}
        rows.append({"test": split, "model": m["published"][split], **r27.spread(rec["day"].to_numpy()[use], y[use], score[use], m["day"][split][use]), **inside})
    best, factor = choose(days, y, use)
    pooled, inside_farm, hours = r27.montreal(m["farm"], factor * kept[best].to_numpy())
    chosen.append({"test": "farm", "left_out": "Montréal", "number": best, "auroc_where_chosen": r27.auroc(y[use], np.sign(factor) * days[best][use]), "auroc_left_out": pooled})
    at_farm = (hours["hive"] + hours["day"].astype(str)).to_numpy()
    rows.append({"test": "farm", "model": m["published"]["farm"], **r27.spread(at_farm, hours["y"].to_numpy(), hours["new_day"].to_numpy(), m["farm_hours"]["new_day"].to_numpy())})
    out = pd.DataFrame(rows)
    out["behind"] = out["model"] - out["auroc"]
    out.to_csv(r27.TABLES / "round29_number_chosen_blind.csv", index=False, float_format="%.4f", lineterminator="\n")
    pd.DataFrame(chosen).to_csv(r27.TABLES / "round29_choices.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\n" + out.round(3).to_string(index=False) + "\n\n" + pd.DataFrame(chosen).round(3).to_string(index=False))
    print(f"\nMontréal, mean inside a hive: {inside_farm:.3f}, model {m['farm_inside']:.3f}")
    print("\nit was " + ("not " if (out.loc[out["test"].isin(r27.SPLITS), "behind"] <= r27.NOISE).all() else "") + "the looking")


if __name__ == "__main__":
    noise() if sys.argv[1:] == ["noise"] else main()
