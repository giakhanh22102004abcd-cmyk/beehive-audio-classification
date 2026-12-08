"""Metrics, grouped bootstrap intervals, calibration and the hour-by-hour alarm replay."""

from __future__ import annotations

import numpy as np
import pandas as pd
from sklearn.metrics import (
    accuracy_score,
    average_precision_score,
    balanced_accuracy_score,
    confusion_matrix,
    f1_score,
    roc_auc_score,
)


def group_mean(values: np.ndarray, groups: np.ndarray) -> tuple[np.ndarray, np.ndarray]:
    """Mean of ``values`` (n,) or (n, k) per group; returns (group names, means)."""
    codes, names = pd.factorize(np.asarray(groups), sort=True)
    values = np.asarray(values, dtype=float)
    flat = values.reshape(len(values), -1)
    sums = np.zeros((len(names), flat.shape[1]))
    np.add.at(sums, codes, flat)
    counts = np.bincount(codes, minlength=len(names))[:, None]
    out = sums / counts
    return np.asarray(names), out.reshape((len(names),) + values.shape[1:])


def binary_scores(y_true, p, threshold: float = 0.5) -> dict[str, float]:
    """Scores of an alarm probability ``p`` against 0 / 1 truth."""
    y_true = np.asarray(y_true).astype(int)
    p = np.asarray(p, dtype=float)
    pred = (p >= threshold).astype(int)
    both = len(np.unique(y_true)) == 2
    tn, fp, fn, tp = confusion_matrix(y_true, pred, labels=[0, 1]).ravel()
    return {
        "auroc": float(roc_auc_score(y_true, p)) if both else float("nan"),
        "ap": float(average_precision_score(y_true, p)) if both else float("nan"),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, pred)) if both else float("nan"),
        "accuracy": float(accuracy_score(y_true, pred)),
        "f1_macro": float(f1_score(y_true, pred, average="macro", zero_division=0)),
        "sensitivity": float(tp / (tp + fn)) if tp + fn else float("nan"),
        "specificity": float(tn / (tn + fp)) if tn + fp else float("nan"),
        "n": int(len(y_true)),
        "n_pos": int(y_true.sum()),
    }


def multiclass_scores(y_true, proba) -> dict[str, float]:
    y_true = np.asarray(y_true).astype(int)
    proba = np.asarray(proba, dtype=float)
    k = proba.shape[1]
    pred = proba.argmax(axis=1)
    present = np.unique(y_true)
    out = {
        "accuracy": float(accuracy_score(y_true, pred)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, pred)),
        "f1_macro": float(f1_score(y_true, pred, labels=list(range(k)), average="macro", zero_division=0)),
        "n": int(len(y_true)),
    }
    aucs = [roc_auc_score((y_true == c).astype(int), proba[:, c]) for c in present if 0 < (y_true == c).sum() < len(y_true)]
    out["auroc_macro"] = float(np.mean(aucs)) if aucs else float("nan")
    return out


def bootstrap_ci(metric, groups, *arrays, n: int = 1000, seed: int = 0) -> tuple[float, float]:
    """95 % percentile interval, resampling whole groups (recordings or days) with replacement:
    windows of one recording are not independent observations."""
    groups = np.asarray(groups)
    names, inv = np.unique(groups, return_inverse=True)
    members = [np.flatnonzero(inv == i) for i in range(len(names))]
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n):
        pick = rng.integers(0, len(names), len(names))
        idx = np.concatenate([members[i] for i in pick])
        v = metric(*[a[idx] for a in arrays])
        if np.isfinite(v):
            vals.append(v)
    if not vals:
        return float("nan"), float("nan")
    lo, hi = np.percentile(vals, [2.5, 97.5])
    return float(lo), float(hi)


def auroc(y, p) -> float:
    y = np.asarray(y)
    return float(roc_auc_score(y, p)) if len(np.unique(y)) == 2 else float("nan")


def calibration_table(y_true, p, bins: int = 10) -> tuple[pd.DataFrame, float]:
    """Reliability table of a binary probability and its expected calibration error."""
    y_true = np.asarray(y_true).astype(float)
    p = np.asarray(p, dtype=float)
    edges = np.linspace(0, 1, bins + 1)
    which = np.clip(np.digitize(p, edges[1:-1]), 0, bins - 1)
    rows, ece = [], 0.0
    for b in range(bins):
        m = which == b
        if not m.any():
            continue
        conf, freq = float(p[m].mean()), float(y_true[m].mean())
        ece += m.mean() * abs(conf - freq)
        rows.append({"bin_low": edges[b], "bin_high": edges[b + 1], "n": int(m.sum()), "mean_p": conf, "observed": freq})
    return pd.DataFrame(rows), float(ece)


def threshold_for_specificity(y_true, p, specificity: float = 0.95) -> float:
    """Smallest threshold whose false-alarm rate on the given data is at most 1 - specificity."""
    neg = np.sort(np.asarray(p)[np.asarray(y_true) == 0])
    if len(neg) == 0:
        return 0.5
    return float(np.quantile(neg, specificity))


def smooth_causal(times: np.ndarray, p: np.ndarray, hours: float) -> np.ndarray:
    """Mean of the alarm probability over the previous ``hours`` (current reading included)."""
    t = np.asarray(times).astype("datetime64[s]").astype(np.int64)
    order = np.argsort(t)
    out = np.empty(len(p), dtype=float)
    lo = 0
    csum = np.concatenate([[0.0], np.cumsum(np.asarray(p, float)[order])])
    ts = t[order]
    for i in range(len(ts)):
        while ts[i] - ts[lo] > hours * 3600:
            lo += 1
        out[order[i]] = (csum[i + 1] - csum[lo]) / (i + 1 - lo)
    return out


def alarm_replay(times, y_alarm, p, threshold: float, hours: float = 6.0) -> dict:
    """Replay one hive hour by hour: smooth the probability over ``hours``, raise the alarm
    when it crosses ``threshold``. Reports the delay from the first true alarm hour to the
    first alarm, and the share of healthy hours spent in alarm."""
    times = np.asarray(times).astype("datetime64[s]")
    order = np.argsort(times)
    times, y, p = times[order], np.asarray(y_alarm)[order].astype(int), np.asarray(p, float)[order]
    s = smooth_causal(times, p, hours)
    on = s >= threshold
    out = {"hours_total": int(len(y)), "healthy_hours": int((y == 0).sum()), "alarm_hours": int((y == 1).sum()),
           "false_alarm_share": float(on[y == 0].mean()) if (y == 0).any() else float("nan"),
           "caught_share": float(on[y == 1].mean()) if (y == 1).any() else float("nan"),
           "delay_hours": float("nan")}
    if (y == 1).any():
        first = np.flatnonzero(y == 1)[0]
        hit = np.flatnonzero(on & (np.arange(len(y)) >= first) & (y == 1))
        if len(hit):
            out["delay_hours"] = float((times[hit[0]] - times[first]) / np.timedelta64(1, "h"))
    return out
