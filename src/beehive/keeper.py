"""What a lamp means, in the keeper's own words: which hive and where, what is suspected, why, what to do now.

No measure and no score is named here; those are in the technical part of the page and in the notebook. The page
(``web/build_page.py``, ``web/static/keeper.js``) and the yard's station (``station.py``) take their words from this
file, so a message on the phone and the page it opens never say two different things. Standard library only: the page
is built without the packages of the model.

The model has learned one kind of trouble: the queen is gone, or a new one is not accepted yet. No word here names a
brood disease or mites, which it has never heard; the page shows the keeper how to look for those himself.
"""

from __future__ import annotations

import re
import unicodedata
from datetime import datetime

WORDS = {   # colour of the lamp: (what is suspected, what to do)
    "alarm": ("ong chúa có vấn đề", "Mở tổ hôm nay hoặc ngày mai. Tìm ong chúa, trứng mới, mũ chúa."),
    "watch": ("tiếng hơi lạ", "Ghi âm thêm 1–2 ngày. Đèn chuyển đỏ thì mở tổ."),
    "ok": ("chưa cần mở", "Đàn vẫn kêu như lúc khỏe. Giữ lịch mở định kỳ."),
    # not a colour of its own: the lamp is red, but it is not the queen that is suspected (hush.py)
    "hush": ("tổ gần như im tiếng", "Ra xem ngay hôm nay: ong còn ra vào cửa tổ không? Hết ong là đàn đã bỏ đi hoặc đã chết. Còn ong thì xem micro có bị rơi, bị bít keo không."),
    # no lamp at all: the model has only heard Apis mellifera, and a hum as high as the native bee's misleads it (round 31)
    "native": ("ong nội: mở theo lịch", "Đèn xanh, vàng, đỏ học từ ong ngoại, chưa dùng được cho ong nội. Mở theo lịch định kỳ; máy vẫn báo khi tổ gần như im tiếng."),
}
FOUND = {   # what a keeper may write after an opening
    "queen": "thấy chúa hoặc trứng mới",
    "none": "không thấy chúa",
    "cells": "có mũ chúa",
    "laying": "một lỗ mấy trứng",
    "brood": "nghi thối ấu trùng",
    "mite": "nghi có ve",
    "dead": "ong chết nhiều trước cửa",
    "empty": "thùng trống, đàn đã bỏ đi hoặc chết",
    "unsure": "chưa rõ",
}
FAR = ((1.5, "khác nhiều"), (1.0, "khác rõ"), (0.0, "hơi khác"))   # from how many times the red line on; the last is amber's
MAYBE = "Máy có thể nhầm, nhất là sau mưa to, gió lớn. Mở tổ mới biết chắc."   # rain and wind: docs/phan_bien.md, question 27
WORD = {"": "Tổ", "to": "Tổ", "hive": "Tổ", "thung": "Thùng", "dan": "Đàn"}   # how a numbered hive is called, by what its folder says


def how_far(score: float, red: float) -> str:
    """How different the colony sounds from its healthy days: the day's score against the red line."""
    return next(word for times, word in FAR if score >= times * red)


def since(hours: int) -> str:
    return "hôm nay" if hours < 2 else f"{hours} giờ nay" if hours < 48 else f"{hours // 24} ngày nay"


def reason(score: float, hours: int, red: float) -> str:
    """Why the lamp left green: since when, and how far from the healthy sound."""
    return f"{since(hours)} đàn kêu {how_far(score, red)} so với lúc khỏe."


def silence(hours: int, softer: float) -> str:
    """Why a hive is called silent: since when, and how little of its hum is left (``hush.hushed``). Ten dB are a tenth of the power."""
    return f"{since(hours)} tiếng ong chưa bằng một phần {'trăm' if softer >= 20 else 'mười'} lúc khỏe, dù máy vẫn ghi đều."


def lit_for(series: list[dict], least: int) -> int:
    """For how many hours the lamp has not been green, from the series of ``inference.monitor`` up to its last recording."""
    began = None
    for s in reversed(series):
        if s["recordings"] < least or s["level"] == "queenright":
            break
        began = s["t"]
    return round((datetime.fromisoformat(series[-1]["t"]) - datetime.fromisoformat(began)).total_seconds() / 3600) if began else 0


def first(text: str) -> str:
    return text[:1].upper() + text[1:]


def plain(name: str) -> str:
    """Words without accents or case, one space between them: 'Khu_Ong nội' is 'khu ong noi'."""
    bare = "".join(c for c in unicodedata.normalize("NFD", name.replace("đ", "d").replace("Đ", "D")) if not unicodedata.combining(c))
    return re.sub(r"[^a-z0-9]+", " ", bare.lower()).strip()


def key_of(name: str) -> str:
    """Letters and digits alone, without accents or case: 'Tổ số 03', 'To 3' and 'to_3' are one hive."""
    return re.sub(r"(^|\D)0+(?=\d)", r"\1", re.sub(r"^to so ", "to ", plain(name))).replace(" ", "")


def is_native(name: str) -> bool:
    """Does a hive or its zone say by its name that native bees (Apis cerana) live there: 'Khu ong nội/Tổ 1'? The page reads names by the same rule."""
    return bool(re.search(r"\bong noi\b", plain(name)))


def nice(name: str) -> str:
    """A folder's name as a keeper would write it: 'to_01' is 'Tổ 1', 'khu a1' is 'Khu A1'; any other name, like 'Khu Đồi', stays as it is.
    The page names the hives of a memory card by the same rule (web/static/book.js)."""
    tidy = re.sub(r"[_\s]+", " ", name).strip()
    hive, zone = re.fullmatch(r"(to|hive|thung|dan|)(\d{1,4})", key_of(tidy)), re.fullmatch(r"khu([a-z]?\d{1,3}|[a-z])", key_of(tidy))
    return f"{WORD[hive[1]]} {hive[2]}" if hive else f"Khu {zone[1].upper()}" if zone else tidy


def named(name: str, zone: str = "") -> str:
    """A hive and where it stands, inside a sentence: 'Tổ 6, khu A'."""
    return f"{name}, khu{zone[3:]}" if zone.startswith("Khu") else f"{name}, {zone}" if zone else name
