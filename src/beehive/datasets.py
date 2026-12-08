"""The two source datasets, turned into one table of recordings and one table of clips.

SBCM (Smart Bee Colony Monitor, Kaggle ``annajyang/beehive-sounds``)
    ``all_data_updated.csv`` has one row per hourly recording: hive, time, BME280 readings
    inside the hive, local weather and the queen status at that time. The audio of a
    recording is stored as 30 s or 60 s files ``<stamp>_<device>__segment<k>.wav``.

    Queen status in the CSV -> label used here:

    ====== ===================================== ==============
    status meaning (dataset card)                state
    ====== ===================================== ==============
    0      original queen                        ``queenright``
    1      queen not present                     ``queenless``
    2      new queen present, rejected           ``rejecting``
    3      new queen present, newly accepted     ``queenright``
    ====== ===================================== ==============

NU-Hive (Zenodo 1321278)
    10-minute recordings with hand-labelled ``bee`` / ``nobee`` intervals (``.lab``); the
    file name says whether the hive had its queen.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

import numpy as np
import pandas as pd

from .config import STATE_INDEX

SBCM_STATE = {0: "queenright", 1: "queenless", 2: "rejecting", 3: "queenright"}
SBCM_STATUS_VI = {0: "chúa gốc", 1: "mất chúa", 2: "chúa mới bị từ chối", 3: "chúa mới đã được nhận"}
# Hives 3 and 5 were studied 5-14 June 2022, hives 1 and 4 from 14 June to 15 July. Hives of
# one cohort share the weather hour by hour and went through the queen states on the same
# days, so anything that follows the calendar can "predict" the state inside a cohort.
SBCM_COHORT = {3: "A", 5: "A", 1: "B", 4: "B"}

SEGMENT_RE = re.compile(r"^(?P<stamp>\d{4}-\d{2}-\d{2}--\d{2}-\d{2}-\d{2})_(?P<device>\d+)__segment(?P<seg>\d+)\.wav$")

ENV_COLUMNS = {
    "hive temp": "hive_temp",
    "hive humidity": "hive_humidity",
    "hive pressure": "hive_pressure",
    "weather temp": "weather_temp",
    "weather humidity": "weather_humidity",
    "weather pressure": "weather_pressure",
    "wind speed": "wind_speed",
    "cloud coverage": "cloud",
}


def read_sbcm_table(csv_path) -> pd.DataFrame:
    """One row per hourly recording, with tidy column names and the labels used here."""
    raw = pd.read_csv(csv_path)
    df = pd.DataFrame(
        {
            "recording": "S_" + raw["file name"].str.replace(".raw", "", regex=False),
            "dataset": "sbcm",
            "hive": "S" + raw["hive number"].astype(str),
            "cohort": raw["hive number"].map(SBCM_COHORT),
            "device": raw["device"].astype(int),
            "time": pd.to_datetime(raw["date"]),
            "status": raw["queen status"].astype(int),
        }
    )
    df["state"] = df["status"].map(SBCM_STATE)
    df["y_state"] = df["state"].map(STATE_INDEX).astype(int)
    for src, dst in ENV_COLUMNS.items():
        df[dst] = pd.to_numeric(raw[src], errors="coerce").astype(float)
    # A weather service outage is written as 0 hPa / 0 % in four rows.
    bad = df["weather_pressure"] < 800
    df.loc[bad, ["weather_pressure", "weather_humidity", "weather_temp", "wind_speed", "cloud"]] = np.nan
    return df.sort_values(["hive", "time"]).reset_index(drop=True)


def parse_segment_name(name: str) -> tuple[str, int] | None:
    """``2022-06-05--17-41-01_2__segment0.wav`` -> (``S_2022-06-05--17-41-01_2``, 0)."""
    m = SEGMENT_RE.match(name.rsplit("/", 1)[-1])
    if not m:
        return None
    return f"S_{m['stamp']}_{m['device']}", int(m["seg"])


# NU-Hive ---------------------------------------------------------------------
NAME_RE = re.compile(
    r"^Hive(?P<hive>\d+)_(?P<day>\d{2})_(?P<month>\d{2})_(?P<year>\d{4})_(?P<queen>NO_QueenBee|QueenBee)"
    r"_H\d+_audio_+(?P<hh>\d{2})_(?P<mm>\d{2})_(?P<ss>\d{2})$"
)


@dataclass(frozen=True)
class Interval:
    start: float
    end: float
    label: str  # "bee" or "nobee"


def parse_nuhive_name(stem: str) -> dict:
    m = NAME_RE.match(stem)
    if not m:
        raise ValueError(f"not a NU-Hive recording name: {stem!r}")
    g = m.groupdict()
    queen = g["queen"] == "QueenBee"
    return {
        "recording": "N_" + stem,
        "dataset": "nuhive",
        "hive": "N" + g["hive"],
        "cohort": f"N{g['hive']}",
        "device": 0,
        "time": pd.Timestamp(f"{g['year']}-{g['month']}-{g['day']} {g['hh']}:{g['mm']}:{g['ss']}"),
        "status": -1,
        "state": "queenright" if queen else "queenless",
        "y_state": STATE_INDEX["queenright" if queen else "queenless"],
    }


def parse_lab(text: str) -> list[Interval]:
    """Parse a ``.lab`` file: first line is the recording name, then ``start end label``."""
    out: list[Interval] = []
    for line in text.splitlines()[1:]:
        parts = line.split()
        if len(parts) != 3 or parts[2] not in ("bee", "nobee"):
            continue
        start, end = float(parts[0]), float(parts[1])
        if end > start:
            out.append(Interval(start, end, parts[2]))
    return sorted(out, key=lambda iv: iv.start)


def label_windows(intervals: list[Interval], starts_s: list[float], length_s: float) -> list[str | None]:
    """``bee`` / ``nobee`` for every window that lies entirely inside one interval, else None."""
    out: list[str | None] = []
    for t0 in starts_s:
        t1 = t0 + length_s
        lab = None
        for iv in intervals:
            if iv.start <= t0 + 1e-6 and t1 <= iv.end + 1e-6:
                lab = iv.label
                break
        out.append(lab)
    return out
