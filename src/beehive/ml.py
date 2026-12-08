"""Classical models on window features, and the cross-validation loop shared by every experiment.

Every model is a scikit-learn pipeline: missing values -> standardise -> (PCA) -> classifier.
All preprocessing is fitted inside the training fold only.
"""

from __future__ import annotations

import os
import time

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, ClassifierMixin, clone
from sklearn.decomposition import PCA
from sklearn.impute import SimpleImputer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import StandardScaler

from .config import SEED
from .protocols import make_folds

N_JOBS = int(os.environ.get("BEEHIVE_JOBS", "-1"))  # threads per model; lower it when several runs share the machine
MODEL_NAMES = ("logreg", "svm_rbf", "random_forest", "xgboost", "lightgbm")
MODEL_VI = {
    "logreg": "Logistic Regression",
    "svm_rbf": "SVM (RBF)",
    "random_forest": "Random Forest",
    "xgboost": "XGBoost",
    "lightgbm": "LightGBM",
    "cnn": "CNN hợp nhất (EfficientNet-B0)",
    "ensemble": "Ghép LightGBM + CNN",
}


class Subsampled(ClassifierMixin, BaseEstimator):
    """Fit ``estimator`` on at most ``max_rows`` rows (class-stratified). Kernel SVMs do not
    scale to 50 000 windows; neighbouring windows are near-duplicates, so little is lost."""

    def __init__(self, estimator=None, max_rows: int = 8000, seed: int = SEED):
        self.estimator = estimator
        self.max_rows = max_rows
        self.seed = seed

    def fit(self, X, y):
        y = np.asarray(y)
        if len(y) > self.max_rows:
            rng = np.random.default_rng(self.seed)
            keep = []
            for c in np.unique(y):
                rows = np.flatnonzero(y == c)
                take = max(50, int(round(self.max_rows * len(rows) / len(y))))
                keep.append(rng.choice(rows, min(len(rows), take), replace=False))
            keep = np.sort(np.concatenate(keep))
            X, y = X[keep], y[keep]
        self.estimator_ = clone(self.estimator).fit(X, y)
        self.classes_ = self.estimator_.classes_
        return self

    def predict_proba(self, X):
        return self.estimator_.predict_proba(X)

    def predict(self, X):
        return self.classes_[self.predict_proba(X).argmax(axis=1)]


def make_classifier(name: str, params: dict | None = None, seed: int = SEED):
    params = dict(params or {})
    if name == "logreg":
        from sklearn.linear_model import LogisticRegression

        return LogisticRegression(**{"C": 0.1, "class_weight": "balanced", "max_iter": 2000, **params})
    if name == "svm_rbf":
        from sklearn.svm import SVC

        max_rows = params.pop("max_rows", 8000)
        svc = SVC(**{"C": 3.0, "gamma": "scale", "class_weight": "balanced", "probability": True, "random_state": seed, **params})
        return Subsampled(svc, max_rows=max_rows, seed=seed)
    if name == "random_forest":
        from sklearn.ensemble import RandomForestClassifier

        return RandomForestClassifier(
            **{"n_estimators": 400, "min_samples_leaf": 3, "max_features": "sqrt", "class_weight": "balanced_subsample",
               "n_jobs": N_JOBS, "random_state": seed, **params}
        )
    if name == "xgboost":
        from xgboost import XGBClassifier

        return XGBClassifier(
            **{"n_estimators": 400, "learning_rate": 0.05, "max_depth": 5, "subsample": 0.7, "colsample_bytree": 0.5,
               "min_child_weight": 5, "reg_lambda": 5.0, "tree_method": "hist", "n_jobs": N_JOBS, "random_state": seed, **params}
        )
    if name == "lightgbm":
        from lightgbm import LGBMClassifier

        return LGBMClassifier(
            **{"n_estimators": 400, "learning_rate": 0.05, "num_leaves": 15, "min_child_samples": 40, "subsample": 0.7,
               "subsample_freq": 1, "colsample_bytree": 0.5, "reg_lambda": 5.0, "class_weight": "balanced",
               "n_jobs": N_JOBS, "random_state": seed, "verbose": -1, **params}
        )
    if name == "blend":
        from sklearn.ensemble import VotingClassifier

        # ``params`` maps a member model to its own settings; the members vote with their probabilities
        return VotingClassifier([(member, make_classifier(member, own, seed)) for member, own in params.items()], voting="soft")
    raise KeyError(f"unknown model {name!r}; choose from {MODEL_NAMES}")


def make_pipeline(name: str, params: dict | None = None, pca: int | None = None, seed: int = SEED,
                  pca_columns: int | None = None) -> Pipeline:
    """``pca`` components are kept from the first ``pca_columns`` columns (an embedding block);
    columns after that (sensor features) pass through standardised. ``pca_columns=None``
    means every column goes through the PCA."""
    prep = [("impute", SimpleImputer(strategy="median", keep_empty_features=True)), ("scale", StandardScaler())]
    if pca and pca_columns is None:
        prep.append(("pca", PCA(n_components=pca, random_state=seed)))
    elif pca:
        from sklearn.compose import ColumnTransformer

        prep.append(("pca", ColumnTransformer(
            [("embedding", PCA(n_components=pca, random_state=seed), slice(0, pca_columns))], remainder="passthrough")))
    return Pipeline([*prep, ("clf", make_classifier(name, params, seed))])


def balanced_weights(y: np.ndarray) -> np.ndarray:
    y = np.asarray(y)
    classes, counts = np.unique(y, return_counts=True)
    w = {c: len(y) / (len(classes) * n) for c, n in zip(classes, counts)}
    return np.array([w[v] for v in y], dtype=np.float32)


def fit_model(pipe: Pipeline, X, y):
    """Fit, giving XGBoost (which has no class_weight) balanced sample weights."""
    if type(pipe.named_steps["clf"]).__name__ == "XGBClassifier":
        return pipe.fit(X, y, clf__sample_weight=balanced_weights(y))
    return pipe.fit(X, y)


def proba_full(pipe: Pipeline, X, n_classes: int) -> np.ndarray:
    """Probabilities in a fixed column layout even if a training fold lacked a class."""
    p = pipe.predict_proba(X)
    out = np.zeros((len(X), n_classes), dtype=np.float32)
    out[:, np.asarray(pipe.named_steps["clf"].classes_, dtype=int)] = p
    return out


def cross_validate(
    X: np.ndarray,
    y: np.ndarray,
    meta: pd.DataFrame,
    protocol: str,
    model: str,
    params: dict | None = None,
    pca: int | None = None,
    n_classes: int | None = None,
    seed: int = SEED,
    log=None,
    pca_columns: int | None = None,
    train_mask: np.ndarray | None = None,
) -> tuple[np.ndarray, np.ndarray]:
    """Out-of-fold probabilities (n, k) and the fold name of every row.

    ``train_mask`` marks the rows allowed in training (e.g. every other window of a clip, to
    halve the fitting time); every row is still predicted when its fold is held out."""
    y = np.asarray(y).astype(int)
    k = n_classes or int(y.max()) + 1
    proba = np.full((len(y), k), np.nan, dtype=np.float32)
    fold_of = np.empty(len(y), dtype=object)
    for name, tr, te in make_folds(meta, protocol, y, seed=seed):
        t0 = time.time()
        if train_mask is not None:
            tr = tr[train_mask[tr]]
        pipe = fit_model(make_pipeline(model, params, pca, seed, pca_columns), X[tr], y[tr])
        proba[te] = proba_full(pipe, X[te], k)
        fold_of[te] = name
        if log:
            log(f"    {protocol}/{name}: train {len(tr)} test {len(te)} {time.time() - t0:.0f}s")
    return proba, fold_of
