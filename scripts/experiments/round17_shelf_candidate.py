"""Round 17 (lần 41): the strongest model left on the shelf, on a farm it has never heard.

WHY. season_check.py (lần 40) read every model of the zoo again with the product's own score: own mark,
24-hour mean. One that had only been judged recording by recording, the pretrained CNN14 embedding under a
random forest, ranks above the shipped model on all three hard splits of SBCM (0.84 / 0.77 / 0.80 against
0.81 / 0.69 / 0.59). It was found by looking, among 15 models and 3 splits, so on SBCM it is a hypothesis
and nothing more. UrBAN 2022 (round 15) can test it once.

WRITTEN BEFORE ANY OF ITS SCORES ON URBAN WAS COMPUTED (2026-12-25).

Candidate: the zoo's recipe untouched. Mean CNN14 embedding of a one-minute recording, median imputer,
standard scaler, PCA to 128, random forest (400 trees, leaf 3, balanced subsample), three states, seed 42,
fitted on the 7,100 clips of the four SBCM hives. First it must give back its saved SBCM predictions.

Everything else is round 15 as it was: the same recordings with bee sound (the shipped model's own
gate), labels, mark (first 12 hours of 4 July), 24-hour mean, primary measure and resampling.

Primary: AUROC of the daily score, three hives pooled, 95 % interval from 2,000 resamples of hive-days
inside each (hive, label) cell. Also the difference from the shipped model on the same resamples.
Secondary: inside each hive and their mean; per recording without a mark; hive 6 in June (QL against NQ),
the only contrast inside one month.

Rules, fixed now:
  C1 "worth a confirming round": the primary interval lies above 0.5, AND the mean inside hives is above
     0.5, AND the difference from the shipped model is above 0.03.
  C2 "closed": the primary is below 0.5, or below the shipped model's 0.565.
  C3 anything else: "the measurement cannot tell".
  C4 In no case does the product change: rule 40 asks for five new dated loss events, UrBAN has two.
One run. No setting is changed after it. (The first run was not round 15 "as it was": it gave back that
round's daily scores only to 0.22, because the 39 recordings of 11 July were missing from the 24-hour means
of 12 July and the window let in one recording exactly 24 hours old. Both were put right, not the rules;
the primary was 0.463 before and is 0.467 after.)

    python scripts/experiments/round17_shelf_candidate.py score   # needs the audio: CNN14 on UrBAN, fit on SBCM
    python scripts/experiments/round17_shelf_candidate.py         # the table, from the scores kept in reports/tables
"""

from __future__ import annotations

import os
import sys
import wave
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts"), str(ROOT / "scripts" / "experiments")]
import round15_urban as r15  # noqa: E402

DATA = Path(os.environ.get("BEEHIVE_DATA_DIR", ROOT / "data"))
TABLES = ROOT / "reports" / "tables"
SCORES = TABLES / "round17_shelf_candidate_scores.csv"
RECIPE = {"model": "random_forest", "params": None, "pca": 128}


def urban() -> pd.DataFrame:
    """Round 15's recordings with bee sound, in the order of its table."""
    return pd.read_csv(TABLES / "round15_urban_recordings.csv", parse_dates=["time"])


def embed(rec: pd.DataFrame) -> np.ndarray:
    from beehive.audio import resample, split_windows
    from beehive.embed import Embedder

    cache = DATA / "tmp" / "round17_urban_cnn14.npy"
    if cache.is_file():
        return np.load(cache)
    net, out = Embedder("cnn14", "cpu"), []
    for i, r in enumerate(rec.itertuples()):
        path = DATA / "raw" / "urban" / "audio" / r.hive / f"{r.time:%d-%m-%Y_%Hh%M}_{r.hive}.wav"
        with wave.open(str(path)) as w:
            y = np.frombuffer(w.readframes(w.getnframes()), "<i2").astype(np.float32) / 32768.0
            sr = w.getframerate()
        out.append(net(split_windows(resample(y, sr))).mean(axis=0))
        if (i + 1) % 100 == 0:
            print(f"  {i + 1}/{len(rec)}", flush=True)
    cache.parent.mkdir(parents=True, exist_ok=True)
    np.save(cache, np.stack(out).astype(np.float32))
    return np.load(cache)


def score() -> None:
    """The candidate's reading of every recording, kept with the tables so the rest needs no audio."""
    rec = urban()
    X, table = sbcm()
    give_back_saved(X, table)
    p = fit(X, table["y_state"].to_numpy()).predict_proba(embed(rec))[:, 0]
    rec[["hive", "time"]].assign(p_queenright=p).to_csv(SCORES, index=False, float_format="%.5f", lineterminator="\n")


def fit(X: np.ndarray, y: np.ndarray):
    from beehive.ml import fit_model, make_pipeline

    return fit_model(make_pipeline(RECIPE["model"], RECIPE["params"], RECIPE["pca"]), X, y)


def alarm_logit(p: np.ndarray) -> np.ndarray:
    p = np.clip(1 - p, 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p))


def sbcm() -> tuple[np.ndarray, pd.DataFrame]:
    """The mean embedding of every SBCM clip, and whose clip it is."""
    from check_training import load

    return np.load(DATA / "processed" / "clip_cnn14.npy").astype(np.float32), load()[1]


def give_back_saved(X: np.ndarray, table: pd.DataFrame) -> None:
    """The recipe, fitted again with each hive left out, against the predictions saved by 03_ml.py zoo."""
    from beehive.config import STATE_KEYS
    from beehive.ml import proba_full

    saved = ROOT / "reports" / "predictions" / "ml_cnn14_random_forest_hive.csv"
    if not saved.is_file():
        print("no saved zoo predictions here: the give-back check is skipped")
        return
    old = pd.read_csv(saved).set_index("recording")["p_queenright"]
    worst = 0.0
    for hive in sorted(table["hive"].unique()):
        te = (table["hive"] == hive).to_numpy()
        p = proba_full(fit(X[~te], table["y_state"].to_numpy()[~te]), X[te], len(STATE_KEYS))[:, 0]
        new = pd.Series(p).groupby(table["recording"].to_numpy()[te]).mean()
        worst = max(worst, float((new - old.loc[new.index]).abs().max()))
    print(f"give-back: largest difference from the saved predictions {worst:.4f}")


def daily(rec: pd.DataFrame, raw: np.ndarray) -> pd.DataFrame:
    """Round 15's mark and 24-hour mean, from another model's raw scores."""
    parts = []
    for _, g in rec.assign(raw=raw).groupby("hive"):
        g = g.sort_values("time").copy()
        own = g["raw"] - g.loc[g["is_mark"], "raw"].mean()
        t, use = g["time"].to_numpy(), ~g["is_mark"].to_numpy()
        g["new_day"] = [own[use & (t <= now) & (now - t < np.timedelta64(24, "h"))].mean() if u else np.nan for now, u in zip(t, use)]
        parts.append(g)
    return pd.concat(parts, ignore_index=True)


def report(scores: Path = SCORES, out: Path = TABLES / "round17_shelf_candidate.csv") -> None:
    """The table of a candidate from its kept scores. Round 18 is judged by the same code."""
    rec = urban()
    kept_scores = pd.read_csv(scores, parse_dates=["time"]).rename(columns={"p_queenright": "candidate"})  # rec has the shipped model's own
    raw = alarm_logit(rec.merge(kept_scores, on=["hive", "time"], validate="1:1")["candidate"].to_numpy())
    check = daily(rec, rec["score_raw"].to_numpy())
    kept = ~check["is_mark"]
    print(f"round 15's own daily score given back: largest difference {np.nanmax(np.abs(check['new_day'] - check['day_score'])[kept]):.4f}")
    t = daily(rec, raw)
    t = t[t["label"].isin(["QL", "QR", "NQ"])].copy()  # the left-out days count in a 24-hour mean, never in a score
    t["y"] = (t["label"] == "QL").astype(int)
    scored, rows = t[~t["is_mark"]], []

    def row(name: str, part: pd.DataFrame, new: str, old: str) -> None:
        a, b = r15.auroc(part["y"], part[new]), r15.auroc(part["y"], part[old])
        rng, cells = np.random.default_rng(0), [[d for _, d in g.groupby("day")] for _, g in part.groupby(["hive", "label"])]
        draws = []
        for _ in range(r15.N_BOOT):
            s = pd.concat([days[j] for days in cells for j in rng.integers(0, len(days), len(days))])
            draws.append((r15.auroc(s["y"], s[new]), r15.auroc(s["y"], s[old])))
        d = np.array(draws)
        q = lambda v: np.nanpercentile(v, [2.5, 97.5])
        (lo, hi), (dlo, dhi) = q(d[:, 0]), q(d[:, 0] - d[:, 1])
        rows.append({"measure": name, "candidate": a, "ci_low": lo, "ci_high": hi, "shipped": b, "difference": a - b, "diff_low": dlo, "diff_high": dhi,
                     "alarm_n": int(part["y"].sum()), "calm_n": int((1 - part["y"]).sum())})
        print(f"{name:34s} candidate {a:.3f} [{lo:.3f}; {hi:.3f}]  shipped {b:.3f}  difference {a - b:+.3f} [{dlo:+.3f}; {dhi:+.3f}]")

    row("primary: daily score, pooled", scored, "new_day", "day_score")
    for hive, g in scored.groupby("hive"):
        row(f"inside {hive}", g, "new_day", "day_score")
    inside = [r for r in rows if r["measure"].startswith("inside")]
    rows.append({"measure": "mean inside hives", **{k: float(np.mean([r[k] for r in inside])) for k in ("candidate", "shipped", "difference")}})
    print(f"{'mean inside hives':34s} candidate {rows[-1]['candidate']:.3f}  shipped {rows[-1]['shipped']:.3f}")
    row("per recording, no mark", t, "raw", "score_raw")
    june = scored[(scored["hive"] == "HIVE-6") & (scored["time"] < "2022-07-01")]
    row("hive 6 in June, QL against NQ", june, "raw", "score_raw")
    pd.DataFrame(rows).to_csv(out, index=False, float_format="%.4f", lineterminator="\n")
    first, mean_inside = rows[0], rows[4]["candidate"]
    if first["ci_low"] > 0.5 and mean_inside > 0.5 and first["difference"] > 0.03:
        print("C1: worth a confirming round")
    elif first["candidate"] < 0.5 or first["candidate"] < first["shipped"]:
        print("C2: closed")
    else:
        print("C3: the measurement cannot tell")


if __name__ == "__main__":
    score() if sys.argv[1:] == ["score"] else report()
