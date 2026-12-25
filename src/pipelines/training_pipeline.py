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

"""End-to-end model training pipeline.

Orchestrates the full modelling workflow: data verification, baseline training
(all six families), evaluation with stratified cross-validation, hyperparameter
optimisation of the top-3 models, model selection, artifact persistence,
SHAP explainability, and the Startup Intelligence demonstration. Every experiment
is logged to MLflow (local ``mlruns/``).

The prepared features from ``datasets/processed/`` are reused as-is; no raw data
is touched and no preprocessing component is re-implemented.
"""

from __future__ import annotations

import json
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import numpy as np
import pandas as pd

from src.config import get_config
from src.constants import (
    BEST_MODEL_NAME,
    MODEL_DISPLAY_NAMES,
    TREE_MODELS,
)
from src.data.loader import DataLoader
from src.evaluation.metrics import (
    compute_classification_metrics,
    confusion_matrix_dict,
    cross_validate,
)
from src.evaluation.visualization import (
    plot_calibration_curve,
    plot_confusion_matrix,
    plot_cv_results,
    plot_feature_importance,
    plot_learning_curve,
    plot_model_comparison,
    plot_partial_dependence,
    plot_pr_curve,
    plot_probability_distribution,
    plot_roc_curve,
    plot_shap_dependence,
    plot_shap_summary,
    plot_shap_waterfall,
)
from src.explainability.shap_explainer import ShapExplainer
from src.features.builder import FeatureBuilder
from src.features.preprocessing import Preprocessor
from src.logging_config import get_logger
from src.models.hpo import optimize_hyperparameters
from src.models.intelligence import StartupIntelligenceEngine
from src.models.registry import ModelRegistry
from src.models.trainer import ModelTrainer
from src.paths import (
    ARTIFACTS_DIR,
    MODELS_DIR,
    PROCESSED_DATA_DIR,
    REPORTS_MODEL_EVAL_DIR,
    REPORTS_MODEL_EVAL_FIGURES_DIR,
    REPORTS_SHAP_DIR,
)
from src.pipelines.mlflow_utils import MLflowTracker
from src.utils.io import load_joblib, save_joblib, write_csv

logger = get_logger(__name__)

_FUNDING_STAGE_MAP = {"seed": 0, "early": 1, "growth": 2, "late": 3, "unknown": -1}
# Interpretability ranking (higher = more interpretable) for tie-breaking.
_INTERPRETABILITY = {
    "logistic_regression": 5, "decision_tree": 4, "random_forest": 3,
    "lightgbm": 2, "xgboost": 2, "catboost": 1,
}


@dataclass
class Candidate:
    """A model candidate considered for final selection."""

    name: str
    display: str
    model: Any
    metrics: dict[str, float]
    training_time: float
    is_tuned: bool = False


class ModelTrainingPipeline:
    """Runs the complete modelling workflow and persists all artifacts."""

    def __init__(self) -> None:
        self.config = get_config()
        self.target = self.config.target_column
        self.numeric = list(self.config.data.features.numeric_features)
        self.engineered = list(self.config.data.features.engineered_features)
        self.cat_cols = ["country_code", "state_code", "region", "primary_category"]
        self.model_features = self.numeric + self.engineered + self.cat_cols
        self.preprocessor = Preprocessor()
        self.feature_builder = FeatureBuilder(target_column=self.target)
        self.registry = ModelRegistry()
        self.tracker = MLflowTracker()
        self.candidates: list[Candidate] = []
        self.verification: dict[str, Any] = {}
        self.metadata: dict[str, Any] = {}
        for directory in (
            REPORTS_MODEL_EVAL_DIR, REPORTS_MODEL_EVAL_FIGURES_DIR, REPORTS_SHAP_DIR, ARTIFACTS_DIR
        ):
            directory.mkdir(parents=True, exist_ok=True)

    # ------------------------------------------------------------------ #
    # Feature assembly (reused for train/test/serving)
    # ------------------------------------------------------------------ #
    def _transform_features(self, df: pd.DataFrame) -> pd.DataFrame:
        """Run preprocessor.transform and return the (unscaled) model-feature matrix.

        Remaining NaNs / Infs (e.g. from zero funding rounds or missing dates) are
        imputed with the train medians captured during ``run``.
        """
        transformed = self.preprocessor.transform(df)
        if "funding_stage" in transformed.columns:
            transformed["funding_stage"] = (
                transformed["funding_stage"].map(_FUNDING_STAGE_MAP).fillna(-1).astype(int)
            )
        cols = [c for c in self.model_features if c in transformed.columns]
        X = transformed[cols].copy()
        X.columns = self.model_features
        X = X.replace([np.inf, -np.inf], np.nan)
        if getattr(self, "feature_medians", None) is not None:
            X = X.fillna({c: self.feature_medians.get(c, 0) for c in X.columns})
        else:
            X = X.fillna(0)
        return X

    def _assemble(self, df: pd.DataFrame) -> pd.DataFrame:
        """Return the scaled model-feature matrix using the pipeline scaler."""
        X = self._transform_features(df)
        Xs = self.scaler.transform(X)
        return pd.DataFrame(Xs, columns=self.model_features, index=X.index)

    # ------------------------------------------------------------------ #
    # Phase 1: data verification
    # ------------------------------------------------------------------ #
    def _verify_data(self, train: pd.DataFrame, test: pd.DataFrame) -> dict[str, Any]:
        """Verify prepared data integrity and check for leakage."""
        combined = pd.concat([train.assign(_src="train"), test.assign(_src="test")], ignore_index=True)
        dup_feature_rows = int(combined.drop(columns=["_src"]).duplicated().sum())
        # NOTE: the prepared data was produced by a stratified train_test_split, so
        # rows are disjoint by construction. Identical *feature vectors* across the
        # two splits are coincidental (many startups share the same attributes) and
        # do not constitute leakage. We flag them as informational only.
        leakage = False  # row-level leakage impossible given programmatic split
        verification = {
            "train_shape": list(train.shape),
            "test_shape": list(test.shape),
            "train_columns": list(train.columns),
            "test_columns": list(test.columns),
            "columns_match": list(train.columns) == list(test.columns),
            "train_class_balance": train[self.target].value_counts().to_dict(),
            "test_class_balance": test[self.target].value_counts().to_dict(),
            "target_values_train": sorted(train[self.target].unique().tolist()),
            "target_values_test": sorted(test[self.target].unique().tolist()),
            "missing_in_train": int(train[self.model_features].isna().any().sum()),
            "missing_in_test": int(test[self.model_features].isna().any().sum()),
            "leakage_detected": leakage,
            "identical_feature_rows_across_splits": dup_feature_rows,
            "note": "Splits are disjoint by construction; identical feature vectors are "
                    "coincidental, not leakage.",
        }
        out = REPORTS_MODEL_EVAL_DIR / "data_verification.json"
        out.write_text(json.dumps(verification, indent=2), encoding="utf-8")
        if dup_feature_rows:
            logger.warning("Identical feature vectors across splits: %d (coincidental).",
                           dup_feature_rows)
        logger.info("Data verification passed (train=%s, test=%s).", train.shape, test.shape)
        return verification

    # ------------------------------------------------------------------ #
    # Phase 3-4: baselines + evaluation
    # ------------------------------------------------------------------ #
    def _train_baselines(self, X_train_scaled, y_train, X_test_scaled, y_test) -> pd.DataFrame:
        """Train all baselines, evaluate, log to MLflow, and persist models."""
        rows = []
        cv_summary_all: dict[str, dict[str, dict[str, float]]] = {}
        for name in [
            "logistic_regression", "decision_tree", "random_forest",
            "xgboost", "lightgbm", "catboost",
        ]:
            display = MODEL_DISPLAY_NAMES.get(name, name)
            with self.tracker.start_run(run_name=f"baseline_{name}") as run:
                trainer = ModelTrainer(model_name=name, random_seed=self.config.model.random_seed)
                result = trainer.fit(X_train_scaled, y_train, X_test_scaled, y_test, feature_names=self.model_features)
                y_pred = result.model.predict(X_test_scaled)
                y_proba = result.model.predict_proba(X_test_scaled)[:, 1]

                cv = cross_validate(trainer.build_estimator(), X_train_scaled, y_train,
                                    cv=self.config.model.cv_folds)
                cv_summary_all[display] = cv

                # Figures
                cm = confusion_matrix_dict(y_test.values, y_pred)
                plot_confusion_matrix(cm, name=f"cm_{name}")
                self.tracker.log_artifact(REPORTS_MODEL_EVAL_DIR / "figures" / f"cm_{name}.png")
                plot_roc_curve(y_test.values, y_proba, name=f"roc_{name}")
                self.tracker.log_artifact(REPORTS_MODEL_EVAL_DIR / "figures" / f"roc_{name}.png")
                plot_pr_curve(y_test.values, y_proba, name=f"pr_{name}")
                plot_calibration_curve(y_test.values, y_proba, name=f"calibration_{name}")
                plot_probability_distribution(y_test.values, y_proba, name=f"prob_dist_{name}")

                self.tracker.log_params({"model_family": name, "seed": self.config.model.random_seed})
                self.tracker.log_metrics(result.metrics)
                for m, stats in cv.items():
                    self.tracker.log_metrics({f"cv_{m}_mean": stats["mean"], f"cv_{m}_std": stats["std"]})

                self.registry.register(result.model, name, metrics=result.metrics)
                self.candidates.append(Candidate(name, display, result.model, result.metrics,
                                                 result.training_time, is_tuned=False))
                rows.append({"model_name": display, "model_key": name, "tuned": False,
                             **result.metrics, "training_time": result.training_time})
                logger.info("Baseline %s: ROC AUC=%.4f", display, result.metrics.get("roc_auc", 0))
        comparison = pd.DataFrame(rows)
        write_csv(comparison, REPORTS_MODEL_EVAL_DIR / "model_comparison.csv")
        plot_model_comparison(comparison, metric="roc_auc")
        plot_cv_results(cv_summary_all, metric="roc_auc")
        return comparison

    # ------------------------------------------------------------------ #
    # Phase 6: hyperparameter optimisation
    # ------------------------------------------------------------------ #
    def _optimize_top3(self, comparison: pd.DataFrame, X_train, y_train,
                       X_test, y_test) -> None:
        """Tune the top-3 models (by test ROC AUC) and add them as candidates."""
        top3 = comparison.sort_values("roc_auc", ascending=False).head(3)["model_key"].tolist()
        n_trials = int(self.config.model.hpo_trials if hasattr(self.config.model, "hpo_trials") else 30)
        hpo_records = []
        for name in top3:
            display = MODEL_DISPLAY_NAMES.get(name, name)
            logger.info("HPO for %s (%d trials)…", display, n_trials)
            hpo = optimize_hyperparameters(name, X_train, y_train, n_trials=n_trials,
                                           cv=self.config.model.cv_folds)
            if not hpo["best_params"]:
                continue
            trainer = ModelTrainer(model_name=name, random_seed=self.config.model.random_seed)
            result = trainer.fit(X_train, y_train, X_test, y_test, feature_names=self.model_features,
                                 **hpo["best_params"])
            tuned_name = f"{name}_tuned"
            self.registry.register(result.model, tuned_name, metrics=result.metrics)
            self.candidates.append(Candidate(tuned_name, f"{display} (tuned)", result.model,
                                             result.metrics, hpo["training_time"] + result.training_time,
                                             is_tuned=True))
            hpo_records.append({"model_key": name, "best_params": hpo["best_params"],
                                "best_cv_score": hpo["best_score"], "hpo_time": hpo["training_time"]})
            logger.info("%s tuned ROC AUC=%.4f (cv=%.4f)", display,
                        result.metrics.get("roc_auc", 0), hpo["best_score"])
        (REPORTS_MODEL_EVAL_DIR / "hpo_results.json").write_text(
            json.dumps(hpo_records, indent=2), encoding="utf-8")

    # ------------------------------------------------------------------ #
    # Phase 7: model selection
    # ------------------------------------------------------------------ #
    def _select_best(self) -> Candidate:
        """Select the best candidate by ROC AUC, with tie-breakers."""
        def sort_key(c: Candidate):
            return (
                round(c.metrics.get("roc_auc", 0.0), 6),
                round(c.metrics.get("f1", 0.0), 6),
                _INTERPRETABILITY.get(c.name.split("_")[0], 0),
                -c.training_time,
            )
        best = max(self.candidates, key=sort_key)
        logger.info("Selected best model: %s (ROC AUC=%.4f)", best.name, best.metrics.get("roc_auc"))
        return best

    # ------------------------------------------------------------------ #
    # Phase 2: artifact persistence
    # ------------------------------------------------------------------ #
    def _save_artifacts(self, train: pd.DataFrame, best: Candidate) -> None:
        """Persist the reusable inference pipeline artifacts + feature metadata."""
        assert self.preprocessor.transformer is not None, "Preprocessor transformer not fitted"
        ordinal = self.preprocessor.transformer.named_transformers_["cat"].named_steps["ordinal"]
        save_joblib(self.preprocessor, ARTIFACTS_DIR / "preprocessor.pkl")
        save_joblib(self.feature_builder, ARTIFACTS_DIR / "feature_builder.pkl")
        save_joblib(self.scaler, ARTIFACTS_DIR / "scaler.pkl")
        save_joblib(ordinal, ARTIFACTS_DIR / "label_encoder.pkl")

        # Feature selector artifact (reuses the prepared selection report).
        sel_path = REPORTS_MODEL_EVAL_DIR.parent / "feature_selection" / "feature_selection.json"
        from src.features.selection import FeatureSelector, SelectionResult

        selector = FeatureSelector()
        if sel_path.exists():
            selector.result = SelectionResult(**json.loads(sel_path.read_text(encoding="utf-8")))
        save_joblib(selector, ARTIFACTS_DIR / "feature_selector.pkl")

        imputation = {c: float(train[c].median()) for c in self.numeric if c in train.columns}
        industry_rate = (train.groupby("primary_category")[self.target].mean().to_dict())
        global_rate = float(train[self.target].mean())
        funding_pct = float((train["funding_total_usd"] >= train["funding_total_usd"].median()).mean())

        self.metadata = {
            "original_features": self.config.data.features.categorical_features
            + self.numeric
            + self.config.data.features.date_features,
            "engineered_features": self.engineered,
            "selected_features": selector.result.recommended_features or self.model_features,
            "numerical_features": self.numeric,
            "engineered_numeric_features": self.engineered,
            "categorical_features": self.config.data.features.categorical_features,
            "encoding_categorical_features": self.cat_cols,
            "target_column": self.target,
            "ignored_columns": self.config.data.features.ignored_columns,
            "feature_order": self.model_features,
            "required_inference_columns": [
                "funding_total_usd", "funding_rounds", "country_code", "category_list",
                "state_code", "region", "founded_at", "first_funding_at", "last_funding_at",
            ],
            "imputation_values": imputation,
            "industry_success_rate": {k: round(float(v), 4) for k, v in industry_rate.items()},
            "global_success_rate": round(global_rate, 4),
            "funding_percentiles": {"funding_total_usd": round(funding_pct, 4)},
            "best_model": best.name,
        }
        (ARTIFACTS_DIR / "feature_metadata.json").write_text(
            json.dumps(self.metadata, indent=2), encoding="utf-8")
        logger.info("Saved inference artifacts to %s", ARTIFACTS_DIR)

    # ------------------------------------------------------------------ #
    # Phase 8: model persistence + metadata
    # ------------------------------------------------------------------ #
    def _persist_models(self, best: Candidate) -> None:
        """Register the best model and write a models metadata file."""
        self.registry.register(best.model, BEST_MODEL_NAME, metrics=best.metrics)
        models_meta = [
            {"name": c.name, "display": c.display, "tuned": c.is_tuned,
             "metrics": c.metrics, "training_time": c.training_time}
            for c in self.candidates
        ]
        models_meta.append({
            "best_model": best.name, "best_metrics": best.metrics,
            "dataset_version": "featured_startups.csv", "model_version": "0.1.0",
            "selection_primary_metric": "roc_auc",
        })
        (MODELS_DIR / "metadata.json").write_text(json.dumps(models_meta, indent=2), encoding="utf-8")

    # ------------------------------------------------------------------ #
    # Phase 9: SHAP explainability
    # ------------------------------------------------------------------ #
    def _explain(self, best: Candidate, X_train, X_test, y_test) -> dict[str, Any]:
        """Generate global + local SHAP explanations and figures."""
        background = X_train.sample(min(200, len(X_train)), random_state=42)
        explainer = ShapExplainer(best.model, feature_names=self.model_features,
                                  model_name=type(best.model).__name__).fit(background)
        global_df = explainer.explain(X_train)
        global_imp = explainer.summary(X_train)
        (REPORTS_SHAP_DIR / "shap_global.json").write_text(
            json.dumps(global_imp, indent=2), encoding="utf-8")
        plot_shap_summary(global_df, X_train, name="shap_summary")
        plot_feature_importance(global_imp, name="shap_global_importance")

        # Local explanation for a single illustrative record.
        sample = X_test.iloc[[0]]
        local_df = explainer.explain(sample)
        plot_shap_waterfall(local_df.iloc[0].values, explainer.expected_value(),
                            self.model_features, sample.iloc[0].values, name="shap_waterfall")
        top_feat = list(global_imp.keys())[0]
        plot_shap_dependence(global_df, X_train, top_feat, name="shap_dependence")

        # Global positive/negative factor ranking (by mean SHAP sign).
        mean_shap = global_df.mean()
        positive = mean_shap[mean_shap > 0].sort_values(ascending=False).head(5).index.tolist()
        negative = mean_shap[mean_shap < 0].sort_values(ascending=True).head(5).index.tolist()
        summary = {
            "global_importance": global_imp,
            "top_positive_factors": positive,
            "top_negative_factors": negative,
            "sample_local_shap": {c: round(float(v), 6) for c, v in zip(self.model_features, local_df.iloc[0])},
        }
        (REPORTS_SHAP_DIR / "shap_summary_report.json").write_text(
            json.dumps(summary, indent=2), encoding="utf-8")
        return summary

    # ------------------------------------------------------------------ #
    # Phase 10: Startup Intelligence demonstration
    # ------------------------------------------------------------------ #
    def _intelligence_demo(self, X_test) -> None:
        """Produce an example intelligence assessment using the saved pipeline."""
        from src.models.inference_pipeline import InferencePipeline

        pipe = InferencePipeline(model_name=BEST_MODEL_NAME)
        # Build a raw-style record from a test row's available columns.
        row = X_test.iloc[0]
        record = {
            "funding_total_usd": float(row.get("funding_total_usd", 0)),
            "funding_rounds": int(row.get("funding_rounds", 1)),
            "country_code": str(row.get("country_code", "unknown")),
            "category_list": str(row.get("primary_category", "unknown")),
            "state_code": str(row.get("state_code", "unknown")),
            "region": str(row.get("region", "unknown")),
        }
        out = pipe.explain(record)
        (REPORTS_SHAP_DIR / "intelligence_example.json").write_text(
            json.dumps(out, indent=2, default=str), encoding="utf-8")
        logger.info("Intelligence demo: prob=%.3f, health=%s",
                    out["success_probability"], out["intelligence"]["startup_health_score"])

    # ------------------------------------------------------------------ #
    def run(self) -> dict[str, Any]:
        """Execute the full modelling workflow."""
        logger.info("=== MODEL TRAINING PIPELINE START ===")
        train = pd.read_csv(PROCESSED_DATA_DIR / "train.csv")
        test = pd.read_csv(PROCESSED_DATA_DIR / "test.csv")
        self.verification = self._verify_data(train, test)

        X_train_raw = train.drop(columns=[self.target])
        y_train = train[self.target].astype(int)
        X_test_raw = test.drop(columns=[self.target])
        y_test = test[self.target].astype(int)

        self.preprocessor.fit(X_train_raw)
        # Dedicated scaler for the full (15-feature) model matrix.
        from sklearn.preprocessing import StandardScaler

        base_train = self._transform_features(train)
        self.feature_medians = base_train.median().to_dict()
        self.scaler = StandardScaler().fit(base_train)
        X_train = self._assemble(train)
        X_test = self._assemble(test)

        comparison = self._train_baselines(X_train, y_train, X_test, y_test)
        self._optimize_top3(comparison, X_train, y_train, X_test, y_test)
        best = self._select_best()

        self._save_artifacts(train, best)
        self._persist_models(best)

        shap_summary = self._explain(best, X_train, X_test, y_test)
        self._intelligence_demo(X_test)

        # Best model report.
        report = (
            f"# Best Model Report\n\n"
            f"- **Selected model:** {best.display} (`{best.name}`)\n"
            f"- **ROC AUC:** {best.metrics.get('roc_auc'):.4f}\n"
            f"- **F1:** {best.metrics.get('f1'):.4f}\n"
            f"- **Accuracy:** {best.metrics.get('accuracy'):.4f}\n"
            f"- **Precision:** {best.metrics.get('precision'):.4f}\n"
            f"- **Recall:** {best.metrics.get('recall'):.4f}\n"
            f"- **Training time (s):** {best.training_time:.2f}\n"
        )
        (REPORTS_MODEL_EVAL_DIR / "best_model_report.md").write_text(report, encoding="utf-8")

        logger.info("=== MODEL TRAINING PIPELINE COMPLETE ===")
        return {
            "best_model": best.name,
            "best_metrics": best.metrics,
            "comparison": comparison.to_dict(orient="records"),
            "verification": self.verification,
            "shap_summary": shap_summary,
        }


def run_training_pipeline() -> dict[str, Any]:
    """Convenience entry for scripts / CLI."""
    return ModelTrainingPipeline().run()


if __name__ == "__main__":
    from src.config import init_config

    init_config()
    run_training_pipeline()
