import numpy as np
import pytest
import torch

from beehive.augment import AugmentConfig, augment_wave, mask_spec, mixup
from beehive.evaluation import accuracy_by_confidence, bootstrap_f1, confusion, per_class, scores, soft_vote


def test_augment_with_p0_is_identity():
    w = torch.randn(4, 1000)
    assert torch.equal(augment_wave(w, AugmentConfig(p=0.0)), w)


def test_augment_keeps_shape_and_changes_signal():
    torch.manual_seed(0)
    w = torch.randn(8, 88200) * 0.1
    out = augment_wave(w, AugmentConfig(p=1.0))
    assert out.shape == w.shape and torch.isfinite(out).all()
    assert not torch.allclose(out, w)


def test_noise_only_hits_requested_snr():
    torch.manual_seed(0)
    w = torch.sin(torch.linspace(0, 2000, 88200)).repeat(64, 1)
    cfg = AugmentConfig(p=1.0, speed=(1.0, 1.0), shift_ms=(0.0, 0.0), gain_db=0.0, snr_db=(20.0, 20.0))
    out = augment_wave(w, cfg)
    snr = 10 * torch.log10(w.pow(2).mean(1) / (out - w).pow(2).mean(1))
    assert snr.mean().item() == pytest.approx(20.0, abs=0.5)


def test_masks_stay_within_report_limits():
    torch.manual_seed(0)
    db = torch.zeros(16, 128, 173)
    out = mask_spec(db, AugmentConfig(), fill=-80.0)
    masked_frames = (out == -80).all(dim=1).sum(dim=1)  # whole columns
    masked_bins = (out == -80).all(dim=2).sum(dim=1)  # whole rows
    assert (masked_frames >= 1).all() and (masked_frames <= 2 * int(173 * 0.10)).all()
    assert (masked_bins >= 1).all() and (masked_bins <= 2 * int(128 * 0.15)).all()


def test_mixup_keeps_label_mass():
    torch.manual_seed(0)
    x, y = torch.randn(6, 3, 4, 4), torch.eye(3)[torch.tensor([0, 1, 2, 0, 1, 2])]
    mx, my = mixup(x, y, 0.2)
    assert mx.shape == x.shape and torch.allclose(my.sum(1), torch.ones(6))
    assert mixup(x, y, 0.0)[0] is x


def test_scores_match_hand_computation():
    y = [0, 0, 1, 1, 2, 2]
    p = [0, 1, 1, 1, 2, 0]
    s = scores(y, p)
    assert s["accuracy"] == pytest.approx(4 / 6)
    # per-class F1: c0 p=1/2 r=1/2 -> .5 ; c1 p=2/3 r=1 -> .8 ; c2 p=1 r=1/2 -> 2/3
    assert s["f1"] == pytest.approx((0.5 + 0.8 + 2 / 3) / 3)
    assert [r["support"] for r in per_class(y, p)] == [2, 2, 2]
    assert confusion(y, p).tolist() == [[1, 1, 0], [0, 2, 0], [1, 0, 1]]


def test_soft_vote_is_the_mean_of_probabilities():
    a = np.array([[0.6, 0.3, 0.1], [0.2, 0.2, 0.6]])
    b = np.array([[0.2, 0.7, 0.1], [0.4, 0.4, 0.2]])
    assert np.allclose(soft_vote([a, b]), [[0.4, 0.5, 0.1], [0.3, 0.3, 0.4]])
    with pytest.raises(ValueError):
        soft_vote([a, b[:1]])
    with pytest.raises(ValueError):
        soft_vote([])


def test_bootstrap_interval_contains_point_estimate():
    rng = np.random.default_rng(0)
    y = rng.integers(0, 3, 500)
    p = np.where(rng.random(500) < 0.8, y, rng.integers(0, 3, 500))
    lo, hi = bootstrap_f1(y, p, n=300)
    assert lo < scores(y, p)["f1"] < hi


def test_accuracy_by_confidence_splits_windows():
    y = np.array([0, 1, 2, 0])
    proba = np.array([[0.9, 0.05, 0.05], [0.5, 0.3, 0.2], [0.1, 0.1, 0.8], [0.4, 0.35, 0.25]])
    row = accuracy_by_confidence(y, proba, thresholds=(0.7,))[0]
    assert row["share_above"] == 0.5 and row["accuracy_above"] == 1.0 and row["accuracy_below"] == 0.5
