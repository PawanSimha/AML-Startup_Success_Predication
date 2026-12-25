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

"""Feature engineering.

Transforms a cleaned DataFrame into a model-ready feature DataFrame. Every
feature is derived strictly from columns present in the dataset (no invented
data). Engineered features are documented inline and summarised by
:meth:`FeatureBuilder.describe_features`.
"""

from __future__ import annotations

from typing import Optional

import numpy as np
import pandas as pd

from src.config import get_config
from src.logging_config import get_logger
from src.utils.decorators import log_errors

logger = get_logger(__name__)

# Funding-stage buckets derived from the number of funding rounds.


def _funding_stage(rounds: float) -> str:
    if pd.isna(rounds):
        return "unknown"
    if rounds <= 1:
        return "seed"
    if rounds <= 3:
        return "early"
    if rounds <= 6:
        return "growth"
    return "late"


class FeatureBuilder:
    """Constructs domain features from the cleaned startup dataset."""

    def __init__(self, target_column: str = "success",
                 drop_target: bool = True,
                 date_features: Optional[list[str]] = None) -> None:
        cfg = get_config()
        self.target_column = target_column
        self.drop_target = drop_target
        self.date_features = date_features or cfg.data.features.date_features
        self.engineered_features: list[str] = []

    def _date_series(self, df: pd.DataFrame, column: str) -> pd.Series:
        """Return ``df[column]`` as a datetime series, synthesising NaT if absent."""
        if column not in df.columns:
            logger.warning("Date column '%s' missing from input; using NaT defaults.", column)
            return pd.Series(pd.NaT, index=df.index, dtype="datetime64[ns]")
        series = df[column]
        if not pd.api.types.is_datetime64_any_dtype(series):
            series = pd.to_datetime(series, errors="coerce")
        return series

    @log_errors
    def build_features(self, df: pd.DataFrame, fit: bool = False,
                       imputation_values: Optional[dict[str, float]] = None) -> pd.DataFrame:
        """Return ``df`` augmented with engineered features.

        All configured engineered features are always produced so downstream
        model assembly always receives a complete feature matrix, even when
        optional inference inputs (e.g. first/last funding dates) are omitted.
        Missing values are filled from ``imputation_values`` or column medians,
        with a zero fallback for single-row inference.

        Args:
            df: Cleaned DataFrame (dates already parsed to datetime).
            fit: Compatibility flag for stateful encoders (unused currently).
            imputation_values: Optional training-time medians for engineered
                features (loaded from inference metadata).

        Returns:
            DataFrame with engineered numeric features appended.
        """
        logger.info(
            "Engineering features on %d rows (fit=%s, columns=%s).",
            len(df), fit, list(df.columns),
        )
        out = df.copy()
        engineered: list[str] = []

        founded = self._date_series(out, "founded_at")
        first = self._date_series(out, "first_funding_at")
        last = self._date_series(out, "last_funding_at")

        # --- Temporal features ---------------------------------------- #
        out["company_age_years"] = (
            ((last - founded).dt.days / 365.25).clip(lower=0)
        )
        out["time_to_first_funding_days"] = (first - founded).dt.days.clip(lower=0)
        duration_days = (last - first).dt.days
        out["funding_duration_days"] = duration_days.clip(lower=0)
        out["funding_duration_years"] = (duration_days / 365.25).clip(lower=0)
        engineered.extend([
            "company_age_years",
            "time_to_first_funding_days",
            "funding_duration_days",
            "funding_duration_years",
        ])
        logger.info(
            "Date features derived (missing founded=%d, first=%d, last=%d).",
            int(founded.isna().sum()), int(first.isna().sum()), int(last.isna().sum()),
        )

        # --- Funding-economics features ------------------------------- #
        if "funding_rounds" in out.columns and "funding_total_usd" in out.columns:
            rounds = pd.to_numeric(out["funding_rounds"], errors="coerce")
            total = pd.to_numeric(out["funding_total_usd"], errors="coerce")
            out["avg_funding_per_round"] = total / rounds.replace(0, np.nan)
            duration_years = out["funding_duration_years"].replace(0, np.nan)
            out["funding_frequency"] = (rounds / duration_years).fillna(rounds)
            engineered.extend(["avg_funding_per_round", "funding_frequency"])
        else:
            # Still create the columns so the feature matrix shape is stable.
            out["avg_funding_per_round"] = np.nan
            out["funding_frequency"] = np.nan
            engineered.extend(["avg_funding_per_round", "funding_frequency"])
            logger.warning(
                "funding_rounds/funding_total_usd not both present; "
                "funding-economics features will be imputed."
            )

        # --- Log transforms (tame skew) ------------------------------- #
        if "funding_total_usd" in out.columns:
            out["funding_total_log"] = np.log1p(
                pd.to_numeric(out["funding_total_usd"], errors="coerce").clip(lower=0)
            )
        else:
            out["funding_total_log"] = np.nan
        engineered.append("funding_total_log")

        if "funding_rounds" in out.columns:
            out["funding_rounds_log"] = np.log1p(
                pd.to_numeric(out["funding_rounds"], errors="coerce").clip(lower=0)
            )
        else:
            out["funding_rounds_log"] = np.nan
        engineered.append("funding_rounds_log")

        # --- Funding-stage encoding ------------------------------------ #
        if "funding_rounds" in out.columns:
            out["funding_stage"] = pd.to_numeric(
                out["funding_rounds"], errors="coerce"
            ).apply(_funding_stage)
        else:
            out["funding_stage"] = "unknown"
        # funding_stage is categorical (mapped later in the inference pipeline).
        engineered_categorical = ["funding_stage"]

        # Impute NaN / infinities produced by date arithmetic or zero rounds.
        defaults = imputation_values or {}
        for col in engineered:
            values = pd.to_numeric(out[col], errors="coerce").replace(
                [np.inf, -np.inf], np.nan
            )
            fill = defaults.get(col)
            if fill is None:
                fill = values.median()
            if pd.isna(fill):
                fill = 0.0
                logger.warning(
                    "No imputation median available for '%s'; falling back to %.1f.",
                    col, fill,
                )
            missing_count = int(values.isna().sum())
            if missing_count:
                logger.info(
                    "Imputed %d missing values in '%s' with %.4f.",
                    missing_count, col, float(fill),
                )
            out[col] = values.fillna(fill)

        # Keep the builder attribute in sync with the exact feature list.
        self.engineered_features = sorted(set(engineered + engineered_categorical))
        logger.info(
            "Engineered %d features: %s (output rows=%d, cols=%d).",
            len(self.engineered_features), self.engineered_features,
            len(out), len(out.columns),
        )
        return out

    def describe_features(self) -> dict[str, str]:
        """Return a documentation map of engineered feature -> description."""
        return {
            "company_age_years": "Years from founding to last funding (proxy for maturity).",
            "time_to_first_funding_days": "Days from founding to first funding round.",
            "funding_duration_days": "Days between first and last funding round.",
            "funding_duration_years": "Funding span in years.",
            "avg_funding_per_round": "Total funding divided by number of rounds.",
            "funding_frequency": "Funding rounds per year of funding activity.",
            "funding_total_log": "log1p(total funding) to reduce right-skew.",
            "funding_rounds_log": "log1p(funding rounds) to reduce skew.",
            "funding_stage": "Ordinal stage bucket derived from round count "
                             "(seed/early/growth/late).",
        }
