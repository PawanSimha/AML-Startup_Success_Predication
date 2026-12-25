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

"""Model training orchestration.

Implements estimator construction and training for the six supported model
families. Each estimator respects the configured random seed. Training returns
a :class:`TrainingResult` containing the fitted model, its test/hold-out
metrics, and the feature names used.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any, Optional

import numpy as np
import pandas as pd

from src.constants import RANDOM_SEED, SUPPORTED_MODELS
from src.evaluation.metrics import compute_classification_metrics
from src.logging_config import get_logger

logger = get_logger(__name__)


@dataclass
class TrainingResult:
    """Container for a trained estimator and its recorded metrics."""

    model: Any
    model_name: str
    metrics: dict[str, float] = field(default_factory=dict)
    feature_names: list[str] = field(default_factory=list)
    training_time: float = 0.0


class ModelTrainer:
    """Builds, trains, and evaluates a model family selected by name."""

    def __init__(self, model_name: str = "xgboost",
                 random_seed: int = RANDOM_SEED) -> None:
        if model_name not in SUPPORTED_MODELS:
            raise ValueError(f"Unsupported model '{model_name}'. Choose from {SUPPORTED_MODELS}")
        self.model_name = model_name
        self.random_seed = random_seed

    # ------------------------------------------------------------------ #
    def build_estimator(self, **overrides: Any) -> Any:
        """Instantiate the underlying sklearn-compatible estimator with defaults."""
        logger.info("Building estimator for model family '%s'.", self.model_name)
        seed = self.random_seed
        if self.model_name == "logistic_regression":
            from sklearn.linear_model import LogisticRegression

            params = dict(max_iter=2000, C=1.0, random_state=seed, class_weight="balanced")
            return LogisticRegression(**{**params, **overrides})
        if self.model_name == "decision_tree":
            from sklearn.tree import DecisionTreeClassifier

            params = dict(max_depth=None, min_samples_split=2, random_state=seed,
                          class_weight="balanced")
            return DecisionTreeClassifier(**{**params, **overrides})
        if self.model_name == "random_forest":
            from sklearn.ensemble import RandomForestClassifier

            params = dict(n_estimators=300, max_depth=None, min_samples_split=2,
                          n_jobs=-1, random_state=seed, class_weight="balanced")
            return RandomForestClassifier(**{**params, **overrides})
        if self.model_name == "xgboost":
            from xgboost import XGBClassifier

            params = dict(n_estimators=300, max_depth=6, learning_rate=0.1,
                          subsample=1.0, colsample_bytree=1.0,
                          eval_metric="logloss",
                          random_state=seed, n_jobs=-1)
            return XGBClassifier(**{**params, **overrides})
        if self.model_name == "lightgbm":
            from lightgbm import LGBMClassifier

            params = dict(n_estimators=300, max_depth=-1, learning_rate=0.1,
                          subsample=1.0, colsample_bytree=1.0,
                          random_state=seed, n_jobs=-1, class_weight="balanced",
                          verbose=-1)
            return LGBMClassifier(**{**params, **overrides})
        if self.model_name == "svm":
            from sklearn.svm import SVC

            params = dict(kernel="rbf", C=1.0, gamma="scale",
                          probability=True, class_weight="balanced",
                          random_state=seed)
            return SVC(**{**params, **overrides})
        if self.model_name == "catboost":
            from catboost import CatBoostClassifier

            params = dict(iterations=300, depth=6, learning_rate=0.1,
                          random_state=seed, verbose=0, auto_class_weights="Balanced")
            return CatBoostClassifier(**{**params, **overrides})
        raise ValueError(f"Unsupported model '{self.model_name}'.")

    # ------------------------------------------------------------------ #
    def fit(self, X_train: pd.DataFrame | np.ndarray,
            y_train: pd.Series | np.ndarray,
            X_eval: Optional[pd.DataFrame | np.ndarray] = None,
            y_eval: Optional[pd.Series | np.ndarray] = None,
            feature_names: Optional[list[str]] = None,
            **overrides: Any) -> TrainingResult:
        """Train the estimator and return a :class:`TrainingResult`.

        Metrics are computed on ``X_eval``/``y_eval`` when supplied, otherwise on
        the training set. Any ``**overrides`` are forwarded to
        :meth:`build_estimator` (e.g. tuned hyperparameters).
        """
        import time

        model = self.build_estimator(**overrides)
        feature_names = feature_names or (
            list(X_train.columns) if hasattr(X_train, "columns") else None
        )
        logger.info("Training '%s' on %d samples.", self.model_name, len(X_train))
        start = time.perf_counter()
        model.fit(X_train, y_train)
        elapsed = time.perf_counter() - start

        X_score = X_eval if X_eval is not None else X_train
        y_score = y_eval if y_eval is not None else y_train
        y_pred = model.predict(X_score)
        y_proba = model.predict_proba(X_score)[:, 1]
        metrics = compute_classification_metrics(np.asarray(y_score), np.asarray(y_pred), y_proba)
        logger.info("'%s' done in %.2fs | ROC AUC=%.4f F1=%.4f",
                    self.model_name, elapsed, metrics.get("roc_auc", 0.0), metrics.get("f1", 0.0))
        return TrainingResult(
            model=model, model_name=self.model_name,
            metrics=metrics, feature_names=feature_names or [], training_time=elapsed,
        )

