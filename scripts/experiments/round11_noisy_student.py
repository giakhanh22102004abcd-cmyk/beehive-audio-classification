"""Round 11 (lần 34): noisy student on hives from another recorder, labels not used.

Queue idea 5 (Xie et al. 2020, the BirdCLEF winners; tài liệu mục 2, 8, 9): a teacher fitted
on the labelled hives labels recordings of other hives, a student is fitted on both. The only
other-recorder audio with a known licence here is NU-Hive (CC BY 4.0, two hives, 3,450 units of
10 s). Its true queen labels are NOT used for training (rule 7: one day per state); they are
used once, afterwards, to describe how good the teacher's labels were.

Everything is in the "norm2" setting of lần 20 (each 2-s piece z-scored, 10-s units), because
NU-Hive exists only in that form. Recipe fixed: the shipped one, hives weighted equally.

  T0   recipe on SBCM only                                   (control)
  NS   teacher = T0 -> its most probable state for every NU-Hive unit -> recipe on SBCM + those
  NS2  the same once more with NS as the teacher             (secondary)
Scored on Bulić 2026 (mean AUROC inside hive and recorder, sessions 1-2 dropped) and on SBCM
with each hive left out (AUROC inside the hive; the teacher of a fold never hears that hive).
Three seeds.

RULE, FIXED BEFORE THE RUN (2026-12-14). NS is a SIGNAL only if ALL hold:
  1. Bulić(NS) >= Bulić(T0) + 0.03
  2. at least 2 of the 3 Bulić groups are not lower than T0 by more than 0.02
  3. mean over the four SBCM hives left out >= T0 - 0.01
A signal would earn a round in the product's own one-minute setting; it changes nothing now.
"""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")
import sys, time
sys.path.insert(0, ROOT + "/src"); sys.path.insert(0, ROOT + "/scripts/experiments")
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score
from beehive.ml import fit_model, make_pipeline
from more_hives import QR, SETTING, bulic_scores, part

SEEDS = (42, 43, 44)
T0 = time.time()
say = lambda s: print(f"[{time.time() - T0:5.0f}s] {s}", flush=True)


def fit(X, y, hive, seed):
    return fit_model(make_pipeline(SETTING["model"], {**SETTING["params"], "_balance": "hive"}, None, seed), X, y, hive)


def student(Xs, ys, hs, Xn, hn, seed, rounds):
    """Returns the fitted models [T0, NS, NS2...] and the pseudo-labels of each round."""
    models, labels = [fit(Xs, ys, hs, seed)], []
    for _ in range(rounds):
        labels.append(models[-1].predict_proba(Xn).argmax(1).astype(int))  # columns are the three states in order
        models.append(fit(np.vstack([Xs, Xn]), np.concatenate([ys, labels[-1]]), np.concatenate([hs, hn]), seed))
    return models, labels


def main():
    Xs, ms = part("sbcm"); Xn, mn = part("nuhive"); Xb, mb = part("bulic")
    ys, hs, hn = ms.y_state.to_numpy().astype(int), ms.hive.to_numpy(), mn.hive.to_numpy()
    names = ("T0", "NS", "NS2"); rows = []
    for seed in SEEDS:
        models, labels = student(Xs, ys, hs, Xn, hn, seed, 2)
        for name, m in zip(names, models):
            rows.append({"test": "Bulić", "model": name, "seed": seed, **bulic_scores(m, Xb, mb)})
        true_alarm = (mn.y_state != 0).to_numpy()
        for name, lab in zip(names[1:], labels):
            agree = float(((lab != QR) == true_alarm).mean())
            rows.append({"test": "pseudo-label agreement with the unused NU-Hive labels", "model": name, "seed": seed, "pooled": agree,
                         "mean_p": float((lab != QR).mean())})
        say(f"seed {seed}: Bulić " + ", ".join(f"{r['model']} {r['strata_mean']:.3f}" for r in rows if r["test"] == "Bulić" and r["seed"] == seed)
            + f"; pseudo-labels right {rows[-2]['pooled']:.1%}, called alarm {rows[-2]['mean_p']:.1%}")
        for h in sorted(set(hs)):
            te = hs == h
            models, _ = student(Xs[~te], ys[~te], hs[~te], Xn, hn, seed, 2)
            for name, m in zip(names, models):
                a = roc_auc_score(ys[te] != 0, 1 - m.predict_proba(Xs[te])[:, QR])
                rows.append({"test": f"SBCM left out {h}", "model": name, "seed": seed, "pooled": a})
            say(f"seed {seed}: left out {h}: " + ", ".join(f"{r['model']} {r['pooled']:.3f}" for r in rows[-3:]))
    runs = pd.DataFrame(rows)
    runs.to_csv(ROOT + "/reports/tables/round11_noisy_student_runs.csv", index=False, float_format="%.4f")
    b = runs[runs.test == "Bulić"].groupby("model", sort=False)[[c for c in runs.columns if "/" in c] + ["strata_mean", "pooled"]].mean()
    s = runs[runs.test.str.startswith("SBCM")].groupby(["model", "test"], sort=False)["pooled"].mean().unstack("test")
    s["sbcm_mean"] = s.mean(axis=1)
    out = b.join(s)
    out.reset_index().to_csv(ROOT + "/reports/tables/round11_noisy_student.csv", index=False, float_format="%.4f")
    print(out.round(3).to_string(), flush=True)
    print(runs[runs.test.str.startswith("pseudo")].groupby("model")[["pooled", "mean_p"]].mean().round(3).to_string(), flush=True)
    groups = [c for c in b.columns if "/" in c]
    for name in ("NS", "NS2"):
        checks = {"1 Bulić +0.03": out.loc[name, "strata_mean"] >= out.loc["T0", "strata_mean"] + 0.03,
                  "2 two of three groups hold": int((out.loc[name, groups] >= out.loc["T0", groups] - 0.02).sum()) >= 2,
                  "3 SBCM not worse by 0.01": out.loc[name, "sbcm_mean"] >= out.loc["T0", "sbcm_mean"] - 0.01}
        print(name, {k: ("pass" if v else "FAIL") for k, v in checks.items()}, "->", "SIGNAL" if all(checks.values()) else "no signal", flush=True)
    print("VERDICT (primary NS):", "see above", flush=True)


if __name__ == "__main__":
    main()
