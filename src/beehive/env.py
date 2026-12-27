"""Environment features: what the in-hive sensor and the weather say at recording time.

Two groups, both computed from readings a deployed monitor has at that moment (nothing from
the future):

``INSTANT`` - one reading: hive and outside temperature and humidity, their differences,
the water content of the air (absolute humidity) inside and outside, wind, cloud cover and
the hour of the day as a point on a circle.

``ROLLING`` - the previous 24 hours of the same hive: how steady the hive temperature is, and
how closely it follows the outside temperature. A colony with brood holds its nest near
35 degrees whatever the weather; a colony that stopped raising brood lets it drift.

Deliberately left out: the date, and air pressure. Pressure is the same for every hive in the
region at a given hour, so it identifies the calendar day and, in this dataset, the queen
state the experimenters had set for that day.
"""

from __future__ import annotations

from typing import TYPE_CHECKING

import numpy as np

if TYPE_CHECKING:
    import pandas as pd   # only the tables below need it, and only while they are made: the station reads sensors without it

RAW = ("hive_temp", "hive_humidity", "weather_temp", "weather_humidity", "wind_speed", "cloud")
INSTANT = (
    "hive_temp", "hive_humidity", "weather_temp", "weather_humidity", "wind_speed", "cloud",
    "temp_gap", "humidity_gap", "hive_abs_humidity", "weather_abs_humidity", "abs_humidity_gap",
    "hour_sin", "hour_cos",
)
ROLLING = (
    "hive_temp_mean24", "hive_temp_std24", "hive_temp_range24", "weather_temp_std24", "temp_std_ratio24",
    "temp_follow_slope24", "temp_follow_corr24", "temp_gap_mean24", "hive_humidity_mean24", "hive_humidity_std24",
    "abs_humidity_gap_mean24", "hive_temp_change3",
)
ALL = INSTANT + ROLLING
PRESSURE = ("hive_pressure", "weather_pressure")  # only for the leak demonstration

# Brood-nest reference values from the beekeeping literature, used by the app's sensor notes.
BROOD_TEMP = (32.0, 36.0)
HIVE_HUMIDITY = (40.0, 80.0)


def absolute_humidity(temp_c, rel_humidity):
    """Grams of water per cubic metre of air (Magnus formula)."""
    t = np.asarray(temp_c, dtype=float)
    rh = np.asarray(rel_humidity, dtype=float)
    return 216.7 * (rh / 100.0 * 6.112 * np.exp(17.62 * t / (243.12 + t))) / (273.15 + t)


def instant_features(df: pd.DataFrame) -> pd.DataFrame:
    """Add the INSTANT columns. Needs the RAW columns and ``time`` (NaN / NaT allowed)."""
    import pandas as pd

    out = df.copy()
    for c in RAW:
        if c not in out:
            out[c] = np.nan
    out["temp_gap"] = out["hive_temp"] - out["weather_temp"]
    out["humidity_gap"] = out["hive_humidity"] - out["weather_humidity"]
    out["hive_abs_humidity"] = absolute_humidity(out["hive_temp"], out["hive_humidity"])
    out["weather_abs_humidity"] = absolute_humidity(out["weather_temp"], out["weather_humidity"])
    out["abs_humidity_gap"] = out["hive_abs_humidity"] - out["weather_abs_humidity"]
    t = pd.to_datetime(out["time"]) if "time" in out else pd.Series(pd.NaT, index=out.index)
    hour = t.dt.hour + t.dt.minute / 60.0
    out["hour_sin"] = np.sin(2 * np.pi * hour / 24.0)
    out["hour_cos"] = np.cos(2 * np.pi * hour / 24.0)
    return out


def rolling_features(df: pd.DataFrame, hours: float = 24.0, min_rows: int = 6) -> pd.DataFrame:
    """Add the ROLLING columns from each hive's own previous ``hours`` (current row included)."""
    out = df.copy()
    for c in ROLLING:
        out[c] = np.nan
    if "hive" not in out or "time" not in out:
        return out
    for _, g in out.groupby("hive", sort=False):
        g = g.sort_values("time")
        t = g["time"].to_numpy().astype("datetime64[s]").astype(np.int64)
        ht, wt = g["hive_temp"].to_numpy(float), g["weather_temp"].to_numpy(float)
        hh, gap = g["hive_humidity"].to_numpy(float), g["abs_humidity_gap"].to_numpy(float)
        vals = {c: np.full(len(g), np.nan) for c in ROLLING}
        lo = 0
        for i in range(len(g)):
            while t[i] - t[lo] > hours * 3600:
                lo += 1
            a, b = ht[lo : i + 1], wt[lo : i + 1]
            ok = np.isfinite(a)
            if ok.sum() >= min_rows:
                vals["hive_temp_mean24"][i] = a[ok].mean()
                vals["hive_temp_std24"][i] = a[ok].std()
                vals["hive_temp_range24"][i] = a[ok].max() - a[ok].min()
                vals["hive_humidity_mean24"][i] = np.nanmean(hh[lo : i + 1])
                vals["hive_humidity_std24"][i] = np.nanstd(hh[lo : i + 1])
                if np.isfinite(gap[lo : i + 1]).any():
                    vals["abs_humidity_gap_mean24"][i] = np.nanmean(gap[lo : i + 1])
            both = np.isfinite(a) & np.isfinite(b)
            if both.sum() >= min_rows:
                sa, sb = a[both].std(), b[both].std()
                vals["weather_temp_std24"][i] = sb
                vals["temp_gap_mean24"][i] = (a[both] - b[both]).mean()
                if sb > 0.3:
                    vals["temp_std_ratio24"][i] = sa / sb
                    cov = ((a[both] - a[both].mean()) * (b[both] - b[both].mean())).mean()
                    vals["temp_follow_slope24"][i] = cov / sb**2
                    vals["temp_follow_corr24"][i] = cov / (sa * sb) if sa > 1e-6 else 0.0
            j = np.searchsorted(t, t[i] - 3 * 3600, side="left")
            if j < i and np.isfinite(ht[i]) and np.isfinite(ht[j]):
                vals["hive_temp_change3"][i] = ht[i] - ht[j]
        for c in ROLLING:
            out.loc[g.index, c] = vals[c]
    return out


def environment_table(recordings: pd.DataFrame) -> pd.DataFrame:
    """INSTANT + ROLLING columns for every recording (NaN where the source has no sensors)."""
    return rolling_features(instant_features(recordings))


def vn(x: float, digits: int) -> str:
    """A number as Vietnamese writes it: a comma for the decimals, a real minus sign."""
    return f"{x:.{digits}f}".replace(".", ",").replace("-", "−")


def sensor_notes(hive_temp=None, hive_humidity=None, weather_temp=None) -> list[dict]:
    """Plain-language reading of the sensors for the app. ``level`` is ok / watch / warn.
    ``sensorNotes`` in web/static/engine.js says the same words; a test compares the two."""
    notes: list[dict] = []

    def num(v):
        return v is not None and np.isfinite(v)

    def add(key: str, level: str, text: str) -> None:
        notes.append({"key": key, "level": level, "text": text})

    if num(hive_temp):
        t = f"Nhiệt độ trong tổ {vn(hive_temp, 1)} °C"
        if hive_temp < 25:
            add("hive_temp", "warn", f"{t}, thấp hơn nhiều so với vùng nuôi ấu trùng (32–36 °C). Cảm biến có thể nằm xa cụm ong, hoặc đàn yếu, ít ấu trùng.")
        elif hive_temp < BROOD_TEMP[0]:
            add("hive_temp", "watch", f"{t}, hơi thấp so với vùng nuôi ấu trùng (32–36 °C).")
        elif hive_temp <= BROOD_TEMP[1]:
            add("hive_temp", "ok", f"{t}, đúng khoảng đàn giữ cho ấu trùng (32–36 °C).")
        elif hive_temp <= 38:
            add("hive_temp", "watch", f"{t}, hơi cao. Ong sẽ quạt gió nhiều hơn, tiếng tổ to hơn bình thường.")
        else:
            add("hive_temp", "warn", f"{t}, quá nóng. Che nắng, mở thêm lối thông gió và cấp nước gần tổ.")
    if num(hive_humidity):
        t = f"Độ ẩm trong tổ {vn(hive_humidity, 0)}%"
        if hive_humidity < HIVE_HUMIDITY[0]:
            add("hive_humidity", "watch", f"{t}, khô. Trứng dễ khô nếu kéo dài; đặt nguồn nước gần tổ.")
        elif hive_humidity <= HIVE_HUMIDITY[1]:
            add("hive_humidity", "ok", f"{t}, trong khoảng thường gặp (40–80%).")
        else:
            add("hive_humidity", "warn", f"{t}, quá ẩm. Dễ nấm mốc và bệnh ấu trùng; kiểm tra thông gió và nước đọng.")
    if num(hive_temp) and num(weather_temp):
        gap = hive_temp - weather_temp
        if gap < 1.0 and weather_temp < 30:
            seen = f"Trong tổ chỉ ấm hơn ngoài trời {vn(gap, 1)} °C" if gap >= 0 else f"Trong tổ mát hơn ngoài trời {vn(-gap, 1)} °C"
            add("temp_gap", "watch", f"{seen}. Đàn đang ít giữ nhiệt; nếu kéo dài nhiều ngày, hãy kiểm tra số ấu trùng.")
        else:
            add("temp_gap", "ok", f"Trong tổ {'ấm' if gap >= 0 else 'mát'} hơn ngoài trời {vn(abs(gap), 1)} °C.")
    if num(weather_temp) and (weather_temp < 12 or weather_temp > 38):
        add("weather_temp", "watch", f"Ngoài trời {vn(weather_temp, 1)} °C, ong ít bay; tiếng tổ lúc này khác lúc thời tiết ôn hòa.")
    return notes
