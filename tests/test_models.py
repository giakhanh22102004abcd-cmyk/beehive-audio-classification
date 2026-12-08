import numpy as np
import pytest

from beehive.config import STATE_KEYS
from beehive.deep import DeepSettings, EnvScaler, balanced_probabilities, build_network, predict_network, predict_waves, train_network
from beehive.env import INSTANT, environment_table
from beehive.experiment import load_data, per_recording, score_recordings
from beehive.features import Acoustic, acoustic_features
from beehive.audio import int16_to_float
from beehive.ml import MODEL_NAMES, Subsampled, cross_validate, make_pipeline, proba_full, fit_model


@pytest.fixture(scope="module")
def data(store_dir):
    """The synthetic store with acoustic features and the environment table, as 02_features writes them."""
    from beehive.store import AudioStore

    store = AudioStore(store_dir)
    table = store.window_table()
    waves = int16_to_float(store.batch(table["start"].to_numpy()))
    np.save(store_dir / "feat_acoustic.npy", acoustic_features(waves, Acoustic("cpu")))
    environment_table(store.recordings).to_csv(store_dir / "environment.csv", index=False)
    return load_data(store_dir)


def test_loaded_table_lines_up_with_features_and_environment(data):
    assert len(data.table) == len(data.env) == len(data.matrix("acoustic"))
    sbcm = data.table["dataset"] == "sbcm"
    assert data.env.loc[sbcm, "hive_temp"].notna().all() and data.env.loc[~sbcm, "hive_temp"].isna().all()
    assert (data.table["lo"] <= data.table["start"]).all() and (data.table["start"] <= data.table["hi"]).all()
    x, width = data.features("acoustic+env", np.arange(5))
    assert x.shape == (5, 322 + len(INSTANT)) and width is None


@pytest.mark.parametrize("model", MODEL_NAMES)
def test_each_model_learns_the_three_states_of_a_hive_it_never_heard(data, model):
    rows = np.flatnonzero((data.table["dataset"] == "sbcm").to_numpy())
    table = data.table.iloc[rows].reset_index(drop=True)
    x, _ = data.features("acoustic", rows)
    params = {"n_estimators": 40} if model in ("random_forest", "extra_trees", "xgboost", "lightgbm") else None
    if model == "lightgbm":
        params["min_child_samples"] = 5
    if model == "extra_trees":
        params["min_samples_leaf"] = 2
    proba, fold = cross_validate(x, table["y_state"].to_numpy(), table, "hive", model, params=params, n_classes=3)
    assert np.isfinite(proba).all() and np.allclose(proba.sum(axis=1), 1.0, atol=1e-4)
    assert set(fold) == {"S1", "S3", "S4", "S5"}
    rec = per_recording(table, proba)
    scores = score_recordings(rec)
    assert len(rec) == 32 and scores["alarm_auroc"] > 0.95 and scores["state_balanced_accuracy"] > 0.9


def test_missing_class_in_training_keeps_the_column_layout_and_pca_block_leaves_sensors_alone():
    rng = np.random.default_rng(0)
    x = rng.normal(size=(120, 30)).astype(np.float32)
    x[:, -1] = np.nan  # an all-missing sensor column must not break the pipeline
    y = np.repeat([0, 2], 60)
    x[y == 2, :5] += 3
    pipe = fit_model(make_pipeline("logreg", pca=8, pca_columns=20), x, y)
    p = proba_full(pipe, x, 3)
    assert p.shape == (120, 3) and (p[:, 1] == 0).all() and (p.argmax(1) == y).mean() > 0.95
    assert pipe.named_steps["pca"].transform(np.zeros((1, 30))).shape == (1, 8 + 10)


def test_subsampled_caps_training_rows_but_keeps_every_class():
    from sklearn.linear_model import LogisticRegression

    rng = np.random.default_rng(0)
    y = np.array([0] * 900 + [1] * 90 + [2] * 10)
    x = rng.normal(size=(1000, 4)) + y[:, None]
    seen = {}

    class Spy(LogisticRegression):
        def fit(self, X, y):
            seen["n"], seen["classes"] = len(y), set(y)
            return super().fit(X, y)

    Subsampled(Spy(max_iter=500), max_rows=200).fit(x, y)
    assert seen["classes"] == {0, 1, 2} and 200 <= seen["n"] <= 300


def test_train_mask_limits_fitting_but_every_row_is_still_predicted(data):
    rows = np.flatnonzero((data.table["dataset"] == "sbcm").to_numpy())
    table = data.table.iloc[rows].reset_index(drop=True)
    x, _ = data.features("acoustic", rows)
    mask = (table.groupby("clip_id").cumcount().to_numpy() % 2) == 0
    proba, _ = cross_validate(x, table["y_state"].to_numpy(), table, "cohort", "logreg", n_classes=3, train_mask=mask)
    assert np.isfinite(proba).all()


def test_env_scaler_masks_missing_values_and_round_trips():
    vals = np.array([[30.0, 50.0], [34.0, np.nan], [38.0, 70.0]], np.float32)
    sc = EnvScaler(("a", "b")).fit(vals)
    z, mask = sc.transform(vals)
    assert mask.tolist() == [[1, 1], [1, 0], [1, 1]] and z[1, 1] == 0.0 and z[:, 0].mean() == pytest.approx(0.0, abs=1e-6)
    again = EnvScaler.from_state(sc.state())
    assert np.allclose(again.transform(vals)[0], z)
    blank = EnvScaler(("a", "b")).fit(np.full((3, 2), np.nan, np.float32))
    assert np.isfinite(blank.transform(vals)[0]).all()


def test_balanced_probabilities_give_every_stratum_the_same_total():
    strata = np.array(["a"] * 90 + ["b"] * 10)
    p = balanced_probabilities(strata)
    assert p[:90].sum() == pytest.approx(0.5) and p[90:].sum() == pytest.approx(0.5)


def test_network_runs_with_and_without_sensors():
    import torch

    net = build_network(len(INSTANT), pretrained=False).eval()
    db = torch.zeros(2, 64, 251) - 40
    with torch.inference_mode():
        s1, b1 = net(db)
        s2, _ = net(db, torch.ones(2, len(INSTANT)), torch.ones(2, len(INSTANT)))
    assert s1.shape == (2, len(STATE_KEYS)) and b1.shape == (2,) and not torch.allclose(s1, s2)
    audio_only = build_network(0, pretrained=False).eval()
    with torch.inference_mode():
        assert audio_only(db)[0].shape == (2, 3)


def test_training_loop_and_prediction_on_the_store(data):
    settings = DeepSettings(epochs=1, steps_per_epoch=3, batch_size=8, warmup_steps=1)
    rows = np.arange(len(data.table))
    env = data.env[list(INSTANT)].to_numpy(np.float32)
    net, scaler, history = train_network(data.store.audio, data.table, env, rows, settings, device="cpu", pretrained=False,
                                         log=lambda *_: None, row_weight=np.where(data.table["dataset"] == "sbcm", 1.0, 0.5))
    assert len(history) == 1 and np.isfinite(history[0]["loss"])
    starts = data.table["start"].to_numpy()[:6]
    p, bee = predict_network(net, scaler, data.store.audio, starts, env[:6], "cpu")
    p0, _ = predict_network(net, scaler, data.store.audio, starts, env[:6], "cpu", use_env=False)
    assert p.shape == (6, 3) and bee.shape == (6,) and np.allclose(p.sum(1), 1, atol=1e-4) and not np.allclose(p, p0)
    waves = int16_to_float(data.store.batch(starts))
    pw, _ = predict_waves(net, scaler, waves, env[0], "cpu")
    assert np.allclose(pw[0], p[0], atol=1e-3)
    assert predict_waves(net, scaler, waves[:0], None, "cpu")[0].shape == (0, 3)


def test_blend_votes_with_the_probabilities_of_its_members():
    rng = np.random.default_rng(5)
    X = rng.normal(size=(240, 6)).astype(np.float32)
    y = (X[:, 0] > 0).astype(int) + (X[:, 1] > 0.8).astype(int)
    members = {"logreg": {"C": 0.01}, "random_forest": {"min_samples_leaf": 5, "n_estimators": 40}}
    blend = fit_model(make_pipeline("blend", members), X[:200], y[:200])
    alone = [fit_model(make_pipeline(m, p), X[:200], y[:200]).predict_proba(X[200:]) for m, p in members.items()]
    np.testing.assert_allclose(blend.predict_proba(X[200:]), np.mean(alone, axis=0), atol=1e-6)
    assert proba_full(blend, X[200:], 3).shape == (40, 3)


def test_alarm_only_learns_problem_or_not_and_keeps_the_state_columns():
    rng = np.random.default_rng(7)
    X = rng.normal(size=(300, 5)).astype(np.float32)
    y = np.where(X[:, 0] > 0.3, 1, np.where(X[:, 1] > 1.0, 2, 0))  # queenright 0, queenless 1, rejecting 2
    pipe = fit_model(make_pipeline("logreg", {"C": 1.0, "_target": "alarm"}), X[:250], y[:250])
    p = proba_full(pipe, X[250:], 3)
    assert p.shape == (50, 3) and np.allclose(p.sum(axis=1), 1.0) and np.all(p[:, 2] == 0)
    problem = (y[250:] != 0).astype(int)
    assert p[problem == 1, 1].mean() > p[problem == 0, 1].mean() + 0.3


def test_hive_balance_needs_the_hives_and_changes_the_fit():
    rng = np.random.default_rng(9)
    X = rng.normal(size=(400, 4)).astype(np.float32)
    hive = np.array(["A"] * 360 + ["B"] * 40)
    y = np.where(hive == "A", (X[:, 0] > 0).astype(int), (X[:, 1] > 0).astype(int))  # the two hives disagree on the cue
    balanced = make_pipeline("logreg", {"C": 1.0, "_balance": "hive"})
    with pytest.raises(ValueError):
        fit_model(balanced, X, y)
    plain = fit_model(make_pipeline("logreg", {"C": 1.0}), X, y)
    balanced = fit_model(make_pipeline("logreg", {"C": 1.0, "_balance": "hive"}), X, y, hive)
    w_plain, w_bal = plain.named_steps["clf"].coef_[0], balanced.named_steps["clf"].coef_[0]
    assert abs(w_bal[1]) / abs(w_bal[0]) > 2 * abs(w_plain[1]) / abs(w_plain[0])  # hive B's cue counts for more
