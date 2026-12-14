"""Round 13c (lần 36, second addendum): the 2019 NU-Hive cut with whole 10-minute files.

WRITTEN BEFORE IT WAS RUN, 2026-12-14, after round 13b had shown that the round 13 cache (one
minute of each file) does not reproduce the paper: RBF SVM on 19 mean MFCC, scored per file, mean
of the two directions, 0.632. Round 13 v3 numbers had not been read when this was written.

Nolasco et al. 2019 describe one sample per 10-minute file (MFCC averaged over the file), fit on
one NU-Hive hive and score the other, about 0.91 (MFCC) and 0.94 (with HHT), mean of two folds.
Here every 2-second piece of every NUHIVE-folder file in the Bee Together archive is used (the
same "norm2" preprocessing as round 13: power-normalised pieces at 8 kHz, 10-second units).

Arms, each both directions (fit N1 score N3; fit N3 score N1) and their mean:
  svm_file     the paper's design as near as this archive allows: one row per file = mean of its
               units' 19 mean-MFCC columns (c1 to c19; c0 is zero by construction), RBF SVM
  svm_units    the same SVM fitted on units, file score = mean of its unit scores
  motion_units the shipped recipe (522 motion columns, logistic C=0.01 + forest leaf 15), fitted on
               units, file score = mean unit score; seeds 42 to 44
Reading, fixed now:
  - svm_file mean >= 0.85: the paper's level is reproduced with this archive; the remaining gap
    in round 13 / 13b came from using one minute of each file.
  - svm_file mean < 0.75: not reproduced even with whole files. Possible reasons, none tested
    here: 8 kHz pieces (the paper's audio is wider band), power-normalised pieces (no level),
    MFCC settings. Round 13 then says nothing about the paper's number, and that is what is written.
  - motion_units is reported beside it; nothing is adopted whatever it scores (the product's task
    is a new hive at a new time, not this cut, and two hives cannot referee a change: rule 40).
"""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")
import io, re, sys, time, zipfile
sys.path.insert(0, ROOT + "/src"); sys.path.insert(0, ROOT + "/scripts/experiments")
from pathlib import Path
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from sklearn.pipeline import make_pipeline as sk_pipeline
from sklearn.preprocessing import StandardScaler
from sklearn.svm import SVC

from norm2_feats import Writer, windows

TMP = ROOT + "/data/tmp/"
CACHE = TMP + "n2_nuhive_full"


def build() -> None:
    import soundfile as sf
    z = zipfile.ZipFile(ROOT + "/data/raw/beetogether/beetogether.zip")
    pieces = {}
    for n in z.namelist():
        if n.startswith("NUHIVE/") and n.endswith(".wav"):
            idx, rec = n.split("/")[-1][:-4].split("_", 1)
            assert int(idx) not in pieces.get(rec, {}), n
            pieces.setdefault(rec, {})[int(idx)] = n
    w, t0, gaps = Writer(), time.time(), 0
    for j, rec in enumerate(sorted(pieces)):
        m = re.match(r"(Hive\d)[ _](\d\d)_(\d\d)_(\d{4})_(NO_)?QueenBee____(\d\d)_(\d\d)_(\d\d)", rec)
        idx = sorted(pieces[rec])
        gaps += int(idx[-1] - idx[0] + 1 != len(idx))
        when = f"{m.group(4)}-{m.group(3)}-{m.group(2)} {m.group(6)}:{m.group(7)}:{m.group(8)}"
        info = {"source": "nuhive", "hive": "N" + m.group(1)[-1], "device": "nuhive", "time": when, "recording": rec, "clip": j,
                "y_state": 1 if m.group(5) else 0}
        run = []  # join only consecutive pieces, so no unit spans a missing piece
        for k, i in enumerate(idx + [None]):
            if run and (i is None or i != run[-1] + 1):
                y = np.concatenate([sf.read(io.BytesIO(z.read(pieces[rec][t])), dtype="float32")[0] for t in run])
                if len(windows(y)) >= 2:
                    w.add(windows(y), info)
                run = []
            if i is not None:
                run.append(i)
        if j % 50 == 0:
            print(f"file {j}/{len(pieces)} {time.time() - t0:.0f}s", flush=True)
    w.save(CACHE)
    print(f"{len(w.units)} units from {len(pieces)} files ({gaps} files with missing pieces) in {time.time() - t0:.0f}s", flush=True)


def main() -> None:
    if not Path(CACHE + ".npy").exists():
        build()
    from round13_published_protocols import COLUMNS, Model
    from round7_distill import SEEDS, TABLES
    X, m = np.load(CACHE + ".npy"), pd.read_csv(CACHE + ".csv")
    y, hive, rec = (m["y_state"] != 0).astype(int).to_numpy(), m["hive"].to_numpy(), m["recording"].to_numpy()
    print("units per hive and state:", m.groupby(["hive", "y_state"]).size().to_dict(), "; files:", m.groupby(["hive", "y_state"])["recording"].nunique().to_dict(), flush=True)
    cols = COLUMNS["mfcc_svm"]
    files = pd.DataFrame(X[:, cols]).groupby(rec).mean()
    fy = pd.Series(y, index=rec).groupby(level=0).first().loc[files.index].to_numpy()
    fh = pd.Series(hive, index=rec).groupby(level=0).first().loc[files.index].to_numpy()

    def file_auc(score, sel):
        d = pd.DataFrame({"s": score, "y": y[sel], "r": rec[sel]}).groupby("r").agg(s=("s", "mean"), y=("y", "first"))
        return float(roc_auc_score(d["y"], d["s"])), len(d)

    rows = []
    for a, b in (("N1", "N3"), ("N3", "N1")):
        tr, te = fh == a, fh == b
        svm = sk_pipeline(StandardScaler(), SVC(kernel="rbf", C=1.0, gamma="scale")).fit(files.to_numpy()[tr], fy[tr])
        rows.append({"arm": "svm_file", "fit": a, "score": b, "seed": 0, "auroc": float(roc_auc_score(fy[te], svm.decision_function(files.to_numpy()[te]))),
                     "files": int(te.sum())})
        ut, ue = hive == a, hive == b
        u = Model("mfcc_svm", X[ut], y[ut], 0)
        auc, n = file_auc(u.score(X[ue])[0], ue)
        rows.append({"arm": "svm_units", "fit": a, "score": b, "seed": 0, "auroc": auc, "files": n})
        for seed in SEEDS:
            mo = Model("motion", X[ut], y[ut], seed)
            auc, n = file_auc(mo.score(X[ue])[0], ue)
            rows.append({"arm": "motion_units", "fit": a, "score": b, "seed": seed, "auroc": auc, "files": n})
        print(f"fit {a} done", flush=True)
    out = pd.DataFrame(rows)
    out.to_csv(TABLES / "round13c_full_files.csv", index=False, float_format="%.4f")
    per = out.groupby(["arm", "fit"], sort=False)["auroc"].mean().unstack()
    per["mean_of_directions"] = per.mean(axis=1)
    print(per.round(3).to_string(), flush=True)
    print("done", flush=True)


if __name__ == "__main__":
    main()
