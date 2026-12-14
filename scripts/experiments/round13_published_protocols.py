"""Round 13 (lần 36): the public NU-Hive / OSBH recordings, scored the ways papers score them.

Published queen-detection numbers on these recordings run from below 0.5 to 1.00:
  Nolasco et al. 2019 ("Audio-based identification of beehive states", ICASSP), NU-Hive, two
    hives, one day per queen state: fit on one hive, score the other, AUC about 0.91 (RBF SVM on
    20 MFCC) and 0.94 (with Hilbert-Huang features); a CNN on mel spectra below 0.5.
  Bricout et al. 2024 ("Bee Together", Sensors), 10 hives: 99.2 % accuracy on a random split,
    34 to 84 % per hive left out.
Most of that range is the way the test set was cut, not the model. This round puts the same
recipes through every cut, so each published number can be read against the cut it matches.

Units: 10 seconds, "norm2" (the archive ships power-normalised 2-second pieces). Hives: N1 and N3
(NU-Hive) and the OSBH hives CF003, GH001 (queen) and CJ001 (no queen); CF001 has one unit and
is left out. "Paper days" are the four days of the NUHIVE folder, the ones the 2019 paper had:
N1 31 May (no queen) and 12 June 2018 (queen), N3 14 July (no queen) and 28 July 2017 (queen).
The TBON folder holds three more days of N3 that the 2019 paper did not use: 12 and 15 July (no
queen) and 20 July 2017 (queen). Its N1 segments are the paper days again and are left out.

Three recipes, two classes (queen / no queen):
  motion        the shipped recipe: 522 motion columns, logistic C=0.01 + forest leaf 15
  all           the same classifier on all 644 columns (the colour of the sound as well)
  mfcc_svm      19 mean MFCC (c1 to c19; c0 is zero here because the level is removed before
                the DCT), RBF SVM: the 2019 paper's recipe (20 MFCC) as near as the cache allows

Cuts:
  1 random   5-fold over the units of the paper days          (pieces of one file on both sides)
  2 file     5-fold, whole 10-minute files held out           (same hive and day on both sides)
  3 day      N3: fit on its paper days + N1, score its other days; and the other way round
  4 hive     fit on N1, score N3 (paper days; other days); fit on N3, score N1
  5 site     fit on NU-Hive, score the OSBH hives pooled; fit on OSBH, score NU-Hive
  6 study    fit on the four SBCM hives, score NU-Hive (paper days inside each hive; other days)

WRITTEN BEFORE THE RUNS (2026-12-14). Nothing is adopted here; the colour columns stay out of the
product whatever they score (rule 10). First run: the motion recipe alone, cut 4 with all five
days of N3 pooled (0.488 and 0.390). This second run was written after that and after the 2019
numbers had been read, to ask one thing of them: cut 4 "fit N1, score N3" is scored twice with
the SAME fitted model, on N3's paper days and on its three other days. If 0.91 to 0.94 is the
queen, the other days must be separated as well; if it is that one pair of days, they will not.
Cut 5 "pooled" has one queen state per OSBH hive, so it measures hive identity as much as the
queen; it is reported because papers report it, and marked as such. Three forest seeds.

ADDED AFTER A CODE REVIEW, SAME DAY, BEFORE ANY NUMBER OF THE SECOND RUN WAS READ (the second run
was stopped after its first two seeds; it had printed no result). The review found:
  - The three "other days" of N3 are slices of days, not days: 12 July 15:00-17:00 (10 files, no
    queen), 15 July 06:10-07:00 (6 files, no queen), 20 July 06:10 and 06:20 (2 files, queen). The
    paper days are one minute of every ten-minute file round the clock. So "other days" differs
    from the paper days in hour and in the kind of unit (TBON units are annotated bee segments),
    not only in the day, and its queen class is two files. Rows now carry units and files per
    class, and two more rows score the same fitted model on one slice pair each: 12 July against
    20 July, and 15 July against 20 July (both early morning: the hour-matched pair).
  - In every cut the label is also the day: each (hive, day) has one queen state. Cuts 1 and 2
    keep days on both sides; cuts 3 to 6 put a day on one side only, but within a hive the test
    label still equals the test day. No row here isolates the queen.
  - Cut 5 in both directions: among the OSBH hives the label is the hive (CJ001 no queen, CF003
    and GH001 queen), so "fit OSBH" learns hive identity as much as the queen.
  - Fits differ by cut: cuts 1 to 5 fit two classes with rows unweighted; cut 6 fits the three
    SBCM states with hives weighted equally (as round 11) and scores 1 - P(queen); the SVM always
    fits two classes, unweighted. Accuracy is at 0.5 and only comparable next to the share of
    "no queen" in the row, which is now written.
  - The TBON cache had kept segments that the archive's own table marks as no bee sound (436 of
    2,151 units); it was rebuilt without them (tbon_feats.py). The SVM's first MFCC column was
    zero by construction and is dropped. The SVM has no seed: in cuts 2 to 6 its three rows are
    the same fit, so its seed range there is 0 by construction.
"""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")
import sys
sys.path.insert(0, ROOT + "/src"); sys.path.insert(0, ROOT + "/scripts/experiments")
import numpy as np, pandas as pd
from sklearn.metrics import accuracy_score, balanced_accuracy_score, roc_auc_score
from sklearn.model_selection import GroupKFold, StratifiedKFold
from sklearn.pipeline import make_pipeline as sk_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from beehive.features import clip_columns, clip_names
from beehive.ml import fit_model, make_pipeline
from more_hives import SETTING, TMP
from round7_distill import QR, SEEDS, TABLES, say

NAMES = clip_names()
COLUMNS = {"motion": clip_columns("motion"), "all": np.arange(len(NAMES)),
           "mfcc_svm": np.array([i for i, n in enumerate(NAMES) if n.startswith("mean:mfcc_mean") and not n.endswith("_0")])}


def load(name):
    return np.load(TMP + f"n2_{name}.npy"), pd.read_csv(TMP + f"n2_{name}.csv")


class Model:
    """One recipe fitted on (X, y); ``y`` may hold the three SBCM states (0 = queen)."""

    def __init__(self, recipe, X, y, seed, hive=None):
        self.recipe, self.cols = recipe, COLUMNS[recipe]
        if recipe == "mfcc_svm":
            self.m = sk_pipeline(StandardScaler(), SVC(kernel="rbf", C=1.0, gamma="scale")).fit(X[:, self.cols], (np.asarray(y) != QR).astype(int))
        else:
            params = {**SETTING["params"], **({"_balance": "hive"} if hive is not None else {})}
            self.m = fit_model(make_pipeline(SETTING["model"], params, None, seed), X[:, self.cols], y, hive)

    def score(self, X):
        """(ranking score, called "no queen")."""
        if self.recipe == "mfcc_svm":
            d = self.m.decision_function(X[:, self.cols])
            return d, d > 0
        p = 1.0 - self.m.predict_proba(X[:, self.cols])[:, list(self.m.named_steps["clf"].classes_).index(QR)]
        return p, p >= 0.5


def main() -> None:
    (Xs, ms), (Xn, mn), (Xt, mt) = load("sbcm"), load("nuhive"), load("tbon")
    mn = mn.assign(day=mn["time"].str[:10], folder="NUHIVE"); mt = mt.assign(folder="TBON")
    X = np.vstack([Xn, Xt]); m = pd.concat([mn, mt], ignore_index=True)
    keep = (~((m["folder"] == "TBON") & (m["hive"] == "N1")) & (m["hive"] != "CF001")).to_numpy()
    X, m = X[keep], m[keep].reset_index(drop=True)
    paper_keys = set(zip(m["hive"][m["folder"] == "NUHIVE"], m["time"][m["folder"] == "NUHIVE"]))
    other_keys = set(zip(m["hive"][(m["folder"] == "TBON") & (m["device"] == "nuhive")], m["time"][(m["folder"] == "TBON") & (m["device"] == "nuhive")]))
    assert not paper_keys & other_keys, "the same NU-Hive file is in both folders"
    y = (m["y_state"] != 0).astype(int).to_numpy(); hive = m["hive"].to_numpy(); rec = m["recording"].to_numpy()
    nu = (m["device"] == "nuhive").to_numpy(); paper = (m["folder"] == "NUHIVE").to_numpy()
    n1, n3 = hive == "N1", hive == "N3"; other = n3 & ~paper
    day = m["day"].to_numpy()
    slice_12 = other & np.isin(day, ["2017-07-12", "2017-07-20"])   # 15-17 h against 06:10-06:30
    slice_15 = other & np.isin(day, ["2017-07-15", "2017-07-20"])   # both early morning
    say("units: " + ", ".join(f"{h} {int((hive == h).sum())} ({int(y[hive == h].sum())} no queen)" for h in sorted(set(hive))))
    say("days:  " + ", ".join(f"{h} {d} {'no queen' if q else 'queen'} {n}" for (h, d, q), n in m[nu].groupby(["hive", "day", "y_state"]).size().items()))
    ys, hs = ms["y_state"].to_numpy().astype(int), ms["hive"].to_numpy()
    rows = []

    def add(cut, detail, recipe, seed, sel, score, called, inside=None):
        yy = y[sel]; both = len(np.unique(yy)) == 2; files = rec[sel]
        r = {"cut": cut, "detail": detail, "recipe": recipe, "seed": seed, "auroc": float(roc_auc_score(yy, score)) if both else np.nan,
             "accuracy": float(accuracy_score(yy, called)), "balanced_accuracy": float(balanced_accuracy_score(yy, called)) if both else np.nan, "n": len(yy),
             "share_no_queen": float(yy.mean()), "units_queen": int((yy == 0).sum()), "units_no_queen": int((yy == 1).sum()),
             "files_queen": len(set(files[yy == 0])), "files_no_queen": len(set(files[yy == 1]))}
        if inside is not None:
            per = [roc_auc_score(yy[inside == h], score[inside == h]) for h in np.unique(inside) if len(np.unique(yy[inside == h])) == 2]
            r["auroc_inside_hive"] = float(np.mean(per)) if per else np.nan
        rows.append(r)

    for recipe in COLUMNS:
        for seed in SEEDS:
            idx = np.flatnonzero(paper); yp, gp = y[idx], rec[idx]
            for cut, folds in (("1 random", StratifiedKFold(5, shuffle=True, random_state=seed).split(idx, yp)), ("2 file", GroupKFold(5).split(idx, yp, gp))):
                s = np.empty(len(idx)); c = np.empty(len(idx), bool)
                for tr, te in folds:
                    s[te], c[te] = Model(recipe, X[idx[tr]], y[idx[tr]], seed).score(X[idx[te]])
                add(cut, "paper days, both hives", recipe, seed, idx, s, c, hive[idx])

            def slices(cut, name, model):
                """Score one fitted model on all three other-day slices of N3, then on each slice pair."""
                add(cut, name, recipe, seed, other, *model.score(X[other]))
                add(cut, name + ": 12 July 15-17 h vs 20 July 06 h", recipe, seed, slice_12, *model.score(X[slice_12]))
                add(cut, name + ": 15 July 06-07 h vs 20 July 06 h (hour-matched)", recipe, seed, slice_15, *model.score(X[slice_15]))

            slices("3 day", "fit N3 paper days + N1, score N3 other days", Model(recipe, X[paper], y[paper], seed))
            add("3 day", "fit N3 other days + N1, score N3 paper days", recipe, seed, n3 & paper, *Model(recipe, X[other | n1], y[other | n1], seed).score(X[n3 & paper]))
            from_n1 = Model(recipe, X[n1], y[n1], seed)
            add("4 hive", "fit N1, score N3 paper days (the 2019 cut)", recipe, seed, n3 & paper, *from_n1.score(X[n3 & paper]))
            slices("4 hive", "fit N1, score N3 other days (same model)", from_n1)
            add("4 hive", "fit N3 paper days, score N1 (the 2019 cut)", recipe, seed, n1, *Model(recipe, X[n3 & paper], y[n3 & paper], seed).score(X[n1]))
            add("4 hive", "fit N3 paper and other days, score N1", recipe, seed, n1, *Model(recipe, X[n3], y[n3], seed).score(X[n1]))
            add("5 site", "fit NU-Hive, score OSBH pooled (one state per hive)", recipe, seed, ~nu, *Model(recipe, X[nu], y[nu], seed).score(X[~nu]))
            add("5 site", "fit OSBH (one state per hive), score NU-Hive paper days", recipe, seed, paper, *Model(recipe, X[~nu], y[~nu], seed).score(X[paper]), hive[paper])
            if recipe != "mfcc_svm" or seed == SEEDS[0]:  # the SVM has no seed; one fit on 42,600 units is enough
                study = Model(recipe, Xs, ys, seed, hs if recipe != "mfcc_svm" else None)
            add("6 study", "fit SBCM (4 hives), score NU-Hive paper days", recipe, seed, paper, *study.score(X[paper]), hive[paper])
            slices("6 study", "fit SBCM (4 hives), score N3 other days", study)
            say(f"{recipe} seed {seed} done")
    runs = pd.DataFrame(rows)
    runs.to_csv(TABLES / "round13_published_protocols_runs.csv", index=False, float_format="%.4f")
    out = runs.groupby(["cut", "detail", "recipe"], sort=False)[["auroc", "auroc_inside_hive", "accuracy", "balanced_accuracy", "share_no_queen",
                                                                  "units_queen", "units_no_queen", "files_queen", "files_no_queen"]].mean().reset_index()
    out = out.join(runs.groupby(["cut", "detail", "recipe"], sort=False)["auroc"].agg(lambda a: a.max() - a.min()).rename("auroc_seed_range").reset_index(drop=True))
    out.to_csv(TABLES / "round13_published_protocols.csv", index=False, float_format="%.4f")
    wide = out.pivot(index=["cut", "detail"], columns="recipe", values="auroc").reindex(columns=list(COLUMNS)).reset_index()
    print(wide.round(3).to_string(index=False), flush=True)
    print(out.round(3).to_string(index=False), flush=True)
    say("done")


if __name__ == "__main__":
    main()
