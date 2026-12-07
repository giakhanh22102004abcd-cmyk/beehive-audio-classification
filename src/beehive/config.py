"""Paths, audio constants and class definitions shared by every module.

All values that come from the original report (DPL302 final report, Section III-A
and IV) are marked with ``# report``.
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

# Audio -> Log-Mel spectrogram ------------------------------------------------
SAMPLE_RATE = 44_100  # report: 44.1 kHz mono
CLIP_SECONDS = 2.0  # report: 2 s clips
CLIP_SAMPLES = int(SAMPLE_RATE * CLIP_SECONDS)
N_FFT = 2048  # report
HOP_LENGTH = 512  # report (75 % overlap)
N_MELS = 128  # report
TOP_DB = 80.0  # librosa.power_to_db default, used with ref=np.max
N_FRAMES = 1 + CLIP_SAMPLES // HOP_LENGTH  # 173 frames for a 2 s clip (centered STFT)

# Data split -----------------------------------------------------------------
SPLIT_FRACTIONS = (0.70, 0.15, 0.15)  # report: 70 / 15 / 15, stratified
SEED = 42


@dataclass(frozen=True)
class HiveClass:
    key: str
    label_vi: str
    meaning_vi: str
    action_vi: str


# Order matters: it is the integer label used by every model.
CLASSES: tuple[HiveClass, ...] = (
    HiveClass(
        key="bee",
        label_vi="Tổ bình thường",
        meaning_vi="Có tiếng ong, tổ có ong chúa.",
        action_vi="Không cần mở tổ. Tiếp tục theo dõi theo lịch.",
    ),
    HiveClass(
        key="noqueen",
        label_vi="Nghi mất ong chúa",
        meaning_vi="Có tiếng ong nhưng âm thanh giống tổ đã mất ong chúa.",
        action_vi="Mở tổ kiểm tra trong 1–2 ngày: tìm ong chúa, trứng mới, mũ chúa.",
    ),
    HiveClass(
        key="nobee",
        label_vi="Không nghe tiếng ong",
        meaning_vi="Đoạn ghi âm chủ yếu là tiếng ồn ngoài, không có tiếng ong rõ.",
        action_vi="Kiểm tra micro và vị trí đặt; nếu micro ổn, kiểm tra tổ có bị bỏ không.",
    ),
)
CLASS_KEYS: tuple[str, ...] = tuple(c.key for c in CLASSES)
CLASS_INDEX: dict[str, int] = {k: i for i, k in enumerate(CLASS_KEYS)}

# Numbers printed in the original report (Tables II-IV). Kept only to compare
# against; nothing in this repository is computed from them.
REPORT_RESULTS = {
    "A": {
        "vit_base_patch16_224": {"accuracy": 0.8224, "precision": 0.8086, "recall": 0.7792, "f1": 0.7752},
        "efficientnet_b3": {"accuracy": 0.8220, "precision": 0.8039, "recall": 0.7814, "f1": 0.7789},
        "regnety_040": {"accuracy": 0.8321, "precision": 0.8173, "recall": 0.7937, "f1": 0.7930},
    },
    "B": {
        "logreg": {"accuracy": 0.8210, "f1": 0.7831},
        "knn": {"accuracy": 0.8105, "f1": 0.7650},
        "svm_rbf": {"accuracy": 0.8253, "f1": 0.7892},
        "random_forest": {"accuracy": 0.8301, "f1": 0.7955},
        "xgboost": {"accuracy": 0.8350, "f1": 0.8014},
        "lightgbm": {"accuracy": 0.8393, "f1": 0.8052},
    },
    "C": {"regnety_040+efficientnet_b3": {"accuracy": 0.8379, "f1": 0.8000}},
}
REPORT_N_CLIPS = 13_792
REPORT_CLASS_SHARE = {"bee": 0.397, "noqueen": 0.352, "nobee": 0.251}


def ensure_dirs() -> None:
    for d in (RAW_DIR, PROCESSED_DIR, MODELS_DIR, TABLES_DIR, FIGURES_DIR):
        d.mkdir(parents=True, exist_ok=True)
