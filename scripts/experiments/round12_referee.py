"""Round 12 (lần 35): how small a difference can the referees see?  An audit; nothing is adopted.

Rounds 7 to 11 were decided by two referees: the four SBCM hives (leave one hive out, leave one
recorder out) and the Bulić 2026 farm. Before another candidate is judged, measure the referees.

  A  SBCM    The shipped recipe (motion, logistic C=0.01 + forest leaf 15) on both protocols,
             scored as the product is (own mark, causal 24 h). Day-cluster bootstrap (2000) of
             every headline number and of "weakest". Uses the fold predictions cached by round 7.
  B  Bulić   The shipped model file on the 314 ten-second files. Every pair of sessions inside
             one (hive, recorder): AUROC of "the later session scores higher". Pairs of the SAME
             queen state measure what a session alone does to the score.
  C  NU-Hive The recipe fitted on the four SBCM hives ("norm2", 10-s units, as lần 20 and round 11)
             scores every NU-Hive day there is on disk: the two full days per hive of the NUHIVE
             folder and the days found in the TBON folder (Hive3: 12, 15 and 20 July 2017). Per
             day: mean alarm probability. Per (queenless day, queenright day) of one hive: is the
             queenless day higher, and the AUROC between their units. The four OSBH hives (CF001 gives one unit) have
             one state each and are listed, not scored.

WHAT THE NUMBERS WILL BE USED FOR, WRITTEN BEFORE THE RUN (2026-12-14):
  A  sd of "weakest" under day resampling = the noise of the SBCM referee. A later round may
     certify a gain only if it is larger than this noise allows; the README states the interval
     next to every headline number.
  B  if a same-state pair is separated as far from 0.5 as the queenright-queenless pairs are on
     average, Bulić cannot referee differences between models; it stays a smoke test (it can
     still catch a model that flips) and the README says so next to "0.66".
     (After the first run the session table of the data set was read again: the pairs are now
     ordered by the real start time and marked with the "Position" column of that table. The
     first run ordered them by session number. The table cannot be read as one fixed half per
     position, see POSITION below.)
  C  description of transfer to another farm and recorder: how many of the day pairs point the
     right way. No rule: seven pairs cannot carry one. NU-Hive was already seen in lần 20 (one
     pair per hive); only the TBON days are new.

ADDED THE SAME DAY, AFTER A, B AND C HAD BEEN READ (so it is description, and says so):
  D  SBCM    The same cached fold predictions, scored four ways, from the way papers score
             (every recording alone, one threshold for all hives) to the way the product
             scores (the hive's own mark, then 24 hours). Used only to put the project's
             numbers beside published ones that were scored per recording.
  C  the TBON segments of hive N1 are cut from the same two days as its NUHIVE files; they are
     left out so that no audio is counted twice (the first run of C had them in).

AFTER A CODE REVIEW, SAME DAY (wording and support columns; no planned use was changed):
  A  The interval resamples hive-days only. Hours of one hive are serially dependent (24-hour
     mean, one queen event per hive, two hives of a cohort orphaned at the same hour), and hive,
     recorder, refit and the choice of recipe are not resampled at all: the interval is a LOWER
     bound on the uncertainty, and it is the level of one model. A gain between two models is a
     paired difference and keeps its own paired day bootstrap (rounds 8 and 10). within_hive
     and worst_hive are now seed means like auroc; the "weakest" row carries the hours and hives
     of the weaker question; days_calm / days_alarm count the hive-days behind each side.
  B  |AUROC - 0.5| is positive with no effect at all: with independent files its sd is about
     sqrt((na + nb + 1) / (12 na nb)), 0.07 to 0.13 for these sessions (column noise_sd), and the
     files of a session are not independent. The planned use compares the largest of three such
     values with the mean of four, so it is a weak test; it is reported, and the README reading
     rests on the whole table (two clean pairs, position and recorder tied to the state), not on
     the one pair at 0.875.
  C  The TBON "days" of N3 are slices: 12 July 15:00-17:00, 15 July 06:10-07:00, 20 July 06:10
     and 06:20. Six of the seven day pairs are one hive's 3 x 2 grid and share days, so the
     summary is per hive and the mean of the hive means, not the mean over pairs.

    python round12_referee.py            every part
    python round12_referee.py C D        only those

AFTER A SECOND REVIEW, SAME DAY: planned use B over-reaches. Distance from 0.5 is positive even
with no effect; the pair that triggered it (sessions 8 and 9) also changes position, so it is not a
clean same-state pair; the only clean one (10 and 11) is 0.425, inside its noise. All the evidence
sits in one group of three sessions (hive 1, recorder 2). Bulić stays a smoke test for other reasons
(two clean mixed pairs, noise about 0.1 each; 79 % of esp32-03 files queenless). In A, the interval
of the weakest row takes min(loss, recovery) inside each resample, so it leans low by construction.
"""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")
import itertools, sys
sys.path.insert(0, ROOT + "/src"); sys.path.insert(0, ROOT + "/scripts/experiments")
import joblib, numpy as np, pandas as pd
from sklearn.metrics import accuracy_score, balanced_accuracy_score, roc_auc_score

from beehive.experiment import CONTRASTS, add_scores, per_recording, ranking
from beehive.features import clip_columns
from more_hives import TMP, part
from round7_distill import QR, SEEDS, TABLES, Lab, bulic_data, say, to3
from round11_noisy_student import fit

N_BOOT = 2000


def weakest(rec: pd.DataFrame) -> float:
    return min(ranking(rec, "score_smooth", ci=False, contrast=c)["auroc"] for c in ("loss", "recovery"))


def sbcm_referee() -> pd.DataFrame:
    lab = Lab(); rows = []
    for protocol, folds in lab.folds.items():
        recs = []
        for seed in SEEDS:
            p = np.empty(len(lab.table))
            for test, train in folds:
                te = np.isin(lab.hive, test)
                p[te] = lab.teacher("self", train, seed)[te]
            recs.append(add_scores(per_recording(lab.table, to3(p))))
        mean = recs[0].copy()
        mean["score_smooth"] = np.mean([r["score_smooth"].to_numpy() for r in recs], axis=0)
        test = mean[~mean["baseline"]]
        support = {}
        for c in CONTRASTS:
            per_seed = [ranking(x, "score_smooth", ci=False, contrast=c) for x in recs]
            calm, alarm = CONTRASTS[c]
            support[c] = {"hours": per_seed[0]["n"], "alarm_hours": per_seed[0]["n_alarm"], "hives": per_seed[0]["hives"],
                          "days_calm": test.loc[test["status"].isin(calm), "day"].nunique(), "days_alarm": test.loc[test["status"].isin(alarm), "day"].nunique()}
            rows.append({"protocol": protocol, "question": c, "auroc": float(np.mean([r["auroc"] for r in per_seed])),
                         "within_hive": float(np.mean([r["auroc_within_hive"] for r in per_seed])), "worst_hive": float(np.mean([r["auroc_worst_hive"] for r in per_seed])), **support[c]})
        days, inv = np.unique(mean["day"].to_numpy(), return_inverse=True)
        members = [np.flatnonzero(inv == i) for i in range(len(days))]
        rng = np.random.default_rng(0); boot = {c: [] for c in (*CONTRASTS, "weakest")}
        for _ in range(N_BOOT):
            s = mean.iloc[np.concatenate([members[i] for i in rng.integers(0, len(days), len(days))])]
            v = {c: ranking(s, "score_smooth", ci=False, contrast=c)["auroc"] for c in CONTRASTS}
            v["weakest"] = min(v["loss"], v["recovery"])
            for c, x in v.items():
                boot[c].append(x)
        weaker = min(("loss", "recovery"), key=lambda c: np.mean([ranking(x, "score_smooth", ci=False, contrast=c)["auroc"] for x in recs]))
        rows.append({"protocol": protocol, "question": "weakest", "auroc": float(np.mean([weakest(x) for x in recs])), "weaker_question": weaker, **support[weaker]})
        for row in rows[-len(boot):]:
            b = np.array(boot[row["question"]]); b = b[np.isfinite(b)]
            row.update(sd=float(b.std()), ci_low=float(np.percentile(b, 2.5)), ci_high=float(np.percentile(b, 97.5)), hive_days_resampled=len(days))
            say(f"A {protocol:6s} {row['question']:8s}: {row['auroc']:.3f}  sd {row['sd']:.3f}  95 % [{row['ci_low']:.3f}, {row['ci_high']:.3f}]")
    return pd.DataFrame(rows)


# The "Position" column of the data set's session table (data/raw/bulic/README.md). The README
# says every hive was split into two halves, one left inside the apiary and one moved outside,
# and that one half kept the queen. Read that way, the same half of hives 1 and 4 would carry
# both queen states on the same morning (hive 1 "inside": queenright 08:49, queenless 09:04,
# queenright 09:28), so the column is kept as written and called a position, not a half.
POSITION = {1: "inside", 2: "inside", 3: "outside", 4: "inside", 5: "inside", 6: "inside", 7: "inside", 8: "outside", 9: "inside",
        10: "inside", 11: "inside", 12: "outside", 13: "inside", 14: "outside"}


def bulic_referee() -> pd.DataFrame:
    meta, X = bulic_data()
    shipped = joblib.load(ROOT + "/models/nghe_to/gbm.joblib")
    meta = meta.assign(p=1 - shipped["state"].predict_proba(X[:, clip_columns("motion")])[:, QR], t=pd.to_datetime(meta["time"]))
    rows = []
    for (h, s), g in meta.groupby(["hive", "station"]):
        start = g.groupby("session")["t"].min().sort_values()
        for a, b in itertools.combinations(start.index, 2):  # a starts before b
            ga, gb = g[g["session"] == a], g[g["session"] == b]
            qa, qb = int(ga["ql"].iloc[0]), int(gb["ql"].iloc[0])
            later = roc_auc_score(np.r_[np.zeros(len(ga)), np.ones(len(gb))], np.r_[ga["p"], gb["p"]])
            rows.append({"hive": h, "recorder": s, "earlier": a, "later": b, "kind": "same state" if qa == qb else "queen state differs",
                         "position": "same position" if POSITION[a] == POSITION[b] else "other position", "files_earlier": len(ga), "files_later": len(gb),
                         "minutes_apart": (start[b] - start[a]).total_seconds() / 60, "mean_earlier": ga["p"].mean(), "mean_later": gb["p"].mean(),
                         "auroc_later_higher": later, "auroc_queenless_higher": np.nan if qa == qb else (later if qb else 1 - later)})
    out = pd.DataFrame(rows)
    out["away_from_half"] = (out["auroc_later_higher"] - 0.5).abs()
    na, nb = out["files_earlier"], out["files_later"]
    out["noise_sd"] = np.sqrt((na + nb + 1) / (12 * na * nb))  # sd of an AUROC with no effect and independent files
    for (kind, half), g in out.groupby(["kind", "position"]):
        right = "" if kind == "same state" else f"; queenless higher in {int((g['auroc_queenless_higher'] > 0.5).sum())}, AUROC {g['auroc_queenless_higher'].mean():.3f}"
        say(f"B Bulić {kind}, {half}: {len(g)} session pairs, distance from 0.5: mean {g['away_from_half'].mean():.3f}, largest {g['away_from_half'].max():.3f}{right}")
    say(f"B Bulić: {meta['session'].nunique()} sessions, {len(meta)} files, {meta['t'].dt.date.nunique()} days")
    return out


def nuhive_referee() -> tuple[pd.DataFrame, pd.DataFrame]:
    Xs, ms = part("sbcm"); Xn, mn = part("nuhive"); Xt, mt = part("tbon")
    mn = mn.assign(day=mn["time"].str[:10], folder="NUHIVE")
    mt = mt.assign(folder="TBON")
    X = np.vstack([Xn, Xt]); m = pd.concat([mn, mt], ignore_index=True)
    keep = ~((m["folder"] == "TBON") & (m["hive"] == "N1")).to_numpy()  # the same two days as the NUHIVE files of N1
    X, m = X[keep], m[keep].reset_index(drop=True)
    ys, hs = ms["y_state"].to_numpy().astype(int), ms["hive"].to_numpy()
    m["p"] = np.mean([1 - fit(Xs, ys, hs, seed).predict_proba(X)[:, QR] for seed in SEEDS], axis=0)
    days = m.groupby(["hive", "device", "day", "y_state"], sort=True).agg(units=("p", "size"), files=("recording", "nunique"), folders=("folder", lambda s: "+".join(sorted(set(s)))),
                                                                       mean_p=("p", "mean"), sd_between_files=("p", lambda s: s.groupby(m.loc[s.index, "recording"]).mean().std())).reset_index()
    nu = m[m["device"] == "nuhive"]; pairs = []
    for h, g in nu.groupby("hive"):
        for dl, dr in itertools.product(sorted(g.loc[g["y_state"] != 0, "day"].unique()), sorted(g.loc[g["y_state"] == 0, "day"].unique())):
            a, b = g[g["day"] == dl], g[g["day"] == dr]
            pairs.append({"hive": h, "queenless_day": dl, "queenright_day": dr, "mean_queenless": a["p"].mean(), "mean_queenright": b["p"].mean(),
                          "queenless_higher": bool(a["p"].mean() > b["p"].mean()), "auroc_units": roc_auc_score(np.r_[np.ones(len(a)), np.zeros(len(b))], np.r_[a["p"], b["p"]])})
    pairs = pd.DataFrame(pairs)
    per_hive = pairs.groupby("hive")["auroc_units"].mean()
    say(f"C NU-Hive: {int(pairs['queenless_higher'].sum())} of {len(pairs)} day pairs have the queenless day higher (two hives; six pairs are one hive's 3 x 2 grid); "
        f"AUROC per hive {', '.join(f'{h} {v:.3f}' for h, v in per_hive.items())}; mean of the hive means {per_hive.mean():.3f}")
    hours = nu.groupby(["hive", "day"])["time"].agg(["min", "max"]).astype(str)
    say("C hours on disk per day (first and last file):\n" + hours.to_string())
    say("C days:\n" + days.round(3).to_string(index=False))
    return days, pairs


def scoring_ladder() -> pd.DataFrame:
    lab = Lab(); rows = []
    steps = (("hourly recording alone", "score_raw"), ("minus the hive's own first 12 hours", "score_own"), ("then the mean of the last 24 hours (product)", "score_smooth"))
    for protocol, folds in lab.folds.items():
        for seed in SEEDS:
            p = np.empty(len(lab.table))
            for test, train in folds:
                te = np.isin(lab.hive, test)
                p[te] = lab.teacher("self", train, seed)[te]
            rec = add_scores(per_recording(lab.table, to3(p)))
            clips = lab.table.assign(p=p, y_alarm=lab.alarm.astype(int), baseline=lab.table["recording"].isin(set(rec.loc[rec["baseline"], "recording"])).to_numpy())
            for c in CONTRASTS:
                r = ranking(clips, "p", ci=False, contrast=c)
                rows.append({"protocol": protocol, "scoring": "one-minute clip alone", "question": c, "seed": seed, "auroc": r["auroc"], "within_hive": r["auroc_within_hive"], "n": r["n"]})
                for name, column in steps:
                    r = ranking(rec, column, ci=False, contrast=c)
                    rows.append({"protocol": protocol, "scoring": name, "question": c, "seed": seed, "auroc": r["auroc"], "within_hive": r["auroc_within_hive"], "n": r["n"]})
    out = pd.DataFrame(rows).groupby(["protocol", "scoring", "question"], sort=False)[["auroc", "within_hive", "n"]].mean().reset_index()
    say("D the same predictions, four ways of scoring (pooled = one threshold for every hive):\n" + out.round(3).to_string(index=False))
    return out


def ladder_intervals() -> pd.DataFrame:
    """Day-cluster bootstrap (as in part A) of the "any problem" AUROC under each way of scoring,
    leave one hive out, seed-averaged predictions. Clips and hours of one day are resampled together."""
    lab = Lab(); folds = lab.folds["hive"]
    p = np.mean([_fold_predictions(lab, folds, seed) for seed in SEEDS], axis=0)
    rec = add_scores(per_recording(lab.table, to3(p)))
    clips = lab.table.assign(p=p, y_alarm=lab.alarm.astype(int), baseline=lab.table["recording"].isin(set(rec.loc[rec["baseline"], "recording"])).to_numpy())
    tables = {"one-minute clip alone": (clips, "p"), "hourly recording alone": (rec, "score_raw"),
              "minus the hive's own first 12 hours": (rec, "score_own"), "then the mean of the last 24 hours (product)": (rec, "score_smooth")}
    days = np.unique(rec["day"].to_numpy()); rng = np.random.default_rng(0); draws = [rng.integers(0, len(days), len(days)) for _ in range(N_BOOT)]
    rows = []
    for name, (t, col) in tables.items():
        by_day = {d: np.flatnonzero(t["day"].to_numpy() == d) for d in days}
        b = []
        for idx in draws:
            sub = t.iloc[np.concatenate([by_day[days[i]] for i in idx])]
            b.append(ranking(sub, col, ci=False, contrast="all")["auroc"])
        b = np.array(b); b = b[np.isfinite(b)]
        rows.append({"scoring": name, "auroc": ranking(t, col, ci=False, contrast="all")["auroc"], "sd": b.std(), "ci_low": np.percentile(b, 2.5), "ci_high": np.percentile(b, 97.5)})
    out = pd.DataFrame(rows)
    say("D intervals, leave one hive out, any problem, seed-averaged:\n" + out.round(3).to_string(index=False))
    return out


def _fold_predictions(lab, folds, seed):
    p = np.empty(len(lab.table))
    for test, train in folds:
        te = np.isin(lab.hive, test)
        p[te] = lab.teacher("self", train, seed)[te]
    return p


def per_hive_left_out() -> pd.DataFrame:
    """Every one-minute clip of the hive left out, called "no accepted queen" at 0.5: the form
    Bricout et al. 2024 (Table 14) report for the same four hives (accuracy per hive left out)."""
    lab = Lab(); rows = []
    for seed in SEEDS:
        for test, train in lab.folds["hive"]:
            te = np.isin(lab.hive, test); y = lab.alarm[te].astype(int); p = lab.teacher("self", train, seed)[te]
            rows.append({"hive": test[0], "clips": int(te.sum()), "share_no_queen": y.mean(), "accuracy": accuracy_score(y, p >= 0.5),
                         "accuracy_of_one_answer": max(y.mean(), 1 - y.mean()), "balanced_accuracy": balanced_accuracy_score(y, p >= 0.5),
                         "called_no_queen": (p >= 0.5).mean(), "auroc": roc_auc_score(y, p)})
    out = pd.DataFrame(rows).groupby("hive").mean().reset_index()
    say("D each hive left out, one-minute clips, threshold 0.5:\n" + out.round(3).to_string(index=False))
    return out


def main() -> None:
    parts = [a.upper() for a in sys.argv[1:]] or ["A", "B", "C", "D"]
    if "A" in parts:
        sbcm_referee().to_csv(TABLES / "round12_referee_sbcm.csv", index=False, float_format="%.4f")
    if "B" in parts:
        b = bulic_referee(); b.to_csv(TABLES / "round12_referee_bulic.csv", index=False, float_format="%.4f")
        print(b.round(3).to_string(index=False), flush=True)
    if "C" in parts:
        days, pairs = nuhive_referee()
        days.to_csv(TABLES / "round12_referee_nuhive_days.csv", index=False, float_format="%.4f")
        pairs.to_csv(TABLES / "round12_referee_nuhive_pairs.csv", index=False, float_format="%.4f")
        print(pairs.round(3).to_string(index=False), flush=True)
    if "D" in parts:
        scoring_ladder().to_csv(TABLES / "round12_referee_scoring_ladder.csv", index=False, float_format="%.4f")
        per_hive_left_out().to_csv(TABLES / "round12_referee_per_hive.csv", index=False, float_format="%.4f")
        ladder_intervals().to_csv(TABLES / "round12_referee_ladder_intervals.csv", index=False, float_format="%.4f")
    say("done")


if __name__ == "__main__":
    main()
