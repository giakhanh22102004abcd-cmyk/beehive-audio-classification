"""Front end "piece2": every 2-second piece is z-scored and described on its own (no joins inside
an analysis frame), plus a fuller modulation spectrum (16 mel groups x 9 rhythm bins).
10-second units = 5 pieces, described by the mean and spread over their pieces.

    python -I piece_feats.py sbcm|nuhive|bulic
writes data/tmp/p2_<src>.npy (644: the 322 features, mean+spread), p2mod_<src>.npy (288), p2_<src>.csv
"""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")  # the repository

import sys, time, re, io, zipfile
from pathlib import Path
sys.path.insert(0, ROOT + "/src")
import numpy as np, pandas as pd, torch

from beehive.audio import int16_to_float, load
from beehive.config import SAMPLE_RATE, HOP_LENGTH, N_FFT
from beehive.features import Acoustic

PIECE = 2 * SAMPLE_RATE
UNIT = 5
ROOT = Path(ROOT)
TMP = ROOT / "data/tmp"
EDGES = (0.4, 1.0, 2.0, 3.0, 4.5, 6.5, 9.5, 14.0, 20.0, 25.1)
GROUPS = 16
torch.set_num_threads(4)


def pieces(y):
    n = len(y) // PIECE * PIECE
    p = np.asarray(y[:n], np.float64).reshape(-1, PIECE)
    return ((p - p.mean(1, keepdims=True)) / np.maximum(p.std(1, keepdims=True), 1e-8)).astype(np.float32)


class Extract:
    def __init__(self):
        self.ac = Acoustic("cpu")
        self.window = torch.hann_window(N_FFT)

    def __call__(self, x: np.ndarray):
        with torch.inference_mode():
            w = torch.from_numpy(x)
            base = self.ac(w).float().numpy()
            spec = torch.stft(w, N_FFT, HOP_LENGTH, window=self.window, center=True, pad_mode="reflect", return_complex=True).abs() ** 2
            mel = self.ac.logmel.mel.mel_scale(spec)  # (b, 64, frames)
            g = mel.reshape(mel.shape[0], GROUPS, -1, mel.shape[2]).sum(2)
            env = torch.log(torch.clamp(g, min=1e-10))
            env = env - env.mean(2, keepdim=True)
            n_t = env.shape[2]
            mod = torch.fft.rfft(env * torch.hann_window(n_t), dim=2).abs() ** 2
            f = torch.fft.rfftfreq(n_t, HOP_LENGTH / SAMPLE_RATE)
            cols = [torch.log(torch.clamp(mod[:, :, (f >= a) & (f < b)].mean(2), min=1e-10)) for a, b in zip(EDGES[:-1], EDGES[1:])]
            modspec = torch.stack(cols, 2).flatten(1).numpy()
        return base, modspec


class Writer:
    def __init__(self, batch=1500):
        self.ex, self.batch = Extract(), batch
        self.p, self.info, self.base, self.mod, self.meta = [], [], [], [], []

    def add(self, pcs, info):
        self.p.append(pcs); self.info.append(info)
        if sum(len(x) for x in self.p) >= self.batch:
            self.flush()

    def flush(self):
        if not self.p:
            return
        b, m = self.ex(np.concatenate(self.p))
        i = 0
        for pcs, info in zip(self.p, self.info):
            fb, fm = b[i:i + len(pcs)], m[i:i + len(pcs)]
            i += len(pcs)
            for u in range(len(pcs) // UNIT):
                s = slice(UNIT * u, UNIT * (u + 1))
                self.base.append(np.concatenate([fb[s].mean(0), fb[s].std(0)]))
                self.mod.append(np.concatenate([fm[s].mean(0), fm[s].std(0)]))
                self.meta.append({**info, "part": u})
        self.p, self.info = [], []

    def save(self, src):
        self.flush()
        np.save(TMP / f"p2_{src}.npy", np.stack(self.base).astype(np.float32))
        np.save(TMP / f"p2mod_{src}.npy", np.stack(self.mod).astype(np.float32))
        pd.DataFrame(self.meta).to_csv(TMP / f"p2_{src}.csv", index=False)
        print(src, len(self.meta), "units", flush=True)


def run_sbcm(w):
    store = ROOT / "data/processed"
    audio = np.memmap(store / "audio_8k.i16", dtype="<i2", mode="r")
    clips = pd.read_csv(store / "clips.csv")
    rec = pd.read_csv(store / "recordings.csv").set_index("recording")
    clips = clips[clips.recording.map(rec["dataset"]) == "sbcm"]
    t0 = time.time()
    for j, c in enumerate(clips.itertuples()):
        r = rec.loc[c.recording]
        w.add(pieces(int16_to_float(np.asarray(audio[c.offset:c.offset + c.n_samples]))),
              {"source": "sbcm", "hive": r.hive, "device": str(r.device), "time": r.time, "recording": c.recording, "y_state": int(r.y_state)})
        if j % 1000 == 0:
            print(f"sbcm {j}/{len(clips)} {time.time() - t0:.0f}s", flush=True)


def run_nuhive(w):
    import soundfile as sf
    z = zipfile.ZipFile(ROOT / "data/raw/beetogether/beetogether.zip")
    pcs = {}
    for n in z.namelist():
        if n.startswith("NUHIVE/") and n.endswith(".wav"):
            idx, rec = n.rsplit("/", 1)[-1][:-4].split("_", 1)
            pcs.setdefault(rec, {})[int(idx)] = n
    for rec in sorted(pcs):
        m = re.match(r"(Hive\d)[ _](\d\d)_(\d\d)_(\d{4})_(NO_)?QueenBee_+(\d\d)_(\d\d)_(\d\d)", rec)
        take = [pcs[rec].get(i) for i in range(100, 130)]
        if m is None or None in take:
            continue
        y = np.stack([sf.read(io.BytesIO(z.read(t)), dtype="float32")[0] for t in take])
        w.add(pieces(y.reshape(-1)), {"source": "nuhive", "hive": "N" + m.group(1)[-1], "device": "nuhive",
                                      "time": f"{m.group(4)}-{m.group(3)}-{m.group(2)} {m.group(6)}:{m.group(7)}:{m.group(8)}",
                                      "recording": rec, "y_state": int(bool(m.group(5)))})


SESS = {1: (4, 0), 2: (3, 0), 3: (4, 0), 4: (4, 0), 5: (2, 0), 6: (2, 0), 7: (1, 0), 8: (1, 0), 9: (1, 0),
        10: (4, 1), 11: (4, 1), 12: (2, 1), 13: (1, 1), 14: (1, 1)}


def run_bulic(w):
    for f in sorted((ROOT / "data/raw/bulic").glob("data_sound/session_*/*.wav")):
        s = int(f.parent.name.split("_")[1])
        m = re.match(r"(\d{8}T\d{6})_esp32-(\d+)_seq", f.stem)
        w.add(pieces(load(f)), {"source": "bulic", "hive": f"B{SESS[s][0]}", "device": f"esp32-{m.group(2)}",
                                "time": str(pd.Timestamp(m.group(1))), "recording": f.name, "session": s, "y_state": SESS[s][1]})


if __name__ == "__main__":
    src = sys.argv[1]
    w = Writer()
    {"sbcm": run_sbcm, "nuhive": run_nuhive, "bulic": run_bulic}[src](w)
    w.save(src)
