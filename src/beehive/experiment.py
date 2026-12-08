"""Shared plumbing of the experiment scripts: load the feature matrices, and score window
probabilities at the level a beekeeper sees (one answer per hourly recording)."""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import numpy as np
import pandas as pd

from .config import PROCESSED_DIR, STATE_INDEX, STATE_KEYS, WINDOW_SAMPLES
from .env import ALL, INSTANT, PRESSURE, ROLLING
from .evaluation import auroc, binary_scores, bootstrap_ci, group_mean, multiclass_scores
from .features import clip_columns
from .store import AudioStore

QR = STATE_INDEX["queenright"]
QL = STATE_INDEX["queenless"]
ENV_SETS = {"env": list(INSTANT), "env_rolling": list(ALL), "rolling": list(ROLLING), "pressure": list(PRESSURE)}


@dataclass
class Data:
    store: AudioStore
    table: pd.DataFrame  # one row per window, with recording metadata
    env: pd.DataFrame  # one row per window: environment columns
    root: Path

    def matrix(self, name: str) -> np.ndarray:
        """``acoustic`` / ``resnet50`` / ``cnn14`` window matrix (memory-mapped)."""
        file = "feat_acoustic.npy" if name == "acoustic" else f"emb_{name}.npy"
        return np.load(self.root / file, mmap_mode="r")

    def env_matrix(self, which: str) -> np.ndarray:
        return self.env[ENV_SETS[which]].to_numpy(np.float32)

    def features(self, spec: str, rows: np.ndarray) -> tuple[np.ndarray, int | None]:
        """Stack feature blocks named in ``spec`` (e.g. ``cnn14+env``) for ``rows``.
        Returns the matrix and the width of a leading embedding block (for PCA) or None."""
        blocks, emb_width = [], None
        for i, part in enumerate(spec.split("+")):
            if part in ENV_SETS:
                blocks.append(self.env_matrix(part)[rows])
            else:
                m = np.asarray(self.matrix(part)[rows], dtype=np.float32)
                if part != "acoustic":
                    if i != 0:
                        raise ValueError("an embedding must be the first block")
                    emb_width = m.shape[1]
                blocks.append(m)
        return np.hstack(blocks), emb_width


def load_data(root: Path = PROCESSED_DIR) -> Data:
    store = AudioStore(root)
    table = store.window_table()
    env = pd.read_csv(root / "environment.csv")
    env = table[["recording"]].merge(env, on="recording", how="left")
    # where a jittered training crop may start: anywhere inside the clip for SBCM, fixed for NU-Hive
    clips = store.clips.set_index("clip_id")
    off = table["clip_id"].map(clips["offset"]).to_numpy()
    n = table["clip_id"].map(clips["n_samples"]).to_numpy()
    sbcm = (table["dataset"] == "sbcm").to_numpy()
    table["lo"] = np.where(sbcm, off, table["start"])
    table["hi"] = np.where(sbcm, off + n - WINDOW_SAMPLES, table["start"])
    table["day"] = table["hive"].astype(str) + "_" + pd.to_datetime(table["time"]).dt.strftime("%Y-%m-%d")
    return Data(store=store, table=table, env=env, root=root)


BASELINE_HOURS = 12
UNITS = ("window", "clip")


def unit_table(data: Data, unit: str = "clip") -> pd.DataFrame:
    """The SBCM rows the classical models are fitted on: one per 5-second ``window`` or one
    per one-minute ``clip`` (six of them make an hourly recording)."""
    t = data.table[data.table["dataset"] == "sbcm"]
    if unit == "window":
        return t.reset_index(drop=True)
    if unit != "clip":
        raise KeyError(f"unknown unit {unit!r}; choose from {UNITS}")
    return t.drop_duplicates("clip_id").drop(columns=["window_id", "start", "start_s", "lo", "hi"]).reset_index(drop=True)


def _clip_stats(matrix: np.ndarray, rows: np.ndarray, clip: np.ndarray, spread: bool, block: int = 400) -> np.ndarray:
    """Mean (and spread) of the window rows of each clip, read a few hundred clips at a time."""
    cuts = np.concatenate([[0], np.flatnonzero(np.diff(clip)) + 1, [len(clip)]])
    out = []
    for i in range(0, len(cuts) - 1, block):
        lo, hi = cuts[i], cuts[min(i + block, len(cuts) - 1)]
        x = np.asarray(matrix[rows[lo:hi]], dtype=np.float64)
        starts = cuts[i:min(i + block, len(cuts) - 1)] - lo
        n = np.diff(np.concatenate([starts, [hi - lo]]))[:, None]
        mean = np.add.reduceat(x, starts, axis=0) / n
        if spread:
            sq = np.add.reduceat(x * x, starts, axis=0) / n
            mean = np.hstack([mean, np.sqrt(np.maximum(sq - mean**2, 0.0))])
        out.append(mean.astype(np.float32))
    return np.vstack(out)


def unit_features(data: Data, spec: str, unit: str = "clip") -> tuple[np.ndarray, int | None]:
    """Feature blocks named in ``spec`` (``acoustic``, ``cnn14+env`` ...) for the rows of
    :func:`unit_table`. A clip is described by the mean of its windows; for the hand-made
    features also by their spread between windows. Clip matrices are cached next to the store.
    Returns the matrix and the width of a leading embedding block (for PCA) or None."""
    rows = np.flatnonzero((data.table["dataset"] == "sbcm").to_numpy())
    clip = data.table["clip_id"].to_numpy()[rows]
    first = np.concatenate([[0], np.flatnonzero(np.diff(clip)) + 1])
    blocks, emb_width = [], None
    for i, part in enumerate(spec.split("+")):
        if part in ENV_SETS:
            m = data.env_matrix(part)[rows]
            blocks.append(m if unit == "window" else m[first])
            continue
        family = part if part in ("acoustic", "motion") else None
        source = "acoustic" if family else part
        if unit == "window":
            if family == "motion":
                raise ValueError("the motion family needs the spread between windows: use clips")
            m = np.asarray(data.matrix(source)[rows], dtype=np.float32)
        else:
            cache = data.root / f"clip_{source}.npy"
            if not cache.exists():
                np.save(cache, _clip_stats(data.matrix(source), rows, clip, spread=source == "acoustic"))
            m = np.load(cache)
            if family:
                m = m[:, clip_columns(family)]
        if not family:
            if i != 0:
                raise ValueError("an embedding must be the first block")
            emb_width = m.shape[1]
        blocks.append(m)
    return np.hstack(blocks), emb_width


def baseline_mask(rec: pd.DataFrame, hours: int = BASELINE_HOURS) -> np.ndarray:
    """The first ``hours`` recordings of each hive, taken from its opening run with the
    original queen: what a monitor hears right after it is fitted to a colony known to be in
    order. ``rec`` has one row per recording (hive, time, y_alarm). Hive S5 has two such hours."""
    base = np.zeros(len(rec), bool)
    pos = pd.Series(np.arange(len(rec)), index=rec.index)
    for _, g in rec.sort_values("time").groupby("hive"):
        opening = g["y_alarm"].to_numpy().cumsum() == 0
        base[pos[g.index[opening][:hours]].to_numpy()] = True
    return base


def logit(p) -> np.ndarray:
    p = np.clip(np.asarray(p, dtype=float), 1e-4, 1 - 1e-4)
    return np.log(p / (1 - p))


def relative_score(rec: pd.DataFrame, base: np.ndarray, column: str = "p_alarm") -> np.ndarray:
    """The alarm score of every recording minus the mean score of the same hive's baseline
    hours, on the logit scale. A model heard through another box and microphone reads every
    hour of a hive too high or too low by about the same amount; the hive's own first hours
    measure that amount. Hives without a baseline keep their raw score."""
    z = logit(rec[column].to_numpy())
    out = z.copy()
    hive = rec["hive"].to_numpy()
    for h in pd.unique(hive):
        m = hive == h
        if (m & base).any():
            out[m] = z[m] - z[m & base].mean()
    return out


SMOOTH_HOURS = 24.0  # one full day: the alarm score follows the daily cycle of the colony


def smooth_by_hive(rec: pd.DataFrame, values: np.ndarray, hours: float) -> np.ndarray:
    """Causal mean over the last ``hours`` hours, inside each hive. ``rec`` has a 0..n-1 index."""
    from .evaluation import smooth_causal

    out = np.empty(len(rec))
    for _, g in rec.groupby("hive"):
        out[g.index] = smooth_causal(g["time"].to_numpy(), values[g.index], hours)
    return out


def add_scores(rec: pd.DataFrame, base_hours: int = BASELINE_HOURS, hours: float = SMOOTH_HOURS) -> pd.DataFrame:
    """The three alarm scores of a monitor, per hourly recording: ``score_raw`` (logit of the
    alarm probability), ``score_own`` (minus the hive's own first hours) and ``score_smooth``
    (the own-mark score averaged over the last ``hours`` hours)."""
    rec = rec.sort_values(["hive", "time"]).reset_index(drop=True)
    rec["baseline"] = baseline_mask(rec, base_hours)
    rec["score_raw"] = logit(rec["p_alarm"])
    rec["score_own"] = relative_score(rec, rec["baseline"].to_numpy())
    rec["score_smooth"] = smooth_by_hive(rec, rec["score_own"].to_numpy(), hours)
    return rec


# Which hours a score is asked to tell apart. The label "queenright" covers two different
# periods of a hive: the original queen at the start (status 0) and, weeks later, the accepted
# new queen (status 3). A model can score well on "all" by telling early summer from late
# summer; "loss" and "recovery" ask the two questions separately.
CONTRASTS = {"all": ((0, 3), (1, 2)), "loss": ((0,), (1, 2)), "recovery": ((3,), (1, 2))}


def ranking(rec: pd.DataFrame, column: str, ci: bool = True, contrast: str = "all") -> dict:
    """AUROC of an alarm score over the hours after the baseline: one threshold for every
    hive (pooled), and the mean of the AUROC inside each hive. ``contrast`` keeps the hours
    of some statuses only: "loss" = original queen against no accepted queen, "recovery" =
    accepted new queen against no accepted queen."""
    from .evaluation import auroc, bootstrap_ci

    calm, alarm = CONTRASTS[contrast]
    t = rec[~rec["baseline"] & rec["status"].isin(calm + alarm)]

    def one(y, p) -> float:
        y = np.asarray(y)
        return auroc(y, np.asarray(p)) if 0 < y.sum() < len(y) else float("nan")

    inside = [one(g["y_alarm"], g[column]) for _, g in t.groupby("hive")]
    known = [v for v in inside if np.isfinite(v)]
    out = {"auroc": one(t["y_alarm"], t[column]), "auroc_within_hive": float(np.mean(known)) if known else float("nan"),
           "auroc_worst_hive": float(np.min(known)) if known else float("nan"), "n": len(t), "n_alarm": int(t["y_alarm"].sum()), "hives": len(known)}
    if ci and np.isfinite(out["auroc"]):
        out["ci_low"], out["ci_high"] = bootstrap_ci(one, t["day"].to_numpy(), t["y_alarm"].to_numpy(), t[column].to_numpy(), n=1000)
    return out


def balanced_ranking(rec: pd.DataFrame, column: str) -> float:
    """The mean of the pooled "loss" and "recovery" AUROC (whichever exist): high only for a
    score that separates the troubled hours from both kinds of queenright hours."""
    values = [ranking(rec, column, ci=False, contrast=c)["auroc"] for c in ("loss", "recovery")]
    values = [v for v in values if np.isfinite(v)]
    return float(np.mean(values)) if values else float("nan")


def center_by_group(X: np.ndarray, groups: np.ndarray, scale: bool = True) -> np.ndarray:
    """Standardise every column inside each group (a hive) with that group's own mean and
    spread, labels never used. It removes what is constant for a hive - its microphone,
    its box, where the sensor sits - and keeps how the hive departs from its own usual
    sound. A monitor can do this once it has listened to a hive for some days."""
    X = np.array(X, dtype=np.float32, copy=True)
    groups = np.asarray(groups)
    for g in pd.unique(groups):
        m = groups == g
        mu = np.nanmean(X[m], axis=0)
        X[m] -= mu
        if scale:
            sd = np.nanstd(X[m], axis=0)
            X[m] /= np.where(sd > 1e-6, sd, 1.0)
    return X


def center_causal(X: np.ndarray, groups: np.ndarray, times: np.ndarray, recordings: np.ndarray, min_recordings: int = 12) -> np.ndarray:
    """As :func:`center_by_group`, but each recording is standardised with the statistics of
    the same hive's *earlier* recordings only (plus itself): what a monitor has at that hour.
    Rows before ``min_recordings`` recordings exist use the first ``min_recordings``."""
    X = np.asarray(X, dtype=np.float32)
    out = np.empty_like(X)
    groups, recordings = np.asarray(groups), np.asarray(recordings)
    t = pd.to_datetime(pd.Series(times)).to_numpy()
    for g in pd.unique(groups):
        rows = np.flatnonzero(groups == g)
        rec_codes, rec_names = pd.factorize(recordings[rows])
        first_time = pd.Series(t[rows]).groupby(rec_codes).min().to_numpy()
        order = np.argsort(first_time, kind="stable")
        rank = np.empty(len(order), int)
        rank[order] = np.arange(len(order))
        r = rank[rec_codes]  # chronological index of each row's recording
        Xg = X[rows].astype(np.float64)
        n_rec = len(order)
        cnt = np.bincount(r, minlength=n_rec).astype(float)
        s1 = np.zeros((n_rec, X.shape[1]))
        s2 = np.zeros((n_rec, X.shape[1]))
        np.add.at(s1, r, np.nan_to_num(Xg))
        np.add.at(s2, r, np.nan_to_num(Xg) ** 2)
        c, c1, c2 = np.cumsum(cnt), np.cumsum(s1, axis=0), np.cumsum(s2, axis=0)
        use = np.maximum(np.arange(n_rec), min(min_recordings, n_rec) - 1)
        mu = c1[use] / c[use, None]
        sd = np.sqrt(np.maximum(c2[use] / c[use, None] - mu**2, 0.0))
        sd = np.where(sd > 1e-6, sd, 1.0)
        out[rows] = ((Xg - mu[r]) / sd[r]).astype(np.float32)
    return out


def per_recording(table: pd.DataFrame, proba: np.ndarray) -> pd.DataFrame:
    """Average the window probabilities of each recording; one row per recording."""
    names, mean = group_mean(proba, table["recording"].to_numpy())
    first = table.drop_duplicates("recording").set_index("recording").loc[names]
    out = pd.DataFrame({"recording": names, "hive": first["hive"].to_numpy(), "cohort": first["cohort"].to_numpy(),
                        "device": first["device"].to_numpy(), "day": first["day"].to_numpy(), "time": first["time"].to_numpy(),
                        "status": first["status"].to_numpy().astype(int), "y_state": first["y_state_rec"].to_numpy().astype(int)})
    for i, k in enumerate(STATE_KEYS):
        out[f"p_{k}"] = mean[:, i]
    out["p_alarm"] = 1.0 - out["p_queenright"]
    out["y_alarm"] = (out["y_state"] != QR).astype(int)
    out["y_queenless"] = (out["y_state"] == QL).astype(int)
    return out


def score_recordings(rec: pd.DataFrame, ci: bool = False, n_boot: int = 500) -> dict:
    """Headline numbers per hourly recording. ``alarm`` = the hive needs opening
    (queenless or rejecting a new queen); ``queenless`` = queen absent."""
    p3 = rec[[f"p_{k}" for k in STATE_KEYS]].to_numpy()
    alarm = binary_scores(rec["y_alarm"], rec["p_alarm"])
    ql = binary_scores(rec["y_queenless"], rec["p_queenless"])
    multi = multiclass_scores(rec["y_state"], p3)
    out = {
        "n_recordings": len(rec),
        "alarm_auroc": alarm["auroc"], "alarm_balanced_accuracy": alarm["balanced_accuracy"],
        "alarm_sensitivity": alarm["sensitivity"], "alarm_specificity": alarm["specificity"],
        "queenless_auroc": ql["auroc"], "queenless_ap": ql["ap"],
        "state_accuracy": multi["accuracy"], "state_balanced_accuracy": multi["balanced_accuracy"], "state_f1_macro": multi["f1_macro"],
    }
    # ranking inside each hive (mean over hives): what a per-hive alarm threshold can use
    inside = [auroc(g["y_alarm"].to_numpy(), g["p_alarm"].to_numpy()) for _, g in rec.groupby("hive")]
    out["alarm_auroc_within_hive"] = float(np.nanmean(inside)) if len(inside) else float("nan")
    out["alarm_auroc_worst_hive"] = float(np.nanmin(inside)) if len(inside) else float("nan")
    if ci:
        lo, hi = bootstrap_ci(auroc, rec["day"].to_numpy(), rec["y_alarm"].to_numpy(), rec["p_alarm"].to_numpy(), n=n_boot)
        out["alarm_auroc_ci_low"], out["alarm_auroc_ci_high"] = lo, hi
    return out


def score_by_fold(rec: pd.DataFrame, fold_col: str = "hive") -> pd.DataFrame:
    rows = []
    for name, g in rec.groupby(fold_col):
        rows.append({fold_col: name, **score_recordings(g)})
    return pd.DataFrame(rows)
