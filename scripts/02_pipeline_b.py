"""Pipeline B (hybrid): ResNet50 features + six classical classifiers, then two extra checks.

    python scripts/02_pipeline_b.py
    python scripts/02_pipeline_b.py --resume   # reuse the tables of steps 1 and 2 if they exist

1. Report protocol: random stratified 70/15/15 split of clips. Grid on validation, refit on
   train, score once on test. The best model by validation F1 becomes the web app's model.
2. Extra, not in the report: split by recording (no recording in two parts).
3. Extra, not in the report: leave one session (one hive, one day) out, scored per clip and
   per recording with the web app's verdict rule.
"""

import _bootstrap  # noqa: F401

import argparse
import json
import time

import joblib
import numpy as np
import pandas as pd

from beehive import __version__
from beehive.config import CLASS_KEYS, MODELS_DIR, PROCESSED_DIR, REPORTS_DIR, TABLES_DIR, ensure_dirs
from beehive.evaluation import accuracy_by_confidence, bootstrap_f1, per_class, scores
from beehive.hybrid import candidates, extract_embeddings, final_pipeline, search
from beehive.inference import BUNDLE_PATH, BUNDLE_VERSION, verdict
from beehive.models import EXTRACTOR
from beehive.store import ClipStore

PRED_DIR = REPORTS_DIR / "predictions"
LOSO_DIR = MODELS_DIR / "leave_session_out"  # the five models of step 3, reused by 06_web_samples.py


def save_pred(path, clip_ids, y, proba):
    df = pd.DataFrame(proba, columns=[f"p_{k}" for k in CLASS_KEYS])
    df.insert(0, "clip_id", clip_ids)
    df.insert(1, "y", y)
    df.to_csv(path, index=False)


def main():
    import torch

    ap = argparse.ArgumentParser()
    ap.add_argument("--resume", action="store_true", help="reuse pipeline_b.csv / pipeline_b_by_recording.csv")
    args = ap.parse_args()

    ensure_dirs()
    PRED_DIR.mkdir(parents=True, exist_ok=True)
    store = ClipStore()
    emb_path = PROCESSED_DIR / "embeddings_resnet50.npy"
    if emb_path.is_file():
        x = np.load(emb_path)
    else:
        t0 = time.time()
        x = extract_embeddings(store)
        np.save(emb_path, x)
        print(f"embeddings: {x.shape} in {time.time() - t0:.0f}s")
    y = store.y
    clip_ids = store.index["clip_id"].to_numpy()
    use_gpu = torch.cuda.is_available()

    # 1. report protocol --------------------------------------------------------------
    tr, va, te = (store.ids(p, "split_random") for p in ("train", "val", "test"))
    rows, search_rows, fitted = [], [], {}
    res_path = TABLES_DIR / "pipeline_b.csv"
    resume = args.resume and res_path.is_file()
    if resume:  # the search is deterministic; take its choices from the saved table
        print(f"resume: reusing {res_path.name}")
        by_name = {c.name: c for c in candidates(use_gpu)}
        for _, r in pd.read_csv(res_path).iterrows():
            fitted[r["model"]] = (by_name[r["model"]], {"k": int(r["k"]), "params": json.loads(r["params"])}, None)
    for cand in [] if resume else candidates(use_gpu):
        t0 = time.time()
        best = search(cand, x[tr], y[tr], x[va], y[va])
        for t in best.pop("tried"):
            search_rows.append({"model": cand.name, **t})
        pipe = final_pipeline(cand, best).fit(x[tr], y[tr])
        proba = pipe.predict_proba(x[te])
        pred = proba.argmax(1)
        s = scores(y[te], pred)
        lo, hi = bootstrap_f1(y[te], pred)
        rows.append(
            {
                "model": cand.name,
                "k": best["k"],
                "params": json.dumps(best["params"]),
                "val_f1": best["val_f1"],
                **{f"test_{m}": v for m, v in s.items()},
                "test_f1_ci_low": lo,
                "test_f1_ci_high": hi,
                "minutes": round((time.time() - t0) / 60, 1),
            }
        )
        fitted[cand.name] = (cand, best, pipe)
        save_pred(PRED_DIR / f"B_{cand.name}_test.csv", clip_ids[te], y[te], proba)
        print(f"{cand.name}: val_f1 {best['val_f1']:.4f}  test_f1 {s['f1']:.4f}  acc {s['accuracy']:.4f}")
    if resume:
        res = pd.read_csv(res_path)
    else:
        res = pd.DataFrame(rows)
        res.to_csv(res_path, index=False)
        pd.DataFrame(search_rows).to_csv(TABLES_DIR / "pipeline_b_search.csv", index=False)

    # the web app's model: best validation F1
    best_name = res.sort_values("val_f1", ascending=False).iloc[0]["model"]
    cand, best, pipe = fitted[best_name]
    if pipe is None:
        pipe = final_pipeline(cand, best).fit(x[tr], y[tr])
    p_val = pipe.predict_proba(x[va])
    p_te = pipe.predict_proba(x[te])
    conf_val = accuracy_by_confidence(y[va], p_val)
    # lowest threshold at which validation windows above it are right at least 90 % of the time
    threshold = next((r["threshold"] for r in conf_val if r["accuracy_above"] >= 0.90), 0.9)
    conf_test = accuracy_by_confidence(y[te], p_te)
    pd.DataFrame(conf_test).to_csv(TABLES_DIR / "confidence_test.csv", index=False)
    pd.DataFrame(per_class(y[te], p_te.argmax(1))).to_csv(TABLES_DIR / "per_class_best_b.csv", index=False)

    # 2. split by recording -------------------------------------------------------------
    rtr, rte = store.ids("train", "split_recording"), store.ids("test", "split_recording")
    rows_rec = []
    rec_path = TABLES_DIR / "pipeline_b_by_recording.csv"
    if resume and rec_path.is_file():
        print(f"resume: reusing {rec_path.name}")
    for name, (c, b, _) in [] if resume and rec_path.is_file() else fitted.items():
        p = final_pipeline(c, b).fit(x[rtr], y[rtr])
        pr = p.predict(x[rte])
        s = scores(y[rte], pr)
        rows_rec.append({"model": name, **{f"test_{m}": v for m, v in s.items()}})
        print(f"by recording {name}: f1 {s['f1']:.4f}")
    if rows_rec:
        pd.DataFrame(rows_rec).to_csv(rec_path, index=False)

    # 3. leave one session out ------------------------------------------------------------
    sessions = store.index["session"].to_numpy()
    recs = store.index["recording"].to_numpy()
    rows_s, rows_r = [], []
    LOSO_DIR.mkdir(parents=True, exist_ok=True)
    for sess in sorted(set(sessions)):
        hold = sessions == sess
        p = final_pipeline(cand, best).fit(x[~hold], y[~hold])
        joblib.dump({"model_name": best_name, "k": int(best["k"]), "params": best["params"], "session": sess,
                     "pipeline": p}, LOSO_DIR / f"{sess}.joblib", compress=3)
        pr = p.predict(x[hold])
        s = scores(y[hold], pr)
        rows_s.append(
            {
                "session": sess,
                "clips": int(hold.sum()),
                "accuracy": s["accuracy"],
                **{f"true_{k}": int((y[hold] == i).sum()) for i, k in enumerate(CLASS_KEYS)},
                **{f"pred_{k}": int((pr == i).sum()) for i, k in enumerate(CLASS_KEYS)},
            }
        )
        for r in sorted(set(recs[hold])):
            m = recs[hold] == r
            true_v = verdict([CLASS_KEYS[i] for i in y[hold][m]])["status"]
            pred_v = verdict([CLASS_KEYS[i] for i in pr[m]])["status"]
            rows_r.append({"session": sess, "recording": r, "clips": int(m.sum()), "true": true_v, "pred": pred_v})
        print(f"leave out {sess}: clip accuracy {s['accuracy']:.4f}")
    pd.DataFrame(rows_s).to_csv(TABLES_DIR / "leave_session_out.csv", index=False)
    pd.DataFrame(rows_r).to_csv(TABLES_DIR / "leave_session_out_recordings.csv", index=False)

    # bundle for the web app ----------------------------------------------------------------
    # The model and its settings were chosen on the report split; the app's copy is then refit on
    # every clip (all five sessions), the usual last step before use. Its expected accuracy on a new
    # hive day is the leave-one-session-out figure above, not the random-split one.
    pipe_all = final_pipeline(cand, best).fit(x, y)
    row = res.set_index("model").loc[best_name]
    import lightgbm
    import sklearn

    bundle = {
        "version": BUNDLE_VERSION,
        "pipeline": pipe_all,
        "model_name": best_name,
        "extractor": EXTRACTOR,
        "classes": list(CLASS_KEYS),
        "uncertain_below": threshold,
        "verdict_rules": {"nobee_share": 0.5, "noqueen_share": 0.5},
        "card": {
            "model": best_name,
            "extractor": EXTRACTOR,
            "k": int(best["k"]),
            "test_accuracy": round(float(row["test_accuracy"]), 4),
            "test_f1": round(float(row["test_f1"]), 4),
            "test_f1_ci": [round(float(row["test_f1_ci_low"]), 4), round(float(row["test_f1_ci_high"]), 4)],
            "uncertain_below": threshold,
            "test_clips": int(len(te)),
            "trained_on_clips": int(len(y)),
            "leave_session_out_accuracy": round(float(np.mean([r["accuracy"] for r in rows_s])), 4),
            "leave_session_out_recordings_right": int(sum(r["true"] == r["pred"] for r in rows_r)),
            "leave_session_out_recordings": len(rows_r),
            "package_version": __version__,
            "sklearn": sklearn.__version__,
            "lightgbm": lightgbm.__version__,
        },
    }
    MODELS_DIR.mkdir(parents=True, exist_ok=True)
    joblib.dump(bundle, BUNDLE_PATH, compress=3)
    print(f"saved {BUNDLE_PATH} ({best_name}, threshold {threshold})")


if __name__ == "__main__":
    main()
