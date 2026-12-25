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

"""Model-evaluation visualisations.

Generates all figures required by the evaluation and explainability phases and
persists them under ``reports/model_evaluation/figures/`` (and ``reports/shap/``
for SHAP plots). Each function returns the written path.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")  # headless backend; must precede pyplot import
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402
from sklearn.calibration import calibration_curve  # noqa: E402
from sklearn.inspection import partial_dependence  # noqa: E402
from sklearn.metrics import PrecisionRecallDisplay, RocCurveDisplay  # noqa: E402
from sklearn.model_selection import learning_curve  # noqa: E402

from src.logging_config import get_logger
from src.paths import REPORTS_MODEL_EVAL_FIGURES_DIR, REPORTS_SHAP_DIR
from src.visualization import plots

logger = get_logger(__name__)


def plot_confusion_matrix(cm_dict: dict[str, Any], name: str = "confusion_matrix",
                          title: str = "Confusion Matrix") -> Path:
    """Plot a confusion matrix from a :func:`confusion_matrix_dict` result."""
    matrix = np.array(cm_dict["matrix"])
    fig, ax = plt.subplots(figsize=(5, 4))
    sns.heatmap(matrix, annot=True, fmt="d", cmap="Blues", cbar=False,
                xticklabels=["Pred 0", "Pred 1"], yticklabels=["True 0", "True 1"], ax=ax)
    ax.set_title(title)
    return plots.save_figure(fig, name, REPORTS_MODEL_EVAL_FIGURES_DIR)


def plot_roc_curve(y_true, y_proba, name: str = "roc_curve", ax=None) -> Path:
    """Plot the receiver-operating-characteristic curve."""
    fig, ax = plt.subplots(figsize=(6, 5)) if ax is None else (ax.figure, ax)
    RocCurveDisplay.from_predictions(y_true, y_proba, ax=ax)
    ax.set_title("ROC Curve")
    return plots.save_figure(fig, name, REPORTS_MODEL_EVAL_FIGURES_DIR)


def plot_pr_curve(y_true, y_proba, name: str = "pr_curve") -> Path:
    """Plot the precision-recall curve."""
    fig, ax = plt.subplots(figsize=(6, 5))
    PrecisionRecallDisplay.from_predictions(y_true, y_proba, ax=ax)
    ax.set_title("Precision-Recall Curve")
    return plots.save_figure(fig, name, REPORTS_MODEL_EVAL_FIGURES_DIR)


def plot_feature_importance(importance: dict[str, float], name: str = "feature_importance") -> Path:
    """Plot global feature importance (model or SHAP based)."""
    return plots.plot_feature_importance(importance, name)


def plot_learning_curve(model, X, y, name: str = "learning_curve",
                        cv: int = 5) -> Path:
    """Plot train/validation learning curves for ``model``."""
    from sklearn.model_selection import ShuffleSplit

    cv_strategy = ShuffleSplit(n_splits=10, test_size=0.2, random_state=42)
    train_sizes, train_scores, val_scores = learning_curve(
        model, X, y, cv=cv_strategy, train_sizes=np.linspace(0.1, 1.0, 10),
        scoring="roc_auc", n_jobs=-1,
    )
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.plot(train_sizes, train_scores.mean(1), "o-", label="Train")
    ax.plot(train_sizes, val_scores.mean(1), "o-", label="Validation")
    ax.fill_between(train_sizes, train_scores.mean(1) - train_scores.std(1),
                    train_scores.mean(1) + train_scores.std(1), alpha=0.1)
    ax.fill_between(train_sizes, val_scores.mean(1) - val_scores.std(1),
                    val_scores.mean(1) + val_scores.std(1), alpha=0.1)
    ax.set_xlabel("Training size")
    ax.set_ylabel("ROC AUC")
    ax.set_title("Learning Curve")
    ax.legend()
    return plots.save_figure(fig, name, REPORTS_MODEL_EVAL_FIGURES_DIR)


def plot_calibration_curve(y_true, y_proba, name: str = "calibration_curve",
                           n_bins: int = 10) -> Path:
    """Plot the calibration (reliability) curve."""
    frac_pos, mean_pred = calibration_curve(y_true, y_proba, n_bins=n_bins, strategy="uniform")
    fig, ax = plt.subplots(figsize=(6, 5))
    ax.plot(mean_pred, frac_pos, "s-", label="Model")
    ax.plot([0, 1], [0, 1], "k:", label="Perfectly calibrated")
    ax.set_xlabel("Mean predicted probability")
    ax.set_ylabel("Fraction of positives")
    ax.set_title("Calibration Curve")
    ax.legend()
    return plots.save_figure(fig, name, REPORTS_MODEL_EVAL_FIGURES_DIR)


def plot_model_comparison(comparison: pd.DataFrame, metric: str = "roc_auc",
                          name: str = "model_comparison") -> Path:
    """Bar chart comparing a metric across models."""
    df = comparison.sort_values(metric, ascending=False)
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.barplot(x=df["model_name"], y=df[metric], ax=ax, palette="viridis", legend=False)
    ax.set_title(f"Model Comparison — {metric}")
    ax.set_ylabel(metric)
    plt.xticks(rotation=30, ha="right")
    return plots.save_figure(fig, name, REPORTS_MODEL_EVAL_FIGURES_DIR)


def plot_cv_results(cv_summary: dict[str, dict[str, dict[str, float]]],
                    metric: str = "roc_auc", name: str = "cv_results") -> Path:
    """Plot cross-validation mean ± std for a metric across models."""
    models = list(cv_summary.keys())
    means = [cv_summary[m][metric]["mean"] for m in models]
    stds = [cv_summary[m][metric]["std"] for m in models]
    order = np.argsort(means)[::-1]
    models = [models[i] for i in order]
    means = [means[i] for i in order]
    stds = [stds[i] for i in order]
    fig, ax = plt.subplots(figsize=(8, 5))
    ax.barh(models, means, xerr=stds, color="#4C72B0")
    ax.invert_yaxis()
    ax.set_xlabel(metric)
    ax.set_title(f"Cross-Validation — {metric}")
    return plots.save_figure(fig, name, REPORTS_MODEL_EVAL_FIGURES_DIR)


def plot_probability_distribution(y_true, y_proba, name: str = "probability_distribution") -> Path:
    """Plot the predicted-probability distribution split by true class."""
    y_true = np.asarray(y_true)
    y_proba = np.asarray(y_proba)
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.kdeplot(y_proba[y_true == 0], fill=True, label="Failure (0)", ax=ax)
    sns.kdeplot(y_proba[y_true == 1], fill=True, label="Success (1)", ax=ax)
    ax.set_xlabel("Predicted success probability")
    ax.set_title("Probability Distribution")
    ax.legend()
    return plots.save_figure(fig, name, REPORTS_MODEL_EVAL_FIGURES_DIR)


def plot_partial_dependence(model, X, features, name: str = "partial_dependence") -> Path:
    """Plot partial-dependence plots for the given features."""
    pd_results = partial_dependence(model, X, features, kind="average", grid_resolution=20)
    n = len(features)
    fig, axes = plt.subplots(1, n, figsize=(5 * n, 4), squeeze=False)
    for i, feat in enumerate(features):
        ax = axes[0][i]
        ax.plot(pd_results["grid_values"][i], pd_results["average"][i])
        ax.set_xlabel(str(feat))
        ax.set_title(f"PDP: {feat}")
    fig.tight_layout()
    return plots.save_figure(fig, name, REPORTS_MODEL_EVAL_FIGURES_DIR)


def plot_shap_summary(shap_values_df: pd.DataFrame, X: pd.DataFrame,
                      name: str = "shap_summary") -> Path:
    """Beeswarm-style SHAP summary plot (feature value vs SHAP value colored by feature value)."""
    fig, ax = plt.subplots(figsize=(8, max(4, shap_values_df.shape[1] * 0.35)))
    # Beeswarm: for each feature, plot SHAP value vs feature value (jittered)
    features = shap_values_df.columns.tolist()
    for i, feat in enumerate(features):
        vals = X[feat].values
        shaps = shap_values_df[feat].values
        # Normalize feature values for color
        vmin, vmax = np.nanpercentile(vals, 5), np.nanpercentile(vals, 95)
        norm = plt.Normalize(vmin, vmax)
        colors = plt.cm.RdBu_r(norm(vals))
        y = np.full_like(shaps, i) + np.random.uniform(-0.3, 0.3, len(shaps))
        ax.scatter(shaps, y, c=colors, s=10, alpha=0.6, edgecolors='none')
    ax.set_yticks(range(len(features)))
    ax.set_yticklabels(features)
    ax.axvline(0, color='k', linestyle='--', linewidth=0.5)
    ax.set_xlabel("SHAP value (impact on model output)")
    ax.set_title("SHAP Summary (Beeswarm)")
    return plots.save_figure(fig, name, REPORTS_SHAP_DIR)


def plot_shap_waterfall(explanation_values: np.ndarray, expected_value: float,
                        feature_names: list[str], feature_values: np.ndarray,
                        name: str = "shap_waterfall") -> Path:
    """Waterfall plot for a single prediction's SHAP values."""
    fig, ax = plt.subplots(figsize=(8, max(4, len(feature_names) * 0.35)))
    # Sort by absolute SHAP value
    order = np.argsort(np.abs(explanation_values))[::-1]
    pos = np.arange(len(order))
    colors = ['#D62728' if v > 0 else '#1F77B4' for v in explanation_values[order]]
    ax.barh(pos, explanation_values[order], color=colors, edgecolor='k')
    ax.set_yticks(pos)
    ax.set_yticklabels([f"{feature_names[i]} = {feature_values[i]:.2f}" for i in order])
    ax.axvline(expected_value, color='k', linestyle='--', label=f'Base value ({expected_value:.3f})')
    ax.set_xlabel("SHAP value")
    ax.set_title("SHAP Waterfall")
    ax.legend()
    return plots.save_figure(fig, name, REPORTS_SHAP_DIR)


def plot_shap_dependence(shap_values_df: pd.DataFrame, X: pd.DataFrame, feature: str,
                         name: str = "shap_dependence") -> Path:
    """Dependence plot for a single feature's SHAP values (feature value vs SHAP value)."""
    fig, ax = plt.subplots(figsize=(7, 5))
    ax.scatter(X[feature], shap_values_df[feature], alpha=0.4, s=10, c="#4C72B0")
    ax.set_xlabel(f"Feature value: {feature}")
    ax.set_ylabel(f"SHAP value for {feature}")
    ax.set_title(f"SHAP Dependence: {feature}")
    return plots.save_figure(fig, name, REPORTS_SHAP_DIR)
