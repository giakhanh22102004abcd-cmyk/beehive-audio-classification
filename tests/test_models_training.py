import json

import numpy as np
import pytest
import torch
from sklearn.linear_model import LogisticRegression
from sklearn.svm import SVC

from beehive.config import CLASS_KEYS
from beehive.features import int16_to_float
from beehive.hybrid import Candidate, embed_waves, final_pipeline, make_pipeline, search
from beehive.models import PIPELINE_A_MODELS, TrainSettings, create_cnn1d, create_extractor, create_image_model
from beehive.store import ClipStore
from beehive.training import train_model


def test_cnn1d_maps_mel_sequence_to_three_classes():
    out = create_cnn1d(3)(torch.randn(4, 128, 173))
    assert out.shape == (4, 3)


def test_unknown_model_name_is_rejected():
    with pytest.raises(KeyError):
        create_image_model("resnet9000", 3, pretrained=False)


def test_report_models_are_all_known():
    assert {"vit_base_patch16_224", "efficientnet_b3", "regnety_040", "densenet121"} <= set(PIPELINE_A_MODELS)


def test_extractor_is_frozen_and_gives_2048_features():
    m = create_extractor(pretrained=False)
    assert not any(p.requires_grad for p in m.parameters())
    with torch.no_grad():
        assert m(torch.randn(2, 3, 224, 224)).shape == (2, 2048)


def test_make_pipeline_caps_k_at_feature_count():
    pipe = make_pipeline(LogisticRegression(), 99999)
    assert pipe.named_steps["select"].k == 2048
    assert [n for n, _ in pipe.steps] == ["scale", "select", "clf"]


def test_search_picks_the_best_k_on_validation():
    rng = np.random.default_rng(0)
    x = rng.standard_normal((300, 2048)).astype(np.float32)
    y = rng.integers(0, 3, 300)
    x[:, :5] += y[:, None] * 2.0  # only five informative features
    cand = Candidate("logreg", LogisticRegression(max_iter=500), {"C": [0.1]})
    best = search(cand, x[:200], y[:200], x[200:], y[200:], k_grid=(5, 2048), log=lambda *_: None)
    assert best["k"] == 5 and best["val_f1"] > 0.9
    assert len(best["tried"]) == 2


def test_final_svm_pipeline_can_give_probabilities():
    pipe = final_pipeline(Candidate("svm_rbf", SVC()), {"k": 10, "params": {"C": 1.0}})
    assert pipe.named_steps["clf"].probability is True


def test_embed_waves_handles_empty_input(tiny_extractor):
    assert embed_waves(np.zeros((0, 88200), np.float32), tiny_extractor, "cpu").shape == (0, 2048)


def test_train_model_writes_checkpoint_history_and_test_predictions(processed_dir, tmp_path):
    store = ClipStore(processed_dir)
    res = train_model(
        "cnn1d",
        store,
        tmp_path,
        settings=TrainSettings(epochs=2, batch_size=8),
        device="cpu",
        max_batches=2,
        log=lambda *_: None,
    )
    for suffix in (".pt", "_history.csv", "_test.csv", "_result.json"):
        assert (tmp_path / f"cnn1d{suffix}").is_file()
    assert res["pipeline"] == "A" and 1 <= res["best_epoch"] <= 2
    pred = __import__("pandas").read_csv(tmp_path / "cnn1d_test.csv")
    assert list(pred.columns) == ["clip_id", "y"] + [f"p_{k}" for k in CLASS_KEYS]
    assert np.allclose(pred[[f"p_{k}" for k in CLASS_KEYS]].sum(1), 1.0, atol=1e-3)
    assert json.loads((tmp_path / "cnn1d_result.json").read_text())["model"] == "cnn1d"


def test_synthetic_classes_are_separable_by_features(processed_dir, tiny_extractor):
    """Sanity check of the whole Pipeline B path on the synthetic hum / silence clips."""
    store = ClipStore(processed_dir)
    x = embed_waves(int16_to_float(np.asarray(store.waves)), tiny_extractor, "cpu")
    tr, te = store.ids("train"), store.ids("test")
    pipe = make_pipeline(LogisticRegression(max_iter=2000), 256).fit(x[tr], store.y[tr])
    assert (pipe.predict(x[te]) == store.y[te]).mean() > 0.8
