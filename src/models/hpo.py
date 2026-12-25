# StartupIQ --- AI-powered startup success prediction with explainable intelligence.
# Copyright (C) 2026 Pawan Simha R
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

"""Hyperparameter optimisation.

Provides a single entry point that tunes one of the supported model families
to maximise cross-validated ROC-AUC. Optuna is used when available; otherwise
the implementation transparently falls back to ``RandomizedSearchCV`` (sklearn).
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn.model_selection import RandomizedSearchCV, StratifiedKFold

from src.constants import RANDOM_SEED
from src.logging_config import get_logger
from src.models.trainer import ModelTrainer

logger = get_logger(__name__)

# Search spaces expressed in a backend-agnostic way. Lists -> categorical,
# tuples -> uniform/int ranges passed to the optimiser.
SEARCH_SPACES: dict[str, dict[str, Any]] = {
    "logistic_regression": {"C": ("loguniform", 1e-3, 10.0)},
    "decision_tree": {"max_depth": ("int", 3, 20), "min_samples_split": ("int", 2, 20)},
    "random_forest": {
        "n_estimators": ("int", 100, 500),
        "max_depth": ("int", 5, 30),
        "min_samples_split": ("int", 2, 10),
        "min_samples_leaf": ("int", 1, 20),
        "max_features": (["sqrt", "log2"]),
        "class_weight": ["balanced", None],
    },
    "svm": {
        "C": ("loguniform", 0.1, 100.0),
        "gamma": ("loguniform", 1e-3, 1.0),
    },
    "xgboost": {
        "max_depth": ("int", 3, 10),
        "learning_rate": ("loguniform", 0.01, 0.3),
        "n_estimators": ("int", 100, 500),
        "subsample": ("uniform", 0.6, 1.0),
        "colsample_bytree": ("uniform", 0.6, 1.0),
        "min_child_weight": ("int", 1, 10),
        "gamma": ("uniform", 0, 5.0),
        "reg_lambda": ("uniform", 0, 5.0),
    },
    "lightgbm": {
        "max_depth": ("int", 4, 12),
        "learning_rate": ("loguniform", 0.01, 0.3),
        "n_estimators": ("int", 100, 500),
        "subsample": ("uniform", 0.6, 1.0),
        "colsample_bytree": ("uniform", 0.6, 1.0),
        "reg_lambda": ("uniform", 0, 5.0),
        "min_child_weight": ("int", 1, 10),
    },
    "catboost": {
        "depth": ("int", 3, 10),
        "learning_rate": ("loguniform", 0.01, 0.3),
        "iterations": ("int", 100, 500),
        "l2_leaf_reg": ("uniform", 1.0, 10.0),
    },
}


def _suggest(trial: Any, name: str, spec: Any) -> Any:
    """Translate a search-space spec into an Optuna suggestion."""
    if isinstance(spec, list):
        return trial.suggest_categorical(name, spec)
    kind, low, high = spec
    if kind == "int":
        return trial.suggest_int(name, int(low), int(high))
    if kind == "uniform":
        return trial.suggest_float(name, float(low), float(high))
    if kind == "loguniform":
        return trial.suggest_float(name, float(low), float(high), log=True)
    raise ValueError(f"Unknown spec kind {kind}")


def optimize_hyperparameters(model_name: str, X: pd.DataFrame, y: pd.Series,
                             n_trials: int = 40, cv: int = 5,
                             scoring: str = "roc_auc"
                             ) -> dict[str, Any]:
    """Tune ``model_name`` and return best params, score, and training time.

    Uses Optuna when available; otherwise falls back to ``RandomizedSearchCV`` (sklearn).
    The ``scoring`` parameter selects the optimization metric for cross-validation
    (``"roc_auc"`` or ``"accuracy"``).
    """
    import time

    space = SEARCH_SPACES.get(model_name)
    if space is None:
        logger.warning("No search space for %s; skipping HPO.", model_name)
        return {"best_params": {}, "best_score": float("nan"), "training_time": 0.0}

    skf = StratifiedKFold(n_splits=cv, shuffle=True, random_state=RANDOM_SEED)
    start = time.perf_counter()

    try:
        import optuna  # noqa: F401

        return _optimize_optuna(model_name, X, y, space, n_trials, skf)
    except ImportError:
        logger.info("Optuna unavailable; using RandomizedSearchCV for %s.", model_name)
        return _optimize_randomized(model_name, X, y, space, n_trials, skf, start, scoring)


def _optimize_optuna(model_name: str, X, y, space, n_trials, skf) -> dict[str, Any]:
    import optuna
    import time

    start = time.perf_counter()
    trainer = ModelTrainer(model_name=model_name)

    def objective(trial: Any) -> float:
        params = {name: _suggest(trial, name, spec) for name, spec in space.items()
                  if not (isinstance(spec, list) and len(spec) == 1)}
        # Handle single-element lists gracefully.
        for name, spec in space.items():
            if isinstance(spec, list) and len(spec) == 1:
                params[name] = spec[0]
        model = trainer.build_estimator(**params)
        from sklearn.model_selection import cross_val_score

        scores = cross_val_score(model, X, y, cv=skf, scoring="roc_auc", n_jobs=-1)
        return float(scores.mean())

    study = optuna.create_study(direction="maximize")
    study.optimize(objective, n_trials=n_trials, show_progress_bar=False)
    elapsed = time.perf_counter() - start
    logger.info("Optuna(%s): best ROC AUC=%.4f", model_name, study.best_value)
    return {
        "best_params": study.best_params,
        "best_score": float(study.best_value),
        "training_time": round(elapsed, 3),
    }


def _optimize_randomized(model_name: str, X, y, space, n_trials, skf, start, scoring: str = "roc_auc") -> dict[str, Any]:
    import time

    trainer = ModelTrainer(model_name=model_name)
    base = trainer.build_estimator()
    param_dist: dict[str, Any] = {}
    for name, spec in space.items():
        if isinstance(spec, list):
            param_dist[name] = spec
        elif spec[0] == "int":
            param_dist[name] = np.arange(int(spec[1]), int(spec[2]) + 1)
        elif spec[0] == "uniform":
            param_dist[name] = np.linspace(spec[1], spec[2], 10)
        elif spec[0] == "loguniform":
            param_dist[name] = np.logspace(np.log10(spec[1]), np.log10(spec[2]), 10)
    search = RandomizedSearchCV(
        base, param_distributions=param_dist, n_iter=min(n_trials, 30),
        scoring=scoring, cv=skf, n_jobs=-1, random_state=RANDOM_SEED,
    )
    search.fit(X, y)
    elapsed = time.perf_counter() - start
    logger.info("RandomizedSearchCV(%s): best %s=%.4f", model_name, scoring, search.best_score_)
    return {
        "best_params": search.best_params_,
        "best_score": float(search.best_score_),
        "training_time": round(elapsed, 3),
    }

