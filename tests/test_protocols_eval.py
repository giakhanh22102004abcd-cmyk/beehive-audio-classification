import numpy as np
import pandas as pd
import pytest

from beehive.evaluation import (
    alarm_replay,
    binary_scores,
    bootstrap_ci,
    auroc,
    calibration_table,
    group_mean,
    multiclass_scores,
    smooth_causal,
    threshold_for_specificity,
)
from beehive.protocols import PROTOCOLS, make_folds


@pytest.fixture(scope="module")
def meta():
    """4 hives in 2 cohorts, 6 days x 4 hourly recordings x 2 clips x 3 windows each."""
    rows = []
    clip = 0
    for hive, cohort in (("S1", "B"), ("S3", "A"), ("S4", "B"), ("S5", "A")):
        for day in range(6):
            for hour in range(4):
                rec = f"{hive}_{day}_{hour}"
                for _ in range(2):
                    for _w in range(3):
                        rows.append({"clip_id": clip, "recording": rec, "hive": hive, "cohort": cohort,
                                     "time": pd.Timestamp("2022-06-01") + pd.Timedelta(days=day, hours=hour), "y": day % 3})
                    clip += 1
    return pd.DataFrame(rows)


@pytest.mark.parametrize("protocol", PROTOCOLS)
def test_every_window_is_tested_exactly_once_and_never_trained_on_in_its_fold(meta, protocol):
    folds = make_folds(meta, protocol, meta["y"].to_numpy())
    tested = np.concatenate([te for _, _, te in folds])
    assert sorted(tested) == list(range(len(meta)))
    for _, tr, te in folds:
        assert not set(tr) & set(te)


@pytest.mark.parametrize("protocol, unit", [("random", "clip_id"), ("recording", "recording"), ("hive", "hive"), ("cohort", "cohort")])
def test_the_unit_of_each_protocol_never_straddles_train_and_test(meta, protocol, unit):
    for _, tr, te in make_folds(meta, protocol, meta["y"].to_numpy()):
        assert not set(meta[unit].iloc[tr]) & set(meta[unit].iloc[te])


def test_day_protocol_keeps_a_hive_day_together_and_hive_protocol_names_the_held_out_hive(meta):
    day = meta["hive"] + meta["time"].dt.strftime("%Y-%m-%d")
    for _, tr, te in make_folds(meta, "day", meta["y"].to_numpy()):
        assert not set(day.iloc[tr]) & set(day.iloc[te])
    assert [n for n, _, _ in make_folds(meta, "hive", meta["y"].to_numpy())] == ["S1", "S3", "S4", "S5"]
    assert [n for n, _, _ in make_folds(meta, "cohort", meta["y"].to_numpy())] == ["A", "B"]
    with pytest.raises(KeyError):
        make_folds(meta, "nope", meta["y"].to_numpy())


def test_group_mean_and_scores():
    names, mean = group_mean(np.array([[1.0, 0.0], [0.0, 1.0], [0.2, 0.8]]), np.array(["b", "a", "a"]))
    assert list(names) == ["a", "b"] and np.allclose(mean, [[0.1, 0.9], [1.0, 0.0]])
    s = binary_scores([0, 0, 1, 1], [0.1, 0.6, 0.7, 0.9])
    assert s["auroc"] == 1.0 and s["sensitivity"] == 1.0 and s["specificity"] == 0.5 and s["balanced_accuracy"] == 0.75
    assert np.isnan(binary_scores([1, 1], [0.2, 0.9])["auroc"])
    m = multiclass_scores([0, 1, 2, 2], np.eye(3)[[0, 1, 2, 0]])
    assert m["accuracy"] == 0.75 and m["balanced_accuracy"] == pytest.approx((1 + 1 + 0.5) / 3)


def test_bootstrap_interval_resamples_groups_and_brackets_the_estimate():
    rng = np.random.default_rng(0)
    y = np.repeat(rng.integers(0, 2, 60), 5)
    p = np.clip(y * 0.3 + rng.normal(0.4, 0.2, len(y)), 0, 1)
    groups = np.repeat(np.arange(60), 5)
    lo, hi = bootstrap_ci(auroc, groups, y, p, n=200)
    assert lo < auroc(y, p) < hi and hi - lo < 0.3
    by_row = bootstrap_ci(auroc, np.arange(len(y)), y, p, n=200)
    assert (hi - lo) > (by_row[1] - by_row[0])  # ignoring the grouping looks falsely precise


def test_calibration_and_threshold():
    table, ece = calibration_table([0, 0, 1, 1], [0.05, 0.05, 0.95, 0.95], bins=10)
    assert ece == pytest.approx(0.05) and table["n"].sum() == 4
    assert threshold_for_specificity([0, 0, 0, 0, 1], [0.1, 0.2, 0.3, 0.4, 0.9], 0.75) == pytest.approx(0.325)


def test_alarm_replay_smooths_over_past_hours_only():
    t = pd.date_range("2022-06-01", periods=12, freq="h").to_numpy()
    p = np.array([0.1] * 6 + [0.9] * 6)
    s = smooth_causal(t, p, hours=2)
    assert s[5] == pytest.approx(0.1) and s[6] == pytest.approx((0.1 + 0.1 + 0.9) / 3) and s[8] == pytest.approx(0.9)
    y = np.array([0] * 6 + [1] * 6)
    r = alarm_replay(t, y, p, threshold=0.5, hours=2)
    assert r["false_alarm_share"] == 0.0 and r["delay_hours"] == 1.0 and r["caught_share"] == pytest.approx(5 / 6)
    never = alarm_replay(t, y, np.full(12, 0.1), threshold=0.5, hours=2)
    assert np.isnan(never["delay_hours"]) and never["caught_share"] == 0.0


def test_strict_contrasts_do_not_reward_a_score_that_only_tells_the_season():
    from beehive.experiment import CONTRASTS, add_scores, ranking

    # two hives, hourly: 30 h original queen (status 0), 20 h without (1), 20 h new queen refused (2), 40 h accepted (3)
    status = np.repeat([0, 1, 2, 3], [30, 20, 20, 40])
    rows = []
    for hive in ("A", "B"):
        time = pd.date_range("2022-06-01", periods=len(status), freq="h")
        rows.append(pd.DataFrame({"hive": hive, "time": time, "day": [f"{hive}{t.date()}" for t in time], "status": status,
                                  "y_alarm": np.isin(status, [1, 2]).astype(int)}))
    rec = pd.concat(rows, ignore_index=True)
    assert CONTRASTS["loss"] == ((0,), (1, 2)) and CONTRASTS["recovery"] == ((3,), (1, 2))

    # a score that is high from the day the queen is lost and stays high: it knows "early or late", nothing about the queen
    # (ranked on the hourly own-mark score: exact ties do not survive the running mean of the daily score)
    season = add_scores(rec.assign(p_alarm=np.where(rec["status"] == 0, 0.2, 0.8)), base_hours=12)
    assert ranking(season, "score_own", ci=False, contrast="loss")["auroc"] == pytest.approx(1.0)
    assert ranking(season, "score_own", ci=False, contrast="recovery")["auroc"] == pytest.approx(0.5)
    assert ranking(season, "score_own", ci=False, contrast="all")["auroc"] == pytest.approx((18 + 0.5 * 40) / 58)

    # a score that follows the trouble itself wins both questions
    true = add_scores(rec.assign(p_alarm=np.where(rec["y_alarm"] == 1, 0.8, 0.2)), base_hours=12)
    for contrast in CONTRASTS:
        r = ranking(true, "score_own", ci=False, contrast=contrast)
        assert r["auroc"] == pytest.approx(1.0) and r["auroc_within_hive"] == pytest.approx(1.0) and r["hives"] == 2
    # the first 12 hours of each hive are its mark and are never scored; the daily mean lags the change by design
    assert true["baseline"].sum() == 24 and ranking(true, "score_own", ci=False, contrast="loss")["n"] == 2 * (18 + 40)
    assert true.loc[true["status"] == 1, "score_smooth"].iloc[0] < true.loc[true["status"] == 1, "score_own"].iloc[0]


def test_the_surest_hours_that_are_wrong_come_right_after_a_new_queen(monkeypatch):
    """Question 41 of docs/phan_bien.md says whose hours they are; this works them out again from the published scores."""
    import csv
    from importlib import import_module
    from pathlib import Path

    root = Path(__file__).resolve().parents[1]
    monkeypatch.syspath_prepend(str(root / "scripts"))
    from beehive.experiment import add_scores

    rec = add_scores(pd.read_csv(root / "reports" / "predictions" / "final_hive.csv", parse_dates=["time"]))
    p, _ = import_module("05_analysis").nested_probability(rec, "score_smooth")
    rec = rec.assign(p=p)[~rec["baseline"].to_numpy()]
    table, _ = calibration_table(rec["y_alarm"].to_numpy(), rec["p"].to_numpy())
    with (root / "reports" / "tables" / "final_calibration.csv").open(encoding="utf-8", newline="") as f:
        assert [int(r["n"]) for r in csv.DictReader(f)] == table["n"].tolist()
    wrong = rec[(rec["p"] >= 0.9) & (rec["y_alarm"] == 0)]
    s4 = wrong[wrong["hive"] == "S4"]
    accepted = rec.loc[(rec["hive"] == "S4") & (rec["status"] == 3), "time"].min()
    assert (len(wrong), len(s4)) == (57, 56) and s4["time"].between(accepted, accepted + pd.Timedelta(days=4)).all()
    told = (root / "docs" / "phan_bien.md").read_text(encoding="utf-8")
    assert "Ở hàng cuối có 57 giờ sai thì 56 giờ là của tổ S4, trong bốn ngày đầu sau khi đàn đã nhận chúa mới." in told
