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

"""Reusable inference pipeline.

Bundles the persisted preprocessing components and the selected model into a
single object that can score a raw startup record and explain the prediction.
Designed for both batch use and the FastAPI service. Loading is lazy and cached.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any, Protocol

import numpy as np
import pandas as pd

from src.config import get_config
from src.constants import (
    ARTIFACTS_FEATURE_BUILDER,
    ARTIFACTS_FEATURE_METADATA,
    ARTIFACTS_FEATURE_SELECTOR,
    ARTIFACTS_LABEL_ENCODER,
    ARTIFACTS_PREPROCESSOR,
    ARTIFACTS_SCALER,
    BEST_MODEL_NAME,
)
from src.explainability.shap_explainer import ShapExplainer
from src.features.builder import FeatureBuilder
from src.features.preprocessing import Preprocessor
from src.logging_config import get_logger
from src.models.intelligence import IntelligenceContext, StartupIntelligenceEngine
from src.paths import ARTIFACTS_DIR, MODELS_DIR, PROCESSED_DATA_DIR
from src.utils.decorators import log_errors
from src.utils.io import load_joblib, read_csv

logger = get_logger(__name__)

_FUNDING_STAGE_MAP = {"seed": 0, "early": 1, "growth": 2, "late": 3, "unknown": -1}


class _Predictor(Protocol):
    def predict_proba(self, X: pd.DataFrame) -> np.ndarray: ...


class InferencePipeline:
    """Loads artifacts and serves predictions + SHAP explanations."""

    @log_errors
    def __init__(self, model_name: str = BEST_MODEL_NAME,
                 artifacts_dir: Path = ARTIFACTS_DIR,
                 models_dir: Path = MODELS_DIR) -> None:
        self.config = get_config()
        self.model_name = model_name
        self.artifacts_dir = Path(artifacts_dir)
        self.models_dir = Path(models_dir)
        logger.info(
            "Initialising InferencePipeline (model=%s, artifacts=%s, models=%s).",
            model_name, self.artifacts_dir, self.models_dir,
        )

        self.preprocessor: Preprocessor = load_joblib(self.artifacts_dir / ARTIFACTS_PREPROCESSOR)  # type: ignore[assignment]
        self.feature_builder: FeatureBuilder = load_joblib(self.artifacts_dir / ARTIFACTS_FEATURE_BUILDER)  # type: ignore[assignment]
        self.scaler = load_joblib(self.artifacts_dir / ARTIFACTS_SCALER)  # type: ignore[assignment]
        self.feature_selector = load_joblib(self.artifacts_dir / ARTIFACTS_FEATURE_SELECTOR)  # type: ignore[assignment]
        self.label_encoder = load_joblib(self.artifacts_dir / ARTIFACTS_LABEL_ENCODER)  # type: ignore[assignment]
        metadata_path = self.artifacts_dir / ARTIFACTS_FEATURE_METADATA
        logger.info("Loading feature metadata from %s.", metadata_path)
        self.metadata: dict[str, Any] = json.loads(metadata_path.read_text(encoding="utf-8"))
        self.model: _Predictor = load_joblib(self.models_dir / model_name / "model.joblib")  # type: ignore[assignment]
        self.model_features: list[str] = self.metadata["feature_order"]
        self.imputation_values: dict[str, float] = self.metadata.get("imputation_values", {})
        self.engineered_imputation_values: dict[str, float] = self.metadata.get(
            "engineered_imputation_values", {}
        )
        logger.info(
            "Feature metadata loaded (%d ordered features, %d numeric defaults, "
            "%d engineered defaults).",
            len(self.model_features), len(self.imputation_values),
            len(self.engineered_imputation_values),
        )
        self.intelligence = StartupIntelligenceEngine(self.config)
        self._explainer: ShapExplainer | None = None
        self._background: pd.DataFrame | None = self._load_background()
        logger.info(
            "InferencePipeline loaded (model=%s, %d features, engineered defaults=%d).",
            model_name, len(self.model_features), len(self.engineered_imputation_values),
        )

    # ------------------------------------------------------------------ #
    def _assemble_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Run preprocessor.transform and return the scaled model-feature matrix."""
        logger.info(
            "Assembling model features from %d rows and %d columns.",
            len(df), len(df.columns),
        )
        try:
            transformed = self.preprocessor.transform(df)
            # Encode funding_stage (string) to its ordinal representation.
            if "funding_stage" in transformed.columns:
                transformed["funding_stage"] = (
                    transformed["funding_stage"]
                    .map(_FUNDING_STAGE_MAP).fillna(-1).astype(int)
                )
            missing = [c for c in self.model_features if c not in transformed.columns]
            if missing:
                logger.warning(
                    "Missing %d model feature(s) after transform: %s. Filling with 0.",
                    len(missing), missing,
                )
                for col in missing:
                    transformed[col] = 0.0
            X = transformed[self.model_features].copy()
            X = X.apply(pd.to_numeric, errors="coerce")
            X = X.replace([np.inf, -np.inf], np.nan)
            defaults = {
                **{c: 0.0 for c in self.model_features},
                **self.imputation_values,
                **self.engineered_imputation_values,
            }
            for col in self.model_features:
                missing_count = int(X[col].isna().sum())
                if missing_count:
                    fill = defaults.get(col, 0.0)
                    logger.warning(
                        "Imputing %d missing value(s) in model feature '%s' with %.4f.",
                        missing_count, col, float(fill),
                    )
                    X[col] = X[col].fillna(fill)
            Xs = self.scaler.transform(X)  # type: ignore[attr-defined]
            logger.info(
                "Feature assembly complete: shape=%s, finite=%s.",
                Xs.shape, bool(np.isfinite(Xs).all()),
            )
            return pd.DataFrame(Xs, columns=self.model_features, index=X.index)
        except Exception as exc:  # noqa: BLE001
            logger.exception("Feature assembly failed: %s", exc)
            raise

    def predict_proba(self, record: dict | pd.DataFrame) -> float:
        """Return the success probability for a single raw record."""
        try:
            if isinstance(record, dict):
                record = pd.DataFrame([record])
            logger.info("Scoring %d record(s) for inference.", len(record))
            prepared = self.preprocessor.prepare_inference(record, self.imputation_values)
            engineered = self.feature_builder.build_features(
                prepared, imputation_values=self.engineered_imputation_values
            )
            X = self._assemble_features(engineered)
            probability = float(self.model.predict_proba(X)[0, 1])
            logger.info("Prediction complete: success_probability=%.6f", probability)
            return probability
        except Exception as exc:  # noqa: BLE001
            logger.exception("predict_proba failed: %s", exc)
            raise

    def _load_background(self) -> pd.DataFrame | None:
        """Load a representative SHAP background sample from training data."""
        try:
            train_path = PROCESSED_DATA_DIR / "train.csv"
            if not train_path.exists():
                logger.info("SHAP background file not found at %s; using fallback.", train_path)
                return None
            logger.info("Loading SHAP background from %s.", train_path)
            train_df = read_csv(train_path)
            sample = train_df.sample(min(100, len(train_df)), random_state=42)
            prepared = self.preprocessor.prepare_inference(sample, self.imputation_values)
            engineered = self.feature_builder.build_features(
                prepared, imputation_values=self.engineered_imputation_values
            )
            X = self._assemble_features(engineered)
            logger.info("Loaded SHAP background from %d training rows.", len(X))
            return X
        except Exception as exc:  # noqa: BLE001
            logger.exception("Could not load SHAP background; using fallback: %s", exc)
            return None

    def _build_context(self, record: dict) -> IntelligenceContext:
        """Build intelligence context from metadata aggregates."""
        meta = self.metadata
        industry_rates = meta.get("industry_success_rate", {})
        global_rate = float(meta.get("global_success_rate", 0.5))
        primary = str(record.get("category_list", "")).split("|")[0].strip().lower()
        benchmark = float(industry_rates.get(primary, global_rate))
        funding_pct = float(meta.get("funding_percentiles", {}).get(
            "funding_total_usd", 0.5))
        # Refine funding percentile using the actual record if present.
        ftu = record.get("funding_total_usd")
        if ftu is not None and "funding_total_usd" in meta.get("funding_percentiles_by_value", {}):
            funding_pct = float(meta["funding_percentiles_by_value"]["funding_total_usd"])
        logger.debug(
            "Intelligence context: industry=%s, benchmark=%.4f, global=%.4f, funding_pct=%.4f.",
            primary, benchmark, global_rate, funding_pct,
        )
        return IntelligenceContext(industry_benchmark=benchmark, global_rate=global_rate,
                                   funding_percentile=funding_pct)

    def explain(self, record: dict) -> dict[str, Any]:
        """Predict and explain a single record; returns probability + intelligence."""
        try:
            if isinstance(record, dict):
                record = pd.DataFrame([record])
            logger.info(
                "Explaining %d record(s); input columns=%s.",
                len(record), list(record.columns),
            )
            prepared = self.preprocessor.prepare_inference(record, self.imputation_values)
            logger.info("Preprocessing for explanation complete.")
            engineered = self.feature_builder.build_features(
                prepared, imputation_values=self.engineered_imputation_values
            )
            logger.info("Feature engineering for explanation complete.")
            X = self._assemble_features(engineered)

            probability = float(self.model.predict_proba(X)[0, 1])
            logger.info("Model probability computed: %.6f", probability)
            if self._explainer is None:
                background = self._background
                if background is None:
                    logger.warning(
                        "No SHAP background available; using zero background fallback."
                    )
                    background = pd.DataFrame(
                        np.zeros((1, len(self.model_features))),
                        columns=self.model_features,
                    )
                logger.info("Fitting SHAP explainer (model=%s).", type(self.model).__name__)
                self._explainer = ShapExplainer(
                    self.model, feature_names=self.model_features,
                    model_name=type(self.model).__name__,
                ).fit(background)

            shap_df = self._explainer.explain(X)
            shap_values = {
                c: round(float(v), 6)
                for c, v in zip(self.model_features, shap_df.iloc[0])
            }
            logger.info("SHAP attribution computed for %d features.", len(shap_values))
            context = self._build_context(
                record.iloc[0].to_dict() if hasattr(record, "iloc") else record
            )
            intelligence = self.intelligence.generate(probability, shap_values, context)
            output = {
                "success_probability": probability,
                "shap_values": shap_values,
                "intelligence": intelligence.to_dict(),
            }
            logger.info(
                "Explanation complete: prob=%.4f, health=%s, risk=%s, outcome=%s.",
                probability,
                intelligence.to_dict().get("startup_health_score"),
                intelligence.to_dict().get("investor_risk_score"),
                intelligence.to_dict().get("predicted_outcome"),
            )
            return output
        except Exception as exc:  # noqa: BLE001
            logger.exception("InferencePipeline.explain failed: %s", exc)
            raise

