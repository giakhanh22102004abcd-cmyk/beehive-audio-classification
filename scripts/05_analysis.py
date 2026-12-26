"""From out-of-fold predictions to the numbers that get published.

    python scripts/05_analysis.py --models ml_acoustic_lightgbm,dl_cnn_fusion_sound --final ml_final

A name is a prediction file in ``reports/predictions`` without its split: ``<name>_hive.csv``,
``<name>_cohort.csv`` and ``<name>_device.csv`` are read when they exist. ``a+b`` is the mean of
the state probabilities of ``a`` and ``b``. Everything here is about hives the model never heard.

For every model, per hourly recording:

1. raw        the alarm probability as it comes out of the model
2. own mark   minus the mean score of the same hive's first 12 hours (known to be in order)
3. daily      the own-mark score averaged over the last 24 hours

Every score is ranked three times: over all hours ("all"), original queen against no accepted
queen ("loss") and accepted new queen against no accepted queen ("recovery"). The label
"queenright" covers the first days and the last weeks of a hive, so a model can look good on
"all" by telling the season; the two strict contrasts do not let it.

For the ``--final`` model (the one that ships) also: how many baseline hours and how much
averaging are worth it, how many recordings a day are needed, the alarm threshold of each hive
set on the other hives only, the hour-by-hour replay, calibration of the published probability
and what the three states are confused with. ``reports/final.json`` also carries the result of
the nested selection (``ml_nested.csv``), which is the honest figure of the whole procedure.
"""

from __future__ import annotations

import argparse
import json

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression

import _bootstrap  # noqa: F401
from beehive.config import PREDICTIONS_DIR, PROCESSED_DIR, REPORTS_DIR, STATE_KEYS, TABLES_DIR, ensure_dirs
from beehive.evaluation import auroc, binary_scores, calibration_table, threshold_for_specificity
from beehive.experiment import BASELINE_HOURS, CONTRASTS, SMOOTH_HOURS, add_scores, baseline_mask, logit, ranking, score_recordings, smooth_by_hive
from beehive.protocols import HARD_PROTOCOLS

P_COLS = [f"p_{k}" for k in STATE_KEYS]
SPECIFICITY = 0.90  # the "alarm" line: one calm hour in ten rings
WATCH_SPECIFICITY = 0.80  # the "watch" line below it: more of the trouble caught, twice the false rings
VARIANTS = (("raw", "score_raw"), ("own_mark", "score_own"), ("own_mark_day", "score_smooth"))


def strict(rec: pd.DataFrame, column: str) -> dict:
    """The two strict contrasts of one score, flat: pooled and inside each hive."""
    out = {}
    for c in ("loss", "recovery"):
        r = ranking(rec, column, ci=False, contrast=c)
        out[f"auroc_{c}"], out[f"auroc_{c}_within_hive"] = r["auroc"], r["auroc_within_hive"]
    return out


def contrasts(rec: pd.DataFrame, column: str) -> dict:
    """One score under the three contrasts, each with its interval."""
    return {c: ranking(rec, column, contrast=c) for c in CONTRASTS}


def load(name: str, protocol: str) -> pd.DataFrame | None:
    parts = []
    for one in name.split("+"):
        path = PREDICTIONS_DIR / f"{one}_{protocol}.csv"
        if not path.exists():
            return None
        parts.append(pd.read_csv(path, parse_dates=["time"]).sort_values("recording").reset_index(drop=True))
    out = parts[0].copy()
    for p in parts[1:]:
        assert (p["recording"] == out["recording"]).all()
    out[P_COLS] = sum(p[P_COLS].to_numpy() for p in parts) / len(parts)
    out["p_alarm"] = 1.0 - out["p_queenright"]
    return out.sort_values(["hive", "time"]).reset_index(drop=True)


def nested_thresholds(rec: pd.DataFrame, column: str, specificity: float = SPECIFICITY) -> dict[str, float]:
    """For every hive: the threshold that keeps the wanted specificity on the *other* hives."""
    t = rec[~rec["baseline"]]
    return {h: threshold_for_specificity(t.loc[t["hive"] != h, "y_alarm"], t.loc[t["hive"] != h, column], specificity) for h in sorted(t["hive"].unique())}


def operating_point(rec: pd.DataFrame, column: str, thresholds: dict[str, float]) -> dict:
    t = rec[~rec["baseline"]]
    on = (t[column].to_numpy() >= t["hive"].map(thresholds).to_numpy()).astype(float)
    pooled = binary_scores(t["y_alarm"], on, 0.5)
    rows = []
    for hive, g in t.groupby("hive"):
        s = binary_scores(g["y_alarm"], (g[column] >= thresholds[hive]).astype(float), 0.5)
        rows.append({"hive": hive, "threshold": thresholds[hive], "sensitivity": s["sensitivity"], "specificity": s["specificity"],
                     "balanced_accuracy": s["balanced_accuracy"], "auroc": auroc(g["y_alarm"].to_numpy(), g[column].to_numpy()),
                     "hours": len(g), "alarm_hours": int(g["y_alarm"].sum())})
    return {"sensitivity": pooled["sensitivity"], "specificity": pooled["specificity"], "balanced_accuracy": pooled["balanced_accuracy"], "by_hive": rows}


def replay(rec: pd.DataFrame, column: str, thresholds: dict[str, float]) -> pd.DataFrame:
    """Hour by hour through each hive: when does the alarm first come on after the queen is
    gone, how much of the trouble is spent in alarm, how often it rings on a calm hive."""
    rows = []
    for hive, g in rec.groupby("hive"):
        g = g.sort_values("time")
        on = (g[column] >= thresholds[hive]).to_numpy() & ~g["baseline"].to_numpy()
        y = g["y_alarm"].to_numpy()
        calm = (y == 0) & ~g["baseline"].to_numpy()
        row = {"hive": hive, "hours": len(g), "baseline_hours": int(g["baseline"].sum()), "alarm_state_hours": int(y.sum()),
               "caught_share": float(on[y == 1].mean()), "false_alarm_share": float(on[calm].mean()) if calm.any() else float("nan"),
               "delay_hours": float("nan"), "false_alarms_before": int(on[: np.flatnonzero(y == 1)[0]].sum()) if y.any() else 0}
        hit = np.flatnonzero(on & (y == 1))
        if len(hit):
            first = np.flatnonzero(y == 1)[0]
            row["delay_hours"] = float((g["time"].iloc[hit[0]] - g["time"].iloc[first]) / pd.Timedelta(hours=1))
        after = g["status"].to_numpy() == 3
        row["alarm_share_after_acceptance"] = float(on[after].mean()) if after.any() else float("nan")
        rows.append(row)
    return pd.DataFrame(rows)


def nested_probability(rec: pd.DataFrame, column: str) -> tuple[np.ndarray, dict]:
    """Turn the score into a probability with a one-variable logistic fit on the other hives
    (per held-out hive), and the fit on all four hives for the app."""
    t = rec[~rec["baseline"]]
    p = np.full(len(rec), np.nan)
    for hive in sorted(t["hive"].unique()):
        tr = t[t["hive"] != hive]
        lr = LogisticRegression(C=10.0, class_weight="balanced").fit(tr[[column]].to_numpy(), tr["y_alarm"].to_numpy())
        m = (rec["hive"] == hive).to_numpy()
        p[m] = lr.predict_proba(rec.loc[m, [column]].to_numpy())[:, 1]
    lr = LogisticRegression(C=10.0, class_weight="balanced").fit(t[[column]].to_numpy(), t["y_alarm"].to_numpy())
    return p, {"slope": float(lr.coef_[0, 0]), "intercept": float(lr.intercept_[0])}


def app_block(name: str, protocol: str = "hive") -> dict | None:
    """What the app does with one upload: a single one-minute clip of a hive never heard,
    judged alone, or against a mark made of the hive's first ``n`` recordings. Scored on the
    clips recorded after the first 12 hours; thresholds at 90 % specificity over the four hives."""
    from beehive.experiment import load_data, unit_table

    files = [PREDICTIONS_DIR / f"{one}_{protocol}_units.npy" for one in name.split("+")]
    if not all(f.exists() for f in files):
        return None
    t = unit_table(load_data(), "clip")
    z = logit(1.0 - np.mean([np.load(f).astype(float)[:, 0] for f in files], axis=0))
    rec = t.drop_duplicates("recording").assign(y_alarm=lambda d: (d["status"].isin([1, 2])).astype(int)).reset_index(drop=True)
    y = t["status"].isin([1, 2]).to_numpy().astype(int)
    hive, clip_rec = t["hive"].to_numpy(), t["recording"].to_numpy()
    scored = ~np.isin(clip_rec, rec.loc[baseline_mask(rec, BASELINE_HOURS), "recording"])

    def point(score: np.ndarray) -> dict:
        thr = threshold_for_specificity(y[scored], score[scored], SPECIFICITY)
        s = binary_scores(y[scored], (score[scored] >= thr).astype(float), 0.5)
        return {"threshold": thr, "auroc": auroc(y[scored], score[scored]), "sensitivity": s["sensitivity"], "specificity": s["specificity"],
                "margin": float(0.25 * np.std(score[scored & (y == 0)])), "clips": int(scored.sum())}

    marks = []
    for n in (1, 3, 6, 12):
        mark_rec = rec.loc[baseline_mask(rec, n), ["hive", "recording"]]
        rel = z.copy()
        for h, g in mark_rec.groupby("hive"):
            rel[hive == h] -= z[np.isin(clip_rec, g["recording"])].mean()
        marks.append({"mark_recordings": n, **point(rel)})
    return {"absolute": point(z), "marks": marks, "own_mark": next(m for m in marks if m["mark_recordings"] == 3)}


def sampling_effect(raw: pd.DataFrame) -> pd.DataFrame:
    """How many recordings a day does the daily mean need? Keep only the recordings made at
    ``per_day`` evenly spaced hours of the day (every possible phase in turn), take the mark
    from those that fall in the first 12 hours, average over 24 hours and rank."""
    from beehive.evaluation import smooth_causal

    full = add_scores(raw)
    hour = pd.to_datetime(full["time"]).dt.hour.to_numpy()
    rows = []
    for per_day in (1, 2, 3, 4, 6, 8, 12, 24):
        step, scores, inside, extra = 24 // per_day, [], [], []
        for phase in range(step):
            t = full[hour % step == phase].copy()
            for h, g in t.groupby("hive"):
                base = g["baseline"].to_numpy()
                mark = g["score_raw"].to_numpy()[base].mean() if base.any() else full.loc[(full["hive"] == h) & full["baseline"], "score_raw"].mean()
                t.loc[g.index, "score_smooth"] = smooth_causal(g["time"].to_numpy(), g["score_raw"].to_numpy() - mark, SMOOTH_HOURS)
            r = ranking(t, "score_smooth", ci=False)
            scores.append(r["auroc"])
            inside.append(r["auroc_within_hive"])
            extra.append(strict(t, "score_smooth"))
        rows.append({"per_day": per_day, "auroc": float(np.mean(scores)), "auroc_min": float(np.min(scores)), "auroc_max": float(np.max(scores)),
                     "auroc_within_hive": float(np.mean(inside)), **pd.DataFrame(extra).mean().to_dict()})
    return pd.DataFrame(rows)


def weather_effect(rec: pd.DataFrame, thresholds: dict[str, float]) -> pd.DataFrame:
    """Does the alarm ring more often at some hours or in some weather? Share of calm hours
    in alarm (false alarms) and of troubled hours in alarm (caught), by condition."""
    sensors = pd.read_csv(PROCESSED_DIR / "recordings.csv").set_index("recording")
    t = rec[~rec["baseline"]].join(sensors[["hive_temp", "hive_humidity", "weather_temp", "weather_humidity", "wind_speed", "cloud"]], on="recording")
    t = t.assign(on=(t["score_smooth"] >= t["hive"].map(thresholds)).astype(float), hour=pd.to_datetime(t["time"]).dt.hour)
    cuts = {
        "hour": pd.cut(t["hour"], [-1, 5, 11, 17, 23], labels=["0-6 giờ", "6-12 giờ", "12-18 giờ", "18-24 giờ"]),
        "weather_temp": pd.cut(t["weather_temp"], [-50, 20, 28, 60], labels=["dưới 20 °C", "20-28 °C", "trên 28 °C"]),
        "weather_humidity": pd.cut(t["weather_humidity"], [-1, 40, 70, 101], labels=["dưới 40 %", "40-70 %", "trên 70 %"]),
        "wind_speed": pd.cut(t["wind_speed"], [-1, 3, 6, 100], labels=["dưới 3 m/s", "3-6 m/s", "trên 6 m/s"]),
        "hive_temp": pd.cut(t["hive_temp"], [-50, 25, 32, 80], labels=["dưới 25 °C", "25-32 °C", "trên 32 °C"]),
    }
    rows = []
    for factor, bins in cuts.items():
        for level, g in t.groupby(bins, observed=True):
            calm, trouble = g[g["y_alarm"] == 0], g[g["y_alarm"] == 1]
            rows.append({"factor": factor, "level": str(level), "calm_hours": len(calm), "false_alarm_share": calm["on"].mean() if len(calm) else np.nan,
                         "trouble_hours": len(trouble), "caught_share": trouble["on"].mean() if len(trouble) else np.nan})
    return pd.DataFrame(rows)


def summarise(name: str, protocol: str, rec: pd.DataFrame) -> list[dict]:
    s = score_recordings(rec)
    rows = []
    for variant, column in VARIANTS:
        for c in CONTRASTS:
            # intervals where they get published: every score over all hours, the daily mean under the strict contrasts
            rows.append({"model": name, "protocol": protocol, "score": variant, "contrast": c,
                         **ranking(rec, column, ci=c == "all" or variant == "own_mark_day", contrast=c),
                         "queenless_auroc": s["queenless_auroc"], "state_balanced_accuracy": s["state_balanced_accuracy"]})
    return rows


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--models", required=True, help="comma-separated prediction names; a+b = mean of two")
    ap.add_argument("--final", required=True, help="the model the app ships")
    args = ap.parse_args()
    ensure_dirs()

    rows = []
    for name in dict.fromkeys([*args.models.split(","), args.final]):
        for protocol in HARD_PROTOCOLS:
            rec = load(name, protocol)
            if rec is not None:
                rows += summarise(name, protocol, add_scores(rec))
    models = pd.DataFrame(rows)
    models.to_csv(TABLES_DIR / "final_models.csv", index=False, float_format="%.4f")
    show = models[models["score"] == "own_mark_day"].pivot_table(index=["model", "protocol"], columns="contrast", values=["auroc", "auroc_within_hive"], sort=False)
    print(show.to_string(float_format="%.3f"))

    final: dict = {"model": args.final, "baseline_hours": BASELINE_HOURS, "smooth_hours": SMOOTH_HOURS, "specificity_target": SPECIFICITY, "protocols": {}}
    for protocol in HARD_PROTOCOLS:
        raw = load(args.final, protocol)
        if raw is None:
            continue
        rec = add_scores(raw)
        rec.to_csv(PREDICTIONS_DIR / f"final_{protocol}.csv", index=False, float_format="%.5f")
        block: dict = {v: ranking(rec, c) for v, c in VARIANTS}
        block["contrasts"] = contrasts(rec, "score_smooth")
        block["contrasts_raw"] = contrasts(rec, "score_raw")
        thr = nested_thresholds(rec, "score_smooth")
        block["operating_point"] = operating_point(rec, "score_smooth", thr)
        block["operating_point_raw"] = operating_point(rec, "score_raw", nested_thresholds(rec, "score_raw"))
        final["protocols"][protocol] = block
        if protocol != "hive":
            continue

        sweep = []
        for b in (0, 1, 3, 6, 12, 24, 48):
            for h in (1, 3, 6, 12, 24, 48):
                r = add_scores(raw, b, h) if b else add_scores(raw, 1, h).assign(score_smooth=lambda d: smooth_by_hive(d, d["score_raw"].to_numpy(), h))
                # compare every setting on the same hours: those after the longest baseline tried here
                r["baseline"] = baseline_mask(r, 24)
                sweep.append({"baseline_hours": b, "smooth_hours": h, **ranking(r, "score_smooth", ci=False), **strict(r, "score_smooth")})
        pd.DataFrame(sweep).to_csv(TABLES_DIR / "final_sweep.csv", index=False, float_format="%.4f")
        sampling = sampling_effect(raw)
        sampling.to_csv(TABLES_DIR / "final_sampling.csv", index=False, float_format="%.4f")

        rep = replay(rec, "score_smooth", thr)
        watch_thr = nested_thresholds(rec, "score_smooth", WATCH_SPECIFICITY)
        watch_rep = replay(rec, "score_smooth", watch_thr)
        pd.concat([rep.assign(level="alarm"), watch_rep.assign(level="watch")]).to_csv(TABLES_DIR / "final_replay.csv", index=False, float_format="%.4f")
        pd.DataFrame(block["operating_point"]["by_hive"]).to_csv(TABLES_DIR / "final_by_hive.csv", index=False, float_format="%.4f")
        p, platt = nested_probability(rec, "score_smooth")
        scored = ~rec["baseline"].to_numpy()
        table, ece = calibration_table(rec["y_alarm"].to_numpy()[scored], p[scored])
        table.to_csv(TABLES_DIR / "final_calibration.csv", index=False, float_format="%.4f")
        by_status = (rec[scored].assign(on=(rec["score_smooth"] >= rec["hive"].map(thr))[scored], watch=(rec["score_smooth"] >= rec["hive"].map(watch_thr))[scored],
                                        p=p[scored], score=rec["score_smooth"][scored])
                     .groupby(["hive", "status"]).agg(hours=("on", "size"), alarm_share=("on", "mean"), watch_share=("watch", "mean"),
                                                      mean_score=("score", "mean"), mean_p=("p", "mean")).reset_index())
        by_status.to_csv(TABLES_DIR / "final_by_status.csv", index=False, float_format="%.4f")
        weather = weather_effect(rec, watch_thr)  # at the watch line: enough rings on both sides to compare conditions
        weather.to_csv(TABLES_DIR / "final_weather.csv", index=False, float_format="%.4f")
        pred = rec[P_COLS].to_numpy().argmax(axis=1)
        cm = pd.crosstab(rec["y_state"].map(lambda i: STATE_KEYS[i]), pd.Series(pred, index=rec.index).map(lambda i: STATE_KEYS[i])).reindex(index=STATE_KEYS, columns=STATE_KEYS, fill_value=0)
        cm.to_csv(TABLES_DIR / "final_confusion.csv")
        t = rec[scored]
        block.update({
            "thresholds": thr, "replay": rep.to_dict(orient="records"), "ece": ece, "platt": platt,
            "confusion": {"labels": list(STATE_KEYS), "matrix": cm.to_numpy().tolist()},
            "state": score_recordings(rec),
            # what the app ships: one threshold over all four hives' out-of-fold scores
            "deploy_threshold": threshold_for_specificity(t["y_alarm"], t["score_smooth"], SPECIFICITY),
            "deploy_threshold_hourly": threshold_for_specificity(t["y_alarm"], t["score_own"], SPECIFICITY),
            "deploy_threshold_raw": threshold_for_specificity(t["y_alarm"], t["score_raw"], SPECIFICITY),
            "watch": {"specificity_target": WATCH_SPECIFICITY, "thresholds": watch_thr, "replay": watch_rep.to_dict(orient="records"),
                      "operating_point": operating_point(rec, "score_smooth", watch_thr),
                      "deploy_threshold": threshold_for_specificity(t["y_alarm"], t["score_smooth"], WATCH_SPECIFICITY)},
        })
        op, opr = block["operating_point"], block["operating_point_raw"]
        print(f"\n{args.final}, hives never heard, threshold from the other hives at {SPECIFICITY:.0%} specificity")
        print(f"  raw score:          sensitivity {opr['sensitivity']:.3f} specificity {opr['specificity']:.3f}")
        print(f"  own mark + daily mean: sensitivity {op['sensitivity']:.3f} specificity {op['specificity']:.3f}")
        w = block["watch"]["operating_point"]
        print(f"  watch line ({WATCH_SPECIFICITY:.0%}):    sensitivity {w['sensitivity']:.3f} specificity {w['specificity']:.3f}")
        print(watch_rep.to_string(index=False, float_format="%.2f"))
        print(sampling.to_string(index=False, float_format="%.3f"))
        print(rep.to_string(index=False, float_format="%.2f"))
        print(by_status.to_string(index=False, float_format="%.2f"))
        print(weather.to_string(index=False, float_format="%.2f"))
        print(f"  ECE {ece:.3f}; confusion\n{cm}")
    final["app"] = app_block(args.final)
    nested = TABLES_DIR / "ml_nested.csv"
    if nested.exists():
        # the selection repeated without the scored hive: what the whole procedure is worth
        final["nested"] = {}
        for _, r in pd.read_csv(nested).iterrows():
            block = {c: {"auroc": r[f"monitor_{c}"], "ci_low": r[f"monitor_{c}_ci_low"], "ci_high": r[f"monitor_{c}_ci_high"],
                         "auroc_within_hive": r[f"monitor_{c}_within_hive"], "auroc_worst_hive": r[f"monitor_{c}_worst_hive"]} for c in CONTRASTS}
            final["nested"].setdefault(r["scenario"], {})[r["criterion"]] = {"protocol": r["protocol"], **block, "chosen": json.loads(r["chosen"])}
    choice = TABLES_DIR / "ml_nested_choice.csv"
    if choice.exists():
        c = pd.read_csv(choice, keep_default_na=False)
        row = c[c["ships_as"] == args.final].iloc[0]
        final["setting"] = {"family": row["family"], "model": row["model"], "params": json.loads(row["params"]), "candidates": len(c),
                            "robust": float(row["robust"]), "known_weakest": float(row["known_weakest"]), "other_weakest": float(row["other_weakest"])}
    for protocol, block in final["protocols"].items():
        print(f"{args.final}, {protocol}: " + "; ".join(
            f"{c} {block['contrasts'][c]['auroc']:.3f} [{block['contrasts'][c].get('ci_low', float('nan')):.3f}, {block['contrasts'][c].get('ci_high', float('nan')):.3f}] "
            f"inside {block['contrasts'][c]['auroc_within_hive']:.3f}" for c in CONTRASTS))
    if final["app"]:
        a = final["app"]
        print(f"a one-minute clip, no mark:  AUROC {a['absolute']['auroc']:.3f}, sensitivity {a['absolute']['sensitivity']:.3f} at specificity {a['absolute']['specificity']:.3f}")
        for m in a["marks"]:
            print(f"  against a mark of {m['mark_recordings']:2d} recordings: AUROC {m['auroc']:.3f}, sensitivity {m['sensitivity']:.3f} at specificity {m['specificity']:.3f}, threshold {m['threshold']:+.2f}")
    (REPORTS_DIR / "final.json").write_text(json.dumps(final, indent=1, default=float), encoding="utf-8")


if __name__ == "__main__":
    main()
