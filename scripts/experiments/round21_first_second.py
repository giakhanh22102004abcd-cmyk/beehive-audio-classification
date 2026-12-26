"""Round 21 (lần 45): does the lamp depend on the second at which a recording begins?

WHY. The model hears a minute as twelve pieces of five seconds, cut from the first second on. Begin the same recording
two seconds later and every piece is another one, though the bees are the same. A recorder begins where it likes, and a
keeper may cut the start off a file. How far the score moves then was never measured.

HOW IT CAME UP, AND WHAT WAS SEEN BEFORE THIS FILE WAS WRITTEN (2026-12-26). While the program that records from
microphones (scripts/ghi_tieng.py) was tried with two of the page's examples, a recording gave another score than the
file it was played from. The sound was the same to 0.1 dB in every band; what differed was where the pieces began.
Moved by up to five seconds, one example scored between 1.10 and 1.32, the other between 0.74 and 1.17. The two lines of
the lamp stand 0.12 and 0.24 above the hive's own mark. Nothing else was looked at: no AUROC, no lamp.

WHAT IS MEASURED. The first minute of every SBCM recording (four hives, 1,222 recordings), from the 8 kHz store, read
from second 0, 0.5, 1 … 4.5 on: ten ways to begin, eleven pieces of five seconds each. Scored by the shipped recipe
fitted on the other three hives as published, so no hive is scored by a model that heard it. Then as the product scores:
minus the hive's own mark (first 12 hours), mean of the last 24 hours, the two shipped lines.

    one minute alone    how far the score of a recording moves between second 0 and another second
    any second          200 draws in which every recording, the healthy ones too, begins at a second of its own
    the same second     all recordings begin at the same second: ten rows

One minute an hour is less than the five the product asks for, so this is its worst case: over five minutes the moves
of the single minutes partly cancel. 200 recordings of UrBAN (16 kHz) go through the same under the shipped model; only
the move of the score is reported.

RULES, FIXED BEFORE ANY OF THESE NUMBERS WAS COMPUTED.
  B1 "the second does not matter to the lamp": in the median draw the AUROC (trouble against calm, four hives pooled,
     daily score) differs from the one at second 0 by at most 0.02, AND at most 10 % of the scored hours show another
     lamp.
  B2 If B1 fails, the README lists it among the limits, with the share of hours whose lamp hangs on it.
  B3 The move of one minute alone goes into docs/phan_bien.md in either case, beside "one recording is not enough".
  B4 Neither the model, its lines, nor the way the product cuts a recording changes in any case. Hearing every minute
     twice, 2.5 seconds apart, is measured too, and only written down for the day when the model may be changed.
One run. No setting is changed after it.

MENDED AFTER THE RUN (2026-12-26, the text above is as it was pushed before it, commit 0df8459). The columns
``lit_in_trouble`` and ``lit_in_calm`` took the state of a recording from a table in another order than the lamps. No
rule rests on them, and nothing else changed: the same scores and the same draws give the same AUROC and lamps.

    python scripts/experiments/round21_first_second.py          # the tables, from the scores kept in reports/tables
    python scripts/experiments/round21_first_second.py score    # hear everything again; needs the audio
"""

from __future__ import annotations

import json
import os
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "src"), str(ROOT / "scripts"), str(ROOT / "scripts" / "experiments")]
DATA = Path(os.environ.get("BEEHIVE_DATA_DIR", ROOT / "data"))
TABLES = ROOT / "reports" / "tables"
SCORES, FARM_SCORES = TABLES / "round21_first_second_scores.csv", TABLES / "round21_first_second_urban_scores.csv"
SECONDS = [k / 2 for k in range(10)]
NAMES = [f"s{s:.1f}" for s in SECONDS]
PIECES, DRAWS, SEED = 11, 200, 42


# ---------------------------------------------------------------- the sound
def row(job: tuple) -> np.ndarray:
    """One minute, begun at each of the ten seconds: (10, features)."""
    file, i, sr = job
    from beehive.audio import resample
    from beehive.config import SAMPLE_RATE, WINDOW_SAMPLES
    from beehive.features import Acoustic, acoustic_features, clip_columns, clip_vector

    global _TOOL
    if "_TOOL" not in globals():
        _TOOL = Acoustic("cpu")
    y = resample(np.array(np.load(file, mmap_mode="r")[i]) / np.float32(32767), sr)
    starts = [int(s * SAMPLE_RATE) + k * WINDOW_SAMPLES for s in SECONDS for k in range(PIECES)]
    f = acoustic_features(np.stack([y[a : a + WINDOW_SAMPLES] for a in starts]).astype(np.float32), _TOOL)
    return np.stack([clip_vector(g)[clip_columns("motion")] for g in f.reshape(len(SECONDS), PIECES, -1)]).astype(np.float32)


def hear(file: Path, sr: int, n: int, name: str) -> np.ndarray:
    out = []
    with ProcessPoolExecutor(max_workers=os.cpu_count()) as pool:
        for i, x in enumerate(pool.map(row, ((str(file), i, sr) for i in range(n)), chunksize=8)):
            out.append(x)
            if (i + 1) % 200 == 0:
                print(f"  {name} {i + 1}/{n}", flush=True)
    return np.stack(out)


def score() -> None:
    import joblib

    from beehive.config import SEED as FOLD_SEED
    from beehive.protocols import make_folds
    from check_training import load
    from round18_repeated_minutes import fit as fit_recipe
    from round19_compressed_files import farm_minutes, first_minutes

    every, table = load()
    mine = table.loc[table.sort_values("clip_id").drop_duplicates("recording").index].reset_index(drop=True)
    first_minutes(mine["clip_id"].to_numpy())
    x, p = hear(DATA / "tmp" / "round19_first_minutes.npy", 8000, len(mine), "SBCM"), np.empty((len(mine), len(NAMES)))
    for hive, train, _ in make_folds(table, "hive", table["y_state"].to_numpy(), seed=FOLD_SEED):
        test, model = np.flatnonzero(mine["hive"].to_numpy() == hive), fit_recipe(every, table, train)
        for k in range(len(NAMES)):
            p[test, k] = 1 - model.predict_proba(x[test, k])[:, 0]
        print(f"  scored without {hive}: {len(test)} recordings", flush=True)
    mine[["recording"]].join(pd.DataFrame(p, columns=NAMES)).to_csv(SCORES, index=False, float_format="%.5f", lineterminator="\n")

    rec, _ = farm_minutes()
    u = hear(DATA / "tmp" / "round19_urban_minutes.npy", 16000, len(rec), "UrBAN")
    shipped = joblib.load(ROOT / "models" / "nghe_to" / "gbm.joblib")["state"]
    q = pd.DataFrame({name: 1 - shipped.predict_proba(u[:, k])[:, 0] for k, name in enumerate(NAMES)})
    rec[["hive", "time"]].join(q).to_csv(FARM_SCORES, index=False, float_format="%.5f", lineterminator="\n")


# ---------------------------------------------------------------- what the scores say
def tables() -> None:
    from beehive.experiment import add_scores, logit, ranking
    from check_training import FOLDER
    from round19_compressed_files import lamps

    rules = json.loads((ROOT / "models" / "nghe_to" / "card.json").read_text(encoding="utf-8"))["rules"]
    rec = pd.read_csv(FOLDER / "sbcm_recordings.csv", parse_dates=["time"])
    rec["day"], rec["y_alarm"] = rec["hive"] + "_" + rec["time"].dt.strftime("%Y-%m-%d"), rec["status"].isin([1, 2]).astype(int)
    p = pd.read_csv(SCORES).set_index("recording").loc[rec["recording"], NAMES].to_numpy()

    def product(now: np.ndarray) -> tuple[float, np.ndarray, np.ndarray, np.ndarray]:
        t = add_scores(rec.assign(p_alarm=now))   # in the order of hive and time, which is not that of ``rec``
        return ranking(t, "score_smooth", ci=False)["auroc"], lamps(t["score_smooth"].to_numpy(), rules), ~t["baseline"].to_numpy(), t["y_alarm"].to_numpy()

    left, lamp, scored, y = product(p[:, 0])
    rows, rng, n = [], np.random.default_rng(SEED), np.arange(len(p))

    def judge(how: str, second: str, now: np.ndarray, twice: bool = False) -> dict:
        a, colour, *_ = product(now)
        return {"how": how, "second": second, "heard_twice": twice, "auroc": a, "auroc_change": a - left, "other_lamp": (colour != lamp)[scored].mean(),
                "lit_in_trouble": (colour > 0)[scored & (y == 1)].mean(), "lit_in_calm": (colour > 0)[scored & (y == 0)].mean()}

    half = len(NAMES) // 2      # 2.5 seconds on
    rows += [judge("the same second", name, p[:, k]) for k, name in enumerate(NAMES)]
    rows += [judge("the same second", name, (p[:, k] + p[:, k + half]) / 2, True) for k, name in enumerate(NAMES[:half])]
    for twice in (False, True):
        draws = []
        for _ in range(DRAWS):
            k = rng.integers(len(NAMES), size=len(p))
            draws.append(judge("any second", "", (p[n, k] + p[n, (k + half) % len(NAMES)]) / 2 if twice else p[n, k], twice))
        d = pd.DataFrame(draws)
        for q in (0.05, 0.5, 0.95):
            rows.append({"how": "any second", "second": f"quantile {q}", "heard_twice": twice, **d.drop(columns=["how", "second", "heard_twice"]).quantile(q).to_dict()})
        if not twice:
            change, other = d["auroc_change"].abs().median(), d["other_lamp"].median()
    t = pd.DataFrame(rows)
    t.to_csv(TABLES / "round21_first_second.csv", index=False, float_format="%.4f", lineterminator="\n")
    print(t.round(3).to_string(index=False))
    print(f"\nB1: median change of the AUROC {change:.4f} (at most 0.02), other lamp {other:.4f} (at most 0.10): "
          f"{'the second does not matter to the lamp' if change <= 0.02 and other <= 0.10 else 'B2, part of the lamp hangs on it'}")

    moves = []
    for name, q in (("SBCM", p), ("UrBAN", pd.read_csv(FARM_SCORES)[NAMES].to_numpy())):
        z = logit(q)
        for what, m in (("between second 0 and another", np.abs(z[:, 1:] - z[:, :1]).ravel()), ("between the lowest and the highest of ten", z.max(1) - z.min(1))):
            moves.append({"farm": name, "recordings": len(q), "move": what, "median": np.median(m), "p90": np.quantile(m, 0.9), "largest": m.max()})
    m = pd.DataFrame(moves)
    m.to_csv(TABLES / "round21_first_second_moves.csv", index=False, float_format="%.4f", lineterminator="\n")
    print("\none minute alone, the move of its score:\n" + m.round(3).to_string(index=False))


if __name__ == "__main__":
    if sys.argv[1:] == ["score"]:
        score()
    tables()
