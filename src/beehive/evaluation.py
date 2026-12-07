"""Metrics (report Section IV-C: accuracy, macro precision / recall, macro F1)."""

from __future__ import annotations

import numpy as np
from sklearn.metrics import accuracy_score, confusion_matrix, precision_recall_fscore_support

from .config import CLASS_KEYS


def scores(y_true, y_pred) -> dict[str, float]:
    p, r, f, _ = precision_recall_fscore_support(
        y_true, y_pred, labels=list(range(len(CLASS_KEYS))), average="macro", zero_division=0
    )
    return {"accuracy": float(accuracy_score(y_true, y_pred)), "precision": float(p), "recall": float(r), "f1": float(f)}


def per_class(y_true, y_pred) -> list[dict]:
    p, r, f, s = precision_recall_fscore_support(
        y_true, y_pred, labels=list(range(len(CLASS_KEYS))), average=None, zero_division=0
    )
    return [
        {"class": k, "precision": float(p[i]), "recall": float(r[i]), "f1": float(f[i]), "support": int(s[i])}
        for i, k in enumerate(CLASS_KEYS)
    ]


def confusion(y_true, y_pred) -> np.ndarray:
    return confusion_matrix(y_true, y_pred, labels=list(range(len(CLASS_KEYS))))


def bootstrap_f1(y_true, y_pred, n: int = 1000, seed: int = 0) -> tuple[float, float]:
    """95 % percentile interval of the macro F1 over test-set resamples."""
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n):
        idx = rng.integers(0, len(y_true), len(y_true))
        vals.append(scores(y_true[idx], y_pred[idx])["f1"])
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return float(lo), float(hi)


def soft_vote(prob_list: list[np.ndarray]) -> np.ndarray:
    """Pipeline C: P_ens(c) = 1/N * sum_i P_i(c)  (report Section III-B-3)."""
    if not prob_list:
        raise ValueError("need at least one probability matrix")
    shapes = {p.shape for p in prob_list}
    if len(shapes) != 1:
        raise ValueError(f"probability matrices differ in shape: {shapes}")
    return np.mean(np.stack(prob_list), axis=0)


def accuracy_by_confidence(y_true, proba, thresholds=(0.5, 0.6, 0.7, 0.8, 0.9)) -> list[dict]:
    """How often the top class is right when its probability is at least / below a threshold."""
    y_true = np.asarray(y_true)
    top = proba.max(axis=1)
    pred = proba.argmax(axis=1)
    rows = []
    for t in thresholds:
        hi = top >= t
        rows.append(
            {
                "threshold": t,
                "share_above": float(hi.mean()),
                "accuracy_above": float((pred[hi] == y_true[hi]).mean()) if hi.any() else float("nan"),
                "accuracy_below": float((pred[~hi] == y_true[~hi]).mean()) if (~hi).any() else float("nan"),
            }
        )
    return rows
