import numpy as np
import pandas as pd
import pytest

from beehive.config import CLASS_INDEX, CLIP_SAMPLES
from beehive.dataset import (
    Interval,
    find_recordings,
    group_split,
    parse_lab,
    parse_name,
    stratified_split,
    to_int16,
    window_labels,
)
from beehive.store import ClipStore


def test_parse_name_reads_hive_date_and_queen():
    info = parse_name("Hive1_31_05_2018_NO_QueenBee_H1_audio___15_40_00")
    assert (info.hive, info.date, info.time, info.queen) == ("1", "2018-05-31", "15:40:00", False)
    assert info.session == "H1_2018-05-31"
    assert parse_name("Hive3_20_07_2017_QueenBee_H3_audio___06_30_00").queen is True


@pytest.mark.parametrize("bad", ["CF003 - Active - Day - (214)", "Hive1_QueenBee", ""])
def test_parse_name_rejects_other_files(bad):
    with pytest.raises(ValueError):
        parse_name(bad)


def test_parse_lab_skips_header_dots_and_unknown_labels():
    text = "name\n0\t78.45\tbee\n78.46 78.95 nobee\n80 81 swarm\n90 89 bee\n.\n"
    assert parse_lab(text) == [Interval(0.0, 78.45, "bee"), Interval(78.46, 78.95, "nobee")]


def test_window_labels_keeps_only_windows_inside_one_interval():
    ivs = [Interval(0, 5, "bee"), Interval(5, 9, "nobee"), Interval(9, 12, "bee")]
    got = window_labels(ivs, duration=12.0, queen=True)
    # windows: [0,2) [2,4) bee; [4,6) crosses -> dropped; [6,8) nobee; [8,10) crosses; [10,12) bee
    assert got == [(0.0, "bee"), (2.0, "bee"), (6.0, "nobee"), (10.0, "bee")]


def test_window_labels_maps_bee_sound_of_queenless_hive_to_noqueen():
    got = window_labels([Interval(0, 4, "bee"), Interval(4, 6, "nobee")], 6.0, queen=False)
    assert [k for _, k in got] == ["noqueen", "noqueen", "nobee"]


def test_window_labels_drops_partial_last_window():
    assert window_labels([Interval(0, 5, "bee")], 5.0, queen=True) == [(0.0, "bee"), (2.0, "bee")]


def test_find_recordings_skips_lab_without_audio(raw_dir):
    pairs = find_recordings(raw_dir)
    assert len(pairs) == 6
    assert all(w.suffix == ".wav" and l.suffix == ".lab" for w, l in pairs)


def test_build_clips_resamples_to_44k_mono_and_labels(processed_dir):
    store = ClipStore(processed_dir)
    assert store.waves.shape[1] == CLIP_SAMPLES and store.waves.dtype == np.int16
    df = store.index
    assert set(df["label"]) == {"bee", "noqueen", "nobee"}
    assert (df["y"] == df["label"].map(CLASS_INDEX)).all()
    assert df.loc[df.recording.str.contains("NO_Queen"), "label"].isin(["noqueen", "nobee"]).all()
    assert df.loc[~df.recording.str.contains("NO_Queen"), "label"].isin(["bee", "nobee"]).all()
    rec = pd.read_csv(processed_dir / "recordings.csv")
    assert rec["source_sr"].eq(16000).all() and rec["source_channels"].eq(2).all()
    assert rec["duration_s"].round().eq(20).all()


def test_stratified_split_is_disjoint_complete_and_keeps_class_shares():
    y = np.array([0] * 400 + [1] * 350 + [2] * 250)
    split = stratified_split(y)
    assert set(split) == {"train", "val", "test"}
    counts = pd.Series(split).value_counts()
    assert counts["train"] == 700 and counts["val"] == 150 and counts["test"] == 150
    for part in ("train", "val", "test"):
        share = np.bincount(y[split == part], minlength=3) / (split == part).sum()
        assert np.allclose(share, [0.40, 0.35, 0.25], atol=0.01)


def test_stratified_split_is_reproducible():
    y = np.arange(300) % 3
    assert (stratified_split(y) == stratified_split(y)).all()


def test_group_split_never_puts_a_recording_in_two_parts():
    groups = np.repeat([f"r{i}" for i in range(20)], 30)
    y = np.repeat(np.arange(20) % 2, 30)
    split = group_split(groups, y)
    per_group = pd.DataFrame({"g": groups, "s": split}).groupby("g")["s"].nunique()
    assert per_group.max() == 1
    assert set(split) == {"train", "val", "test"}


def test_to_int16_clips_instead_of_wrapping():
    assert to_int16(np.array([1.5, -1.5, 0.0])).tolist() == [32767, -32768, 0]


def test_store_rejects_mismatched_files(processed_dir, tmp_path):
    import shutil

    shutil.copy(processed_dir / "clips.csv", tmp_path / "clips.csv")
    np.save(tmp_path / "clips_int16.npy", np.zeros((1, CLIP_SAMPLES), np.int16))
    with pytest.raises(ValueError):
        ClipStore(tmp_path)


def test_store_batch_returns_rows_in_requested_order(processed_dir):
    store = ClipStore(processed_dir)
    idx = np.array([5, 1, 3])
    assert np.array_equal(store.batch(idx), np.asarray(store.waves)[idx])
