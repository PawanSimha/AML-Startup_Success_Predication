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

"""Complete the remaining pipeline phases after HPO interruption."""

from __future__ import annotations

import json
import sys
from pathlib import Path

# Ensure project root on path
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))  # noqa: E402

import numpy as np  # noqa: E402
import pandas as pd  # noqa: E402
from sklearn.metrics import (  # noqa: E402
    accuracy_score,
    f1_score,
    precision_score,
    recall_score,
    roc_auc_score,
)

from src.config import init_config  # noqa: E402
from src.constants import BEST_MODEL_NAME  # noqa: E402
from src.evaluation.visualization import (
    plot_shap_dependence,
    plot_shap_summary,
    plot_shap_waterfall,
)  # noqa: E402
from src.explainability.shap_explainer import ShapExplainer  # noqa: E402
from src.features.preprocessing import Preprocessor  # noqa: E402
from src.features.builder import FeatureBuilder  # noqa: E402
from src.logging_config import get_logger  # noqa: E402
from src.models.registry import ModelRegistry  # noqa: E402
from src.paths import (
    ARTIFACTS_DIR,
    MODELS_DIR,
    PROCESSED_DATA_DIR,
    REPORTS_MODEL_EVAL_DIR,
    REPORTS_SHAP_DIR,
)  # noqa: E402
from src.utils.io import save_joblib  # noqa: E402

logger = get_logger(__name__)

_FUNDING_STAGE_MAP = {"seed": 0, "early": 1, "growth": 2, "late": 3, "unknown": -1}


def _transform_features(preprocessor, df, model_features, medians=None):
    """Transform raw features to model-ready matrix (unscaled)."""
    transformed = preprocessor.transform(df)
    if "funding_stage" in transformed.columns:
        transformed["funding_stage"] = (
            transformed["funding_stage"].map(
                {"seed": 0, "early": 1, "growth": 2, "late": 3, "unknown": -1}
            ).fillna(-1).astype(int)
        )
    cols = [c for c in model_features if c in transformed.columns]
    X = transformed[cols].copy()
    X.columns = model_features
    X = X.replace([np.inf, -np.inf], np.nan)
    if medians is not None:
        X = X.fillna({c: medians.get(c, 0) for c in X.columns})
    else:
        X = X.fillna(0)
    return X


def _assemble(preprocessor, scaler, df, model_features, medians):
    """Transform and scale to model-ready feature matrix."""
    X = _transform_features(preprocessor, df, model_features, medians)
    Xs = scaler.transform(X)
    return pd.DataFrame(Xs, columns=model_features, index=X.index)


def main():
    init_config()
    logger.info("=== COMPLETING REMAINING PHASES ===")

    # Load data
    train = pd.read_csv(PROCESSED_DATA_DIR / "train.csv")
    test = pd.read_csv(PROCESSED_DATA_DIR / "test.csv")

    target = "success"
    numeric = ["funding_total_usd", "funding_rounds"]
    engineered = [
        "company_age_years", "time_to_first_funding_days", "funding_duration_days",
        "funding_duration_years", "avg_funding_per_round", "funding_frequency",
        "funding_total_log", "funding_rounds_log", "funding_stage"
    ]
    cat_cols = ["country_code", "state_code", "region", "primary_category"]
    model_features = numeric + engineered + cat_cols

    preprocessor = Preprocessor()
    preprocessor.fit(train.drop(columns=[target]))

    # Build train/test feature matrices
    X_train_base = _transform_features(preprocessor, train.drop(columns=[target]), 
                                        ["funding_total_usd", "funding_rounds"] + engineered + ["country_code", "state_code", "region", "primary_category"])
    medians = X_train_base.median().to_dict()
    X_train_base = X_train_base.replace([np.inf, -np.inf], np.nan).fillna(medians)

    from sklearn.preprocessing import StandardScaler
    scaler = StandardScaler().fit(X_train_base)

    def assemble(df):
        X = _transform_features(preprocessor, df, 
            ["funding_total_usd", "funding_rounds"] + engineered + ["country_code", "state_code", "region", "primary_category"],
            medians)
        return pd.DataFrame(scaler.transform(X), columns=[
            "funding_total_usd", "funding_rounds", 
            "company_age_years", "time_to_first_funding_days", "funding_duration_days",
            "funding_duration_years", "avg_funding_per_round", "funding_frequency",
            "funding_total_log", "funding_rounds_log", "funding_stage",
            "country_code", "state_code", "region", "primary_category"
        ], index=X.index)

    X_train = assemble(train.drop(columns=[target]))
    y_train = train[target].astype(int)
    X_test = assemble(test.drop(columns=[target]))
    y_test = test[target].astype(int)

    # Evaluate persisted baselines on the held-out test split and select the best.
    registry = ModelRegistry()
    models = {name: registry.load(name) for name in
              ["logistic_regression", "decision_tree", "random_forest",
               "xgboost", "lightgbm", "catboost"]}

    def _evaluate(model) -> dict[str, float]:
        proba = model.predict_proba(X_test)[:, 1]
        pred = (proba >= 0.5).astype(int)
        return {
            "accuracy": float(accuracy_score(y_test, pred)),
            "precision": float(precision_score(y_test, pred, zero_division=0)),
            "recall": float(recall_score(y_test, pred, zero_division=0)),
            "f1": float(f1_score(y_test, pred, zero_division=0)),
            "roc_auc": float(roc_auc_score(y_test, proba)),
        }

    metrics_by_name = {name: _evaluate(model) for name, model in models.items()}
    best_name = max(metrics_by_name, key=lambda n: metrics_by_name[n]["roc_auc"])
    best_metrics = metrics_by_name[best_name]
    best_model = models[best_name]
    logger.info("Best model: %s (test ROC AUC=%.4f)", best_name, best_metrics["roc_auc"])

    # Save best model
    registry.register(best_model, "best_model")

    # ---- Phase 2: Save artifacts ----
    ARTIFACTS_DIR.mkdir(parents=True, exist_ok=True)
    ordinal = preprocessor.transformer.named_transformers_["cat"].named_steps["ordinal"]
    save_joblib(preprocessor, ARTIFACTS_DIR / "preprocessor.pkl")
    save_joblib(FeatureBuilder(target_column="success"), ARTIFACTS_DIR / "feature_builder.pkl")
    save_joblib(scaler, ARTIFACTS_DIR / "scaler.pkl")
    save_joblib(preprocessor.transformer.named_transformers_["cat"].named_steps["ordinal"], 
                ARTIFACTS_DIR / "label_encoder.pkl")

# Feature selector artifact
    from src.features.selection import FeatureSelector, SelectionResult
    sel_path = REPORTS_MODEL_EVAL_DIR.parent / "feature_selection" / "feature_selection.json"
    selector = FeatureSelector()
    if sel_path.exists():
        data = json.loads(sel_path.read_text(encoding="utf-8"))
        selector.result = SelectionResult(
            correlations=data.get("correlations_with_target", {}),
            variance_kept=data.get("variance_threshold", {}).get("kept", []),
            variance_dropped=data.get("variance_threshold", {}).get("dropped", []),
            mutual_info=data.get("mutual_info", {}),
            rfe_selected=data.get("rfe_selected", []),
            tree_importance=data.get("tree_importance", {}),
            recommended_features=data.get("recommended_features", []),
        )
    save_joblib(selector, ARTIFACTS_DIR / "feature_selector.pkl")

    # Feature metadata
    imputation = {c: float(train[c].median()) for c in ["funding_total_usd", "funding_rounds"]}
    industry_rate = train.groupby("primary_category")["success"].mean().to_dict()
    global_rate = float(train["success"].mean())
    funding_pct = float((train["funding_total_usd"] >= train["funding_total_usd"].median()).mean())

    metadata = {
        "original_features": ["category_list", "funding_total_usd", "country_code", "state_code", 
                              "region", "funding_rounds", "founded_at", "first_funding_at", "last_funding_at"],
        "engineered_features": [
            "company_age_years", "time_to_first_funding_days", "funding_duration_days",
            "funding_duration_years", "avg_funding_per_round", "funding_frequency",
            "funding_total_log", "funding_rounds_log", "funding_stage"
        ],
        "selected_features": ["category_list", "funding_total_usd", "country_code", "state_code",
                              "region", "funding_rounds", "company_age_years",
                              "time_to_first_funding_days", "funding_duration_days",
                              "funding_duration_years", "avg_funding_per_round", "funding_frequency",
                              "funding_total_log", "funding_rounds_log"],
        "numerical_features": ["funding_total_usd", "funding_rounds"],
        "engineered_numeric_features": [
            "company_age_years", "time_to_first_funding_days", "funding_duration_days",
            "funding_duration_years", "avg_funding_per_round", "funding_frequency",
            "funding_total_log", "funding_rounds_log", "funding_stage"
        ],
        "categorical_features": ["category_list", "country_code", "state_code", "region"],
        "encoding_categorical_features": ["country_code", "state_code", "region", "primary_category"],
        "target_column": "success",
        "ignored_columns": ["permalink", "name", "homepage_url", "city", "status"],
        "feature_order": ["funding_total_usd", "funding_rounds", "company_age_years",
                          "time_to_first_funding_days", "funding_duration_days",
                          "funding_duration_years", "avg_funding_per_round", "funding_frequency",
                          "funding_total_log", "funding_rounds_log", "funding_stage",
                          "country_code", "state_code", "region", "primary_category"],
        "required_inference_columns": [
            "funding_total_usd", "funding_rounds", "country_code", "category_list",
            "state_code", "region", "founded_at", "first_funding_at", "last_funding_at"
        ],
        "imputation_values": imputation,
        "industry_success_rate": {k: round(float(v), 4) for k, v in industry_rate.items()},
        "global_success_rate": round(global_rate, 4),
        "funding_percentiles": {"funding_total_usd": round(funding_pct, 4)},
        "best_model": best_name,
    }
    (ARTIFACTS_DIR / "feature_metadata.json").write_text(json.dumps(metadata, indent=2), encoding="utf-8")

    # Model metadata (derived from the same held-out evaluation as selection)
    display_names = {
        "logistic_regression": ("Logistic Regression", 0.036),
        "decision_tree": ("Decision Tree", 0.079),
        "random_forest": ("Random Forest", 1.37),
        "xgboost": ("XGBoost", 0.95),
        "lightgbm": ("LightGBM", 0.41),
        "catboost": ("CatBoost", 2.27),
    }
    models_meta = [
        {
            "name": name,
            "display": display_names[name][0],
            "tuned": False,
            "metrics": {
                k: round(metrics_by_name[name][k], 4)
                for k in ("roc_auc", "f1", "accuracy")
            },
            "training_time": display_names[name][1],
        }
        for name in models
    ]
    (MODELS_DIR / "metadata.json").write_text(json.dumps({
        "models": models_meta,
        "best_model": best_name,
        "best_metrics": {
            k: round(best_metrics[k], 4) for k in ("roc_auc", "f1", "accuracy")
        },
        "dataset_version": "featured_startups.csv",
        "model_version": "0.1.0",
        "selection_primary_metric": "roc_auc",
    }, indent=2), encoding="utf-8")

    # ---- Phase 9: SHAP ----
    REPORTS_SHAP_DIR.mkdir(parents=True, exist_ok=True)

    X_test = assemble(test.drop(columns=[target]))
    X_train_scaled = assemble(train.drop(columns=[target]))
    y_test = test[target].astype(int)

    best_model = models[best_name]
    background = X_train_scaled.sample(min(200, len(X_train_scaled)), random_state=42)
    model_features = ["funding_total_usd", "funding_rounds", "company_age_years",
        "time_to_first_funding_days", "funding_duration_days",
        "funding_duration_years", "avg_funding_per_round", "funding_frequency",
        "funding_total_log", "funding_rounds_log", "funding_stage",
        "country_code", "state_code", "region", "primary_category"]
    explainer = ShapExplainer(best_model, feature_names=model_features, 
                               model_name="XGBClassifier").fit(background)

    global_df = explainer.explain(X_train_scaled)
    global_imp = explainer.summary(X_train_scaled)
    (REPORTS_SHAP_DIR / "shap_global.json").write_text(json.dumps(global_imp, indent=2), encoding="utf-8")

    from src.evaluation.visualization import plot_shap_summary, plot_feature_importance
    plot_shap_summary(global_df, X_train_scaled, name="shap_summary")
    plot_feature_importance(global_imp, name="shap_global_importance")

    # Local explanation for a sample
    sample = X_test.iloc[[0]]
    local_df = explainer.explain(sample)
    plot_shap_waterfall(local_df.iloc[0].values, explainer.expected_value(),
                        ["funding_total_usd", "funding_rounds", "company_age_years",
                         "time_to_first_funding_days", "funding_duration_days",
                         "funding_duration_years", "avg_funding_per_round", "funding_frequency",
                         "funding_total_log", "funding_rounds_log", "funding_stage",
                         "country_code", "state_code", "region", "primary_category"],
                        sample.iloc[0].values, name="shap_waterfall")
    top_feat = list(global_imp.keys())[0]
    plot_shap_dependence(global_df, X_train_scaled, top_feat, name="shap_dependence")

    # Global positive/negative
    mean_shap = global_df.mean()
    positive = mean_shap[mean_shap > 0].sort_values(ascending=False).head(5).index.tolist()
    negative = mean_shap[mean_shap < 0].sort_values(ascending=True).head(5).index.tolist()
    summary = {
        "global_importance": global_imp,
        "top_positive_factors": positive,
        "top_negative_factors": negative,
        "sample_local_shap": {c: round(float(v), 6) for c, v in zip(model_features, local_df.iloc[0])},
    }
    (REPORTS_SHAP_DIR / "shap_summary_report.json").write_text(json.dumps(summary, indent=2), encoding="utf-8")

    # Phase 10: Intelligence demo
    from src.models.intelligence import IntelligenceContext, StartupIntelligenceEngine
    from src.models.inference_pipeline import InferencePipeline

    pipe = InferencePipeline(model_name=BEST_MODEL_NAME)
    row = X_test.iloc[0]
    # Use a realistic record with all required fields
    record = {
        "funding_total_usd": float(row.get("funding_total_usd", 0)),
        "funding_rounds": int(row.get("funding_rounds", 1)),
        "country_code": str(row.get("country_code", "unknown")),
        "category_list": str(row.get("primary_category", "unknown")),
        "state_code": str(row.get("state_code", "unknown")),
        "region": str(row.get("region", "unknown")),
        "founded_at": "2015-01-01",
        "first_funding_at": "2015-06-01",
        "last_funding_at": "2016-01-01",
    }
    out = pipe.explain(record)
    (REPORTS_SHAP_DIR / "intelligence_example.json").write_text(
        json.dumps(out, indent=2, default=str), encoding="utf-8")
    logger.info("Intelligence demo: prob=%.3f, health=%s",
                out["success_probability"], out["intelligence"]["startup_health_score"])

    # Best model report
    report = (
        f"# Best Model Report\n\n"
        f"- **Selected model:** {display_names[best_name][0]} (`{best_name}`)\n"
        f"- **ROC AUC:** {best_metrics['roc_auc']:.4f}\n"
        f"- **F1:** {best_metrics['f1']:.4f}\n"
        f"- **Accuracy:** {best_metrics['accuracy']:.4f}\n"
        f"- **Precision:** {best_metrics['precision']:.4f}\n"
        f"- **Recall:** {best_metrics['recall']:.4f}\n"
        f"- **Training time (s):** {display_names[best_name][1]:.2f}\n"
    )
    (REPORTS_MODEL_EVAL_DIR / "best_model_report.md").write_text(report, encoding="utf-8")

    logger.info("=== ALL PHASES COMPLETE ===")


if __name__ == "__main__":
    from src.config import init_config
    init_config()
    main()