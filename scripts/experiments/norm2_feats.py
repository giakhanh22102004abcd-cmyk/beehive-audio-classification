"""Features for every source under one preprocessing ("norm2"): z-score each 2-second piece,
join the pieces, cut 5-second windows, describe 10-second units (2 windows) by clip vectors.

    python -I norm2_feats.py sbcm|nuhive|bulic OUT_PREFIX [--limit N]

BeeTogether ships NU-Hive only as z-scored 2-second pieces, so every source gets the same.
"""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")  # the repository

import sys, time, re, io, zipfile
from pathlib import Path
sys.path.insert(0, ROOT + "/src")
import numpy as np, pandas as pd

from beehive.audio import int16_to_float, load
from beehive.config import SAMPLE_RATE, WINDOW_SAMPLES
from beehive.features import Acoustic, acoustic_features, clip_vector

PIECE = 2 * SAMPLE_RATE
ROOT = Path(ROOT)


def norm2(y: np.ndarray) -> np.ndarray:
    n = len(y) // PIECE * PIECE
    p = y[:n].reshape(-1, PIECE).astype(np.float64)
    p = (p - p.mean(1, keepdims=True)) / np.maximum(p.std(1, keepdims=True), 1e-8)
    return p.reshape(-1).astype(np.float32)


def windows(y: np.ndarray) -> np.ndarray:
    k = len(y) // WINDOW_SAMPLES
    return y[: k * WINDOW_SAMPLES].reshape(k, WINDOW_SAMPLES)


class Writer:
    """Collect windows of many items, extract in batches, keep 10-s unit vectors."""

    def __init__(self, batch: int = 1200):
        self.ex, self.batch = Acoustic("cpu"), batch
        self.pending, self.pending_meta, self.units, self.meta = [], [], [], []

    def add(self, wins: np.ndarray, info: dict):
        self.pending.append(wins)
        self.pending_meta.append(info)
        if sum(len(w) for w in self.pending) >= self.batch:
            self.flush()

    def flush(self):
        if not self.pending:
            return
        f = acoustic_features(np.concatenate(self.pending), self.ex)
        i = 0
        for w, info in zip(self.pending, self.pending_meta):
            fw = f[i : i + len(w)]
            i += len(w)
            for u in range(len(w) // 2):
                self.units.append(clip_vector(fw[2 * u : 2 * u + 2]))
                self.meta.append({**info, "part": u})
        self.pending, self.pending_meta = [], []

    def save(self, prefix: str):
        self.flush()
        np.save(prefix + ".npy", np.stack(self.units).astype(np.float32))
        pd.DataFrame(self.meta).to_csv(prefix + ".csv", index=False)


def sbcm(w: Writer, limit: int | None):
    store = ROOT / "data/processed"
    audio = np.memmap(store / "audio_8k.i16", dtype="<i2", mode="r")
    clips = pd.read_csv(store / "clips.csv")
    rec = pd.read_csv(store / "recordings.csv").set_index("recording")
    clips = clips[clips.recording.map(rec["dataset"]) == "sbcm"]
    if limit:
        clips = clips.head(limit)
    t0 = time.time()
    for j, c in enumerate(clips.itertuples()):
        y = norm2(int16_to_float(np.asarray(audio[c.offset : c.offset + c.n_samples])))
        r = rec.loc[c.recording]
        w.add(windows(y), {"source": "sbcm", "hive": r.hive, "device": r.device, "time": r.time, "recording": c.recording,
                           "clip": c.clip_id, "y_state": int(r.y_state)})
        if j % 500 == 0:
            print(f"sbcm {j}/{len(clips)} {time.time() - t0:.0f}s", flush=True)


def nuhive(w: Writer, limit: int | None, zpath: str):
    z = zipfile.ZipFile(zpath)
    import soundfile as sf

    pieces = {}
    for n in z.namelist():
        if n.startswith("NUHIVE/") and n.endswith(".wav"):
            idx, rec = n.split("/")[-1][:-4].split("_", 1)
            pieces.setdefault(rec, {})[int(idx)] = n
    recs = sorted(pieces)[:limit] if limit else sorted(pieces)
    t0 = time.time()
    for j, rec in enumerate(recs):
        m = re.match(r"(Hive\d)[ _](\d\d)_(\d\d)_(\d{4})_(NO_)?QueenBee____(\d\d)_(\d\d)_(\d\d)", rec)
        take = [pieces[rec].get(i) for i in range(100, 130)]
        if any(t is None for t in take):
            continue
        y = np.concatenate([sf.read(io.BytesIO(z.read(t)), dtype="float32")[0] for t in take])
        when = f"{m.group(4)}-{m.group(3)}-{m.group(2)} {m.group(6)}:{m.group(7)}:{m.group(8)}"
        w.add(windows(y), {"source": "nuhive", "hive": "N" + m.group(1)[-1], "device": "nuhive", "time": when,
                           "recording": rec, "clip": j, "y_state": 1 if m.group(5) else 0})
        if j % 100 == 0:
            print(f"nuhive {j}/{len(recs)} {time.time() - t0:.0f}s", flush=True)


SESSIONS = {1: (4, 0), 2: (3, 0), 3: (4, 0), 4: (4, 0), 5: (2, 0), 6: (2, 0), 7: (1, 0), 8: (1, 0), 9: (1, 0),
            10: (4, 1), 11: (4, 1), 12: (2, 1), 13: (1, 1), 14: (1, 1)}


def bulic(w: Writer, limit: int | None, root: str):
    files = sorted(Path(root).glob("data_sound/session_*/*.wav"))[:limit] if limit else sorted(Path(root).glob("data_sound/session_*/*.wav"))
    for j, f in enumerate(files):
        s = int(f.parent.name.split("_")[1])
        m = re.match(r"(\d{8}T\d{6})_esp32-(\d+)_seq", f.stem)
        y = norm2(load(f))
        w.add(windows(y), {"source": "bulic", "hive": f"B{SESSIONS[s][0]}", "device": f"esp32-{m.group(2)}",
                           "time": str(pd.Timestamp(m.group(1))), "recording": f.name, "clip": j, "session": s,
                           "y_state": SESSIONS[s][1]})


if __name__ == "__main__":
    src, out = sys.argv[1], sys.argv[2]
    limit = int(sys.argv[sys.argv.index("--limit") + 1]) if "--limit" in sys.argv else None
    w = Writer()
    t0 = time.time()
    if src == "sbcm":
        sbcm(w, limit)
    elif src == "nuhive":
        nuhive(w, limit, str(ROOT / "data/raw/beetogether/beetogether.zip"))
    elif src == "bulic":
        bulic(w, limit, str(ROOT / "data/raw/bulic"))
    w.save(out)
    print(f"{src}: {len(w.units)} units in {time.time() - t0:.0f}s", flush=True)
