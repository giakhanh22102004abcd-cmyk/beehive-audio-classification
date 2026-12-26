"""Classical models on the four SBCM hives.

    python scripts/03_ml.py ladder     # the same model under six splits, easiest to hardest
    python scripts/03_ml.py zoo        # 3 feature families x 5 models on hives never heard
    python scripts/03_ml.py env        # what the sensors add, alone and next to the sound
    python scripts/03_ml.py nested     # family, model and settings chosen inside the training hives only
    python scripts/03_ml.py final      # the chosen setting under every split
    python scripts/03_ml.py hives      # the chosen setting taught by one, two or three hives
    python scripts/03_ml.py recorder   # taught only by the other hive with the same kind of recorder
    python scripts/03_ml.py window     # the deployed kind of model: one answer per 5 seconds
    python scripts/03_ml.py bee        # "are there bees at all": NU-Hive hives held out in turn

    --features acoustic,cnn14          restrict the zoo to some feature families

A model is fitted on one-minute clips (the mean and the spread of the 5-second windows inside
the clip), its three state probabilities are averaged over the clips of an hourly recording,
and the recording is what gets scored. Out-of-fold predictions of every run are kept in
``reports/predictions/`` for the later steps (own-baseline score, smoothing, ensemble, replay).
"""

from __future__ import annotations

import argparse
import itertools
import json
import time

import numpy as np
import pandas as pd

import _bootstrap  # noqa: F401
from beehive.config import DATA_DIR, PREDICTIONS_DIR, STATE_KEYS, TABLES_DIR, ensure_dirs
from beehive.experiment import CONTRASTS, add_scores, load_data, per_recording, ranking, score_recordings, unit_features, unit_table
from beehive.ml import MODEL_NAMES, cross_validate, fit_model, make_pipeline, proba_full, split_meta
from beehive.protocols import HARD_PROTOCOLS, PROTOCOLS

PCA_DIM = 128
ALL_PROTOCOLS = (*PROTOCOLS, "device")
FAMILIES = ("acoustic", "resnet50", "cnn14")
NESTED_FAMILIES = ("acoustic", "motion")
NESTED_GRID: dict[str, tuple[dict, ...]] = {
    "logreg": ({"C": 0.01}, {"C": 0.1}, {"C": 1.0}),
    "random_forest": ({"min_samples_leaf": 3}, {"min_samples_leaf": 15}, {"min_samples_leaf": 15, "max_features": 0.1}, {"min_samples_leaf": 3, "max_depth": 6}),
    "lightgbm": ({"num_leaves": 15, "min_child_samples": 40}, {"num_leaves": 7, "min_child_samples": 80},
                 {"num_leaves": 7, "min_child_samples": 80, "colsample_bytree": 0.2, "n_estimators": 200}),
}


def run(data, spec: str, model: str, protocol: str, unit: str = "clip", params=None) -> tuple[dict, pd.DataFrame]:
    table = unit_table(data, unit)
    X, emb_width = unit_features(data, spec, unit)
    y = table["y_state"].to_numpy()
    # a window model is fitted on every other window: neighbours are near-duplicates
    mask = (table.groupby("clip_id").cumcount().to_numpy() % 2 == 0) if unit == "window" else None
    t0 = time.time()
    proba, fold = cross_validate(X, y, table, protocol, model, params=params, pca=PCA_DIM if emb_width else None,
                                 pca_columns=emb_width if emb_width and X.shape[1] > emb_width else None,
                                 n_classes=len(STATE_KEYS), train_mask=mask)
    rec = per_recording(table, proba)
    rec["fold"] = rec["recording"].map(table.assign(fold=fold).drop_duplicates("recording").set_index("recording")["fold"]).to_numpy()
    rec.attrs["units"] = proba  # one row per clip or window, in the order of unit_table
    row = {"features": spec, "model": model, "protocol": protocol, "unit": unit, **score_recordings(rec, ci=True),
           "n_features": X.shape[1], "seconds": round(time.time() - t0)}
    return row, rec


def line(row: dict) -> str:
    return (f"{row['features']:22s} {row['model']:14s} {row['protocol']:9s} alarm AUROC {row['alarm_auroc']:.3f} "
            f"[{row['alarm_auroc_ci_low']:.3f}, {row['alarm_auroc_ci_high']:.3f}] inside hive {row['alarm_auroc_within_hive']:.3f} "
            f"queenless {row['queenless_auroc']:.3f} bal.acc {row['state_balanced_accuracy']:.3f} ({row['seconds']}s)")


def sweep(data, jobs, table_name: str, prefix: str) -> None:
    """Run (spec, model, protocol, unit) jobs, saving the table after each one."""
    path = TABLES_DIR / table_name
    done = pd.read_csv(path) if path.exists() else pd.DataFrame()
    for spec, model, protocol, unit in jobs:
        if len(done) and ((done["features"] == spec) & (done["model"] == model) & (done["protocol"] == protocol) & (done["unit"] == unit)).any():
            continue
        row, rec = run(data, spec, model, protocol, unit)
        stem = f"{prefix}_{spec.replace('+', '-')}_{model}_{protocol}"
        rec.to_csv(PREDICTIONS_DIR / f"{stem}.csv", index=False, float_format="%.5f")
        np.save(PREDICTIONS_DIR / f"{stem}_units.npy", rec.attrs["units"].astype(np.float16))
        print(line(row), flush=True)
        # another process may be filling the same table: read it again before writing
        done = pd.read_csv(path) if path.exists() else pd.DataFrame()
        done = pd.concat([done, pd.DataFrame([row])], ignore_index=True)
        done.to_csv(path, index=False, float_format="%.4f")


# Two members that vote with their probabilities: a linear model and a tree model fail on different hives.
NESTED_BLENDS: tuple[dict[str, dict], ...] = (
    {"logreg": {"C": 0.01}, "random_forest": {"min_samples_leaf": 15}},
    {"logreg": {"C": 0.01}, "lightgbm": {"num_leaves": 15, "min_child_samples": 40}},
)


# Round 2, on the motion family only (acoustic turns upside down on a recorder it has not heard):
# stronger regularisation, every hive weighing the same in the fit (S4 alone has a third of the
# hours), learning "queen problem or not" instead of the three states, Extra Trees, and more blends.
# Appended after round 1, so the index of every round-1 candidate (and its cached fits) is unchanged.
HIVE = {"_balance": "hive"}
ALARM_TARGET = {"_target": "alarm"}
ROUND2_SINGLE: tuple[tuple[str, dict], ...] = (
    ("logreg", {"C": 0.003}), ("logreg", {"C": 0.001}),
    ("logreg", {"C": 0.01, **HIVE}), ("logreg", {"C": 0.003, **HIVE}),
    ("random_forest", {"min_samples_leaf": 40}),
    ("random_forest", {"min_samples_leaf": 15, **HIVE}), ("random_forest", {"min_samples_leaf": 40, **HIVE}),
    ("extra_trees", {"min_samples_leaf": 15}),
    ("logreg", {"C": 0.01, **ALARM_TARGET}), ("random_forest", {"min_samples_leaf": 15, **ALARM_TARGET}),
)
ROUND2_BLENDS: tuple[dict, ...] = (
    {"logreg": {"C": 0.003}, "random_forest": {"min_samples_leaf": 15}},
    {"logreg": {"C": 0.01}, "random_forest": {"min_samples_leaf": 40}},
    {"logreg": {"C": 0.01}, "random_forest": {"min_samples_leaf": 15}, "lightgbm": {"num_leaves": 15, "min_child_samples": 40}},
    {"logreg": {"C": 0.01}, "random_forest": {"min_samples_leaf": 15}, **HIVE},
    {"logreg": {"C": 0.003}, "random_forest": {"min_samples_leaf": 40}, **HIVE},
    {"logreg": {"C": 0.01}, "extra_trees": {"min_samples_leaf": 15}},
    {"logreg": {"C": 0.01}, "random_forest": {"min_samples_leaf": 15}, **ALARM_TARGET},
)


def blend_members(params: dict) -> list[tuple[str, dict]]:
    """The members of a blend with the blend's own weighting and target, as single candidates."""
    own, meta = split_meta(params)
    return [(member, {**settings, **meta}) for member, settings in own.items()]


def candidates(round2: bool = False) -> list[tuple[str, str, dict]]:
    """Single models first (their order is the index of the cached fits), then the blends of each
    family, then (``round2``) round 2. Every member of a blend is also a single candidate."""
    single = [(f, m, dict(params)) for f in NESTED_FAMILIES for m, grid in NESTED_GRID.items() for params in grid]
    out = single + [(f, "blend", {m: dict(own) for m, own in blend.items()}) for f in NESTED_FAMILIES for blend in NESTED_BLENDS]
    if round2:
        out += [("motion", m, dict(params)) for m, params in ROUND2_SINGLE]
        out += [("motion", "blend", {k: (dict(v) if isinstance(v, dict) else v) for k, v in blend.items()}) for blend in ROUND2_BLENDS]
    for family, model, params in out:
        if model == "blend":
            for member in blend_members(params):
                assert (family, *member) in out, f"blend member {member} is not a candidate"
    return out


def monitor(table: pd.DataFrame, proba: np.ndarray, ci: bool = False) -> dict:
    """The published scores of a set of out-of-fold clip probabilities: the alarm score against
    the hive's own first 12 hours, averaged over a day, ranked over the hours after. One block
    per contrast (all hours, queen loss, recovery), ``balanced`` (the mean of the last two)
    and ``weakest`` (the lower of the two)."""
    rec = add_scores(per_recording(table, proba))
    out: dict = {c: ranking(rec, "score_smooth", ci=ci, contrast=c) for c in CONTRASTS}
    two = [out[c]["auroc"] for c in ("loss", "recovery") if np.isfinite(out[c]["auroc"])]
    out["balanced"] = float(np.mean(two)) if two else float("nan")
    out["weakest"] = float(np.min(two)) if two else float("nan")
    return out


def monitor_columns(m: dict) -> dict:
    row = {"monitor_balanced": m["balanced"], "monitor_weakest": m["weakest"]}
    for c in CONTRASTS:
        row.update({f"monitor_{c}": m[c]["auroc"], f"monitor_{c}_within_hive": m[c]["auroc_within_hive"], f"monitor_{c}_worst_hive": m[c]["auroc_worst_hive"]})
        if "ci_low" in m[c]:
            row.update({f"monitor_{c}_ci_low": m[c]["ci_low"], f"monitor_{c}_ci_high": m[c]["ci_high"]})
    return row


CRITERIA = ("robust", "weakest", "loss")  # the first one decides what ships
SCENARIOS = {"known": "a hive whose kind of recorder the model has heard on another hive",
             "other": "a hive whose kind of recorder the model has never heard"}


def nested(data, round2: bool = False, top: int = 1) -> None:
    """Choose the feature family, the model and its settings without the scored hive, once
    for each of the two situations a monitor meets.

    known   The scored hive is left out; the three others train. Among those three, a
            candidate is fitted on two hives and scored on the third wherever the third's kind
            of recorder is also among the two (two inner folds). The winner is fitted on the
            three hives and scores the hive left out.
    other   The scored hive and the other hive with its recorder are both left out of
            training; the two hives of the other recorder train. The candidate is chosen on
            the scored hive's recorder-mate (one inner fold) and then scores the hive itself.

    Two inner scores are kept for every candidate and every hive left out. ``weakest`` is the
    lower of the AUROC for queen loss (original queen against no accepted queen) and for
    recovery (accepted new queen against no accepted queen), both with one threshold for every
    hive: the app has a single alarm threshold, and a score that only tells the early weeks
    from the late ones wins one question and loses the other. It is measured once on inner
    hives whose kind of recorder trains (``known_weakest``) and once on the inner hive whose
    kind of recorder does not (``other_weakest``).

    What ships is chosen by ``robust``, the lower of those two. Nobody who uses the app owns
    one of the two recorders of this dataset, so a candidate that is excellent on a recorder
    it has heard and upside down on any other one is of no use. The same procedure is also
    run with ``weakest`` and with queen loss alone inside each situation, to show how much
    the criterion matters. The published numbers are those of the whole procedure, choice
    included. Fits are shared: a pair of training hives serves several folds, so there are
    six pairs and up to four triples per candidate, cached in ``data/tmp/nested``. The one
    setting that ships has the best ``robust`` score averaged over the four hives.

    ``round2`` adds the round-2 candidates; ``top`` > 1 averages the probabilities of the ``top``
    candidates with the best inner score instead of taking the single best. Either one writes its
    tables under its own name (``ml_nested_r2_top3.csv``...), next to the published ones."""
    tag = "" if (not round2 and top == 1) else f"_r{2 if round2 else 1}_top{top}"
    table = unit_table(data, "clip")
    y, hive = table["y_state"].to_numpy(), table["hive"].to_numpy()
    device = table.drop_duplicates("hive").set_index("hive")["device"].to_dict()
    hives = sorted(pd.unique(hive))
    mate = {h: next(o for o in hives if o != h and device[o] == device[h]) for h in hives}
    X = {f: unit_features(data, f, "clip")[0] for f in NESTED_FAMILIES}
    cache = DATA_DIR / "tmp" / "nested"
    cache.mkdir(parents=True, exist_ok=True)
    k = len(STATE_KEYS)
    cands = candidates(round2)

    def fit_predict(ci: int, train: tuple[str, ...]) -> np.ndarray:
        """Probabilities of every clip outside ``train`` (rows inside it stay NaN)."""
        path = cache / f"c{ci:02d}_{'-'.join(train)}.npy"
        family, model, params = cands[ci]
        if model == "blend":  # the mean of its members' probabilities, which are fitted and cached on their own
            return np.mean([fit_predict(cands.index((family, member, own)), train) for member, own in blend_members(params)], axis=0)
        proba = np.full((len(y), k), np.nan, np.float32)
        te = np.flatnonzero(~np.isin(hive, train))
        if path.exists():
            proba[te] = np.load(path)
            return proba
        tr = np.flatnonzero(np.isin(hive, train))
        pipe = fit_model(make_pipeline(model, params), X[family][tr], y[tr], hive[tr])
        proba[te] = proba_full(pipe, X[family][te], k)
        np.save(path, proba[te])
        return proba

    def score(proba: np.ndarray, which: list[str]) -> dict:
        rows = np.flatnonzero(np.isin(hive, which))
        m = monitor(table.iloc[rows].reset_index(drop=True), proba[rows])
        return {"weakest": m["weakest"], "balanced": m["balanced"], "loss": m["loss"]["auroc"], "recovery": m["recovery"]["auroc"]}

    inner_rows = []
    for ci, (family, model, params) in enumerate(cands):
        t0 = time.time()
        pair = {tr: fit_predict(ci, tr) for tr in itertools.combinations(hives, 2)}
        for held in hives:
            rest = [h for h in hives if h != held]
            proba = np.full((len(y), k), np.nan, np.float32)
            for inner in rest:  # the hive scored inside: predicted by the two other training hives
                proba[hive == inner] = pair[tuple(h for h in rest if h != inner)][hive == inner]
            known = [h for h in rest if h != mate[held]]  # their recorder-mate is among the two that train
            row = {"candidate": ci, "family": family, "model": model, "params": json.dumps(params), "held_out": held}
            for scenario, which in (("known", known), ("other", [mate[held]])):
                row.update({f"{scenario}_{key}": v for key, v in score(proba, which).items()})
            inner_rows.append(row)
        mine = pd.DataFrame(inner_rows[-len(hives):])
        print(f"{ci:2d} {family:9s} {model:14s} {json.dumps(params):70s} inner, known recorder: weakest {mine['known_weakest'].mean():.3f} "
              f"loss {mine['known_loss'].mean():.3f} recovery {mine['known_recovery'].mean():.3f}; other recorder: weakest {mine['other_weakest'].mean():.3f} {time.time() - t0:.0f}s", flush=True)
        pd.DataFrame(inner_rows).to_csv(TABLES_DIR / f"ml_nested_inner{tag}.csv", index=False, float_format="%.4f")
    inner = pd.DataFrame(inner_rows)
    inner["robust"] = inner[["known_weakest", "other_weakest"]].min(axis=1, skipna=False)

    rows, chosen = [], {}
    runs = [("known", "hive", c) for c in CRITERIA] + [("other", "device", c) for c in CRITERIA[:2]]
    for scenario, protocol, criterion in runs:
        column = "robust" if criterion == "robust" else f"{scenario}_{criterion}"
        proba = np.full((len(y), k), np.nan, np.float32)
        picks = {}
        for held in hives:
            mine = inner[(inner["held_out"] == held) & inner[column].notna()]
            best_ones = [int(c) for c in mine.nlargest(top, column)["candidate"]]
            best = best_ones[0]
            picks[held] = best
            train = tuple(h for h in hives if h != held) if scenario == "known" else tuple(h for h in hives if device[h] != device[held])
            proba[hive == held] = np.mean([fit_predict(c, train)[hive == held] for c in best_ones], axis=0)
            print(f"{scenario}/{criterion}: held out {held}, trained on {'+'.join(train)}: chose {[cands[c] for c in best_ones]} "
                  f"(inner {mine[column].max():.3f}, candidates {mine[column].min():.3f}-{mine[column].max():.3f})", flush=True)
        chosen[(scenario, criterion)] = picks
        rec = per_recording(table, proba)
        rec["fold"] = rec["hive"] if scenario == "known" else rec["device"]
        stem = f"ml_nested{tag}" if criterion == CRITERIA[0] else f"ml_nested{tag}-{criterion}"
        rec.to_csv(PREDICTIONS_DIR / f"{stem}_{protocol}.csv", index=False, float_format="%.5f")
        np.save(PREDICTIONS_DIR / f"{stem}_{protocol}_units.npy", proba.astype(np.float16))
        m = monitor(table, proba, ci=True)
        rows.append({"scenario": scenario, "criterion": criterion, "protocol": protocol, **score_recordings(rec, ci=True), **monitor_columns(m),
                     "chosen": json.dumps({h: [cands[c][0], cands[c][1], cands[c][2]] for h, c in picks.items()})})
        print(f"nested, {SCENARIOS[scenario]}, chosen by {criterion}, own mark + daily mean: " + "; ".join(
            f"{c} AUROC {m[c]['auroc']:.3f} [{m[c].get('ci_low', float('nan')):.3f}, {m[c].get('ci_high', float('nan')):.3f}] inside hive {m[c]['auroc_within_hive']:.3f}"
            for c in CONTRASTS), flush=True)
    pd.DataFrame(rows).to_csv(TABLES_DIR / f"ml_nested{tag}.csv", index=False, float_format="%.4f")

    columns = ["robust"] + [f"{s}_{c}" for s in SCENARIOS for c in ("weakest", "loss", "recovery")]
    choice = inner.groupby(["candidate", "family", "model", "params"], as_index=False)[columns].mean()
    for scenario in SCENARIOS:
        picks = chosen[(scenario, CRITERIA[0])]
        choice[f"chosen_{scenario}"] = choice["candidate"].map(pd.Series(list(picks.values())).value_counts()).fillna(0).astype(int)
    choice["ships_as"] = ""
    choice.loc[choice["robust"].nlargest(top).index, "ships_as"] = "ml_final"
    choice = choice.sort_values("robust", ascending=False)
    choice.to_csv(TABLES_DIR / f"ml_nested_choice{tag}.csv", index=False, float_format="%.4f")
    print(choice.drop(columns="candidate").to_string(index=False, float_format="%.3f"), flush=True)


def shipped(name: str) -> tuple[str, str, dict]:
    choice = pd.read_csv(TABLES_DIR / "ml_nested_choice.csv", keep_default_na=False)
    row = choice[choice["ships_as"] == name].iloc[0]
    return row["family"], row["model"], json.loads(row["params"])


def final(data) -> None:
    """The setting that ships (``ml_final``) under every split. Saved for the analysis and the web data."""
    rows = []
    for name in ("ml_final",):
        family, model, params = shipped(name)
        for protocol in (*HARD_PROTOCOLS, "same_device", "random", "recording", "day"):
            row, rec = run(data, family, model, protocol, "clip", params)
            rec.to_csv(PREDICTIONS_DIR / f"{name}_{protocol}.csv", index=False, float_format="%.5f")
            np.save(PREDICTIONS_DIR / f"{name}_{protocol}_units.npy", rec.attrs["units"].astype(np.float16))
            scored = add_scores(rec)
            m: dict = {c: ranking(scored, "score_smooth", ci=True, contrast=c) for c in CONTRASTS}
            two = [m[c]["auroc"] for c in ("loss", "recovery") if np.isfinite(m[c]["auroc"])]
            m |= {"balanced": float(np.mean(two)) if two else float("nan"), "weakest": float(np.min(two)) if two else float("nan")}
            rows.append({"name": name, **row, "params": json.dumps(params), **monitor_columns(m)})
            print(name, line(row), "own mark + daily mean: " + ", ".join(f"{c} {m[c]['auroc']:.3f} (inside {m[c]['auroc_within_hive']:.3f})" for c in CONTRASTS), flush=True)
            pd.DataFrame(rows).to_csv(TABLES_DIR / "ml_final.csv", index=False, float_format="%.4f")


def hives(data) -> None:
    """How many hives does the shipped setting need to hear? It is fitted on every set of one,
    two and three hives and reads each hive left out; the own-mark daily score is ranked
    inside that hive. ``recorder_heard`` tells whether a training hive had the same recorder."""
    family, model, params = shipped("ml_final")
    table = unit_table(data, "clip")
    X, _ = unit_features(data, family, "clip")
    y, hive = table["y_state"].to_numpy(), table["hive"].to_numpy()
    device = table.drop_duplicates("hive").set_index("hive")["device"].to_dict()
    names = sorted(pd.unique(hive))
    rows = []
    for n in (1, 2, 3):
        for train in itertools.combinations(names, n):
            tr = np.isin(hive, train)
            pipe = fit_model(make_pipeline(model, params), X[tr], y[tr], hive[tr])
            for held in (h for h in names if h not in train):
                te = np.flatnonzero(hive == held)
                m = monitor(table.iloc[te].reset_index(drop=True), proba_full(pipe, X[te], len(STATE_KEYS)))
                rows.append({"n_train": n, "train": "+".join(train), "held_out": held, "recorder_heard": device[held] in {device[h] for h in train},
                             **{f"{c}_auroc": m[c]["auroc"] for c in CONTRASTS}})
                print(rows[-1], flush=True)
            pd.DataFrame(rows).to_csv(TABLES_DIR / "ml_hives.csv", index=False, float_format="%.4f")
    t = pd.DataFrame(rows)
    print(t.groupby("n_train")[[f"{c}_auroc" for c in CONTRASTS]].mean().to_string(float_format="%.3f"))
    print(t.groupby(["n_train", "recorder_heard"])[[f"{c}_auroc" for c in CONTRASTS]].agg(["mean", "count"]).to_string(float_format="%.3f"))


def bee(data) -> None:
    """A two-way model "bees / no bees" on 5-second windows. The four SBCM hives only have
    windows with bees, so the empty-hive examples all come from NU-Hive: one of its two
    hives is held out in turn, with its microphone and its yard."""
    from sklearn.metrics import balanced_accuracy_score, roc_auc_score

    table = data.table
    X = data.matrix("acoustic")
    y = table["bee"].to_numpy()
    hive, sbcm = table["hive"].to_numpy(), (table["dataset"] == "sbcm").to_numpy()
    thin = table.groupby("clip_id").cumcount().to_numpy() % 6 == 0  # one SBCM window in six is plenty of "bees"
    rows = []
    for held in sorted(pd.unique(hive[~sbcm])):
        tr = np.flatnonzero((sbcm & thin) | (~sbcm & (hive != held)))
        te = np.flatnonzero(~sbcm & (hive == held))
        pipe = fit_model(make_pipeline("lightgbm", {"n_estimators": 300}), np.asarray(X[tr], np.float32), y[tr])
        p = pipe.predict_proba(np.asarray(X[te], np.float32))[:, 1]
        row = {"held_out": held, "windows": len(te), "with_bees": int(y[te].sum()), "bee_auroc": roc_auc_score(y[te], p),
               "bee_balanced_accuracy": balanced_accuracy_score(y[te], p >= 0.5),
               "bee_sensitivity": float((p[y[te] == 1] >= 0.5).mean()), "nobee_specificity": float((p[y[te] == 0] < 0.5).mean())}
        rows.append(row)
        print(row, flush=True)
    pd.DataFrame(rows).to_csv(TABLES_DIR / "ml_bee.csv", index=False, float_format="%.4f")


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["ladder", "zoo", "env", "nested", "final", "hives", "recorder", "window", "bee"])
    ap.add_argument("--features", default=",".join(FAMILIES))
    ap.add_argument("--round2", action="store_true", help="nested: add the round-2 candidates")
    ap.add_argument("--top", type=int, default=1, help="nested: average the probabilities of this many best candidates")
    args = ap.parse_args()
    ensure_dirs()
    data = load_data()

    if args.stage == "ladder":
        sweep(data, [("acoustic", m, p, "clip") for m in ("logreg", "lightgbm") for p in ALL_PROTOCOLS], "ml_ladder.csv", "ml")
    elif args.stage == "zoo":
        for f in args.features.split(","):  # one table per family, so families can run side by side
            sweep(data, [(f, m, p, "clip") for m in MODEL_NAMES for p in HARD_PROTOCOLS], f"ml_zoo_{f}.csv", "ml")
    elif args.stage == "env":
        specs = ("acoustic", "env", "env_rolling", "pressure", "acoustic+env", "acoustic+env_rolling")
        sweep(data, [(s, "lightgbm", p, "clip") for s in specs for p in ALL_PROTOCOLS], "env_ablation.csv", "ml")
    elif args.stage == "nested":
        nested(data, round2=args.round2, top=args.top)
    elif args.stage == "final":
        final(data)
    elif args.stage == "hives":
        hives(data)
    elif args.stage == "recorder":
        sweep(data, [("acoustic", m, "same_device", "clip") for m in MODEL_NAMES], "ml_recorder.csv", "ml")
    elif args.stage == "window":
        sweep(data, [("acoustic", "lightgbm", p, "window") for p in HARD_PROTOCOLS], "ml_window.csv", "mlw")
    elif args.stage == "bee":
        bee(data)


if __name__ == "__main__":
    main()
