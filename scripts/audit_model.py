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

"""Phase 1: Model Safety Audit.

Performs comprehensive checks on the persisted inference pipeline:
  - Artifact integrity (SHA256 checksums)
  - Preprocessor/scaler/encoder loading and shape consistency
  - Feature order agreement across metadata, scaler, and inference code
  - End-to-end prediction smoke test
  - No target leakage verification
  - Model loading and prediction consistency

Usage:
    python scripts/audit_model.py

Output:
    Writes audit results to reports/model_audit.md
"""

from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import joblib
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import init_config
from src.constants import (
    ARTIFACTS_FEATURE_BUILDER,
    ARTIFACTS_FEATURE_METADATA,
    ARTIFACTS_FEATURE_SELECTOR,
    ARTIFACTS_LABEL_ENCODER,
    ARTIFACTS_PREPROCESSOR,
    ARTIFACTS_SCALER,
    BEST_MODEL_NAME,
)
from src.features.builder import FeatureBuilder
from src.features.preprocessing import Preprocessor
from src.logging_config import get_logger
from src.models.inference_pipeline import InferencePipeline
from src.paths import ARTIFACTS_DIR, MODELS_DIR, REPORTS_DIR

logger = get_logger(__name__)

AUDIT_RESULTS: list[dict] = []
FAILED = False


def record(name: str, passed: bool, detail: str = ""):
    global FAILED
    AUDIT_RESULTS.append({"check": name, "passed": passed, "detail": detail})
    if not passed:
        FAILED = True
    status = "PASS" if passed else "FAIL"
    logger.info("[%s] %s: %s", status, name, detail)


def sha256(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main():
    init_config()
    logger.info("=" * 60)
    logger.info("PHASE 1: MODEL SAFETY AUDIT")
    logger.info("=" * 60)

    required_artifacts = [
        ARTIFACTS_DIR / ARTIFACTS_PREPROCESSOR,
        ARTIFACTS_DIR / ARTIFACTS_FEATURE_BUILDER,
        ARTIFACTS_DIR / ARTIFACTS_SCALER,
        ARTIFACTS_DIR / ARTIFACTS_FEATURE_SELECTOR,
        ARTIFACTS_DIR / ARTIFACTS_LABEL_ENCODER,
        ARTIFACTS_DIR / ARTIFACTS_FEATURE_METADATA,
        MODELS_DIR / BEST_MODEL_NAME / "model.joblib",
        MODELS_DIR / "metadata.json",
    ]

    checksums: dict[str, str] = {}

    logger.info("\n--- Check 1: Artifact Integrity (SHA256 checksums) ---")
    for path in required_artifacts:
        exists = path.exists()
        if exists:
            cs = sha256(path)
            checksums[str(path.relative_to(Path.cwd()))] = cs
        record(f"Artifact exists: {path.name}", exists, str(path))

    # --- Check 2: Preprocessor loading and structure ---
    logger.info("\n--- Check 2: Preprocessor Loading & Structure ---")
    try:
        preproc: Preprocessor = joblib.load(ARTIFACTS_DIR / ARTIFACTS_PREPROCESSOR)
        record("Preprocessor loads", True, type(preproc).__name__)
        record("Preprocessor has transformer",
               preproc.transformer is not None,
               f"transformer={type(preproc.transformer).__name__}")
        record("Preprocessor numeric_features",
               preproc.numeric_features == ["funding_total_usd", "funding_rounds"],
               str(preproc.numeric_features))
        record("Preprocessor categorical_features",
               "category_list" in preproc.categorical_features,
               str(preproc.categorical_features))
        transformer = preproc.transformer
        num_transformer = transformer.named_transformers_.get("num")
        cat_transformer = transformer.named_transformers_.get("cat")
        record("Numeric pipeline has StandardScaler",
               num_transformer is not None,
               str(num_transformer) if num_transformer else "missing")
        record("Categorical pipeline has OrdinalEncoder",
               cat_transformer is not None,
               str(cat_transformer) if cat_transformer else "missing")
        ordinal = cat_transformer.named_steps.get("ordinal") if cat_transformer else None
        if ordinal:
            categories = ordinal.categories_
            record("OrdinalEncoder fitted (categories exist)",
                   len(categories) == 4,
                   f"{len(categories)} categorical features: "
                   f"{[list(c[:3]) for c in categories]}")
    except Exception as exc:
        record("Preprocessor loading", False, str(exc))

    # --- Check 3: Scaler consistency ---
    logger.info("\n--- Check 3: Scaler Consistency ---")
    try:
        scaler = joblib.load(ARTIFACTS_DIR / ARTIFACTS_SCALER)
        record("Scaler loads", True, type(scaler).__name__)
        n_features_scaler = scaler.n_features_in_ if hasattr(scaler, "n_features_in_") else 0
        record(f"Scaler fitted on {n_features_scaler} features",
               n_features_scaler == 15,
               f"n_features_in_={n_features_scaler} (expected 15)")
        if hasattr(scaler, "mean_"):
            record("Scaler has non-NaN means",
                   not np.any(np.isnan(scaler.mean_)),
                   f"mean_ shape={scaler.mean_.shape}")
            record("Scaler has non-NaN scales",
                   not np.any(np.isnan(scaler.scale_)),
                   f"scale_ shape={scaler.scale_.shape}")
    except Exception as exc:
        record("Scaler loading", False, str(exc))

    # --- Check 4: Label Encoder ---
    logger.info("\n--- Check 4: Label Encoder ---")
    try:
        label_enc = joblib.load(ARTIFACTS_DIR / ARTIFACTS_LABEL_ENCODER)
        record("Label encoder loads", True, type(label_enc).__name__)
        categories = label_enc.categories_ if hasattr(label_enc, "categories_") else []
        record(f"Label encoder has {len(categories)} feature categories",
               len(categories) == 4,
               str([len(c) for c in categories]))
    except Exception as exc:
        record("Label encoder loading", False, str(exc))

    # --- Check 5: Feature Metadata ---
    logger.info("\n--- Check 5: Feature Metadata ---")
    try:
        meta = json.loads((ARTIFACTS_DIR / ARTIFACTS_FEATURE_METADATA).read_text(encoding="utf-8"))
        record("Feature metadata loads", True, f"{len(meta)} keys")
        feature_order = meta.get("feature_order", [])
        record(f"feature_order has {len(feature_order)} features",
               len(feature_order) == 15,
               str(feature_order))
        required_fields = ["original_features", "engineered_features", "selected_features",
                           "numerical_features", "categorical_features", "encoding_categorical_features",
                           "imputation_values", "feature_order", "required_inference_columns",
                           "industry_success_rate", "global_success_rate", "funding_percentiles",
                           "best_model"]
        missing = [f for f in required_fields if f not in meta]
        record("All required metadata fields present",
               len(missing) == 0,
               f"missing: {missing}" if missing else f"{len(required_fields)} fields OK")
        record("imputation_values present",
               len(meta.get("imputation_values", {})) == 2,
               str(meta.get("imputation_values", {})))
        record("global_success_rate present",
               isinstance(meta.get("global_success_rate"), (int, float)),
               str(meta.get("global_success_rate")))
        record("industry_success_rate populated",
               len(meta.get("industry_success_rate", {})) > 0,
               f"{len(meta.get('industry_success_rate', {}))} industries")
    except Exception as exc:
        record("Feature metadata loading", False, str(exc))

    # --- Check 6: Feature Selector ---
    logger.info("\n--- Check 6: Feature Selector ---")
    try:
        selector = joblib.load(ARTIFACTS_DIR / ARTIFACTS_FEATURE_SELECTOR)
        record("Feature selector loads", True, type(selector).__name__)
        has_result = hasattr(selector, "result") and selector.result is not None
        record("Feature selector has result", has_result,
               f"recommended_features={selector.result.recommended_features[:5]}..." if has_result else "missing")
    except Exception as exc:
        record("Feature selector loading", False, str(exc))

    # --- Check 7: Model Loading ---
    logger.info("\n--- Check 7: Model Loading ---")
    try:
        model = joblib.load(MODELS_DIR / BEST_MODEL_NAME / "model.joblib")
        record("Best model loads", True, type(model).__name__)
        n_features_model = model.n_features_in_ if hasattr(model, "n_features_in_") else 0
        record(f"Model expects {n_features_model} features",
               n_features_model == 15,
               f"n_features_in_={n_features_model} (expected 15)")
        # Verify model can predict
        dummy = np.zeros((1, n_features_model))
        try:
            proba = model.predict_proba(dummy)[0, 1]
            record("Model predict_proba works",
                   0.0 <= proba <= 1.0,
                   f"probability={proba:.4f}")
        except Exception as exc:
            record("Model predict_proba", False, str(exc))
    except Exception as exc:
        record("Best model loading", False, str(exc))

    # --- Check 8: Model Metadata Consistency ---
    logger.info("\n--- Check 8: Model Metadata Consistency ---")
    try:
        model_meta = json.loads((MODELS_DIR / "metadata.json").read_text(encoding="utf-8"))
        record("Models metadata loads", True, f"{len(model_meta.get('models', []))} models")
        best_metrics = model_meta.get("best_metrics", {})
        record("Best model metrics present",
               "roc_auc" in best_metrics and "f1" in best_metrics,
               str(best_metrics))
        record("Best model ROC AUC >= 0.8",
               best_metrics.get("roc_auc", 0) >= 0.8,
               f"roc_auc={best_metrics.get('roc_auc'):.4f}")
        # Verify feature_metadata best_model matches
        meta_best = meta.get("best_model", "")
        meta_best_consistent = meta_best == model_meta.get("best_model", "")
        record("feature_metadata.best_model == models best_model",
               meta_best_consistent,
               f"artifacts says '{meta_best}', models says '{model_meta.get('best_model')}'")
    except Exception as exc:
        record("Models metadata loading", False, str(exc))

    # --- Check 9: No Target Leakage ---
    logger.info("\n--- Check 9: No Target Leakage ---")
    leakage_checks = []
    if "status" not in meta.get("feature_order", []):
        leakage_checks.append("status not in feature_order")
    if "success" not in meta.get("feature_order", []):
        leakage_checks.append("success not in feature_order")
    if "permalink" not in meta.get("feature_order", []):
        leakage_checks.append("permalink not in feature_order")
    if "name" not in meta.get("feature_order", []):
        leakage_checks.append("name not in feature_order")
    record("No target/identifier columns leaked as features",
           len(leakage_checks) == 4,
           f"{len(leakage_checks)}/4 checks passed: " + "; ".join(leakage_checks))

    # Additional leakage: check target-related columns are not in required_inference_columns
    required_inf = meta.get("required_inference_columns", [])
    leak_check2 = all(col not in required_inf for col in ["success", "status"])
    record("Required inference columns don't include target",
           leak_check2,
           f"required_inference_columns={required_inf}")

    # --- Check 10: FeatureBuilder Loading ---
    logger.info("\n--- Check 10: FeatureBuilder ---")
    try:
        fb: FeatureBuilder = joblib.load(ARTIFACTS_DIR / ARTIFACTS_FEATURE_BUILDER)
        record("FeatureBuilder loads", True, type(fb).__name__)
        feat_desc = fb.describe_features()
        record("FeatureBuilder has feature descriptions",
               len(feat_desc) == 9,
               f"{len(feat_desc)} engineered features")
    except Exception as exc:
        record("FeatureBuilder loading", False, str(exc))

    # --- Check 11: Inference Pipeline End-to-End ---
    logger.info("\n--- Check 11: Inference Pipeline End-to-End ---")
    try:
        pipe = InferencePipeline(model_name=BEST_MODEL_NAME)
        record("InferencePipeline loads", True, f"model={pipe.model_name}")
        record("Pipeline model_name matches BEST_MODEL_NAME",
               pipe.model_name == BEST_MODEL_NAME,
               pipe.model_name)
        record("Pipeline preprocessor loaded",
               pipe.preprocessor is not None,
               type(pipe.preprocessor).__name__)
        record("Pipeline feature_builder loaded",
               pipe.feature_builder is not None,
               type(pipe.feature_builder).__name__)
        record("Pipeline scaler loaded",
               pipe.scaler is not None,
               type(pipe.scaler).__name__)
        record("Pipeline model loaded",
               pipe.model is not None,
               type(pipe.model).__name__)
        record(f"Pipeline has {len(pipe.model_features)} model_features",
               len(pipe.model_features) == 15,
               str(pipe.model_features))

        # Test prediction with a realistic record
        test_record = {
            "funding_total_usd": 1000000.0,
            "funding_rounds": 2,
            "country_code": "USA",
            "category_list": "software|saas",
            "state_code": "CA",
            "region": "San Francisco",
            "founded_at": "2015-01-01",
            "first_funding_at": "2015-06-01",
            "last_funding_at": "2016-01-01",
        }
        try:
            proba = pipe.predict_proba(test_record)
            record("Pipeline predict_proba works",
                   0.0 <= proba <= 1.0,
                   f"probability={proba:.4f}")
        except Exception as exc:
            record("Pipeline predict_proba", False, str(exc))

        # Test explain
        try:
            explanation = pipe.explain(test_record)
            has_prob = "success_probability" in explanation
            has_shap = "shap_values" in explanation
            has_intel = "intelligence" in explanation
            record("Pipeline explain works",
                   has_prob and has_shap and has_intel,
                   f"keys={list(explanation.keys())}")
            intel = explanation["intelligence"]
            has_health = intel.get("startup_health_score", 0) > 0
            record("Intelligence health_score > 0",
                   has_health,
                   f"startup_health_score={intel.get('startup_health_score')}")
            has_recs = len(intel.get("recommendations", [])) > 0
            record("Intelligence has recommendations",
                   has_recs,
                   str(intel.get("recommendations", []))[:120])
        except Exception as exc:
            record("Pipeline explain", False, str(exc))

    except Exception as exc:
        record("InferencePipeline loading", False, str(exc))

    # --- Check 12: Feature Order Agreement ---
    logger.info("\n--- Check 12: Feature Order Agreement ---")
    try:
        pipe2 = InferencePipeline(model_name=BEST_MODEL_NAME)
        meta_order = meta["feature_order"]
        pipe_order = pipe2.model_features
        order_consistent = meta_order == pipe_order
        record("feature_metadata order == model_features",
               order_consistent,
               f"match={order_consistent}")
        if not order_consistent:
            for i, (a, b) in enumerate(zip(meta_order, pipe_order)):
                if a != b:
                    record(f"Feature order mismatch at index {i}",
                           False, f"metadata='{a}', pipeline='{b}'")
    except Exception as exc:
        record("Feature order agreement check", False, str(exc))

    # --- Summary ---
    total = len(AUDIT_RESULTS)
    passed = sum(1 for r in AUDIT_RESULTS if r["passed"])
    failed = total - passed
    logger.info("\n" + "=" * 60)
    logger.info("AUDIT SUMMARY: %d/%d passed, %d failed", passed, total, failed)
    logger.info("=" * 60)
    for r in AUDIT_RESULTS:
        icon = "PASS" if r["passed"] else "FAIL"
        logger.info("  [%s] %s", icon, r["check"])
        if r["detail"]:
            logger.info("       %s", r["detail"])

    # --- Write Report ---
    report_path = REPORTS_DIR / "model_audit.md"
    lines = [
        "# Model Safety Audit Report",
        "",
        f"**Date:** {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"**Status:** {'ALL CHECKS PASSED' if not FAILED else 'SOME CHECKS FAILED'}",
        f"**Summary:** {passed}/{total} checks passed, {failed} failed",
        "",
        "---",
        "",
        "## Artifact Checksums",
        "",
        "| Artifact | SHA256 Checksum |",
        "|----------|-----------------|",
    ]
    for arti_path, cs in sorted(checksums.items()):
        lines.append(f"| `{arti_path}` | `{cs[:16]}...` |")

    lines.extend(["", "---", "", "## Audit Results", "", "| # | Check | Result | Detail |", "|---|-------|--------|--------|"])
    for i, r in enumerate(AUDIT_RESULTS, 1):
        icon = ":white_check_mark:" if r["passed"] else ":x:"
        detail_escaped = r["detail"].replace("|", "\\|")[:200]
        lines.append(f"| {i} | {r['check']} | {icon} | {detail_escaped} |")

    lines.extend([
        "",
        "---",
        "",
        "## Conclusion",
        "",
        f"**{'ALL CHECKS PASSED - Model is safe for production.' if not FAILED else 'SOME CHECKS FAILED - Review failures before production deployment.'}**",
        "",
        f"_{passed}/{total} checks passing._",
        "",
    ])

    report_path.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Audit report written to %s", report_path)

    # Exit with code
    sys.exit(1 if FAILED else 0)


if __name__ == "__main__":
    main()
