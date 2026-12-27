"""Fit the shipped models on all the data and write the bundle the app loads.

    python scripts/06_export.py

The setting (feature family, model, its parameters) is the row marked ``ml_final`` in
``reports/tables/ml_nested_choice.csv``, chosen by ``03_ml.py nested``. Run ``03_ml.py final``,
``03_ml.py hives`` and ``05_analysis.py --final ml_final`` first: the thresholds and the measured
scores written into the card are read from ``reports/final.json`` and the tables, and they all
come from hives the model had not heard. Nothing is measured here.

    models/nghe_to/gbm.joblib   state: queen-state model on one-minute clips
                                bee:   "bees heard / not heard" model on 5-second windows
    models/nghe_to/card.json    rules of the verdict, what was measured, what it was trained on
"""

from __future__ import annotations

import json
import time

import joblib
import numpy as np
import pandas as pd

import _bootstrap  # noqa: F401
from beehive.config import REPORTS_DIR, SAMPLE_RATE, STATE_KEYS, TABLES_DIR, WINDOW_SECONDS
from beehive.experiment import CONTRASTS, load_data, unit_features, unit_table
from beehive.inference import BUNDLE_DIR, BUNDLE_VERSION, RULES
from beehive.ml import MODEL_VI, fit_model, make_pipeline

MODEL_VERSION = "2.0.0"  # raised when a newly trained model is released; the program has its own, beehive.__version__
MIN_RECORDINGS_A_DAY = 8  # below this the daily mean loses most of what it gains (final_sampling.csv)
MARK_RECORDINGS = 3  # the smallest mark that was measured to help (final_sweep.csv)


def sigmoid(z: float) -> float:
    return float(1.0 / (1.0 + np.exp(-z)))


def clean(obj):
    """NaN and infinity are not JSON: the browser refuses the whole file. They become null."""
    if isinstance(obj, dict):
        return {k: clean(v) for k, v in obj.items()}
    if isinstance(obj, (list, tuple)):
        return [clean(v) for v in obj]
    if isinstance(obj, (float, np.floating)):
        return float(obj) if np.isfinite(obj) else None
    if isinstance(obj, np.integer):
        return int(obj)
    return obj


def three(block: dict) -> dict:
    """The three contrasts of one split, as the card publishes them."""
    return {c: {"auroc": round(block[c]["auroc"], 4), "ci": [round(block[c]["ci_low"], 4), round(block[c]["ci_high"], 4)],
                "auroc_within_hive": round(block[c]["auroc_within_hive"], 4)} for c in CONTRASTS}


def level(block: dict, threshold: float, target: float) -> dict:
    op = block["operating_point"]
    return {"specificity_target": target, "threshold": round(threshold, 4), "sensitivity": round(op["sensitivity"], 4), "specificity": round(op["specificity"], 4)}


def main() -> None:
    final = json.loads((REPORTS_DIR / "final.json").read_text(encoding="utf-8"))
    if final["model"] != "ml_final":
        raise SystemExit(f"reports/final.json describes {final['model']}: run 05_analysis.py --final ml_final")
    setting = final["setting"]
    family, model, params = setting["family"], setting["model"], setting["params"]
    splits = pd.read_csv(TABLES_DIR / "ml_final.csv").set_index("protocol")
    grown = pd.read_csv(TABLES_DIR / "ml_hives.csv").groupby("n_train")[[f"{c}_auroc" for c in CONTRASTS]].mean()
    per_day = pd.read_csv(TABLES_DIR / "final_sampling.csv")
    sweep = pd.read_csv(TABLES_DIR / "final_sweep.csv")
    bees = pd.read_csv(TABLES_DIR / "ml_bee.csv")

    data = load_data()
    table = unit_table(data, "clip")
    X, _ = unit_features(data, family, "clip")
    t0 = time.time()
    state = fit_model(make_pipeline(model, params), X, table["y_state"].to_numpy(), table["hive"].to_numpy())
    print(f"state model: {family} {model} {params} on {X.shape[0]} clips x {X.shape[1]} features, {time.time() - t0:.0f}s")

    # bees / no bees: every NU-Hive window (the only source of "no bees"), one SBCM window in six
    t = data.table
    sbcm = (t["dataset"] == "sbcm").to_numpy()
    rows = np.flatnonzero(~sbcm | (t.groupby("clip_id").cumcount().to_numpy() % 6 == 0))
    bee = fit_model(make_pipeline("lightgbm", {"n_estimators": 300}), np.asarray(data.matrix("acoustic")[rows], np.float32), t["bee"].to_numpy()[rows])
    print(f"bee model: {len(rows)} windows, {int((t['bee'].to_numpy()[rows] == 0).sum())} without bees")

    BUNDLE_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump({"state": state, "bee": bee, "unit": "clip", "family": family}, BUNDLE_DIR / "gbm.joblib", compress=3)

    hive, app = final["protocols"]["hive"], final["app"]
    scored = pd.read_csv(REPORTS_DIR / "predictions" / "final_hive.csv")
    calm = scored[~scored["baseline"] & (scored["y_alarm"] == 0)]
    rec = t[sbcm].drop_duplicates("recording")
    rules = {**RULES, "mark_needed": True,
             # one recording, for reference only
             "alarm_threshold": round(sigmoid(app["absolute"]["threshold"]), 4),
             "own_threshold": round(app["own_mark"]["threshold"], 4), "own_margin": round(app["own_mark"]["margin"], 4),
             # the monitor: mean of the own-mark scores of the last hours against two lines
             "monitor_threshold": round(hive["deploy_threshold"], 4), "monitor_watch": round(hive["watch"]["deploy_threshold"], 4),
             "monitor_margin": round(0.25 * float(calm["score_smooth"].std()), 4), "monitor_hours": final["smooth_hours"],
             "monitor_min_recordings": MIN_RECORDINGS_A_DAY, "mark_min_recordings": MARK_RECORDINGS, "mark_hours": final["baseline_hours"]}

    nested = final["nested"]
    names = {"logreg": "hồi quy logistic", "random_forest": "rừng ngẫu nhiên", "extra_trees": "Extra Trees", "lightgbm": "LightGBM"}
    label = " + ".join(names.get(m, m) for m in params if not m.startswith("_")) if model == "blend" else MODEL_VI.get(model, model)
    mark_gain = sweep[sweep["smooth_hours"] == final["smooth_hours"]].set_index("baseline_hours")["auroc"]
    public = {
        "name": "Nghe Tổ", "version": MODEL_VERSION, "model": label, "family": family, "params": params,
        "n_features": int(X.shape[1]), "unit_seconds": 60, "window_seconds": WINDOW_SECONDS, "sample_rate": SAMPLE_RATE, "states": list(STATE_KEYS),
        "trained_on": {"dataset": "Smart Bee Colony Monitor (Kaggle, CC0)", "hives": int(rec["hive"].nunique()), "recordings": int(len(rec)),
                       "clips": int(len(table)), "hours": round(float(sbcm.sum()) * WINDOW_SECONDS / 3600, 1)},
        "rules": {k: rules[k] for k in ("alarm_threshold", "own_threshold", "own_margin", "monitor_threshold", "monitor_watch", "monitor_margin",
                                        "monitor_hours", "monitor_min_recordings", "mark_min_recordings", "mark_hours", "nobee_share", "min_windows")},
        "measured": {
            "note": "Mọi con số đo trên tổ mô hình chưa từng nghe (để riêng từng tổ), điểm trừ mốc của chính tổ đó rồi lấy trung bình 24 giờ.",
            "monitor": {"baseline_hours": final["baseline_hours"], "smooth_hours": final["smooth_hours"], "contrasts": three(hive["contrasts"]),
                        "raw_auroc": round(hive["raw"]["auroc"], 4),
                        "levels": {"alarm": level(hive, hive["deploy_threshold"], final["specificity_target"]),
                                   "watch": level(hive["watch"], hive["watch"]["deploy_threshold"], hive["watch"]["specificity_target"])},
                        "replay": {"alarm": hive["replay"], "watch": hive["watch"]["replay"]}},
            "selection": {"candidates": setting["candidates"], "contrasts": three(nested["known"]["robust"])},
            "other_recorder": {"contrasts": three(final["protocols"]["device"]["contrasts"]), "selection": three(nested["other"]["robust"])},
            "other_cohort": {"contrasts": three(final["protocols"]["cohort"]["contrasts"])},
            "hives_needed": [{"hives": int(n), **{c: round(float(r[f"{c}_auroc"]), 4) for c in CONTRASTS}} for n, r in grown.iterrows()],
            "per_day": [{"recordings": int(r["per_day"]), "auroc": round(float(r["auroc"]), 4), "auroc_within_hive": round(float(r["auroc_within_hive"]), 4)}
                        for _, r in per_day.iterrows()],
            "mark": {"none": round(float(mark_gain[0]), 4), **{f"{int(b)}h": round(float(mark_gain[b]), 4) for b in (1, 3, 12)}},
            "one_recording": app,
            "easy_splits": {p: round(float(splits.loc[p, "monitor_all"]), 4) for p in ("random", "recording", "day")},
            "bee": {"auroc": round(float(bees["bee_auroc"].mean()), 4), "bee_sensitivity": round(float(bees["bee_sensitivity"].mean()), 4),
                    "nobee_specificity": round(float(bees["nobee_specificity"].mean()), 4)},
        },
    }
    card = {"version": BUNDLE_VERSION, "weights": {"gbm": 1.0}, "rules": rules, "public": public}
    (BUNDLE_DIR / "card.json").write_text(json.dumps(clean(card), ensure_ascii=False, indent=1, allow_nan=False), encoding="utf-8")
    size = sum(f.stat().st_size for f in BUNDLE_DIR.iterdir()) / 1e6
    print(f"bundle {BUNDLE_DIR} ({size:.1f} MB); rules {rules}")


if __name__ == "__main__":
    main()
