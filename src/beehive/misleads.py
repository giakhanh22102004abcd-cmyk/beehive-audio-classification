"""What puts the lamp wrong and what does not, told in one place.

Nine rounds of trials asked the same question of the same four hives: change one thing in the recordings, read the lamp of
every scored hour again, and count the hours whose lamp shows another colour or has gone out. The limit was written down before each
run: at most 10 in 100 hours. Each trial has its own table in ``reports/tables``; this module puts them side by side for the figure of
the README (``scripts/08_figures.py``), for both lists on the page (``web/build_page.py``: the numbers for the technical part, the same
trials in a keeper's words for the yard) and for the tests. Only the standard library is used.
"""

from __future__ import annotations

import csv
from pathlib import Path
from typing import NamedTuple

TABLES = Path(__file__).resolve().parents[2] / "reports" / "tables"
LIMIT = 0.10  # of the scored hours, written before each of the nine rounds


class Trial(NamedTuple):
    what: str       # what was changed
    do: str         # what a keeper does about it
    question: int   # of docs/phan_bien.md
    table: str
    where: dict[str, tuple[str, ...]]  # the rows of that table; of several the worst one counts
    columns: tuple[str, ...]           # added up
    keeper: str = ""                   # how a keeper would say it, for the list under the yard; rain and wind have their own line there


TRIALS = (
    Trial("Tệp MP3 hay M4A nén từ 128 kbit/s", "Dùng được", 25, "round19_compressed_files.csv", {"format": ("mp3_128", "m4a128"), "use": ("later",)}, ("other_lamp",)),
    Trial("Thay micro cùng loại, đúng chỗ cũ", "Dùng được", 42, "round38_verdict.csv", {"rule": ("L2 changed midway, the same kind (middle of five)",)}, ("found",)),
    Trial("Máy ghi tự chỉnh âm lượng", "Dùng được", 29, "round25_automatic_volume.csv", {"recorder": ("slow", "quick")}, ("other_colour", "gone_dark")),
    Trial("Bấm máy sớm hay muộn vài giây, mỗi giờ ghi 5 phút", "Dùng được", 26, "round21_two_copies.csv", {"minutes": ("5",)}, ("other_lamp",)),
    Trial("Bấm máy sớm hay muộn vài giây, mỗi giờ ghi 1 phút", "Mỗi giờ ghi đủ 5 phút", 26, "round21_verdict.csv", {"what": ("median share of hours with another lamp",)}, ("found",), "Mỗi giờ chỉ ghi một phút"),
    Trial("Sáu giờ gió lớn", "Chờ đủ 24 giờ lặng gió", 27, "round22_verdict.csv", {"rule": ("R1 wind",)}, ("found",)),
    Trial("Micro không nghe được tiếng trầm, hay xì to", "Mua loại nghe được tiếng trầm", 42, "round38_another_microphone.csv",
          {"microphone": ("from 100 Hz", "from 200 Hz", "from 300 Hz", "speech only", "more hiss"), "use": ("from the start",)}, ("other_colour", "gone_dark"),
          "Ghi bằng tai nghe gọi điện, hay micro không nghe được tiếng trầm"),
    Trial("Giữa chừng đổi sang micro loại khác", "Ghi lại tiếng lúc khỏe", 42, "round38_another_microphone.csv",
          {"microphone": ("from 100 Hz", "from 200 Hz", "from 300 Hz", "speech only", "brighter", "duller", "a peak", "more hiss"), "use": ("changed midway",)},
          ("other_colour", "gone_dark"), "Vừa đổi sang micro loại khác"),
    Trial("Sáu giờ không có bản ghi: hết pin, mất điện", "Chờ ghi đủ lại một ngày", 27, "round24_spells.csv", {"way": ("W1",), "spell_h": ("6",), "after_h": ("0",)}, ("other_colour", "gone_dark"), "Máy nghỉ mấy giờ: hết pin, đầy thẻ, mất điện"),
    Trial("Tiếng cao như ong nội", "Chọn “Ong nội”, đèn thôi sáng", 34, "round31_verdict.csv", {"rule": ("P1 a) native bee: hours of another colour or dark",)}, ("found",), "Nuôi ong nội"),
    Trial("Giữa chừng đổi sang tệp nén mạnh, MP3 32 kbit/s", "Giữ một loại tệp, tốt nhất là WAV", 25, "round19_compressed_files.csv", {"format": ("mp3_32",), "use": ("later",)}, ("other_lamp",), "Giữa chừng đổi sang loại tệp khác"),
    Trial("Ghi tiếng lúc khỏe đúng hôm mưa to", "Chọn ngày khô ráo mà ghi", 27, "round22_verdict.csv", {"rule": ("R2 mark in rain",)}, ("found",), "Tiếng lúc khỏe ghi đúng hôm mưa to"),
    Trial("Ong trét keo, lưới micro còn 1 trong 20 lỗ", "Cạo lưới mỗi lần mở tổ", 37, "round33_sealed_microphone.csv", {"version": ("one hole in twenty",)}, ("other_colour", "gone_dark"), "Lâu chưa cạo lưới micro"),
    Trial("Sáu giờ ồn sát thùng: máy nổ, xe chạy hay loa", "Dời ra xa, chờ đủ 24 giờ yên", 38, "round34_verdict.csv", {"rule": tuple(f"N1 {k}, six hours" for k in ("engine", "road", "voices"))}, ("found",), "Máy nổ, loa hay xe chạy sát thùng mấy giờ liền"),
    Trial("Sát đường, xe chạy ồn suốt ngày đêm", "Đừng đặt máy ghi ở đó", 38, "round34_verdict.csv", {"rule": ("N3 road, every hour",)}, ("found",), "Thùng sát đường, xe chạy suốt ngày"),
    Trial("Ghi tiếng lúc khỏe khi máy nổ đang chạy", "Tắt máy nổ, tắt loa rồi mới ghi", 38, "round34_verdict.csv", {"rule": ("N4 engine, in the healthy hours only",)}, ("found",), "Tiếng lúc khỏe ghi khi máy nổ, loa đang ồn"),
    Trial("Sáu giờ mưa to", "Chờ đủ 24 giờ khô ráo", 27, "round22_verdict.csv", {"rule": ("R1 rain",)}, ("found",)),
)


def share(trial: Trial) -> float:
    """The part of the scored hours whose lamp is not what it would have been."""
    with (TABLES / trial.table).open(encoding="utf-8", newline="") as f:
        rows = [r for r in csv.DictReader(f) if all(r[k] in v for k, v in trial.where.items())]
    if len(rows) != max(len(v) for v in trial.where.values()):
        raise LookupError(f"{trial.table}: {len(rows)} rows for {trial.where}")
    return max(sum(float(r[c]) for c in trial.columns) for r in rows)


def ranked() -> list[tuple[Trial, float]]:
    """Every trial with its share, the harmless ones first."""
    return sorted(((t, share(t)) for t in TRIALS), key=lambda x: x[1])
