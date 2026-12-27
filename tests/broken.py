"""WAV files of every kind of wrong that a failing card or a lost supply may leave behind, made with the standard library alone and the same every time."""

from __future__ import annotations

import math
import random
import struct

RATE, SECONDS = 8000, 3


def wav(frames: bytes, rate: int = RATE, channels: int = 1, bits: int = 16, code: int = 1, before: bytes = b"") -> bytes:
    frame = channels * bits // 8
    head = struct.pack("<4sIHHIIHH", b"fmt ", 16, code, channels, rate, (rate * frame) & 0xFFFFFFFF, frame, bits)
    body = b"WAVE" + head + before + struct.pack("<4sI", b"data", len(frames)) + frames
    return struct.pack("<4sI", b"RIFF", len(body)) + body


def hum() -> list[float]:
    r = random.Random(3)
    return [0.1 * math.sin(2 * math.pi * 250 * i / RATE) + 0.05 * math.sin(2 * math.pi * 500 * i / RATE) + r.gauss(0, 0.02) for i in range(RATE * SECONDS)]


def files() -> dict[str, bytes]:
    y = hum()
    short = struct.pack(f"<{len(y)}h", *(round(32767 * v) for v in y))
    good = wav(short)
    out = {"tot": good, "do dang": good[:4] + bytes(4) + good[8:40] + bytes(4) + good[44:]}      # good; and never finished, both lengths still nought
    for at in range(44):
        for value in (0x00, 0x7F, 0xFF):
            out[f"dau {at:02d} {value:02x}"] = good[:at] + bytes([value]) + good[at + 1 :]
    for n in (0, 1, 11, 20, 30, 43, 44, 45, 1000, RATE * 2, len(good) - 1):
        out[f"cut {n}"] = good[:n]
    for rate in (0, 1, 7, 100, 4000, 7999, 16000, 44101, 400_000, 400_001, 1_000_003, 100_000_007, 2_147_483_647, 4_294_967_295):
        out[f"tan so {rate}"] = wav(short, rate)
    for channels in (2, 3, 255):
        out[f"kenh {channels}"] = wav(short[: len(short) // (2 * channels) * 2 * channels], channels=channels)
    floats = {"thuong": y, "khong phai so": [*y[:900], math.nan, *y[901:]], "vo cung": [*y[:900], math.inf, *y[901:]], "qua to": [v * 1e30 for v in y], "hoi to": [v * 12 for v in y]}
    for name, z in floats.items():
        out[f"so thuc {name}"] = wav(struct.pack(f"<{len(z)}f", *z), bits=32, code=3)
    out |= {"im": wav(bytes(len(short))), "nua giay": wav(short[:RATE]), "co phu luc": wav(short, before=struct.pack("<4sI", b"LIST", 26) + bytes(26)),
            "phu luc le": wav(short, before=struct.pack("<4sI", b"LIST", 27) + bytes(28)), "thua duoi": good + bytes(range(256)) * 9, "chu": "không phải tiếng".encode() * 90}
    return {f"{name}.wav": data for name, data in out.items()}
