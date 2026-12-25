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

"""Model evaluation utilities.

Implements the full metric suite used to compare candidate models: accuracy,
precision, recall, F1, ROC-AUC, PR-AUC, balanced accuracy, Matthews correlation
coefficient, log loss, confusion matrix, classification report, and stratified
cross-validation. All functions are framework-agnostic (accept numpy arrays or
pandas structures).
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
from sklearn import metrics as skm
from sklearn.model_selection import StratifiedKFold, cross_val_score

from src.logging_config import get_logger

logger = get_logger(__name__)

PRIMARY_METRICS: tuple[str, ...] = ("roc_auc", "f1", "accuracy", "precision", "recall")


def compute_classification_metrics(
    y_true: np.ndarray,
    y_pred: np.ndarray,
    y_proba: np.ndarray | None = None,
) -> dict[str, float]:
    """Compute a standard set of binary-classification metrics.

    Args:
        y_true: Ground-truth labels (0/1).
        y_pred: Predicted labels (0/1).
        y_proba: Predicted probabilities for the positive class (optional).

    Returns:
        Flat dictionary of scalar metrics (rounded) suitable for logging.
    """
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    result: dict[str, float] = {
        "accuracy": float(skm.accuracy_score(y_true, y_pred)),
        "precision": float(skm.precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(skm.recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(skm.f1_score(y_true, y_pred, zero_division=0)),
        "balanced_accuracy": float(skm.balanced_accuracy_score(y_true, y_pred)),
        "mcc": float(skm.matthews_corrcoef(y_true, y_pred)),
    }
    if y_proba is not None:
        y_proba = np.asarray(y_proba)
        result["roc_auc"] = float(skm.roc_auc_score(y_true, y_proba))
        result["pr_auc"] = float(skm.average_precision_score(y_true, y_proba))
        result["log_loss"] = float(skm.log_loss(y_true, y_proba))
    return {k: round(v, 6) for k, v in result.items()}


def confusion_matrix_dict(y_true: np.ndarray, y_pred: np.ndarray) -> dict[str, Any]:
    """Return a labelled confusion-matrix dictionary."""
    y_true = np.asarray(y_true)
    y_pred = np.asarray(y_pred)
    cm = skm.confusion_matrix(y_true, y_pred, labels=[0, 1])
    return {
        "labels": [0, 1],
        "matrix": cm.tolist(),
        "tn": int(cm[0, 0]),
        "fp": int(cm[0, 1]),
        "fn": int(cm[1, 0]),
        "tp": int(cm[1, 1]),
    }


def generate_classification_report(y_true: np.ndarray, y_pred: np.ndarray) -> str:
    """Return a scikit-learn style classification report string."""
    return skm.classification_report(y_true, y_pred, digits=4, zero_division=0)


def cross_validate(
    model: Any,
    X: pd.DataFrame,
    y: pd.Series,
    cv: int = 5,
    scoring: tuple[str, ...] = ("roc_auc", "f1"),
) -> dict[str, dict[str, float]]:
    """Run stratified k-fold cross-validation and summarise metrics.

    Args:
        model: Unfitted (or already-fitted) sklearn-compatible estimator.
        X: Feature matrix.
        y: Target series.
        cv: Number of folds.
        scoring: Metrics to evaluate.

    Returns:
        Nested dict ``{metric: {mean, std}}``.
    """
    logger.info("Cross-validating model with %d folds on %d samples.", cv, len(X))
    skf = StratifiedKFold(n_splits=cv, shuffle=True, random_state=42)
    summary: dict[str, dict[str, float]] = {}
    for metric in scoring:
        scores = cross_val_score(model, X, y, cv=skf, scoring=metric, n_jobs=-1)
        summary[metric] = {
            "mean": round(float(scores.mean()), 6),
            "std": round(float(scores.std()), 6),
        }
    return summary
