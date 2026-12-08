"""Paths, audio constants and class definitions shared by every module (version 2).

Version 2 trains on two public datasets:

* ``sbcm``   - Smart Bee Colony Monitor (Kaggle, CC0): 4 hives in California, one recording
  every hour for up to a month, each with in-hive temperature / humidity / pressure
  (BME280) and the local weather; the queen was removed and replaced during the study.
* ``nuhive`` - NU-Hive (Zenodo 1321278, CC BY 4.0): 2 hives, hand-labelled bee / no-bee
  intervals; used for the "no bee sound" detector and as an outside test for queen state.
"""

from __future__ import annotations

import os
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]

DATA_DIR = Path(os.environ.get("BEEHIVE_DATA_DIR", ROOT / "data"))
RAW_DIR = DATA_DIR / "raw"
PROCESSED_DIR = DATA_DIR / "processed"
MODELS_DIR = ROOT / "models"
REPORTS_DIR = ROOT / "reports"
TABLES_DIR = REPORTS_DIR / "tables"
FIGURES_DIR = REPORTS_DIR / "figures"
PREDICTIONS_DIR = REPORTS_DIR / "predictions"

# Audio front end ------------------------------------------------------------
# 99 % of the energy of the hive recordings lies below 1.1 kHz, so everything is brought to
# 8 kHz mono. One rate for every source also removes the "which recorder was this" cue that
# version 1 found in the upper spectrum.
SAMPLE_RATE = 8_000
WINDOW_SECONDS = 5.0
WINDOW_SAMPLES = int(SAMPLE_RATE * WINDOW_SECONDS)
N_FFT = 512  # 64 ms, 15.6 Hz per bin
HOP_LENGTH = 160  # 20 ms
N_MELS = 64
F_MIN = 50.0
F_MAX = 4_000.0
TOP_DB = 80.0
N_FRAMES = 1 + WINDOW_SAMPLES // HOP_LENGTH  # 251 frames per 5 s window

SEED = 42


@dataclass(frozen=True)
class QueenState:
    key: str
    label_vi: str
    meaning_vi: str
    action_vi: str
    alarm: bool


# Order matters: it is the integer label of the queen-state models.
QUEEN_STATES: tuple[QueenState, ...] = (
    QueenState(
        key="queenright",
        label_vi="Tổ ổn định, có ong chúa",
        meaning_vi="Âm thanh và vi khí hậu giống đàn có chúa đang đẻ.",
        action_vi="Không cần mở tổ. Tiếp tục theo dõi theo lịch.",
        alarm=False,
    ),
    QueenState(
        key="queenless",
        label_vi="Nghi mất ong chúa",
        meaning_vi="Âm thanh giống đàn đã mất chúa.",
        action_vi="Mở tổ kiểm tra trong 1-2 ngày: tìm ong chúa, trứng mới, mũ chúa; chuẩn bị chúa thay thế.",
        alarm=True,
    ),
    QueenState(
        key="rejecting",
        label_vi="Chúa mới chưa được nhận",
        meaning_vi="Có chúa mới trong tổ nhưng đàn chưa chấp nhận.",
        action_vi="Giữ chúa trong lồng thêm, kiểm tra lại sau 24 giờ; không thả chúa khi đàn còn vây lồng.",
        alarm=True,
    ),
)
STATE_KEYS: tuple[str, ...] = tuple(s.key for s in QUEEN_STATES)
STATE_INDEX: dict[str, int] = {k: i for i, k in enumerate(STATE_KEYS)}

# The two-way question a beekeeper asks first: does this hive need opening?
ALARM_KEYS: tuple[str, ...] = ("ok", "alarm")

# What the app says when the alarm is on. On hives it has never heard the model tells "something
# is wrong with the queen" from "in order", but not a lost queen from a new queen not yet
# accepted, so the verdict does not pretend to.
ALARM = QueenState(
    key="alarm",
    label_vi="Nghi có vấn đề về ong chúa",
    meaning_vi="Âm thanh lệch khỏi mức lúc tổ còn ổn, theo kiểu của đàn mất chúa hoặc đàn chưa nhận chúa mới.",
    action_vi="Mở tổ kiểm tra trong 1-2 ngày: tìm ong chúa, trứng mới, mũ chúa. Nếu vừa thả chúa mới, giữ chúa trong lồng thêm và xem lại sau 24 giờ.",
    alarm=True,
)

NOBEE = QueenState(
    key="nobee",
    label_vi="Không nghe tiếng ong",
    meaning_vi="Bản ghi chủ yếu là tiếng ồn ngoài, không có tiếng ong rõ.",
    action_vi="Kiểm tra micro và vị trí đặt; nếu micro ổn, kiểm tra tổ có bị bỏ không.",
    alarm=True,
)


def ensure_dirs() -> None:
    for d in (RAW_DIR, PROCESSED_DIR, MODELS_DIR, TABLES_DIR, FIGURES_DIR, PREDICTIONS_DIR):
        d.mkdir(parents=True, exist_ok=True)
