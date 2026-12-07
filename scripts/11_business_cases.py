"""Four field problems a beekeeping business has, put to the app's model and scored.

    python scripts/11_business_cases.py

Run after scripts/09_recording_folds.py. Every clip is judged by the fold model that never heard its
recording (it has heard other recordings of the same hive day: the "calibrated hive" condition).

1. Short recordings: a worker holds the recorder at the hive for 10 s - 2 min, not 10 min.
   Every run of n consecutive labelled clips of a recording is one "visit"; its verdict is compared
   with the verdict the hand labels give for the whole recording.
2. Noise in the yard: white noise and low rumbling noise (wind, engines) mixed in at 20, 10 and 0 dB
   signal-to-noise ratio; the clips are embedded again and judged.
3. A recorder that hears no bees (wrong place, lid open, hive left): how many clips without bee sound
   are caught, and how many clips with bee sound are wrongly called empty.
4. Throughput: how many hives one laptop gets through in an hour (from the measured speed).

Writes reports/tables/business_short.csv, business_noise.csv, business_nobee.csv, business_speed.csv.
"""

import _bootstrap  # noqa: F401

import json

import joblib
import numpy as np
import pandas as pd

from beehive.config import CLASS_KEYS, MODELS_DIR, PROCESSED_DIR, REPORTS_DIR, SEED, TABLES_DIR
from beehive.features import int16_to_float
from beehive.hybrid import embed_waves
from beehive.inference import BUNDLE_PATH, verdict
from beehive.models import create_extractor
from beehive.store import ClipStore

VISITS = {"10 s": 5, "30 s": 15, "1 min": 30, "2 min": 60}
SNRS = (20, 10, 0)
NOBEE = CLASS_KEYS.index("nobee")


def noisy(wave: np.ndarray, snr_db: float, kind: str, rng) -> np.ndarray:
    """Mix noise into float waveforms (n, samples) at the given signal-to-noise ratio."""
    noise = rng.standard_normal(wave.shape).astype(np.float32)
    if kind == "rumble":  # energy falls with frequency, like wind on a microphone or an engine
        noise = np.cumsum(noise, axis=1)
        noise -= noise.mean(axis=1, keepdims=True)
    p_sig = np.mean(wave**2, axis=1, keepdims=True) + 1e-12
    p_noise = np.mean(noise**2, axis=1, keepdims=True) + 1e-12
    return (wave + noise * np.sqrt(p_sig / (p_noise * 10 ** (snr_db / 10)))).astype(np.float32)


def recordings_right(y, pred, recs, sure=None):
    right = conf = conf_right = 0
    names = np.unique(recs)
    for r in names:
        m = recs == r
        t = verdict([CLASS_KEYS[i] for i in y[m]])["status"]
        v = verdict([CLASS_KEYS[i] for i in pred[m]], sure=None if sure is None else sure[m].tolist())
        right += v["status"] == t
        conf += v["confident"]
        conf_right += v["confident"] and v["status"] == t
    return len(names), int(right), int(conf), int(conf_right)


def main():
    import torch

    store = ClipStore()
    x = np.load(PROCESSED_DIR / "embeddings_resnet50.npy")
    y = store.y
    recs = store.index["recording"].to_numpy()
    start = store.index["start_s"].to_numpy()
    threshold = float(joblib.load(BUNDLE_PATH).get("uncertain_below", 0.6))
    fold_of, pipes = {}, []
    for f in sorted((MODELS_DIR / "leave_recording_out").glob("fold*.joblib")):
        got = joblib.load(f)
        pipes.append(got["pipeline"])
        for r in got["recordings"]:
            fold_of[r] = len(pipes) - 1
    fold = np.array([fold_of[r] for r in recs])

    def predict(feats):
        proba = np.zeros((len(y), len(CLASS_KEYS)), np.float32)
        for i, p in enumerate(pipes):
            m = fold == i
            proba[m] = p.predict_proba(feats[m])
        return proba

    proba = predict(x)
    pred, sure = proba.argmax(1), proba.max(1) >= threshold

    # 1. short visits -------------------------------------------------------------------------
    rows = []
    for name, n in VISITS.items():
        visits = right = conf = conf_right = 0
        for r in np.unique(recs):
            idx = np.flatnonzero(recs == r)
            idx = idx[np.argsort(start[idx])]
            truth = verdict([CLASS_KEYS[i] for i in y[idx]])["status"]
            for s in range(0, len(idx) - n + 1, n):
                part = idx[s : s + n]
                v = verdict([CLASS_KEYS[i] for i in pred[part]], sure=sure[part].tolist())
                visits += 1
                right += v["status"] == truth
                conf += v["confident"]
                conf_right += v["confident"] and v["status"] == truth
        rows.append({"visit": name, "clips": n, "visits": visits, "right": right, "right_share": round(right / visits, 4),
                     "given_as_sure": conf, "sure_share": round(conf / visits, 4), "sure_right": conf_right,
                     "sure_right_share": round(conf_right / max(conf, 1), 4)})
    n_rec, right, conf, conf_right = recordings_right(y, pred, recs, sure)
    rows.append({"visit": "10 min (all labelled clips)", "clips": None, "visits": n_rec, "right": right, "right_share": round(right / n_rec, 4),
                 "given_as_sure": conf, "sure_share": round(conf / n_rec, 4), "sure_right": conf_right,
                 "sure_right_share": round(conf_right / max(conf, 1), 4)})
    short = pd.DataFrame(rows)
    short.to_csv(TABLES_DIR / "business_short.csv", index=False)
    print(short.to_string(index=False))

    # 3. no bee sound ---------------------------------------------------------------------------
    empty, sound = y == NOBEE, y != NOBEE
    nobee = pd.DataFrame([{
        "clips_without_bee_sound": int(empty.sum()), "caught": int((pred[empty] == NOBEE).sum()),
        "caught_share": round(float(np.mean(pred[empty] == NOBEE)), 4),
        "clips_with_bee_sound": int(sound.sum()), "wrongly_called_empty": int((pred[sound] == NOBEE).sum()),
        "wrongly_called_empty_share": round(float(np.mean(pred[sound] == NOBEE)), 4),
    }])
    nobee.to_csv(TABLES_DIR / "business_nobee.csv", index=False)
    print(nobee.to_string(index=False))

    # 2. noise ---------------------------------------------------------------------------------
    device = "cuda" if torch.cuda.is_available() else "cpu"
    extractor = create_extractor(pretrained=True).to(device).eval()
    rng = np.random.default_rng(SEED)
    rows = [{"noise": "none", "snr_db": None, "clip_accuracy": round(float(np.mean(pred == y)), 4),
             **dict(zip(("recordings", "right", "given_as_sure", "sure_right"), recordings_right(y, pred, recs, sure)))}]
    conds, feats_all = [], []
    for kind in ("white", "rumble"):
        for snr in SNRS:
            feats = np.empty_like(x)
            for i in range(0, len(y), 512):
                w = int16_to_float(np.asarray(store.waves[i : i + 512]))
                feats[i : i + 512] = embed_waves(noisy(w, snr, kind, rng), extractor, device)
            conds.append((kind, snr))
            feats_all.append(feats)
            print(f"embedded {kind} {snr} dB", flush=True)
    del extractor
    # the kernel SVM is the slow part: every (condition, fold) pair is one job
    jobs = [(c, i) for c in range(len(conds)) for i in range(len(pipes))]
    out = joblib.Parallel(n_jobs=6)(joblib.delayed(pipes[i].predict_proba)(feats_all[c][fold == i]) for c, i in jobs)
    for c, (kind, snr) in enumerate(conds):
        p = np.zeros((len(y), len(CLASS_KEYS)), np.float32)
        for (cc, i), part in zip(jobs, out):
            if cc == c:
                p[fold == i] = part
        pr, su = p.argmax(1), p.max(1) >= threshold
        rows.append({"noise": kind, "snr_db": snr, "clip_accuracy": round(float(np.mean(pr == y)), 4),
                     **dict(zip(("recordings", "right", "given_as_sure", "sure_right"), recordings_right(y, pr, recs, su)))})
        print(rows[-1], flush=True)
    pd.DataFrame(rows).to_csv(TABLES_DIR / "business_noise.csv", index=False)

    # 4. throughput ----------------------------------------------------------------------------
    res = REPORTS_DIR / "results.json"
    speed = json.loads(res.read_text(encoding="utf-8")).get("speed", []) if res.is_file() else []
    rows = []
    for s in speed:
        per_min = s["seconds"] / (s.get("audio_seconds", 600) / 60)
        for minutes in (1, 5, 10):
            rows.append({"device": s["device"], "recording_minutes": minutes, "seconds_each": round(per_min * minutes, 1),
                         "hives_per_hour_of_computing": int(3600 / (per_min * minutes))})
    pd.DataFrame(rows).to_csv(TABLES_DIR / "business_speed.csv", index=False)
    print(pd.DataFrame(rows).to_string(index=False))


if __name__ == "__main__":
    main()
