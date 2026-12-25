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

"""Visualisation helpers for ML data diagnostics and explainability.

Centralises matplotlib/plotly figure creation and persistence. All figures are
saved as PNG into the reports/figures directory (or a caller-supplied path).
"""

from __future__ import annotations

from pathlib import Path

from src.logging_config import get_logger
from src.paths import REPORTS_FIGURES_DIR

import matplotlib

matplotlib.use("Agg")  # headless backend, required for scripts/CI (must precede pyplot)
import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402  (must follow matplotlib.use)
import pandas as pd  # noqa: E402
import seaborn as sns  # noqa: E402

logger = get_logger(__name__)

# Consistent style across all figures.
sns.set_theme(style="whitegrid")
_PALETTE = "viridis"


def save_figure(fig: "plt.Figure", name: str, out_dir: Path = REPORTS_FIGURES_DIR) -> Path:
    """Persist a matplotlib figure to ``<out_dir>/<name>.png``."""
    out_dir = Path(out_dir)
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{name}.png"
    fig.savefig(path, dpi=120, bbox_inches="tight")
    plt.close(fig)
    logger.info("Saved figure '%s' -> %s", name, path)
    return path


def plot_missing_values(df: pd.DataFrame, name: str = "missing_values") -> Path:
    """Render a missingno-style missing-value matrix (seaborn heatmap of mask)."""
    import missingno as msno  # local import keeps heavy dep optional

    logger.info("Plotting missing-value matrix for %d columns.", df.shape[1])
    fig = msno.matrix(df, figsize=(10, 5)).get_figure()
    return save_figure(fig, name)


def plot_distribution(series: pd.Series, name: str,
                      log_scale: bool = False, kde: bool = True) -> Path:
    """Plot the distribution of a numeric series."""
    data = series.dropna()
    # KDE is expensive on large series; disable automatically above a threshold.
    use_kde = kde and len(data) <= 5000
    fig, ax = plt.subplots(figsize=(8, 5))
    sns.histplot(data, ax=ax, kde=use_kde, color="#4C72B0", bins=50)
    if log_scale and (data > 0).any():
        ax.set_xscale("log")
    ax.set_title(f"Distribution of {series.name}")
    return save_figure(fig, name)


def plot_correlation_matrix(df: pd.DataFrame, name: str = "correlation_matrix",
                            method: str = "pearson") -> Path:
    """Plot a correlation heatmap for numeric columns."""
    numeric = df.select_dtypes(include=[np.number])
    if numeric.shape[1] < 2:
        logger.warning("Not enough numeric columns for correlation matrix.")
        return Path("")
    corr = numeric.corr(method=method)
    fig, ax = plt.subplots(figsize=(10, 8))
    sns.heatmap(corr, annot=True, fmt=".2f", cmap="coolwarm", ax=ax, vmin=-1, vmax=1)
    ax.set_title(f"Correlation Matrix ({method})")
    return save_figure(fig, name)


def plot_target_distribution(series: pd.Series, name: str = "target_distribution") -> Path:
    """Plot the class distribution of the target column."""
    counts = series.value_counts().sort_index()
    labels = counts.index.astype(str)
    fig, ax = plt.subplots(figsize=(7, 5))
    sns.barplot(x=labels, y=counts.values, ax=ax, hue=labels, palette=_PALETTE, legend=False)
    for i, v in enumerate(counts.values):
        ax.text(i, v, f"{v:,}", ha="center", va="bottom")
    ax.set_title("Target Distribution")
    ax.set_ylabel("Count")
    return save_figure(fig, name)


def plot_categorical_counts(series: pd.Series, name: str,
                            top_n: int = 20) -> Path:
    """Plot the top-``top_n`` category frequencies for a categorical column."""
    counts = series.value_counts().head(top_n)
    labels = counts.index.astype(str)
    fig, ax = plt.subplots(figsize=(10, 6))
    sns.barplot(x=counts.values, y=labels, ax=ax, hue=labels, palette=_PALETTE, legend=False)
    ax.set_title(f"Top {top_n} categories: {series.name}")
    return save_figure(fig, name)


def plot_box(df: pd.DataFrame, column: str, by: str | None = None,
             name: str | None = None) -> Path:
    """Boxplot of ``column``, optionally grouped by ``by`` (for outliers)."""
    name = name or f"box_{column}"
    fig, ax = plt.subplots(figsize=(8, 5))
    if by:
        sns.boxplot(data=df, x=by, y=column, ax=ax)
    else:
        sns.boxplot(y=df[column].dropna(), ax=ax, color="#55A868")
    ax.set_title(f"Boxplot of {column}")
    return save_figure(fig, name)


def plot_feature_importance(importance: dict[str, float],
                            name: str = "feature_importance") -> Path:
    """Plot global feature importance (e.g. from SHAP or a model)."""
    items = dict(sorted(importance.items(), key=lambda kv: kv[1], reverse=True))
    labels = list(items.keys())
    fig, ax = plt.subplots(figsize=(9, max(4, len(items) * 0.4)))
    sns.barplot(x=list(items.values()), y=labels, ax=ax, hue=labels,
                palette=_PALETTE, legend=False)
    ax.set_title("Feature Importance")
    return save_figure(fig, name)


def plot_scatter(df: pd.DataFrame, x: str, y: str, hue: str | None = None,
                 name: str | None = None, sample: int = 5000) -> Path:
    """Scatter plot of two numeric columns (sampled for performance)."""
    name = name or f"scatter_{x}_{y}"
    data = df if len(df) <= sample else df.sample(sample, random_state=42)
    fig, ax = plt.subplots(figsize=(8, 6))
    sns.scatterplot(data=data, x=x, y=y, hue=hue, ax=ax, alpha=0.4, legend=bool(hue))
    ax.set_title(f"{y} vs {x}")
    return save_figure(fig, name)
