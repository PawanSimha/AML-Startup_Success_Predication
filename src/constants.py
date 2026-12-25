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

"""Project-wide constant values for the Startup Success Prediction System."""

from __future__ import annotations

import os
from pathlib import Path

# ---------------------------------------------------------------------------
# Project metadata
# ---------------------------------------------------------------------------
PROJECT_NAME: str = "Startup Success Prediction System"
PROJECT_VERSION: str = "0.1.0"
PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent

# ---------------------------------------------------------------------------
# Reproducibility
# ---------------------------------------------------------------------------
RANDOM_SEED: int = int(os.getenv("RANDOM_SEED", "42"))

# ---------------------------------------------------------------------------
# Target / modelling configuration
# ---------------------------------------------------------------------------
TARGET_COLUMN: str = "success"
SOURCE_TARGET_COLUMN: str = "status"
SUCCESS_LABELS: tuple[str, ...] = ("acquired", "ipo")
FAILURE_LABELS: tuple[str, ...] = ("closed",)
DROP_LABELS: tuple[str, ...] = ("operating",)
POSITIVE_LABEL: int = 1

# Default metrics used to select the best model during tracking.
PRIMARY_METRIC: str = "roc_auc"
PRIMARY_METRIC_MODE: str = "max"

# ---------------------------------------------------------------------------
# Supported model families
# ---------------------------------------------------------------------------
SUPPORTED_MODELS: tuple[str, ...] = (
    "logistic_regression",
    "decision_tree",
    "random_forest",
    "xgboost",
    "lightgbm",
    "catboost",
    "svm",
)

# Human-readable display names for reporting.
MODEL_DISPLAY_NAMES: dict[str, str] = {
    "logistic_regression": "Logistic Regression",
    "decision_tree": "Decision Tree",
    "random_forest": "Random Forest",
    "xgboost": "XGBoost",
    "lightgbm": "LightGBM",
    "catboost": "CatBoost",
    "svm": "Support Vector Machine",
}

# Models with native tree-based SHAP explainers.
TREE_MODELS: tuple[str, ...] = ("decision_tree", "random_forest", "xgboost", "lightgbm", "catboost")

# Artifact / registry naming
ARTIFACTS_PREPROCESSOR: str = "preprocessor.pkl"
ARTIFACTS_FEATURE_BUILDER: str = "feature_builder.pkl"
ARTIFACTS_SCALER: str = "scaler.pkl"
ARTIFACTS_FEATURE_SELECTOR: str = "feature_selector.pkl"
ARTIFACTS_LABEL_ENCODER: str = "label_encoder.pkl"
ARTIFACTS_FEATURE_METADATA: str = "feature_metadata.json"
BEST_MODEL_NAME: str = "best_model"

# ---------------------------------------------------------------------------
# Artifact / registry naming
# ---------------------------------------------------------------------------
LATEST_MODEL_FILENAME: str = "model.joblib"
PREPROCESSOR_FILENAME: str = "preprocessor.joblib"
