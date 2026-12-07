"""Can a model hold up on a hive day it has never heard? Band-limited features, tested honestly.

    python scripts/08_cross_session.py            # features, every setting, nested choice
    python scripts/08_cross_session.py --reuse    # keep the cached features

Run after scripts/02_pipeline_b.py (its five leave-one-session-out models are the baseline).

What is tried (``beehive/bandfeat.py``):
* features that look only below 4 kHz or 8 kHz (no trace of the recorder's sample rate), with
  or without the clip's loudness, against the same features over the whole 22 kHz;
* per-recording normalisation: none, every feature rescaled inside its recording, or two steps
  (bee sound or not on the rescaled features, queen or not on the raw ones);
* a logistic regression, three strengths.

How it is scored: one session (one hive on one day) is left out, the model is fit on the other
four and judged on the one it never heard. The setting itself is chosen WITHOUT the left-out
session (the same leave-one-out inside the four that remain), so the last table is not tuned
on its own test.

Writes reports/tables/cross_session_settings.csv (every setting, each session unseen),
cross_session_nested.csv (the honest score), cross_session_recordings.csv, session_id_features.csv
and reports/predictions/cross_session_nested.csv.
"""

import _bootstrap  # noqa: F401

import argparse
import itertools
import time

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from beehive.bandfeat import BandStats, band_features, normalise_by_group
from beehive.config import CLASS_KEYS, MODELS_DIR, PROCESSED_DIR, REPORTS_DIR, SEED, TABLES_DIR
from beehive.features import int16_to_float
from beehive.inference import verdict
from beehive.store import ClipStore

BANDS = {"4k": 4000.0, "8k": 8000.0, "22k": None}
FEATURES = ("4k", "8k", "8k+level", "22k")
NORMS = ("none", "recording", "two-step")
STRENGTHS = (0.01, 0.1, 1.0)
SETTINGS = [f"{f}|{n}|{c}" for f, n, c in itertools.product(FEATURES, NORMS, STRENGTHS)]
NOBEE = CLASS_KEYS.index("nobee")


def logreg(c: float):
    return make_pipeline(StandardScaler(), LogisticRegression(C=c, max_iter=1000, class_weight="balanced"))


def proba3(model, x) -> np.ndarray:
    """Probabilities in the order of CLASS_KEYS, zero for a class the model never saw."""
    out = np.zeros((len(x), len(CLASS_KEYS)), np.float32)
    out[:, model.classes_] = model.predict_proba(x)
    return out


def fit_predict(setting: str, feats: dict, y, train, test) -> np.ndarray:
    """Three-class probabilities for the ``test`` rows from a model fit on the ``train`` rows."""
    f, norm, c = setting.split("|")
    c = float(c)
    raw = feats[f]["none"]
    if norm != "two-step":
        x = feats[f][norm]
        return proba3(logreg(c).fit(x[train], y[train]), x[test])
    # step 1: bee sound or not, features rescaled inside each recording
    xr = feats[f]["recording"]
    sound = (y != NOBEE).astype(int)
    m1 = logreg(c).fit(xr[train], sound[train])
    p_sound = m1.predict_proba(xr[test])[:, list(m1.classes_).index(1)] if 1 in m1.classes_ else np.zeros(test.sum())
    # step 2: queen or not, on clips with bee sound, features as they are
    with_sound = train & (y != NOBEE)
    out = np.zeros((int(test.sum()), len(CLASS_KEYS)), np.float32)
    out[:, NOBEE] = 1.0 - p_sound
    if len(np.unique(y[with_sound])) < 2:
        out[:, int(y[with_sound][0])] = p_sound
        return out
    m2 = logreg(c).fit(raw[with_sound], y[with_sound])
    p2 = m2.predict_proba(raw[test])
    for j, cls in enumerate(m2.classes_):
        out[:, int(cls)] = p_sound * p2[:, j]
    return out


def score(y_true, proba, recordings) -> dict:
    pred = proba.argmax(1)
    sound_t, sound_p = y_true != NOBEE, pred != NOBEE
    bees = sound_t  # clips that really hold bee sound: is the queen answer right?
    queen_pred = proba[:, :2].argmax(1)
    right = total = 0
    for rec in np.unique(recordings):
        m = recordings == rec
        total += 1
        right += verdict([CLASS_KEYS[i] for i in y_true[m]])["status"] == verdict([CLASS_KEYS[i] for i in pred[m]])["status"]
    return {
        "clips": int(len(y_true)),
        "accuracy": round(float(np.mean(pred == y_true)), 4),
        "macro_f1": round(float(f1_score(y_true, pred, labels=[0, 1, 2], average="macro", zero_division=0)), 4),
        "sound_accuracy": round(float(np.mean(sound_t == sound_p)), 4),
        "queen_accuracy": round(float(np.mean(queen_pred[bees] == y_true[bees])), 4) if bees.any() else None,
        "recordings": total,
        "recordings_right": int(right),
    }


def leave_out(setting, feats, y, sessions, pool, recordings):
    """Every session of ``pool`` unseen in turn: (rows of scores, mean macro F1)."""
    rows = []
    in_pool = np.isin(sessions, pool)
    for s in pool:
        test = sessions == s
        train = in_pool & ~test
        p = fit_predict(setting, feats, y, train, test)
        rows.append({"setting": setting, "session": s, **score(y[test], p, recordings[test])})
    return rows, float(np.mean([r["macro_f1"] for r in rows]))


def main():
    import torch

    ap = argparse.ArgumentParser()
    ap.add_argument("--reuse", action="store_true", help="reuse data/processed/bandstats_*.npy")
    ap.add_argument("--jobs", type=int, default=6)
    args = ap.parse_args()

    store = ClipStore()
    y = store.y
    sessions = store.index["session"].to_numpy()
    recordings = store.index["recording"].to_numpy()
    names = list(np.unique(sessions))
    device = "cuda" if torch.cuda.is_available() else "cpu"

    # features --------------------------------------------------------------------------------
    base = {}
    for band, f_max in BANDS.items():
        path = PROCESSED_DIR / f"bandstats_{band}.npy"
        if args.reuse and path.is_file():
            base[band] = np.load(path)
            continue
        t0 = time.time()
        stats = BandStats(device=device, f_max=f_max)
        out = np.empty((len(y), stats.n_features), np.float32)
        for i in range(0, len(y), 512):
            out[i : i + 512] = band_features(int16_to_float(np.asarray(store.waves[i : i + 512])), stats)
        np.save(path, out)
        base[band] = out
        print(f"features {band}: {out.shape} in {time.time() - t0:.0f}s on {device}")
    feats = {}
    for f in FEATURES:
        band, level = f.split("+")[0], f.endswith("+level")
        raw = base[band] if level else base[band][:, :-1]
        feats[f] = {"none": raw, "recording": normalise_by_group(raw, recordings)}

    # how much of the session each feature set still gives away ----------------------------------
    rng = np.random.default_rng(SEED)
    code = np.unique(sessions, return_inverse=True)[1]
    tr = rng.random(len(code)) < 0.7
    rows = []
    for f in FEATURES:
        for norm in ("none", "recording"):
            x = feats[f][norm]
            acc = float(np.mean(logreg(1.0).fit(x[tr], code[tr]).predict(x[~tr]) == code[~tr]))
            rows.append({"features": f, "normalised": norm, "session_guess_accuracy": round(acc, 4),
                         "chance": round(float(np.bincount(code[~tr]).max() / (~tr).sum()), 4)})
            print(f"session guessed from one clip, {f} / {norm}: {acc:.1%}")
    pd.DataFrame(rows).to_csv(TABLES_DIR / "session_id_features.csv", index=False)

    # baseline: the web app's model of pipeline B, each session unseen --------------------------------
    emb = np.load(PROCESSED_DIR / "embeddings_resnet50.npy")
    base_rows, base_proba = [], np.zeros((len(y), len(CLASS_KEYS)), np.float32)
    for s in names:
        test = sessions == s
        pipe = joblib.load(MODELS_DIR / "leave_session_out" / f"{s}.joblib")["pipeline"]
        base_proba[test] = proba3(pipe, emb[test])
        base_rows.append({"setting": "pipeline B (ResNet50 + SVM)", "session": s, **score(y[test], base_proba[test], recordings[test])})

    # every setting, each session unseen (optimistic if you pick the best row afterwards) -----------
    t0 = time.time()
    done = joblib.Parallel(n_jobs=args.jobs)(
        joblib.delayed(leave_out)(st, feats, y, sessions, names, recordings) for st in SETTINGS
    )
    all_rows = base_rows + [r for rows_, _ in done for r in rows_]
    pd.DataFrame(all_rows).to_csv(TABLES_DIR / "cross_session_settings.csv", index=False)
    print(f"{len(SETTINGS)} settings, each session unseen: {time.time() - t0:.0f}s")

    # nested: the setting is chosen without the session it is then judged on ---------------------
    nested, rec_rows = [], []
    proba = np.zeros((len(y), len(CLASS_KEYS)), np.float32)
    for s in names:
        t0 = time.time()
        pool = [n for n in names if n != s]
        inner = joblib.Parallel(n_jobs=args.jobs)(
            joblib.delayed(leave_out)(st, feats, y, sessions, pool, recordings) for st in SETTINGS
        )
        best = SETTINGS[int(np.argmax([f1 for _, f1 in inner]))]
        test = sessions == s
        proba[test] = fit_predict(best, feats, y, ~test, test)
        nested.append({"session": s, "setting": best, **score(y[test], proba[test], recordings[test])})
        pred = proba.argmax(1)
        for rec in np.unique(recordings[test]):
            m = recordings == rec
            rec_rows.append({"session": s, "recording": rec,
                             "true": verdict([CLASS_KEYS[i] for i in y[m]])["status"],
                             "pred": verdict([CLASS_KEYS[i] for i in pred[m]])["status"]})
        print(f"{s}: chose {best} in {time.time() - t0:.0f}s -> accuracy {nested[-1]['accuracy']:.1%}, "
              f"bee sound or not {nested[-1]['sound_accuracy']:.1%}, queen {nested[-1]['queen_accuracy']}, "
              f"recordings {nested[-1]['recordings_right']}/{nested[-1]['recordings']}")
    pd.DataFrame(nested).to_csv(TABLES_DIR / "cross_session_nested.csv", index=False)
    pd.DataFrame(rec_rows).to_csv(TABLES_DIR / "cross_session_recordings.csv", index=False)
    out = pd.DataFrame(proba, columns=[f"p_{k}" for k in CLASS_KEYS])
    out.insert(0, "clip_id", store.index["clip_id"].to_numpy())
    out.insert(1, "y", y)
    (REPORTS_DIR / "predictions").mkdir(parents=True, exist_ok=True)
    out.to_csv(REPORTS_DIR / "predictions" / "cross_session_nested.csv", index=False)

    def total(rows_):
        df = pd.DataFrame(rows_)
        w = df["clips"] / df["clips"].sum()
        return (f"accuracy {float((df['accuracy'] * w).sum()):.1%}, bee sound or not {float((df['sound_accuracy'] * w).sum()):.1%}, "
                f"recordings {int(df['recordings_right'].sum())}/{int(df['recordings'].sum())}")

    print("pipeline B, each session unseen:", total(base_rows))
    print("band features, setting chosen without the test session:", total(nested))


if __name__ == "__main__":
    main()
