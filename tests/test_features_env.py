import numpy as np
import pandas as pd
import pytest
import torch

from beehive.config import N_FRAMES, N_MELS, SAMPLE_RATE, TOP_DB
from beehive.env import ALL, INSTANT, ROLLING, absolute_humidity, environment_table, sensor_notes
from beehive.features import Acoustic, LogMel, acoustic_features, acoustic_names

from .conftest import tone


@pytest.fixture(scope="module")
def waves():
    rng = np.random.default_rng(0)
    return np.stack([tone(5.0, f, SAMPLE_RATE, rng) for f in (200, 300, 450)])


def test_logmel_shape_and_relative_scale(waves):
    db = LogMel("cpu")(torch.from_numpy(waves))
    assert db.shape == (3, N_MELS, N_FRAMES)
    assert float(db.max()) == 0.0 and float(db.min()) >= -TOP_DB


def test_logmel_peak_follows_the_hum(waves):
    db = LogMel("cpu")(torch.from_numpy(waves)).mean(dim=2).numpy()
    peaks = db.argmax(axis=1)
    assert peaks[0] < peaks[1] < peaks[2]


def test_acoustic_has_one_named_finite_number_per_feature(waves):
    ext = Acoustic("cpu")
    x = acoustic_features(waves, ext)
    names = acoustic_names()
    assert x.shape == (3, len(names)) == (3, 322) and len(set(names)) == 322
    assert np.isfinite(x).all()
    hum = x[:, names.index("hum_peak_hz")]
    assert np.allclose(hum, [200, 300, 450], atol=16)  # one FFT bin is 15.6 Hz


def test_acoustic_ignores_recording_gain_except_in_the_level(waves):
    ext = Acoustic("cpu")
    a, b = acoustic_features(waves, ext), acoustic_features(waves * 0.25, ext)
    names = acoustic_names()
    level = names.index("level_db")
    assert np.allclose(a[:, level] - b[:, level], 12.04, atol=0.05)  # 20 log10(4)
    rest = np.delete(np.arange(len(names)), level)
    assert np.allclose(a[:, rest], b[:, rest], atol=2e-2)


def hourly(n=40, hive="S1", start="2022-06-10 00:00:00", hive_temp=None, weather_temp=None):
    t = pd.date_range(start, periods=n, freq="h")
    wt = 20 + 6 * np.sin(2 * np.pi * np.arange(n) / 24) if weather_temp is None else weather_temp
    ht = np.full(n, 35.0) if hive_temp is None else hive_temp
    return pd.DataFrame({"recording": [f"{hive}_{i}" for i in range(n)], "hive": hive, "time": t, "hive_temp": ht, "hive_humidity": 50.0,
                         "weather_temp": wt, "weather_humidity": 60.0, "wind_speed": 2.0, "cloud": 10.0})


def test_environment_columns_and_physical_sense():
    env = environment_table(hourly())
    assert set(ALL) <= set(env.columns) and len(INSTANT) == 13 and len(ROLLING) == 12
    assert np.allclose(env["temp_gap"], env["hive_temp"] - env["weather_temp"])
    assert float(absolute_humidity(20.0, 100.0)) == pytest.approx(17.3, abs=0.2)  # textbook value, g/m3
    assert (env["hive_abs_humidity"] > env["weather_abs_humidity"]).all()  # warmer air, similar RH
    assert np.allclose(env["hour_sin"] ** 2 + env["hour_cos"] ** 2, 1.0)


def test_rolling_tells_a_colony_that_holds_its_temperature_from_one_that_drifts():
    n = 48
    outside = 20 + 6 * np.sin(2 * np.pi * np.arange(n) / 24)
    steady = environment_table(hourly(n, "S1", weather_temp=outside))
    drifting = environment_table(hourly(n, "S2", hive_temp=outside + 8, weather_temp=outside))
    assert steady["temp_follow_slope24"].iloc[-1] == pytest.approx(0.0, abs=1e-6)
    assert drifting["temp_follow_slope24"].iloc[-1] == pytest.approx(1.0, abs=1e-6)
    assert drifting["hive_temp_std24"].iloc[-1] > 3 > steady["hive_temp_std24"].iloc[-1] + 2.9
    assert steady["hive_temp_mean24"].iloc[:5].isna().all()  # fewer than 6 readings so far


def test_rolling_never_looks_at_the_future_or_at_another_hive():
    a = hourly(30, "S1")
    b = a.copy()
    b.loc[20:, "hive_temp"] = 10.0  # change only the future of row 19
    other = hourly(30, "S2", hive_temp=np.full(30, 5.0))
    ea = environment_table(pd.concat([a, other], ignore_index=True))
    eb = environment_table(pd.concat([b, other], ignore_index=True))
    cols = list(ROLLING)
    pd.testing.assert_frame_equal(ea.loc[:19, cols], eb.loc[:19, cols])
    alone = environment_table(a)
    pd.testing.assert_frame_equal(ea.loc[:29, cols], alone[cols])


def test_sensor_notes_speak_only_about_what_was_measured():
    assert sensor_notes() == []
    levels = {n["key"]: n["level"] for n in sensor_notes(hive_temp=34.5, hive_humidity=55, weather_temp=22, weather_humidity=60)}
    assert levels == {"hive_temp": "ok", "hive_humidity": "ok", "temp_gap": "ok"}
    hot = sensor_notes(hive_temp=41.0)
    assert [n["level"] for n in hot] == ["warn"] and "41,0 °C" in hot[0]["text"]  # decimals as Vietnamese writes them
    cool = sensor_notes(hive_temp=30.0, weather_temp=33.5)[-1]  # a hive cooler than the air is said to be cooler
    assert cool["key"] == "temp_gap" and "mát hơn ngoài trời 3,5 °C" in cool["text"]
    assert sensor_notes(hive_humidity=float("nan")) == []
    damp = {n["key"]: n["level"] for n in sensor_notes(hive_temp=21.0, hive_humidity=92, weather_temp=20.5)}
    assert damp == {"hive_temp": "warn", "hive_humidity": "warn", "temp_gap": "watch"}
