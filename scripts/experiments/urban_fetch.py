"""Fetch one minute (seconds 30 to 90) of every recording in chosen UrBAN 2022 audio packs.

UrBAN (MuSAELab, Montréal; CC BY 4.0; arXiv 2406.03657, FRDR publication 1627) keeps its audio as
tar packs of 15-minute WAV files (16 kHz, 16 bit, mono), one pack per hive and date range. A pack is
never fetched whole: its tar headers are walked with HTTP Range requests (each header is checked
against its own checksum), and only the 60 seconds wanted from each WAV are read. Each slice is
checked (PCM, 16 bit, one channel) and written as a new WAV built here with the standard library;
nothing from a pack is executed, extracted or unpickled.

Scope allowed by the user on 2026-12-14: one minute per recording of hives 6, 3690 and 3693
around early June and early July 2022 (about 10 to 15 GB). The eight packs are listed in PACKS.

Writes, for each pack, OUT/<hive>/<recording>.wav and OUT/index/<pack>.csv (one row per member:
name, offsets, size, format, what was kept). Run again to resume: the index says where the walk
stopped and slices already on disk are not fetched again.

    python -I urban_fetch.py OUT_DIR [--limit N] [PACK ...]   (no PACK: the eight packs below;
                                                              --limit: stop each walk after N members, for a test)
"""

from __future__ import annotations

import csv
import io
import struct
import sys
import time
import urllib.error
import urllib.request
import wave
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

SOURCE = "https://www.frdr-dfdr.ca/repo/files/1/published/publication_1627/submitted_data/data/audio/beehives_2022/"
PACKS = [
    "audio_HIVE-6_2022-06-01_to_2022-06-20",
    "audio_HIVE-6_2022-07-04_to_2022-07-12",
    "audio_HIVE-3690_2022-06-02_to_2022-06-07",
    "audio_HIVE-3690_2022-07-04_to_2022-07-08",
    "audio_HIVE-3690_2022-07-09_to_2022-07-12",
    "audio_HIVE-3693_2022-06-02_to_2022-06-07",
    "audio_HIVE-3693_2022-07-04_to_2022-07-08",
    "audio_HIVE-3693_2022-07-09_to_2022-07-12",
]
FROM_S, SECONDS = 30, 60
FIELDS = ["member", "header_at", "data_at", "size", "rate", "channels", "bits", "total_s", "kept"]
AGENT = {"User-Agent": "beehive-eval/1.0"}


def get(url: str, start: int, end: int, tries: int = 6) -> bytes:
    """Bytes start..end (inclusive) of url; retries with backoff; insists on a partial answer."""
    for k in range(tries):
        try:
            req = urllib.request.Request(url, headers={**AGENT, "Range": f"bytes={start}-{end}"})
            with urllib.request.urlopen(req, timeout=120) as r:
                if r.status != 206:
                    raise IOError(f"status {r.status}, range not honoured")
                return r.read()
        except Exception as e:  # network trouble: wait and retry
            if getattr(e, "code", None) == 416 or k == tries - 1:
                raise
            time.sleep(2 * (k + 1))
    raise IOError("unreachable")


def resolve(name: str) -> str:
    """The storage URL the repository redirects to (asked once per pack)."""
    req = urllib.request.Request(SOURCE + name + ".tar", headers={**AGENT, "Range": "bytes=0-0"})
    with urllib.request.urlopen(req, timeout=120) as r:
        return r.geturl()


def octal(field: bytes) -> int:
    s = field.split(b"\0")[0].strip()
    return int(s, 8) if s else 0


def header(block: bytes) -> dict | None:
    """One 512-byte tar header, checksum verified; None at the end-of-archive block."""
    if block.count(0) == 512:
        return None
    stored = octal(block[148:156])
    if stored != sum(block[:148]) + 32 * 8 + sum(block[156:512]):
        raise ValueError("tar header checksum does not match")
    name = block[0:100].split(b"\0")[0].decode("utf-8", "replace")
    prefix = block[345:500].split(b"\0")[0].decode("utf-8", "replace") if block[257:262] == b"ustar" else ""
    return {"name": f"{prefix}/{name}" if prefix else name, "size": octal(block[124:136]), "type": block[156:157]}


def wav_layout(head: bytes) -> tuple[int, int, int, int, int]:
    """(rate, channels, bits, offset of PCM data from the member start, PCM bytes) of a RIFF header."""
    if head[:4] != b"RIFF" or head[8:12] != b"WAVE":
        raise ValueError("not a RIFF WAVE file")
    i, fmt = 12, None
    while i + 8 <= len(head):
        cid, n = head[i:i + 4], struct.unpack("<I", head[i + 4:i + 8])[0]
        if cid == b"fmt ":
            fmt = struct.unpack("<HHIIHH", head[i + 8:i + 24])
        elif cid == b"data":
            if fmt is None:
                raise ValueError("data chunk before fmt chunk")
            kind, ch, rate, _, _, bits = fmt
            if kind != 1 or bits != 16 or ch != 1:
                raise ValueError(f"unexpected format {fmt}")
            return rate, ch, bits, i + 8, n
        i += 8 + n + (n & 1)
    raise ValueError("data chunk not found in the first bytes")


def write_wav(path: Path, pcm: bytes, rate: int) -> None:
    tmp = path.with_suffix(".part")
    with wave.open(str(tmp), "wb") as w:
        w.setnchannels(1), w.setsampwidth(2), w.setframerate(rate)
        w.writeframes(pcm)
    tmp.replace(path)


def fetch_pack(pack: str, out: Path, pool: ThreadPoolExecutor, limit: int = 0) -> str:
    hive = pack.split("_")[1]
    (out / hive).mkdir(parents=True, exist_ok=True)
    (out / "index").mkdir(parents=True, exist_ok=True)
    index = out / "index" / f"{pack}.csv"
    done, at = [], 0
    if index.is_file():
        with open(index, newline="", encoding="utf-8") as f:
            done = list(csv.DictReader(f))
        if done and done[-1]["member"] == "END":
            return f"{pack}: already complete ({len(done) - 1} members)"
        if done:
            last = done[-1]
            at = int(last["data_at"]) + -(-int(last["size"]) // 512) * 512
    url = resolve(pack)
    f = open(index, "a", newline="", encoding="utf-8")
    writer = csv.DictWriter(f, FIELDS)
    if not done:
        writer.writeheader()
    jobs, n, long_name = [], len(done), None
    while True:
        try:
            buf = get(url, at, at + 2047)
        except urllib.error.HTTPError as e:  # some packs end without the two zero blocks
            if e.code != 416:
                raise
            buf = bytes(512)
        h = header(buf[:512])
        if h is None:
            writer.writerow({"member": "END", "header_at": at, "data_at": at, "size": 0})
            break
        if h["type"] in (b"x", b"g", b"L"):  # pax or GNU long-name record: read it, go on to the next header
            body = buf[512:512 + h["size"]] if h["size"] <= 1536 else get(url, at + 512, at + 511 + h["size"])
            if h["type"] == b"L":
                long_name = body.split(b"\0")[0].decode("utf-8", "replace")
            elif h["type"] == b"x":
                for rec in body.decode("utf-8", "replace").split("\n"):
                    if " path=" in rec:
                        long_name = rec.split(" path=", 1)[1]
            at += 512 + -(-h["size"] // 512) * 512
            continue
        name, long_name = long_name or h["name"], None
        data_at = at + 512
        row = {"member": name, "header_at": at, "data_at": data_at, "size": h["size"], "rate": "", "channels": "",
               "bits": "", "total_s": "", "kept": ""}
        if h["type"] in (b"0", b"\0") and name.lower().endswith(".wav") and h["size"] > 44:
            head = buf[512:2048]
            try:
                try:
                    rate, ch, bits, pcm_at, pcm_n = wav_layout(head)
                except ValueError as e:
                    if "not found" not in str(e):
                        raise
                    rate, ch, bits, pcm_at, pcm_n = wav_layout(get(url, data_at, data_at + 65535))
                pcm_n = min(pcm_n, h["size"] - pcm_at)
                per_s = rate * ch * bits // 8
                row.update(rate=rate, channels=ch, bits=bits, total_s=round(pcm_n / per_s, 2))
                if pcm_n >= (FROM_S + SECONDS) * per_s:
                    target = out / hive / (Path(name).stem + ".wav")
                    row["kept"] = "yes"
                    if not target.is_file():
                        a = data_at + pcm_at + FROM_S * per_s
                        jobs.append(pool.submit(lambda a=a, b=a + SECONDS * per_s - 1, t=target, r=rate: write_wav(t, get(url, a, b), r)))
                else:
                    row["kept"] = "short"
            except ValueError as e:
                row["kept"] = f"bad: {e}"[:80]
        writer.writerow(row)
        f.flush()
        n += 1
        at = data_at + -(-h["size"] // 512) * 512
        if limit and n >= limit:
            break
    f.close()
    for j in jobs:
        j.result()
    return f"{pack}: {n} members walked, {len(jobs)} slices fetched"


def main() -> None:
    args, limit = sys.argv[2:], 0
    if args[:1] == ["--limit"]:
        limit, args = int(args[1]), args[2:]
    out = Path(sys.argv[1])
    packs = args or PACKS
    with ThreadPoolExecutor(8) as pool, ThreadPoolExecutor(len(packs)) as walkers:
        for msg in walkers.map(lambda p: fetch_pack(p, out, pool, limit), packs):
            print(msg, flush=True)


if __name__ == "__main__":
    main()
