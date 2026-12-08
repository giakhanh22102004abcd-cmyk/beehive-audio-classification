"""Download a public Kaggle dataset archive with parallel range requests and resume.

    python scripts/download_kaggle.py [--dataset sbcm|beetogether] [--parts 8]

sbcm         Smart Bee Colony Monitor (annajyang/beehive-sounds, CC0, 20.7 GB)
beetogether  Bee Together: NU-Hive, OSBH and SBCM joined (augustin23/beetogether, 16 GB)

Public archives need no Kaggle account. They are kept zipped: later steps read the audio
straight from the zip.
"""

from __future__ import annotations

import argparse
import json
import sys
import threading
import time

import requests

import _bootstrap  # noqa: F401  (adds src/ to sys.path)
from beehive.config import RAW_DIR

DATASETS = {
    "sbcm": ("annajyang/beehive-sounds", RAW_DIR / "sbcm" / "beehive-sounds.zip"),
    "beetogether": ("augustin23/beetogether", RAW_DIR / "beetogether" / "beetogether.zip"),
}
API = "https://www.kaggle.com/api/v1/datasets/download/" + DATASETS["sbcm"][0]
OUT = DATASETS["sbcm"][1]
CHUNK = 1 << 20


def signed_url() -> str:
    r = requests.get(API, allow_redirects=False, timeout=60)
    if r.status_code not in (301, 302, 303, 307, 308):
        raise RuntimeError(f"Kaggle answered {r.status_code}, expected a redirect")
    return r.headers["Location"]


def total_size(url: str) -> int:
    r = requests.get(url, headers={"Range": "bytes=0-0"}, timeout=60)
    r.raise_for_status()
    return int(r.headers["Content-Range"].rsplit("/", 1)[1])


def worker(i: int, start: int, end: int, state: dict, lock: threading.Lock) -> None:
    pos = state["pos"][i]
    while pos <= end:
        try:
            with requests.get(state["url"], headers={"Range": f"bytes={pos}-{end}"}, stream=True, timeout=60) as r:
                if r.status_code in (401, 403):
                    with lock:
                        state["url"] = signed_url()
                    continue
                r.raise_for_status()
                with open(OUT, "r+b") as f:
                    f.seek(pos)
                    for block in r.iter_content(CHUNK):
                        f.write(block)
                        pos += len(block)
                        state["pos"][i] = pos
        except (requests.RequestException, OSError) as exc:
            print(f"part {i}: {type(exc).__name__}, retry at {pos}", flush=True)
            time.sleep(5)


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--dataset", choices=sorted(DATASETS), default="sbcm")
    ap.add_argument("--parts", type=int, default=8)
    args = ap.parse_args()
    global API, OUT
    slug, OUT = DATASETS[args.dataset]
    API = "https://www.kaggle.com/api/v1/datasets/download/" + slug
    OUT.parent.mkdir(parents=True, exist_ok=True)
    progress = OUT.with_suffix(".progress.json")
    url = signed_url()
    size = total_size(url)
    step = -(-size // args.parts)
    ranges = [(k * step, min(size, (k + 1) * step) - 1) for k in range(args.parts)]
    if progress.is_file() and OUT.is_file() and OUT.stat().st_size == size:
        saved = json.loads(progress.read_text())
        pos = saved["pos"] if saved.get("ranges") == [list(r) for r in ranges] else [a for a, _ in ranges]
    else:
        with open(OUT, "wb") as f:
            f.truncate(size)
        pos = [a for a, _ in ranges]
    state = {"url": url, "pos": pos}
    lock = threading.Lock()
    threads = [threading.Thread(target=worker, args=(i, a, b, state, lock), daemon=True) for i, (a, b) in enumerate(ranges)]
    for t in threads:
        t.start()
    t0, done0 = time.time(), sum(p - a for p, (a, _) in zip(state["pos"], ranges))
    while any(t.is_alive() for t in threads):
        time.sleep(30)
        done = sum(p - a for p, (a, _) in zip(state["pos"], ranges))
        progress.write_text(json.dumps({"ranges": ranges, "pos": state["pos"]}))
        rate = (done - done0) / max(1e-9, time.time() - t0)
        print(f"{done / 1e9:.2f}/{size / 1e9:.2f} GB  {rate / 1e6:.1f} MB/s", flush=True)
    progress.write_text(json.dumps({"ranges": ranges, "pos": state["pos"]}))
    ok = all(p == b + 1 for p, (_, b) in zip(state["pos"], ranges))
    print("done" if ok else "incomplete", flush=True)
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
