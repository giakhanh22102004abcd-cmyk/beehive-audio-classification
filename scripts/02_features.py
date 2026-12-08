"""Compute, for every 5-second window: the 322 hand-made features and the two frozen
embeddings (ResNet50 on the Log-Mel picture, CNN14 from AudioSet). Also writes the
environment table (one row per recording).

    python scripts/02_features.py [--store DIR] [--only acoustic,resnet50,cnn14]

Outputs in the store directory: ``feat_acoustic.npy`` (float32), ``emb_resnet50.npy`` and
``emb_cnn14.npy`` (float16), ``environment.csv``.
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import numpy as np

import _bootstrap  # noqa: F401
from beehive.audio import int16_to_float
from beehive.config import PROCESSED_DIR
from beehive.embed import EMBED_DIM, Embedder
from beehive.env import ALL, PRESSURE, environment_table
from beehive.features import Acoustic
from beehive.store import AudioStore


def main() -> None:
    import torch

    ap = argparse.ArgumentParser()
    ap.add_argument("--store", type=Path, default=PROCESSED_DIR)
    ap.add_argument("--only", default="acoustic,resnet50,cnn14")
    ap.add_argument("--batch", type=int, default=96)
    args = ap.parse_args()
    want = set(args.only.split(","))
    device = "cuda" if torch.cuda.is_available() else "cpu"
    store = AudioStore(args.store)
    starts = store.windows["start"].to_numpy()
    n = len(starts)
    print(f"{n} windows on {device}")

    env = environment_table(store.recordings)
    env.reindex(columns=["recording", *ALL, *PRESSURE]).to_csv(args.store / "environment.csv", index=False)

    outs, fns = {}, {}
    if "acoustic" in want:
        ac = Acoustic(device)
        outs["acoustic"] = np.lib.format.open_memmap(args.store / "feat_acoustic.npy", "w+", np.float32, (n, ac.n_features))
        fns["acoustic"] = lambda w, ac=ac: ac(torch.from_numpy(w).to(device)).float().cpu().numpy()
    for name in ("resnet50", "cnn14"):
        if name in want:
            emb = Embedder(name, device)
            outs[name] = np.lib.format.open_memmap(args.store / f"emb_{name}.npy", "w+", np.float16, (n, EMBED_DIM[name]))
            fns[name] = lambda w, emb=emb: emb(w, batch_size=args.batch)
    t0 = time.time()
    with torch.inference_mode():
        for s in range(0, n, args.batch):
            idx = np.arange(s, min(n, s + args.batch))
            w = int16_to_float(store.batch(starts[idx]))
            for name, fn in fns.items():
                outs[name][idx] = fn(w)
            if (s // args.batch) % 50 == 0:
                done = s + len(idx)
                print(f"  {done}/{n}  {time.time() - t0:.0f}s  eta {(time.time() - t0) / done * (n - done):.0f}s", flush=True)
    for o in outs.values():
        o.flush()
    print(f"done in {time.time() - t0:.0f}s")


if __name__ == "__main__":
    main()
