"""Everything the page shows that is not typed by hand.

    python scripts/07_web_data.py            # everything below; needs the audio store
    python scripts/07_web_data.py --texts    # only new_farm.json and the sensor notes, from files in this repository

Reads the bundle (``models/nghe_to``), ``reports/final.json`` and the out-of-fold predictions of
the shipped model, and writes into ``web/static``:

    data/index.json          the model card, the verdict rules, the list of example recordings
    data/samples/<id>.json   one example: what /api/analyze returns for it, plus its hive's notes
    data/hives.json          the four hives hour by hour: alarm score, the two lines, events, sensors
    data/new_farm.json       the shipped model on a farm it never heard (round 15), from reports/tables
    samples/<id>.ogg         the example recordings themselves (one minute, 8 kHz)

The examples and the hive diary use what a model that had *never heard that hive* said
(leave-one-hive-out), not the shipped model, which was fitted on all four hives.

A full run starts the folders ``data`` and ``samples`` afresh: ``scripts/10_why.py --pieces`` then puts the
reasons back (``data/why.json``, ``samples/why`` and the reason of every example).
"""

from __future__ import annotations

import argparse
import json
import shutil
from pathlib import Path

import numpy as np
import pandas as pd
import soundfile as sf

import _bootstrap  # noqa: F401
from beehive.audio import int16_to_float
from beehive.config import ALARM, NOBEE, PREDICTIONS_DIR, QUEEN_STATES, REPORTS_DIR, SAMPLE_RATE, STATE_KEYS, TABLES_DIR
from beehive.env import sensor_notes
from beehive.experiment import baseline_mask, load_data, logit, unit_table
from beehive.inference import MONITOR_VI, SENSOR_FIELDS, HiveAnalyzer

STATIC = Path(__file__).resolve().parents[1] / "web" / "static"
STATUS_VI = {0: "Chúa cũ còn trong tổ", 1: "Đã bắt chúa ra, tổ không có chúa", 2: "Đã thả chúa mới, đàn chưa nhận", 3: "Đàn đã nhận chúa mới"}
STATUS_STATE = {0: "queenright", 1: "queenless", 2: "rejecting", 3: "queenright"}
EVENTS = {1: ("queen_removed", "Bắt chúa ra khỏi tổ"), 2: ("queen_introduced", "Thả chúa mới vào tổ"), 3: ("queen_accepted", "Đàn nhận chúa mới")}
MARK_RECORDINGS = 3


def iso(t) -> str:
    return pd.Timestamp(t).strftime("%Y-%m-%dT%H:%M")


def rounded(values, digits: int = 2) -> list:
    return [None if not np.isfinite(v) else round(float(v), digits) for v in np.asarray(values, float)]


def diary(final: dict) -> dict:
    rec = pd.read_csv(PREDICTIONS_DIR / "final_hive.csv", parse_dates=["time"])
    sensors = pd.read_csv(REPORTS_DIR.parent / "data" / "processed" / "recordings.csv").set_index("recording")
    rec = rec.join(sensors[list(SENSOR_FIELDS)], on="recording").sort_values(["hive", "time"])
    block = final["protocols"]["hive"]
    lines = {"alarm": block, "watch": block["watch"]}
    keys = ("delay_hours", "caught_share", "false_alarm_share", "alarm_share_after_acceptance")
    hives = []
    for hive, g in rec.groupby("hive"):
        status = g["status"].to_numpy()
        events = []
        for s, (kind, label) in EVENTS.items():
            at = np.flatnonzero(status == s)
            if len(at):
                events.append({"t": iso(g["time"].iloc[at[0]]), "kind": kind, "label": label})
        thr = {name: float(line["thresholds"][hive]) for name, line in lines.items()}
        scored = ~g["baseline"].to_numpy()
        level = np.where(scored & (g["score_smooth"].to_numpy() >= thr["alarm"]), 2, np.where(scored & (g["score_smooth"].to_numpy() >= thr["watch"]), 1, 0))
        summary = {}
        for name, line in lines.items():
            r = next(r for r in line["replay"] if r["hive"] == hive)
            summary[name] = {k: (None if r[k] is None or not np.isfinite(r[k]) else round(float(r[k]), 3)) for k in keys}
        hives.append({
            "id": hive, "recorder": f"Máy ghi {int(g['device'].iloc[0])}", "from": iso(g["time"].iloc[0]), "to": iso(g["time"].iloc[-1]), "hours": len(g),
            "baseline_hours": int(g["baseline"].sum()), "trouble_hours": int(g["y_alarm"].sum()),
            "thresholds": {k: round(v, 3) for k, v in thr.items()}, "events": events, "summary": summary,
            "t": [iso(t) for t in g["time"]], "status": status.tolist(), "baseline": g["baseline"].astype(int).tolist(),
            "hourly": rounded(g["score_own"]), "score": rounded(g["score_smooth"], 3), "level": level.tolist(),
            **{k: rounded(g[k], 1) for k in SENSOR_FIELDS},
        })
    return {"baseline_hours": final["baseline_hours"], "smooth_hours": final["smooth_hours"],
            "specificity_target": {"alarm": final["specificity_target"], "watch": block["watch"]["specificity_target"]},
            "status": {str(k): {"label": v, "state": STATUS_STATE[k]} for k, v in STATUS_VI.items()}, "hives": hives}


FARM_DOWNLOADED = 1623  # recordings fetched in round 15; the table holds those with bee sound (rule R5 of round15_urban.py)


def new_farm() -> dict:
    """The primary measure of round 15 as its table has it, with what it was measured on."""
    t = pd.read_csv(TABLES_DIR / "round15_urban_summary.csv").set_index("measure")
    main_row = t.loc["primary: daily score, pooled"]
    inside = {k.removeprefix("S1 inside HIVE-"): round(float(v), 4) for k, v in t["auroc"].items() if k.startswith("S1 inside HIVE-")}
    return {"place": "Montréal, Canada", "dataset": "UrBAN (CC BY 4.0)", "year": 2022, "hives": int(main_row["hives"]), "recordings": FARM_DOWNLOADED,
            "scored": int(main_row["alarm_n"] + main_row["calm_n"]), "alarm": int(main_row["alarm_n"]), "loss_events": 2,
            "auroc": round(float(main_row["auroc"]), 4), "ci": [round(float(main_row["ci_low"]), 4), round(float(main_row["ci_high"]), 4)], "inside_hive": inside}


def write_json(path: Path, value, **kw) -> None:
    path.write_text(json.dumps(value, ensure_ascii=False, allow_nan=False, **kw), encoding="utf-8", newline="\n")


def texts() -> None:
    """The parts of the page's data that need no audio: the new farm, and the wording of the sensor notes."""
    write_json(STATIC / "data" / "new_farm.json", new_farm(), indent=1)
    for path in sorted((STATIC / "data" / "samples").glob("*.json")):
        sample = json.loads(path.read_text(encoding="utf-8"))
        sensors = sample["analysis"]["sensors"]
        sensors["notes"] = sensor_notes(*(sensors["values"].get(k) for k in ("hive_temp", "hive_humidity", "weather_temp", "weather_humidity")))
        write_json(path, sample, separators=(",", ":"))


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--texts", action="store_true", help="only what needs no audio")
    if ap.parse_args().texts:
        texts()
        return
    final = json.loads((REPORTS_DIR / "final.json").read_text(encoding="utf-8"))
    an = HiveAnalyzer.load(device="cpu")
    data = load_data()
    clips = unit_table(data, "clip")
    units = np.mean([np.load(PREDICTIONS_DIR / f"{one}_hive_units.npy").astype(float) for one in final["model"].split("+")], axis=0)
    assert len(units) == len(clips)
    z = logit(1.0 - units[:, 0])
    rec = clips.drop_duplicates("recording").assign(y_alarm=lambda d: d["status"].isin([1, 2]).astype(int)).reset_index(drop=True)
    mark_rec = rec.loc[baseline_mask(rec, MARK_RECORDINGS), ["hive", "recording"]]
    marks = {h: float(z[clips["recording"].isin(g["recording"]).to_numpy()].mean()) for h, g in mark_rec.groupby("hive")}

    for old in (STATIC / "data", STATIC / "samples"):
        if old.exists():
            shutil.rmtree(old)
    (STATIC / "data" / "samples").mkdir(parents=True)
    (STATIC / "samples").mkdir()

    store = data.store.clips.set_index("clip_id")
    samples = []
    for (hive, status), g in rec.groupby(["hive", "status"]):
        for rank, where in enumerate((0.35, 0.7)[: 1 if len(g) < 12 else 2]):
            row = g.sort_values("time").iloc[int(len(g) * where)]
            mine = clips[(clips["recording"] == row["recording"])]
            clip = mine.iloc[min(2, len(mine) - 1)]
            i = int(clips.index[clips["clip_id"] == clip["clip_id"]][0])
            off, n = int(store.loc[clip["clip_id"], "offset"]), int(store.loc[clip["clip_id"], "n_samples"])
            y = int16_to_float(np.asarray(data.store.audio[off : off + n]))
            sid = f"{hive.lower()}-{STATUS_STATE[status]}{status}-{rank + 1}"
            sf.write(str(STATIC / "samples" / f"{sid}.ogg"), y, SAMPLE_RATE, format="OGG", subtype="VORBIS")
            t = pd.Timestamp(row["time"])
            sensors = {k: (None if pd.isna(row[k]) else float(row[k])) for k in SENSOR_FIELDS} | {"hour": t.hour + t.minute / 60}
            analysis = an.analyze(y, SAMPLE_RATE, sensors=sensors, mark=marks[hive], state_probabilities=units[i])
            meta = {"id": sid, "hive": hive, "recorder": f"Máy ghi {int(row['device'])}", "time": iso(t), "duration_s": analysis["duration_s"],
                    "file": f"samples/{sid}.ogg", "notes": {"status": int(status), "label": STATUS_VI[int(status)], "state": STATUS_STATE[int(status)]},
                    "status": analysis["verdict"]["status"], "alarm": analysis["verdict"]["alarm"], "confident": analysis["verdict"]["confident"],
                    "score": analysis["verdict"]["score"]}
            write_json(STATIC / "data" / "samples" / f"{sid}.json", {**meta, "analysis": analysis}, separators=(",", ":"))
            samples.append(meta)
    states = {s.key: {"label": s.label_vi, "meaning": s.meaning_vi, "action": s.action_vi, "alarm": s.alarm} for s in (*QUEEN_STATES, ALARM, NOBEE)}
    index = {"model": an.card.get("public", {}), "rules": an.card.get("rules", {}), "states": states, "state_order": [*STATE_KEYS, NOBEE.key],
             "monitor": {k: {"title": v[0], "action": v[1]} for k, v in MONITOR_VI.items()},
             "marks": {"recordings": MARK_RECORDINGS, "note": "Mốc của mỗi tổ mẫu là trung bình 3 bản ghi đầu tiên, lúc chúa cũ còn trong tổ; tổ S5 chỉ có 2 bản ghi như vậy."},
             "samples": sorted(samples, key=lambda s: (s["hive"], s["time"]))}
    write_json(STATIC / "data" / "index.json", index, indent=1)
    write_json(STATIC / "data" / "hives.json", diary(final), separators=(",", ":"))
    texts()
    right = sum(s["alarm"] == (s["notes"]["status"] in (1, 2)) for s in samples)
    size = sum(f.stat().st_size for f in (STATIC / "data").rglob("*") if f.is_file()) / 1e6
    audio = sum(f.stat().st_size for f in (STATIC / "samples").rglob("*") if f.is_file()) / 1e6
    print(f"{len(samples)} examples ({right} whose alarm agrees with the hive notes), data {size:.1f} MB, audio {audio:.1f} MB; now run scripts/10_why.py --pieces")


if __name__ == "__main__":
    main()
