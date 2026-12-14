"""Round 14 (lần 37): what may be claimed from the four SBCM hives. No model is fitted; nothing is adopted.

The four hives are two batches: S1 and S4 lost their queen on the same afternoon (25 June 2022)
and got a new one in the same hour; S3 and S5 likewise on 8 and 9 June. One hive of each batch
has each recorder type. So "leave one hive out", the protocol behind the README's 0.81, keeps the
test hive's batch twin (same removal date) and a hive with the same recorder type in training.
"Leave the batch out" (protocol cohort, computed on 8 December, never shown in the README) was:
any problem 0.594 [0.45, 0.73] pooled, 0.70 inside hives; loss 0.578. A second agent's design
(14 December, design panel) proposed this round; its rules are kept nearly as written.

Inputs: reports/predictions/final_{hive,cohort,device}.csv (the shipped recipe, seed 42, product
scoring: own first 12 hours, causal 24-hour mean) and reports/tables/ml_hives.csv.

WRITTEN BEFORE ANYTHING BELOW WAS COMPUTED (2026-12-14). The placebo p-values and the event
endpoints have not been computed by anyone before this header; the batch-out AUROCs have (above).

Primary endpoint: batch held out (cohort), product scoring (score_smooth). For each hive, the
weaker of the questions it has (loss: original queen against no accepted queen; recovery: accepted
new queen against no accepted queen; rule 2), inside-hive AUROC over the hours after its baseline.
Placebo-time null: the hive's status sequence is shifted circularly along its own hours (every
shift but zero); scores, baseline and 24-hour smoothing stay as they are, so the null keeps their
autocorrelation. p per hive = (1 + shifts at least as high) / (number of shifts + 1). z per hive
= Phi^-1(1 - p); z is averaged inside a batch (twins are not independent), then the two batch
values are combined by Stouffer, (zA + zB) / sqrt(2). Averaging dependent z's makes this
conservative. The same p is reported for leave one hive out and leave one recorder type out.

Secondary, descriptive:
  Table A  ml_hives.csv by what the training set holds for each test hive (batch twin, the hive
           with the same recorder type, the unrelated hive).
  Events   the three loss events with scored hours before removal (S1, S3, S4; S5 has 2 hours
           before removal, both baseline, so its delay cannot be measured). Watch threshold set
           as the product sets it: 80 % specificity on the other hives' hours. Hours from removal
           to the first watch hour (censored at 96); share of watch hours among the original-
           queen hours before removal; watch runs (off to on) per hive-week of queenright hours.

Rules, fixed now:
  R1 Reporting, whatever comes out: the README never shows 0.81 without saying that the batch
     twin and a hive of the same recorder type were in training, shows the batch-out figure next
     to it, and says what every interval resampled.
  R2 Batch-out combined p <= 0.10: the README may say "suggestive at another removal date (two
     dates)". p > 0.10: "with the batch held out, not distinguishable from chance on these data".
     No outcome is called certified.
  R3 No candidate model is put to an adoption rule refereed by SBCM and Bulić until at least 5 new
     independent dated loss events exist. An event = one dated queen loss at one site; hives
     changed on the same day at the same apiary count once. Batch out joins hive out and recorder
     out as a protocol every later round must report.
  R4 Adoption path on new events only: a candidate wins an event if its paired inside-hive loss
     AUROC (product scoring, mean of 3 seeds) beats the shipped recipe by more than 0.01 (ties
     lose). Adopt if the first 5 events are all wins, otherwise if at least 7 of 9 are; and only
     with the owner's agreement. (Under no difference the chance of passing is about 0.10.)
  R5 SBCM keeps a veto only (a candidate below the shipped recipe in at least 90 % of paired day
     resamples on any protocol is rejected); Bulić keeps a collapse veto (its two clean session
     pairs both below 0.5). "Not worse by 0.01" conditions are not used in new rounds.
  R6 Round 10 (simulated recorder) is re-run only on new hives, under its five written
     conditions, and must also pass R4.
  R7 None of this is applied back to the candidates of rounds 7 to 11: their verdicts stand.
"""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")
import sys
sys.path.insert(0, ROOT + "/src")
import numpy as np, pandas as pd
from scipy.stats import norm
from sklearn.metrics import roc_auc_score

from beehive.evaluation import threshold_for_specificity

TABLES = ROOT + "/reports/tables/"
QUESTIONS = {"loss": ((0,), (1, 2)), "recovery": ((3,), (1, 2))}
WATCH_SPECIFICITY = 0.80
CENSOR_HOURS = 96


def say(msg: str) -> None:
    print(msg, flush=True)


def weaker(status: np.ndarray, score: np.ndarray) -> tuple[float, str]:
    best = (np.inf, "")
    for q, (calm, alarm) in QUESTIONS.items():
        keep = np.isin(status, calm + alarm)
        y = np.isin(status[keep], alarm)
        if 0 < y.sum() < len(y):
            best = min(best, (roc_auc_score(y, score[keep]), q))
    return best


def placebo(protocol: str) -> pd.DataFrame:
    rec = pd.read_csv(ROOT + f"/reports/predictions/final_{protocol}.csv", parse_dates=["time"])
    rows = []
    for hive, g in rec[~rec["baseline"]].sort_values("time").groupby("hive"):
        status, score = g["status"].to_numpy(), g["score_smooth"].to_numpy()
        stat, question = weaker(status, score)
        null = np.array([weaker(np.roll(status, k), score)[0] for k in range(1, len(status))])
        p = (1 + np.sum(null >= stat)) / (len(null) + 1)
        rows.append({"protocol": protocol, "hive": hive, "batch": g["cohort"].iloc[0], "hours": len(g), "question": question,
                     "auroc_weaker": stat, "null_mean": null.mean(), "null_sd": null.std(), "p": p, "z": norm.isf(p)})
    out = pd.DataFrame(rows)
    zb = out.groupby("batch")["z"].mean()
    combined = float(zb.sum() / np.sqrt(len(zb)))
    out["z_batch"] = out["batch"].map(zb); out["z_combined"] = combined; out["p_combined"] = float(norm.sf(combined))
    return out


def table_a() -> pd.DataFrame:
    t = pd.read_csv(TABLES + "ml_hives.csv")
    twin = {"S1": "S4", "S4": "S1", "S3": "S5", "S5": "S3"}
    same = {"S1": "S3", "S3": "S1", "S4": "S5", "S5": "S4"}

    def comp(r):
        tr, h = r["train"].split("+"), r["held_out"]
        parts = [name for name, ok in (("batch twin", twin[h] in tr), ("same recorder", same[h] in tr),
                                       ("unrelated", any(x not in (twin[h], same[h]) for x in tr))) if ok]
        return " + ".join(parts)

    t["training holds"] = t.apply(comp, axis=1)
    return t.groupby("training holds", sort=False)[["all_auroc", "loss_auroc", "recovery_auroc"]].agg(["mean", "count"]).round(3)


def events(protocol: str) -> pd.DataFrame:
    rec = pd.read_csv(ROOT + f"/reports/predictions/final_{protocol}.csv", parse_dates=["time"]).sort_values(["hive", "time"])
    after = rec[~rec["baseline"]]
    thr = {h: threshold_for_specificity(after.loc[after["hive"] != h, "y_alarm"], after.loc[after["hive"] != h, "score_smooth"], WATCH_SPECIFICITY)
           for h in sorted(after["hive"].unique())}
    rows = []
    for hive, g in rec.groupby("hive"):
        g = g.reset_index(drop=True)
        on = (g["score_smooth"] >= thr[hive]).to_numpy() & ~g["baseline"].to_numpy()
        status, base = g["status"].to_numpy(), g["baseline"].to_numpy()
        lost = np.flatnonzero(np.isin(status, (1, 2)))
        before = (status == 0) & ~base
        calm = np.isin(status, (0, 3)) & ~base
        runs = int(np.sum(on[calm][1:] & ~on[calm][:-1]) + (on[calm][0] if calm.any() else 0))
        row = {"protocol": protocol, "hive": hive, "scored_hours_before_removal": int(before[: lost[0]].sum()) if len(lost) else 0,
               "watch_share_before_removal": float(on[: lost[0]][before[: lost[0]]].mean()) if len(lost) and before[: lost[0]].any() else np.nan,
               "delay_hours": np.nan, "watch_runs_per_hive_week": runs / (calm.sum() / 168) if calm.any() else np.nan, "queenright_hours": int(calm.sum())}
        if len(lost) and row["scored_hours_before_removal"] > 0:
            t0 = g["time"].iloc[lost[0]]
            hit = [i for i in range(lost[0], len(g)) if on[i] and (g["time"].iloc[i] - t0) <= pd.Timedelta(hours=CENSOR_HOURS)]
            row["delay_hours"] = float((g["time"].iloc[hit[0]] - t0) / pd.Timedelta(hours=1)) if hit else float(CENSOR_HOURS)
            row["caught_within_96h"] = bool(hit)
        rows.append(row)
    return pd.DataFrame(rows)


def main() -> None:
    p = pd.concat([placebo(x) for x in ("cohort", "hive", "device")], ignore_index=True)
    p.to_csv(TABLES + "round14_claims_placebo.csv", index=False, float_format="%.4f")
    for protocol, g in p.groupby("protocol", sort=False):
        say(f"placebo {protocol:6s}: combined z {g['z_combined'].iloc[0]:.2f}, one-sided p {g['p_combined'].iloc[0]:.3f}")
    say(p.round(3).to_string(index=False))
    a = table_a()
    a.to_csv(TABLES + "round14_claims_composition.csv")
    say("Table A, inside-hive AUROC of the product score by what training holds:\n" + a.to_string())
    e = pd.concat([events(x) for x in ("cohort", "hive", "device")], ignore_index=True)
    e.to_csv(TABLES + "round14_claims_events.csv", index=False, float_format="%.4f")
    say("events:\n" + e.round(3).to_string(index=False))
    say("done")


if __name__ == "__main__":
    main()
