"""Why the model fails on a session it has never heard: how much each session gives itself away.

    python scripts/07_session_check.py

Run after scripts/02_pipeline_b.py and before scripts/05_report.py. CPU only, a few minutes.

* Session fingerprint: a logistic regression on the ResNet50 features guesses which of the five
  sessions a clip comes from (random 70/30 split of clips). If it is near 100 %, every clip carries
  its session's recording conditions, and queen status (one status per session) can be read off them.
* High frequencies: share of a clip's power above 16.5 kHz. Hive 1 was recorded at 32 kHz, so its
  clips have almost nothing there once resampled to 44.1 kHz; hive 3 (44.1 kHz) does.
* Bee sound or not, one session left out: the same logistic regression on the easier two-class task
  (bee sound vs no bee), to see whether even that carries over to a new session.

Writes reports/tables/session_fingerprint.csv and reports/tables/session_id.csv.
"""

import _bootstrap  # noqa: F401

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

from beehive.config import PROCESSED_DIR, SAMPLE_RATE, SEED, TABLES_DIR
from beehive.store import ClipStore

HIGH_HZ = 16_500
CLIPS_FOR_POWER = 120  # per session, enough for a stable median


def logreg():
    return make_pipeline(StandardScaler(), LogisticRegression(C=1.0, max_iter=2000))


def main():
    store = ClipStore()
    x = np.asarray(np.load(PROCESSED_DIR / "embeddings_resnet50.npy", mmap_mode="r"), dtype=np.float32)
    audio = np.load(PROCESSED_DIR / "clips_int16.npy", mmap_mode="r")
    sessions = store.index["session"].to_numpy()
    y = store.y
    assert len(x) == len(sessions) == len(audio), "embeddings, clips and index differ in length"
    recs = pd.read_csv(TABLES_DIR / "recordings.csv")
    recs["time"] = recs["recording"].str.extract(r"___(\d\d_\d\d)")[0].str.replace("_", ":")
    rng = np.random.default_rng(SEED)

    # 1. which session is this clip from?
    names, code = np.unique(sessions, return_inverse=True)
    train = rng.random(len(code)) < 0.7
    guess = logreg().fit(x[train], code[train]).predict(x[~train])
    sid = pd.DataFrame([{
        "test_clips": int((~train).sum()),
        "accuracy": round(float(np.mean(guess == code[~train])), 4),
        "chance": round(float(np.bincount(code[~train]).max() / (~train).sum()), 4),
    }])
    sid.to_csv(TABLES_DIR / "session_id.csv", index=False)
    print(f"session guessed from one clip: {sid.iloc[0]['accuracy']:.1%} (largest session {sid.iloc[0]['chance']:.1%})")

    # 2 and 3, per session
    freqs = np.fft.rfftfreq(audio.shape[1], 1 / SAMPLE_RATE)
    sound = (y != 2).astype(int)  # bee or noqueen = bee sound; nobee = no bee
    rows = []
    for s in names:
        hold = sessions == s
        pick = np.sort(rng.choice(np.flatnonzero(hold), CLIPS_FOR_POWER, replace=False))
        power = np.abs(np.fft.rfft(audio[pick].astype(np.float32), axis=1)) ** 2
        high = power[:, freqs > HIGH_HZ].sum(axis=1) / power.sum(axis=1)

        pred = logreg().fit(x[~hold], sound[~hold]).predict(x[hold])
        t = sound[hold]
        r = recs[recs["session"] == s]
        rows.append({
            "session": s,
            "hive": int(r["hive"].iloc[0]),
            "queen": bool(r["queen"].iloc[0]),
            "recordings": len(r),
            "clips": int(hold.sum()),
            "source_sr": int(r["source_sr"].iloc[0]),
            "first_time": r["time"].min(),
            "last_time": r["time"].max(),
            "power_above_16k5_median": float(f"{np.median(high):.3g}"),
            "sound_vs_nobee_accuracy": round(float(np.mean(pred == t)), 4),
            "sound_recall": round(float(np.mean(pred[t == 1] == 1)), 4),
            "nobee_recall": round(float(np.mean(pred[t == 0] == 0)), 4),
        })
        print(f"{s}: {rows[-1]['source_sr']} Hz, {rows[-1]['first_time']}-{rows[-1]['last_time']}, "
              f"power above 16.5 kHz {rows[-1]['power_above_16k5_median']:.2e}, "
              f"bee sound vs no bee (session unseen) {rows[-1]['sound_vs_nobee_accuracy']:.1%}")
    pd.DataFrame(rows).to_csv(TABLES_DIR / "session_fingerprint.csv", index=False)
    print(f"wrote {TABLES_DIR / 'session_fingerprint.csv'} and {TABLES_DIR / 'session_id.csv'}")


if __name__ == "__main__":
    main()
