"""Cut the NU-Hive recordings into labelled 2 s clips and assign the splits.

    python scripts/01_build_dataset.py

Writes data/processed/{clips_int16.npy, clips.csv, recordings.csv} and
reports/tables/{dataset_summary.csv, split_counts.csv, recordings.csv}.
"""

import _bootstrap  # noqa: F401

import json

import pandas as pd

from beehive.config import CLASS_KEYS, PROCESSED_DIR, RAW_DIR, REPORT_CLASS_SHARE, REPORT_N_CLIPS, TABLES_DIR, ensure_dirs
from beehive.dataset import build_clips, group_split, stratified_split

if __name__ == "__main__":
    ensure_dirs()
    df = build_clips(RAW_DIR / "nuhive", PROCESSED_DIR)
    df["split_random"] = stratified_split(df["y"].to_numpy())
    df["split_recording"] = group_split(df["recording"].to_numpy(), df["y"].to_numpy())
    df.to_csv(PROCESSED_DIR / "clips.csv", index=False)

    rec = pd.read_csv(PROCESSED_DIR / "recordings.csv")
    rec.to_csv(TABLES_DIR / "recordings.csv", index=False)

    rows = []
    for split in ("split_random", "split_recording"):
        t = df.groupby([split, "label"]).size().unstack(fill_value=0).reindex(columns=list(CLASS_KEYS), fill_value=0)
        t.insert(0, "split", split)
        rows.append(t.reset_index().rename(columns={split: "part"}))
    pd.concat(rows).to_csv(TABLES_DIR / "split_counts.csv", index=False)

    share = df["label"].value_counts(normalize=True).reindex(list(CLASS_KEYS))
    summary = {
        "recordings": int(rec.shape[0]),
        "sessions": int(rec["session"].nunique()),
        "hours": round(rec["duration_s"].sum() / 3600, 2),
        "clips": int(len(df)),
        "clips_in_report": REPORT_N_CLIPS,
        **{f"share_{k}": round(float(share[k]), 4) for k in CLASS_KEYS},
        **{f"report_share_{k}": v for k, v in REPORT_CLASS_SHARE.items()},
    }
    pd.DataFrame([summary]).to_csv(TABLES_DIR / "dataset_summary.csv", index=False)
    print(json.dumps(summary, indent=1))
    print(rec.groupby(["session", "queen"]).agg(recordings=("recording", "size"), clips=("clips", "sum")))
