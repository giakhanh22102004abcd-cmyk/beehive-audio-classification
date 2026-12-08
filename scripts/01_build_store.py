"""Build the compact 8 kHz audio store from the two downloads.

    python scripts/01_build_store.py [--out DIR] [--no-sbcm] [--no-nuhive] [--workers 6]

Reads ``data/raw/sbcm/beehive-sounds.zip`` (without unpacking it) and ``data/raw/nuhive/``;
writes ``data/processed/{audio_8k.i16, clips.csv, recordings.csv, windows.csv}``. After this
step the raw downloads are no longer needed.
"""

from __future__ import annotations

import argparse
import time
from pathlib import Path

import _bootstrap  # noqa: F401
from beehive.config import PROCESSED_DIR, RAW_DIR
from beehive.store import build_store


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=PROCESSED_DIR)
    ap.add_argument("--no-sbcm", action="store_true")
    ap.add_argument("--no-nuhive", action="store_true")
    ap.add_argument("--workers", type=int, default=6)
    args = ap.parse_args()
    t0 = time.time()
    build_store(
        None if args.no_sbcm else RAW_DIR / "sbcm" / "beehive-sounds.zip",
        None if args.no_nuhive else RAW_DIR / "nuhive",
        out_dir=args.out,
        workers=args.workers,
    )
    print(f"done in {time.time() - t0:.0f} s")


if __name__ == "__main__":
    main()
