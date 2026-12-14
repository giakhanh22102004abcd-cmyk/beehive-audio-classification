"""Round 13b (lần 36, addendum): two controls the code review of round 13 asked for.

WRITTEN BEFORE ANY ROUND 13 (v3) NUMBER WAS READ, 2026-12-14, while that run was still going.

A. The 2019 cut in the paper's unit. Nolasco et al. 2019 score one 10-minute file per sample
   (MFCC averaged over the file), and 0.91 / 0.94 are means of the two hive-independent folds.
   Round 13 scores 10-second units, one direction per row. Here the same fits (fit N1 score N3
   paper days; fit N3 paper days score N1) are scored per file: the mean of the unit scores of
   each file, AUROC over files; and the mean of the two directions. Recipes mfcc_svm and motion.
   Reading, fixed now: if mfcc_svm per file, mean of directions, is 0.85 or more, this cache
   reproduces the paper's level and the "other days" rows of round 13 speak to the paper's number.
   If it is below 0.75, this pipeline does not reproduce the paper (one minute of each file,
   norm2 pieces), and round 13 says nothing about whether the paper's 0.91 is the queen or the
   day; that is written as such.

B. Unit kind with hive, day and hour held fixed. The TBON folder holds bee-only annotated
   segments of 17 N1 files that are also NUHIVE-folder files (31 May 15:00-15:40, no queen;
   12 June 15:00-17:00, queen). Round 13 drops them. Here a model fitted on N3's paper days
   scores (i) N1's NUHIVE units of exactly those 17 files and (ii) N1's TBON units of the same
   files. Both are the same hive, days and hours; only the kind of unit differs (fixed seconds
   200-260 of the file against bee-only segments). Reported: AUROC of each, and the mean score
   shift TBON minus NUHIVE per day. Reading, fixed now: if the two AUROCs differ by more than
   0.10, or the shift exceeds 0.5 sd of the NUHIVE scores, the N3 "other days" rows of round 13
   cross a unit-kind difference that can on its own move them, and are reported as not
   separating day from unit kind.
Nothing is adopted. One CPU process.
"""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")
import sys
sys.path.insert(0, ROOT + "/src"); sys.path.insert(0, ROOT + "/scripts/experiments")
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score

from round13_published_protocols import Model, load
from round7_distill import SEEDS, TABLES, say


def per_file(y, s, rec):
    d = pd.DataFrame({"y": y, "s": s, "rec": rec}).groupby("rec").agg(y=("y", "first"), s=("s", "mean"))
    return float(roc_auc_score(d["y"], d["s"])), len(d)


def main() -> None:
    (Xn, mn), (Xt, mt) = load("nuhive"), load("tbon")
    yn, yt = (mn["y_state"] != 0).astype(int).to_numpy(), (mt["y_state"] != 0).astype(int).to_numpy()
    n1, n3 = (mn["hive"] == "N1").to_numpy(), (mn["hive"] == "N3").to_numpy()
    rec_n = mn["recording"].to_numpy()
    t_n1 = (mt["hive"] == "N1").to_numpy()
    files = set(mt.loc[t_n1, "time"])
    same = n1 & mn["time"].isin(files).to_numpy()
    say(f"N1 files in both folders: {len(files)}; NUHIVE units of them {int(same.sum())}, TBON units {int(t_n1.sum())}")
    rows = []
    for recipe in ("mfcc_svm", "motion"):
        for seed in (SEEDS[:1] if recipe == "mfcc_svm" else SEEDS):
            a = Model(recipe, Xn[n1], yn[n1], seed); b = Model(recipe, Xn[n3], yn[n3], seed)
            sa, sb = a.score(Xn[n3])[0], b.score(Xn[n1])[0]
            fa, na = per_file(yn[n3], sa, rec_n[n3]); fb, nb = per_file(yn[n1], sb, rec_n[n1])
            ua, ub = roc_auc_score(yn[n3], sa), roc_auc_score(yn[n1], sb)
            rows.append({"part": "A", "recipe": recipe, "seed": seed, "unit_fit_n1_score_n3": ua, "unit_fit_n3_score_n1": ub, "unit_mean": (ua + ub) / 2,
                         "file_fit_n1_score_n3": fa, "file_fit_n3_score_n1": fb, "file_mean": (fa + fb) / 2, "files_n3": na, "files_n1": nb})
            s_nu, s_tb = b.score(Xn[same])[0], b.score(Xt[t_n1])[0]
            sd = s_nu.std()
            r = {"part": "B", "recipe": recipe, "seed": seed, "auroc_nuhive_units": roc_auc_score(yn[same], s_nu), "auroc_tbon_units": roc_auc_score(yt[t_n1], s_tb),
                 "nuhive_units": int(same.sum()), "tbon_units": int(t_n1.sum())}
            for q, name in ((0, "queen_12jun"), (1, "no_queen_31may")):
                r[f"shift_sd_{name}"] = (s_tb[yt[t_n1] == q].mean() - s_nu[yn[same] == q].mean()) / sd
            rows.append(r)
            say(f"{recipe} seed {seed} done")
    out = pd.DataFrame(rows)
    out.to_csv(TABLES / "round13b_controls.csv", index=False, float_format="%.4f")
    for part, g in out.groupby("part"):
        say(f"part {part}:\n" + g.dropna(axis=1, how="all").groupby("recipe").mean(numeric_only=True).drop(columns="seed").round(3).T.to_string())
    say("done")


if __name__ == "__main__":
    main()
