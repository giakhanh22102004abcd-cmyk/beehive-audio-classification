import numpy as np
import pandas as pd
import pytest

from beehive.audio import decode, int16_to_float, resample, split_windows, to_int16, window_starts, AudioError
from beehive.config import SAMPLE_RATE, STATE_INDEX, WINDOW_SAMPLES
from beehive.datasets import Interval, label_windows, parse_lab, parse_nuhive_name, parse_segment_name, read_sbcm_table
from beehive.store import AUDIO_FILE, AudioStore

from .conftest import NU_SR, tone, wav_bytes


def test_resample_keeps_the_tone_and_the_duration():
    rng = np.random.default_rng(0)
    y = tone(2.0, 300, 22_050, rng, noise=0.0)
    z = resample(y, 22_050)
    assert abs(len(z) - 2 * SAMPLE_RATE) <= 1
    spec = np.abs(np.fft.rfft(z))
    assert abs(np.fft.rfftfreq(len(z), 1 / SAMPLE_RATE)[spec.argmax()] - 300) < 2


def test_to_int16_only_scales_signals_above_full_scale():
    quiet, gain = to_int16(np.array([0.0, 0.5, -0.5], np.float32))
    assert gain == 1.0 and quiet[1] == 16384
    loud, gain = to_int16(np.array([0.0, 2.0, -1.0], np.float32))
    assert gain == pytest.approx(0.4995) and loud.max() == 32734  # 0.999 of full scale
    assert np.allclose(int16_to_float(quiet), [0, 0.5, -0.5], atol=1e-4)


@pytest.mark.parametrize("seconds, n_windows", [(0.5, 0), (2, 1), (5, 1), (5.5, 1), (6.5, 2), (10, 2), (14, 3)])
def test_split_windows_counts_and_matches_window_starts(seconds, n_windows):
    y = np.arange(int(seconds * SAMPLE_RATE), dtype=np.float32)
    wins = split_windows(y)
    starts = window_starts(len(y))
    assert wins.shape == (n_windows, WINDOW_SAMPLES) and len(starts) == n_windows
    for w, s in zip(wins, starts):
        if len(y) >= WINDOW_SAMPLES:
            assert np.array_equal(w, y[s : s + WINDOW_SAMPLES])


def test_short_clip_is_filled_by_repeating_not_by_silence():
    y = np.ones(2 * SAMPLE_RATE, np.float32)
    assert split_windows(y).min() == 1.0


def test_decode_rejects_garbage_and_reads_stereo():
    with pytest.raises(AudioError):
        decode(b"")
    with pytest.raises(AudioError):
        decode(b"not audio at all")
    rng = np.random.default_rng(0)
    y = tone(1.0, 200, NU_SR, rng)
    out, sr = decode(wav_bytes(np.stack([y, y], axis=1), NU_SR))
    assert sr == NU_SR and out.ndim == 1 and len(out) == NU_SR


def test_a_broken_file_is_heard_or_told_in_words_and_never_takes_the_memory():
    """One wrong byte in a header may ask for a thousand million samples a second. A station with a gigabyte of memory must live through it."""
    import tracemalloc

    from beehive.audio import MAX_SECONDS, check

    from .broken import files

    heard, told = {}, {}
    tracemalloc.start()
    for name, data in files().items():
        try:
            y, sr = decode(data)
            check(len(y), sr)
            heard[name] = len(resample(y, sr)) / SAMPLE_RATE
        except AudioError as fault:
            told[name] = str(fault)
    peak = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    assert peak < 60e6 and len(heard) > 60 and len(told) > 60
    assert heard["tot.wav"] == heard["do dang.wav"] == heard["thua duoi.wav"] == 3.0          # what was written is heard, whatever the header says of it
    assert "tệp bị hỏng" in told["tan so 100000007.wav"] and "100.000.007 Hz" in told["tan so 100000007.wav"] and "16 kHz" in told["tan so 4000.wav"]
    assert told["so thuc qua to.wav"] == told["so thuc khong phai so.wav"] == "Tệp âm thanh chứa giá trị lỗi." and "so thuc hoi to.wav" in heard
    with pytest.raises(AudioError, match="31 phút"):
        check((MAX_SECONDS + 60) * 8000, 8000)


def test_a_flac_that_lost_its_power_is_heard_up_to_the_break(tmp_path):
    """Without its last words a FLAC says nothing of its length; libsndfile then gives a number that a loop would never reach."""
    import io

    import soundfile as sf

    from beehive.audio import seconds_in

    y = tone(20.0, 250, 8000, np.random.default_rng(0))
    b = io.BytesIO()
    sf.write(b, y, 8000, format="FLAC", subtype="PCM_16")
    whole = bytearray(b.getvalue())
    whole[21] &= 0xF0          # the 36 bits of STREAMINFO that hold the number of samples
    whole[22:26] = bytes(4)
    path = tmp_path / "mat-dien.flac"
    path.write_bytes(whole)
    out, sr = decode(path)
    assert (len(out), sr) == (160_000, 8000) and np.abs(out - y).max() < 1e-4 and seconds_in(path) == 20.0
    out, _ = decode(bytes(whole[: len(whole) // 2]))
    assert 80_000 * 0.8 < len(out) < 160_000 and np.abs(out - y[: len(out)]).max() < 1e-4
    with pytest.raises(AudioError, match="Không đọc được"):
        decode(bytes(whole[:200]))


def test_sbcm_table_maps_status_to_three_states_and_hides_outages(sbcm_zip):
    import io
    import zipfile

    df = read_sbcm_table(io.BytesIO(zipfile.ZipFile(sbcm_zip).read("all_data_updated.csv")))
    assert len(df) == 32 and set(df["hive"]) == {"S1", "S3", "S4", "S5"}
    assert dict(zip(df["status"], df["state"])) == {0: "queenright", 1: "queenless", 2: "rejecting", 3: "queenright"}
    assert set(df.loc[df["hive"].isin(["S3", "S5"]), "cohort"]) == {"A"} and set(df.loc[df["hive"].isin(["S1", "S4"]), "cohort"]) == {"B"}
    assert df["weather_pressure"].isna().sum() == 1 and df["weather_humidity"].isna().sum() == 1
    assert df["hive_temp"].notna().all()


def test_names_and_annotations_are_parsed():
    assert parse_segment_name("sound_files/sound_files/2022-06-05--17-41-01_2__segment3.wav") == ("S_2022-06-05--17-41-01_2", 3)
    assert parse_segment_name("readme.txt") is None
    info = parse_nuhive_name("Hive3_31_05_2018_NO_QueenBee_H3_audio___15_00_00")
    assert info["hive"] == "N3" and info["state"] == "queenless" and info["time"] == pd.Timestamp("2018-05-31 15:00:00")
    with pytest.raises(ValueError):
        parse_nuhive_name("something_else")
    ivs = parse_lab("name\n0\t10\tbee\n10\t14\tnobee\nbroken line\n14\t20\tbee\n.\n")
    assert ivs == [Interval(0, 10, "bee"), Interval(10, 14, "nobee"), Interval(14, 20, "bee")]
    assert label_windows(ivs, [0, 5, 7.5, 15], 5.0) == ["bee", "bee", None, "bee"]


def test_store_holds_every_file_once_and_windows_point_inside_their_clip(store_dir):
    store = AudioStore(store_dir)
    clips, win, rec = store.clips, store.windows, store.recordings
    assert (store_dir / AUDIO_FILE).stat().st_size == 2 * int(clips["n_samples"].sum())
    assert len(clips) == 32 * 2 + 2 and len(rec) == 32 + 2  # the stray zip member and the audio-less .lab are skipped
    assert (clips["offset"].to_numpy()[1:] == np.cumsum(clips["n_samples"].to_numpy())[:-1]).all()
    c = clips.set_index("clip_id").loc[win["clip_id"]]
    assert (win["start"].to_numpy() >= c["offset"].to_numpy()).all()
    assert (win["start"].to_numpy() + WINDOW_SAMPLES <= (c["offset"] + c["n_samples"]).to_numpy()).all()
    table = store.window_table()
    sbcm = table[table["dataset"] == "sbcm"]
    assert len(sbcm) == 32 * 2 * 2 and (sbcm["bee"] == 1).all() and (sbcm["y_state"] == sbcm["y_state_rec"]).all()
    nu = table[table["dataset"] == "nuhive"]
    assert set(nu["bee"]) == {0, 1} and (nu.loc[nu["bee"] == 0, "y_state"] == -1).all()
    assert set(nu.loc[nu["bee"] == 1, "y_state"]) == {STATE_INDEX["queenright"], STATE_INDEX["queenless"]}


def test_store_audio_is_the_resampled_recording(store_dir):
    store = AudioStore(store_dir)
    first = store.window_table().iloc[0]
    wave = int16_to_float(store.batch(np.array([first["start"]])))[0]
    spec = np.abs(np.fft.rfft(wave))
    peak = np.fft.rfftfreq(len(wave), 1 / SAMPLE_RATE)[spec.argmax()]
    assert 200 < peak < 450 and np.abs(wave).max() > 0.1
