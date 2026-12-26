"""What a lamp means, in the keeper's own words: which hive and where, what is suspected, why, what to do now.

No measure and no score is named here; those are in the technical part of the page and in the notebook. The page
(``web/build_page.py``, ``web/static/field.js``) and the yard's station (``station.py``) take their words from this
file, so a message on the phone and the page it opens never say two different things. Standard library only: the page
is built without the packages of the model.

The model has learned one kind of trouble: the queen is gone, or a new one is not accepted yet. No word here names a
brood disease or mites, which it has never heard; the page shows the keeper how to look for those himself.
"""

from __future__ import annotations

from datetime import datetime

WORDS = {   # colour of the lamp: (what is suspected, what to do)
    "alarm": ("ong chúa có chuyện", "Mở tổ hôm nay hoặc ngày mai. Tìm ong chúa, trứng mới, mũ chúa."),
    "watch": ("tiếng hơi lạ", "Ghi âm thêm 1-2 ngày. Đèn chuyển đỏ thì mở tổ."),
    "ok": ("chưa cần mở", "Đàn vẫn kêu như lúc khỏe. Giữ lịch mở định kỳ."),
}
FAR = ((1.5, "khác nhiều"), (1.0, "khác rõ"), (0.0, "hơi khác"))   # from how many times the red line on; the last is amber's
MAYBE = "Máy có thể nhầm. Mở tổ mới biết chắc."


def how_far(score: float, red: float) -> str:
    """How different the colony sounds from its healthy days: the day's score against the red line."""
    return next(word for times, word in FAR if score >= times * red)


def since(hours: int) -> str:
    return "hôm nay" if hours < 2 else f"{hours} giờ nay" if hours < 48 else f"{hours // 24} ngày nay"


def reason(score: float, hours: int, red: float) -> str:
    """Why the lamp left green: since when, and how far from the healthy sound."""
    return f"{since(hours)} đàn kêu {how_far(score, red)} so với lúc khỏe."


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


def named(name: str, zone: str = "") -> str:
    """A hive and where it stands, inside a sentence: 'Tổ 6, khu A'."""
    return f"{name}, khu{zone[3:]}" if zone.startswith("Khu") else f"{name}, {zone}" if zone else name
