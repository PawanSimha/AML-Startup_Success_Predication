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

"""SHAP-based explainability.

Wraps the ``shap`` library to produce global and local explanations for fitted
models. The explainer is selected automatically based on model family (tree vs
linear); a kernel fallback covers any other estimator.
"""

from __future__ import annotations

from typing import Any

import numpy as np
import pandas as pd
import shap

from src.constants import TREE_MODELS
from src.logging_config import get_logger
from src.utils.decorators import log_errors

logger = get_logger(__name__)


class ShapExplainer:
    """Computes SHAP values for a fitted model and input data."""

    def __init__(self, model: Any, feature_names: list[str] | None = None,
                 model_name: str | None = None) -> None:
        self.model = model
        self.feature_names = feature_names
        self.model_name = model_name or type(model).__name__
        self.explainer: Any = None
        self._background: pd.DataFrame | None = None

    def fit(self, background: pd.DataFrame | None = None) -> "ShapExplainer":
        """Create the appropriate SHAP explainer for the model type."""
        logger.info("Fitting SHAP explainer for model=%s", self.model_name)
        if background is not None and len(background) > 200:
            background = background.sample(200, random_state=42)
        self._background = background
        if "Forest" in self.model_name or "Tree" in self.model_name or "XGB" in self.model_name.upper() or "LGBM" in self.model_name.upper() or "CatBoost" in self.model_name:
            self.explainer = shap.TreeExplainer(self.model)
        elif "Linear" in self.model_name or "Logistic" in self.model_name:
            self.explainer = shap.LinearExplainer(self.model, background or np.zeros((1, len(self.feature_names or []))))
        else:
            self.explainer = shap.Explainer(self.model, background)
        return self

    def explain(self, X: pd.DataFrame) -> pd.DataFrame:
        """Return a DataFrame of SHAP values aligned to ``X`` columns."""
        if self.explainer is None:
            self.fit(X)
        logger.info("Explaining %d rows with SHAP.", len(X))
        shap_values = self.explainer.shap_values(X)
        # For binary classifiers TreeExplainer may return a list [neg, pos].
        if isinstance(shap_values, list):
            shap_values = shap_values[-1]
        elif hasattr(shap_values, "values"):
            shap_values = shap_values.values
        return pd.DataFrame(shap_values, columns=self.feature_names or list(X.columns), index=X.index)

    def summary(self, X: pd.DataFrame) -> dict[str, float]:
        """Return global feature importance (mean absolute SHAP) per feature."""
        shap_df = self.explain(X)
        importance = shap_df.abs().mean().sort_values(ascending=False)
        return {k: round(float(v), 6) for k, v in importance.items()}

    def expected_value(self) -> float:
        """Return the model expected value (base value) if available."""
        try:
            ev = self.explainer.expected_value
            if isinstance(ev, (list, np.ndarray)):
                return float(ev[-1])
            return float(ev)
        except Exception:  # noqa: BLE001
            return 0.0
