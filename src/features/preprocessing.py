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

"""Data cleaning / preprocessing pipeline.

Implements a reusable, scikit-learn-style cleaning pipeline. The pipeline is
split into two concerns to avoid leakage:

1. :meth:`Preprocessor.clean` — structural, leakage-safe cleaning applied to the
   whole dataset *before* splitting: type parsing (funding, dates), text
   normalisation, dropping ambiguous ``operating`` rows, deriving the binary
   ``success`` target, de-duplication, missing-value handling, and IQR-based
   outlier capping.
2. :meth:`Preprocessor.build_transformer` / ``fit`` / ``transform`` —
   encoding + scaling fitted **only on the training split** during modelling.

The raw dataset is never modified; cleaned outputs are written to
``datasets/processed/``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import numpy as np
import pandas as pd
from sklearn.base import BaseEstimator, TransformerMixin
from sklearn.compose import ColumnTransformer
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OrdinalEncoder, StandardScaler

from src.config import get_config
from src.constants import (
    DROP_LABELS,
    FAILURE_LABELS,
    SUCCESS_LABELS,
    TARGET_COLUMN,
)
from src.logging_config import get_logger
from src.utils.decorators import log_errors
from src.utils.io import write_csv

logger = get_logger(__name__)


class Preprocessor(BaseEstimator, TransformerMixin):
    """Cleans and transforms startup data for modelling."""

    def __init__(self, numeric_features: Optional[list[str]] = None,
                 categorical_features: Optional[list[str]] = None,
                 date_features: Optional[list[str]] = None,
                 ignored_columns: Optional[list[str]] = None,
                 source_target: str = "status",
                 outlier_caps: bool = True,
                 iqr_k: float = 3.0) -> None:
        cfg = get_config()
        self.numeric_features = numeric_features or cfg.data.features.numeric_features
        self.categorical_features = (
            categorical_features or cfg.data.features.categorical_features
        )
        self.date_features = date_features or cfg.data.features.date_features
        self.ignored_columns = ignored_columns or cfg.data.features.ignored_columns
        self.source_target = source_target
        self.outlier_caps = outlier_caps
        self.iqr_k = iqr_k
        self.transformer: Optional[ColumnTransformer] = None
        self._primary_category_col = "primary_category"

    # ------------------------------------------------------------------ #
    # Stage 1: structural cleaning (no leakage)
    # ------------------------------------------------------------------ #
    @log_errors
    def clean(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply leakage-safe structural cleaning and derive the target.

        Args:
            df: Raw DataFrame.

        Returns:
            Cleaned DataFrame with parsed types, derived ``success`` target,
            and identifier/ignored columns removed.
        """
        logger.info(
            "Starting structural cleaning on %d rows (columns=%s).",
            len(df), list(df.columns),
        )
        out = df.copy()

        # 1. Normalise text columns (strip + lower where sensible).
        out = self._normalize_text(out)

        # 2. Parse funding to numeric; treat '-' / blank as missing.
        out["funding_total_usd"] = pd.to_numeric(
            out["funding_total_usd"].replace("-", np.nan), errors="coerce"
        )

        # 3. Parse date columns.
        for col in self.date_features:
            if col in out.columns:
                out[col] = pd.to_datetime(out[col], errors="coerce")

        # 4. Derive primary category from the pipe-separated list.
        if "category_list" in out.columns:
            out[self._primary_category_col] = (
                out["category_list"].fillna("").str.split("|").str[0].str.strip()
            )

        # 5. Drop ambiguous outcome rows (operating) per configuration.
        before = len(out)
        out = out[~out[self.source_target].isin(DROP_LABELS)].copy()
        logger.info("Dropped %d '%s' rows (ambiguous outcome).", before - len(out), DROP_LABELS)

        # 6. Derive the binary success target.
        out[TARGET_COLUMN] = out[self.source_target].apply(
            lambda v: 1 if v in SUCCESS_LABELS else (0 if v in FAILURE_LABELS else np.nan)
        )
        out = out[out[TARGET_COLUMN].notna()].copy()
        out[TARGET_COLUMN] = out[TARGET_COLUMN].astype(int)

        # 7. Remove duplicate rows (full-row) and duplicate identifiers.
        dup = out.duplicated().sum()
        out = out.drop_duplicates().reset_index(drop=True)
        if "permalink" in out.columns:
            out = out.drop_duplicates(subset=["permalink"], keep="first").reset_index(drop=True)
        logger.info("Removed %d duplicate rows.", int(dup))

        # 8. Missing-value handling on modelling columns.
        out = self._handle_missing(out)

        # 9. Outlier capping (winsorise) on numeric funding.
        if self.outlier_caps:
            out = self._cap_outliers(out)

        # 10. Drop ignored / identifier columns.
        drop_cols = [c for c in self.ignored_columns if c in out.columns]
        out = out.drop(columns=drop_cols)

        logger.info("Structural cleaning complete: %d rows, %d cols.", *out.shape)
        return out

    def _normalize_text(self, df: pd.DataFrame) -> pd.DataFrame:
        """Strip and lowercase object columns for consistent encoding."""
        for col in df.columns:
            if df[col].dtype == object:
                df[col] = df[col].astype(str).str.strip()
                if col in ("country_code", "state_code", "region", "category_list"):
                    df[col] = df[col].str.lower()
        return df

    def _handle_missing(self, df: pd.DataFrame) -> pd.DataFrame:
        """Impute missing numeric (median) and categorical ('unknown') values."""
        for col in self.numeric_features:
            if col in df.columns and df[col].isna().any():
                median = df[col].median()
                df[col] = df[col].fillna(median)
                logger.info("Imputed %s with median %.2f", col, median)
        cat_cols = [c for c in self.categorical_features if c in df.columns]
        cat_cols.append(self._primary_category_col)
        for col in cat_cols:
            if col in df.columns and df[col].isna().any():
                df[col] = df[col].fillna("unknown")
        return df

    def _cap_outliers(self, df: pd.DataFrame) -> pd.DataFrame:
        """Winsorise numeric columns at the IQR(k) bounds (keeps rows)."""
        for col in self.numeric_features:
            if col not in df.columns:
                continue
            s = df[col].dropna()
            if len(s) < 10:
                continue
            q1, q3 = s.quantile(0.25), s.quantile(0.75)
            iqr = q3 - q1
            lo, hi = q1 - self.iqr_k * iqr, q3 + self.iqr_k * iqr
            df[col] = df[col].clip(lower=lo, upper=hi)
            logger.info("Capped outliers in %s to [%.0f, %.0f].", col, lo, hi)
        return df

    # ------------------------------------------------------------------ #
    # Stage 2: encoding + scaling (fit on train only)
    # ------------------------------------------------------------------ #
    def build_transformer(self) -> ColumnTransformer:
        """Construct the column transformer for encoding + scaling."""
        numeric_pipeline = Pipeline(steps=[("scaler", StandardScaler())])
        categorical_pipeline = Pipeline(
            steps=[
                ("ordinal", OrdinalEncoder(
                    handle_unknown="use_encoded_value", unknown_value=-1))
            ]
        )
        cat_cols = self._encoding_cat_cols()
        self.transformer = ColumnTransformer(
            transformers=[
                ("num", numeric_pipeline, self.numeric_features),
                ("cat", categorical_pipeline, cat_cols),
            ],
            remainder="passthrough",
        )
        logger.info(
            "Built transformer: %d numeric, %d categorical.",
            len(self.numeric_features), len(cat_cols),
        )
        return self.transformer

    def _all_cat_cols(self) -> list[str]:
        """Categorical columns including the derived primary category."""
        cols = list(self.categorical_features)
        cols.append(self._primary_category_col)
        return cols

    def _encoding_cat_cols(self) -> list[str]:
        """Categorical columns actually used for encoding (excludes raw list)."""
        cols = [c for c in self.categorical_features if c != "category_list"]
        cols.append(self._primary_category_col)
        return cols

    @log_errors
    def fit(self, df: pd.DataFrame) -> "Preprocessor":
        """Fit the encoder/scaler on ``df`` (training split only)."""
        logger.info("Fitting preprocessor on %d rows (columns=%s).", len(df), list(df.columns))
        transformer = self.build_transformer()
        feature_cols = self.numeric_features + [
            c for c in self._encoding_cat_cols() if c in df.columns
        ]
        missing = [c for c in self._encoding_cat_cols() if c not in df.columns]
        if missing:
            logger.warning("Categorical columns missing while fitting preprocessor: %s", missing)
        transformer.fit(df[feature_cols])
        self.transformer = transformer
        logger.info(
            "Fitted preprocessing transformer on %d rows using %d features: %s.",
            len(df), len(feature_cols), feature_cols,
        )
        return self

    @log_errors
    def transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Apply the fitted transformer; returns a transformed DataFrame."""
        if self.transformer is None:
            logger.error("Preprocessor.transform called before fit.")
            raise RuntimeError("Preprocessor.fit must be called before transform.")
        feature_cols = self.numeric_features + [
            c for c in self._encoding_cat_cols() if c in df.columns
        ]
        missing_required = [
            c for c in self.numeric_features + self._encoding_cat_cols()
            if c not in df.columns
        ]
        if missing_required:
            logger.warning(
                "Preprocessor.transform input is missing required columns %s (present=%s).",
                missing_required, list(df.columns),
            )
        logger.debug("Transforming %d rows with %d feature columns.", len(df), len(feature_cols))
        transformed = self.transformer.transform(df[feature_cols])
        out = pd.DataFrame(
            transformed,
            columns=self.numeric_features
            + [c for c in self._encoding_cat_cols() if c in df.columns],
            index=df.index,
        )
        # Preserve non-transformed columns (dates, target).
        passthrough = [c for c in df.columns if c not in feature_cols]
        out = pd.concat([out, df[passthrough].reset_index(drop=True)], axis=1)
        logger.debug(
            "Transformed output shape=%s, passthrough columns=%s.",
            out.shape, passthrough,
        )
        return out

    def fit_transform(self, df: pd.DataFrame) -> pd.DataFrame:
        """Fit then transform in one call."""
        return self.fit(df).transform(df)

    # ------------------------------------------------------------------ #
    # Convenience I/O
    # ------------------------------------------------------------------ #
    def clean_and_save(self, df: pd.DataFrame,
                       path: str | Path) -> pd.DataFrame:
        """Clean ``df`` and write it to ``path``; returns the cleaned frame."""
        cleaned = self.clean(df)
        write_csv(cleaned, path)
        return cleaned

    @log_errors
    def prepare_inference(self, df: pd.DataFrame,
                          imputation_values: Optional[dict[str, float]] = None) -> pd.DataFrame:
        """Clean a raw record for inference *without* target derivation.

        Reuses the same parsing/normalisation/imputation/capping steps as
        :meth:`clean` but skips dropping ambiguous outcomes and deriving the
        target (the inference input has no ``status``). Missing numeric values
        are filled from ``imputation_values`` (training medians) when supplied.

        Args:
            df: Raw DataFrame (single row or batch) for scoring.
            imputation_values: Optional mapping of numeric column -> fill value.

        Returns:
            Cleaned DataFrame ready for :meth:`FeatureBuilder.build_features`.
        """
        logger.info(
            "Preparing %d raw row(s) for inference (columns=%s, imputation=%s).",
            len(df), list(df.columns), imputation_values,
        )
        out = df.copy()
        out = self._normalize_text(out)
        if "funding_total_usd" not in out.columns:
            logger.error("prepare_inference input is missing 'funding_total_usd'.")
            raise KeyError("funding_total_usd")
        out["funding_total_usd"] = pd.to_numeric(
            out["funding_total_usd"].replace("-", np.nan), errors="coerce"
        )
        for col in self.date_features:
            if col in out.columns:
                out[col] = pd.to_datetime(out[col], errors="coerce")
            else:
                logger.info("Optional date column '%s' absent from inference input.", col)
        if "category_list" in out.columns:
            out[self._primary_category_col] = (
                out["category_list"].fillna("").str.split("|").str[0].str.strip()
            )
        # Impute numeric (training medians if provided, else column median).
        for col in self.numeric_features:
            if col in out.columns:
                fill = imputation_values.get(col) if imputation_values else out[col].median()
                missing_count = int(out[col].isna().sum())
                if missing_count:
                    logger.info(
                        "Imputing %d missing value(s) in '%s' with %.4f.",
                        missing_count, col, fill if fill is not None else float("nan"),
                    )
                out[col] = out[col].fillna(fill)
            else:
                logger.warning("Numeric column '%s' absent from inference input.", col)
        cat_cols = [c for c in self.categorical_features if c in out.columns]
        cat_cols.append(self._primary_category_col)
        for col in cat_cols:
            if col in out.columns:
                out[col] = out[col].fillna("unknown")
        if self.outlier_caps:
            out = self._cap_outliers(out)
        logger.info(
            "Inference preprocessing complete: shape=%s, columns=%s.",
            out.shape, list(out.columns),
        )
        return out
