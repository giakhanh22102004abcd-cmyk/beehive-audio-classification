"""Round 8 (lần 31): does the five-member ensemble of round 7 really beat the shipped recipe?

Round 7 saw it by accident (robust 0.675 against 0.605, one seed, outside the rule). This round
asks only that question, with the rule fixed first. No distillation, no choosing.

  control    C0  = shipped recipe: motion features, logistic C = 0.01 + random forest leaf 15.
  candidate  BIG = mean alarm probability of five members, all on three-state labels:
                   motion {logistic C=0.01, forest leaf 15, LightGBM 7 leaves}
                   + CNN14 embedding, PCA 128 {LightGBM 7 leaves, logistic C=0.01}.
Scored as the product (own mark of the first 12 h, causal 24-h mean), leave one hive out and
leave one recorder out, weakest = min(loss, recovery), robust = min over the two situations.
Three seeds for every seeded part (forest, LightGBM, PCA); the mean counts.
Paired bootstrap: whole days resampled 2000 times, both models scored on the same resample
(scores averaged over the seeds), share of resamples where BIG's weakest is above C0's.
External farm (Bulić 2026, ESP32): both fitted on the four SBCM hives, mean AUROC inside
(hive, station), sessions 1-2 dropped; CNN14 embeddings of the Bulić clips are computed here.

RULE, FIXED BEFORE THE RUN (2026-12-14). BIG is CONFIRMED only if ALL hold:
  1. robust(BIG) >= robust(C0) + 0.03
  2. weakest on "hive" and on "device" each >= C0 - 0.01
  3. on "device", BIG's weakest is above C0's in >= 90 % of the paired resamples
  4. Bulić(BIG) >= Bulić(C0 refitted here) - 0.01
Confirmed means "worth proposing": shipping it needs the 327 MB CNN14 network at run time,
which is the owner's decision. Not confirmed means the 0.675 of round 7 is recorded as luck.

Descriptive only, never used to choose (rule 13): each member alone, the three motion members
together, the two CNN14 members together.
"""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")  # the repository

import re, sys
from pathlib import Path

sys.path.insert(0, ROOT + "/src")
sys.path.insert(0, ROOT + "/scripts/experiments")
import numpy as np
import pandas as pd

from beehive.experiment import CONTRASTS, add_scores, per_recording, ranking
from beehive.evaluation import auroc
from beehive.features import clip_columns
from beehive.ml import fit_model, make_pipeline, proba_full
from round7_distill import K, MEMBERS, QR, SEEDS, TABLES, TMP, Lab, bulic_data, bulic_score, say, to3

SETS = {"C0 shipped recipe": (0, 1), "BIG five members": (0, 1, 2, 3, 4),
        "member motion logistic": (0,), "member motion forest": (1,), "member motion LightGBM": (2,),
        "member CNN14 LightGBM": (3,), "member CNN14 logistic": (4,),
        "motion trio": (0, 1, 2), "CNN14 pair": (3, 4)}
N_BOOT = 2000


def bulic_cnn14(meta: pd.DataFrame) -> np.ndarray:
    """Mean CNN14 embedding of the 5-s windows of every Bulić clip, as the store does for SBCM."""
    path = TMP / "bulic_cnn14.npy"
    if path.exists():
        return np.load(path)
    from beehive.audio import load, split_windows
    from beehive.embed import Embedder

    emb = Embedder("cnn14", "cpu")
    files = {p.name: p for p in Path(ROOT, "data/raw/bulic/data_sound").glob("session_*/*.wav")}
    out = np.stack([emb(split_windows(load(files[f]))).mean(axis=0) for f in meta["file"]]).astype(np.float32)
    np.save(path, out)
    return out


def weakest_of(rec: pd.DataFrame, column: str) -> float:
    return min(ranking(rec, column, ci=False, contrast=c)["auroc"] for c in ("loss", "recovery"))


def main() -> None:
    lab = Lab()
    n = len(lab.table)
    rows, smooth = [], {}
    for name, members in SETS.items():
        for protocol, folds in lab.folds.items():
            per_seed = []
            for seed in SEEDS:
                p = np.empty(n)
                for test, train in folds:
                    te = np.isin(lab.hive, test)
                    p[te] = np.mean([lab.member(mi, train, seed) for mi in members], axis=0)[te]
                rec = add_scores(per_recording(lab.table, to3(p)))
                row = {"model": name, "protocol": protocol, "seed": seed}
                for c in CONTRASTS:
                    r = ranking(rec, "score_smooth", ci=False, contrast=c)
                    row[c], row[f"{c}_within"] = r["auroc"], r["auroc_within_hive"]
                row["weakest"] = min(row["loss"], row["recovery"])
                for h, g in rec[~rec["baseline"] & rec["status"].isin((0, 1, 2))].groupby("hive"):
                    row[f"loss_{h}"] = auroc(g["y_alarm"].to_numpy(), g["score_smooth"].to_numpy())
                rows.append(row)
                per_seed.append(rec)
            base = per_seed[0].copy()
            base["score_smooth"] = np.mean([r["score_smooth"].to_numpy() for r in per_seed], axis=0)
            smooth[(name, protocol)] = base
            got = pd.DataFrame(rows[-len(SEEDS):])
            say(f"{name:24s} {protocol:6s}: loss {got['loss'].mean():.3f} recovery {got['recovery'].mean():.3f} weakest {got['weakest'].mean():.3f} (sd {got['weakest'].std():.3f})")
    runs = pd.DataFrame(rows)
    runs.to_csv(TABLES / "round8_big_confirm_runs.csv", index=False, float_format="%.4f")

    # paired bootstrap over days
    share = {}
    for protocol in lab.folds:
        a, b = smooth[("C0 shipped recipe", protocol)], smooth[("BIG five members", protocol)]
        assert (a["recording"].to_numpy() == b["recording"].to_numpy()).all()
        days, inv = np.unique(a["day"].to_numpy(), return_inverse=True)
        members = [np.flatnonzero(inv == i) for i in range(len(days))]
        rng = np.random.default_rng(0)
        diff = []
        for _ in range(N_BOOT):
            idx = np.concatenate([members[i] for i in rng.integers(0, len(days), len(days))])
            d = weakest_of(b.iloc[idx], "score_smooth") - weakest_of(a.iloc[idx], "score_smooth")
            if np.isfinite(d):
                diff.append(d)
        diff = np.array(diff)
        share[protocol] = {"share_above": float((diff > 0).mean()), "diff_median": float(np.median(diff)),
                           "diff_low": float(np.percentile(diff, 2.5)), "diff_high": float(np.percentile(diff, 97.5))}
        say(f"paired bootstrap {protocol}: BIG above C0 in {share[protocol]['share_above']:.1%}; difference median {share[protocol]['diff_median']:+.3f} "
            f"[{share[protocol]['diff_low']:+.3f}, {share[protocol]['diff_high']:+.3f}]")

    # external farm
    meta, Xb = bulic_data()
    XB = {"motion": Xb[:, clip_columns("motion")], "cnn14": bulic_cnn14(meta)}
    every = np.ones(n, bool)
    ext = {name: [] for name in SETS}
    for seed in SEEDS:
        p = {}
        for mi, (family, model, params, pca) in enumerate(MEMBERS):
            pipe = fit_model(make_pipeline(model, params, pca, seed), lab.X[family][every], lab.y, lab.hive)
            p[mi] = 1.0 - proba_full(pipe, XB[family], K)[:, QR]
        for name, members in SETS.items():
            ext[name].append(bulic_score(meta, np.mean([p[mi] for mi in members], axis=0)))
        say(f"Bulić seed {seed}: C0 {ext['C0 shipped recipe'][-1]:.3f}  BIG {ext['BIG five members'][-1]:.3f}")

    mean = runs.groupby(["model", "protocol"], sort=False)[["loss", "recovery", "weakest", "loss_within"]].mean().unstack("protocol")
    mean.columns = [f"{b}_{a}" for a, b in mean.columns]
    mean["robust"] = mean[["hive_weakest", "device_weakest"]].min(axis=1)
    mean["bulic"] = [float(np.mean(ext[m])) for m in mean.index]
    c0, big = mean.loc["C0 shipped recipe"], mean.loc["BIG five members"]
    checks = {
        "1 robust +0.03": bool(big["robust"] >= c0["robust"] + 0.03),
        "2 no situation worse by 0.01": bool(big["hive_weakest"] >= c0["hive_weakest"] - 0.01 and big["device_weakest"] >= c0["device_weakest"] - 0.01),
        "3 device above in 90% of resamples": bool(share["device"]["share_above"] >= 0.90),
        "4 Bulić not worse by 0.01": bool(big["bulic"] >= c0["bulic"] - 0.01),
    }
    verdict = "CONFIRMED" if all(checks.values()) else "NOT CONFIRMED: keep shipped recipe"
    mean["gain_robust"] = mean["robust"] - c0["robust"]
    out = mean.reset_index()
    out.to_csv(TABLES / "round8_big_confirm.csv", index=False, float_format="%.4f")
    pd.DataFrame([{"protocol": k, **v} for k, v in share.items()]).to_csv(TABLES / "round8_big_confirm_bootstrap.csv", index=False, float_format="%.4f")
    print(out.to_string(index=False, float_format="%.3f"), flush=True)
    print(runs[runs["model"].isin(("C0 shipped recipe", "BIG five members"))].groupby(["model", "protocol"], sort=False)[
        [c for c in runs.columns if re.match(r"loss_S\d", c)]].mean().round(3).to_string(), flush=True)
    for k, v in checks.items():
        print(f"  {k}: {'pass' if v else 'FAIL'}", flush=True)
    print("VERDICT:", verdict, flush=True)


if __name__ == "__main__":
    main()
