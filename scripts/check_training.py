"""Fit the shipped setting again under the three hard splits and compare with the published report.

    python scripts/check_training.py            # about three minutes on two CPU cores, no audio needed

Needs the libraries of requirements.txt and the clip features kept in this repository
(``data/features``): 7,100 one-minute clips of Smart Bee Colony Monitor (CC0), 522 "motion" features
each, exactly as ``02_features.py`` computed them from the 23 GB of audio. Everything after the
features is done again here: the fits, the averages, each hive's own mark, the 24-hour mean, the AUROC.

    python scripts/check_training.py --write    # the author's side: write data/features from the audio store
"""

from __future__ import annotations

import argparse
import json
import sys
import time

import numpy as np
import pandas as pd

import _bootstrap  # noqa: F401
from beehive.config import DATA_DIR, REPORTS_DIR, ROOT, STATE_KEYS
from beehive.experiment import CONTRASTS, add_scores, per_recording, ranking
from beehive.features import clip_columns
from beehive.ml import cross_validate

FOLDER = ROOT / "data" / "features"
SPLITS = {"hive": "từng tổ", "device": "loại máy ghi", "cohort": "đợt thay chúa"}
CONTRAST_VI = {"all": "có vấn đề / ổn", "loss": "mất chúa", "recovery": "hồi phục"}
TOLERANCE = 0.005  # another CPU or library build may move the last digits


def write() -> None:
    from beehive.experiment import load_data, unit_features, unit_table

    data = load_data()
    table = unit_table(data, "clip")
    x, _ = unit_features(data, "motion", "clip")
    rec = table.drop_duplicates("recording")[["recording", "hive", "cohort", "device", "time", "status", "y_state"]]
    order = pd.Series(np.arange(len(rec)), index=rec["recording"])
    FOLDER.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(FOLDER / "sbcm_clips_motion.npz", x=x.astype(np.float32), clip_id=table["clip_id"].to_numpy(np.int32),
                        recording=order[table["recording"]].to_numpy(np.int16))
    rec.to_csv(FOLDER / "sbcm_recordings.csv", index=False, lineterminator="\n")
    print(f"wrote {FOLDER}: {x.shape[0]} clips x {x.shape[1]} features, {len(rec)} recordings")


def load() -> tuple[np.ndarray, pd.DataFrame]:
    with np.load(FOLDER / "sbcm_clips_motion.npz", allow_pickle=False) as z:
        x, clip, at = z["x"], z["clip_id"], z["recording"]
    rec = pd.read_csv(FOLDER / "sbcm_recordings.csv", parse_dates=["time"])
    table = rec.iloc[at].reset_index(drop=True).assign(clip_id=clip)
    table["y_state_rec"] = table["y_state"]
    table["day"] = table["hive"] + "_" + table["time"].dt.strftime("%Y-%m-%d")
    assert x.shape == (len(table), len(clip_columns("motion")))
    return x, table


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--write", action="store_true", help="write data/features from the audio store")
    if ap.parse_args().write:
        print(f"audio store: {DATA_DIR}")
        write()
        return 0
    report = json.loads((REPORTS_DIR / "final.json").read_text(encoding="utf-8"))
    setting = report["setting"]
    x, table = load()
    y = table["y_state"].to_numpy()
    print(f"Học lại từ {len(table):,} đoạn một phút, {x.shape[1]} đặc trưng, {table['hive'].nunique()} tổ. Mô hình: {setting['params']}\n".replace(",", ".", 1))
    print(f"{'Giữ riêng':16s}{'câu hỏi':18s}{'học lại':>9s}{'báo cáo':>9s}   khớp")
    bad = 0
    for split, name in SPLITS.items():
        t0 = time.time()
        proba, _ = cross_validate(x, y, table, split, setting["model"], params=setting["params"], n_classes=len(STATE_KEYS))
        rec = add_scores(per_recording(table, proba))
        for contrast in CONTRASTS:
            mine = ranking(rec, "score_smooth", ci=False, contrast=contrast)["auroc"]
            published = report["protocols"][split]["contrasts"][contrast]["auroc"]
            ok = abs(mine - published) <= TOLERANCE
            bad += not ok
            seconds = f"  ({time.time() - t0:.0f} giây)" if contrast == "all" else ""
            print(f"{name if contrast == 'all' else '':16s}{CONTRAST_VI[contrast]:18s}{mine:9.4f}{published:9.4f}   {'có' if ok else 'KHÔNG'}{seconds}", flush=True)
    print("\nMọi số học lại khớp với reports/final.json." if not bad else f"\n{bad} số lệch quá {TOLERANCE}.")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main())
