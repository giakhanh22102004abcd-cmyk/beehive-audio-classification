"""Features for the TBON part of BeeTogether ("To bee or not to bee", Nolasco & Benetos 2018):
the annotated bee-only segments of NU-Hive (Hive1, Hive3) and of four OSBH hives (CF001 gives one unit).

    python -I tbon_bee_table.py data/tmp/tbon_bee.csv   (once, any Python with PyTables)
    python -I tbon_feats.py OUT_PREFIX

Same "norm2" form as norm2_feats.py: the archive ships power-normalised 2-second pieces; the pieces of
one annotated segment are joined in order, cut into 5-second windows, and every two windows
(10 seconds) make one unit vector. A segment shorter than 10 seconds gives nothing, and so does
a segment the archive's own table marks as holding no bee sound (3,458 of 13,792 pieces; every
segment is wholly one or the other). The first build kept those: 436 of its 2,151 units were
no-bee audio carrying the queen label of their file (found by a code review, 14/12/2026).

Why it exists: lần 19 wrote TBON off as "the same as NU-Hive". It is not. It holds slices of
three days of Hive3 that the NUHIVE folder does not have (12 July 2017 15:00-17:00, 15 July
06:10-07:00, 20 July 06:10 and 06:20) and OSBH hives recorded with another recorder (CF003,
CJ001, GH001, and one unit of CF001; one queen state each). Its Hive1 files are the same two days
as the NUHIVE folder. For OSBH rows "day" is the file name: those files carry no date.
"""
ROOT = str(__import__("pathlib").Path(__file__).resolve().parents[2]).replace("\\", "/")  # the repository

import sys, time, re, io, zipfile
sys.path.insert(0, ROOT + "/src"); sys.path.insert(0, ROOT + "/scripts/experiments")
import numpy as np
import soundfile as sf

from norm2_feats import Writer, windows

NU = re.compile(r"(Hive\d)_(\d\d)_(\d\d)_(\d{4})_(NO_)?QueenBee_H\d_audio___(\d\d)_(\d\d)_(\d\d)$")
OSBH = re.compile(r"(\w+) - (Missing Queen|Active) - Day")


def describe(source: str) -> dict | None:
    m = NU.match(source)
    if m:
        return {"hive": "N" + m.group(1)[-1], "device": "nuhive", "day": f"{m.group(4)}-{m.group(3)}-{m.group(2)}",
                "time": f"{m.group(4)}-{m.group(3)}-{m.group(2)} {m.group(6)}:{m.group(7)}:{m.group(8)}", "y_state": 1 if m.group(5) else 0}
    m = OSBH.match(source)
    if m:  # the OSBH files carry no date; the file name is the only "day" there is
        return {"hive": m.group(1), "device": "osbh", "day": source, "time": "", "y_state": 1 if m.group(2) == "Missing Queen" else 0}
    return None


def main(out: str) -> None:
    bee = dict(np.genfromtxt(ROOT + "/data/tmp/tbon_bee.csv", delimiter=",", names=True, dtype=None, encoding="utf-8")[["name", "bee"]].tolist())
    z = zipfile.ZipFile(ROOT + "/data/raw/beetogether/beetogether.zip")
    segments: dict = {}
    for n in z.namelist():
        if not (n.startswith("TBON/TBON/") and n.endswith(".wav")):
            continue
        stem = re.sub(r"-upsampled$", "", n.split("/")[-1][:-4]).split("_", 1)[1]
        m = re.match(r"(.*)-(\d+)-(\d+)$", stem)
        piece = segments.setdefault((m.group(1), int(m.group(2))), {})
        assert int(m.group(3)) not in piece, f"two archive names give the same piece: {n}"
        piece[int(m.group(3))] = n
    w = Writer(); t0 = time.time(); used = skipped = unknown = no_bee = 0
    for j, ((source, seg), pieces) in enumerate(sorted(segments.items())):
        info = describe(source)
        order = sorted(pieces)
        if info is None:
            unknown += len(order)
            continue
        flags = {bee[pieces[i].split("/")[-1]] for i in order}
        assert len(flags) == 1, f"segment {source} {seg} mixes bee and no-bee pieces"
        if flags == {0}:
            no_bee += len(order)
            continue
        if order != list(range(len(order))) or len(order) < 5:
            skipped += len(order)
            continue
        y = np.concatenate([sf.read(io.BytesIO(z.read(pieces[i])), dtype="float32")[0] for i in order])
        wins = windows(y)
        wins = wins[: len(wins) // 2 * 2]
        if len(wins) == 0:
            skipped += len(order); continue
        used += len(order)
        w.add(wins, {"source": "tbon", **info, "recording": source, "clip": j, "segment": seg})
        if j % 300 == 0:
            print(f"tbon {j}/{len(segments)} {time.time() - t0:.0f}s", flush=True)
    w.save(out)
    print(f"tbon: {len(w.units)} units of 10 s from {used} pieces ({no_bee} pieces in no-bee segments, {skipped} in segments too short or broken, {unknown} in sources of unknown name) in {time.time() - t0:.0f}s", flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
