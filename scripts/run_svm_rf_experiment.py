#!/usr/bin/env python
"""Run SVM + Random Forest baseline + HPO experiment.

Loads the prepared data (train.csv / test.csv), encodes categoricals with
OrdinalEncoder + scales numerics with StandardScaler, then trains/evaluates
both models and tunes with Optuna (5-fold CV, accuracy scoring).
Reports saved to reports/experiments/. Does NOT modify models/best_model,
artifacts/, or the production pipeline.
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.impute import SimpleImputer
from sklearn.preprocessing import OrdinalEncoder, StandardScaler
from sklearn.pipeline import Pipeline
from sklearn.svm import SVC
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    balanced_accuracy_score, matthews_corrcoef, roc_auc_score,
)
from sklearn.model_selection import StratifiedKFold, cross_val_score

# Project import
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import get_config, init_config
from src.constants import RANDOM_SEED, SUPPORTED_MODELS, MODEL_DISPLAY_NAMES
from src.paths import PROCESSED_DATA_DIR, REPORTS_DIR
from src.utils.io import write_csv

# ── Paths ──────────────────────────────────────────────────────────────
REPORTS_EXPERIMENTS_DIR = REPORTS_DIR / "experiments"
DATA_DIR = Path("datasets/processed")
TRAIN_PATH = DATA_DIR / "train.csv"
TEST_PATH = DATA_DIR / "test.csv"

# ── Helpers ──────────────────────────────────────────────────────────────

def save_report_json(path: Path, data: dict) -> None:
    REPORTS_EXPERIMENTS_DIR.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(data, indent=2), encoding="utf-8")
    # Also write a pretty Markdown summary
    md_path = path.with_suffix(".md")
    lines = [
        f"# {path.stem.replace('_', ' ').title()}",
        "",
        f"- **Dataset**: {data['dataset_info']}",
        f"- **Seed**: {data['seed']}",
        f"- **Splits**: train={data['train_size']}, test={data['test_size']}",
        "",
        "## Model Comparison Table",
        "",
        "| Model | Accuracy | ROC-AUC | F1 | Balanced Acc | MCC | Training (s) |",
        "|---|---|---|---|---|---|---|",
    ]
    for mdl in data["models"]:
        row = mdl["baseline_metrics"]
        lines.append(
            f"| {mdl['name']} | {row['accuracy']:.4f} | {row['roc_auc']:.4f} | "
            f"{row['f1']:.4f} | {row['balanced_accuracy']:.4f} | {row['mcc']:.4f} | "
            f"{mdl['hpo_time']:.2f} |"
        )
    lines.append("")
    lines.append("## Tuning Improvements")
    for mdl in data["models"]:
        baseline = mdl["baseline_metrics"]
        tuned = mdl["tuned_metrics"]
        acc_delta = tuned["accuracy"] - baseline["accuracy"]
        auc_delta = tuned["roc_auc"] - baseline["roc_auc"]
        lines.append(
            f"- **{mdl['name']}**: Accuracy {'+' if acc_delta >= 0 else ''}{acc_delta:+.4f} pp, "
            f"ROC-AUC {'+' if auc_delta >= 0 else ''}{auc_delta:+.4f}"
        )
    md_path.write_text("\n".join(lines), encoding="utf-8")
    print(f"Wrote reports: {path} + {md_path}")


def evaluate_model(y_true, y_prob, y_pred):
    """Compute metric dict for a model's test-set predictions."""
    return {
        "accuracy": float(accuracy_score(y_true, y_pred)),
        "precision": float(precision_score(y_true, y_pred, zero_division=0)),
        "recall": float(recall_score(y_true, y_pred, zero_division=0)),
        "f1": float(f1_score(y_true, y_pred, zero_division=0)),
        "balanced_accuracy": float(balanced_accuracy_score(y_true, y_pred)),
        "mcc": float(matthews_corrcoef(y_true, y_pred)),
        "roc_auc": float(roc_auc_score(y_true, y_prob)),
    }


def cross_validate_model(model, X, y, cv, scoring="accuracy"):
    """Run CV and return mean +- std for requested scoring + roc_auc."""
    scores = cross_val_score(model, X, y, cv=cv, scoring=scoring, n_jobs=-1)
    roc_auc_scores = cross_val_score(model, X, y, cv=cv, scoring="roc_auc", n_jobs=-1)
    return {
        f"{scoring}_mean": float(scores.mean()),
        f"{scoring}_std": float(scores.std()),
        "roc_auc_mean": float(roc_auc_scores.mean()),
        "roc_auc_std": float(roc_auc_scores.std()),
    }


def make_X_y(df):
    """Return X DataFrame and y Series."""
    target = "success"
    y = df[target].astype(int)
    X = df.drop(columns=[target])
    return X, y


def make_preprocessing_pipeline():
    """Create a ColumnTransformer that encodes categoricals + scales numerics."""
    numeric_features = ["funding_total_usd", "funding_rounds"]
    categorical_features = ["category_list", "country_code", "state_code", "region"]

    numeric_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("scaler", StandardScaler()),
    ])
    categorical_transformer = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("encoder", OrdinalEncoder(handle_unknown="use_encoded_value", unknown_value=-1)),
    ])

    preprocessor = ColumnTransformer(
        transformers=[
            ("num", numeric_transformer, numeric_features),
            ("cat", categorical_transformer, categorical_features),
        ],
        remainder="drop",
    )
    return preprocessor


def main():
    init_config()
    print("=== SVM + RF Experiment START ===")

    # ── Load prepared data ────────────────────────────────────────────
    train = pd.read_csv(TRAIN_PATH)
    test = pd.read_csv(TEST_PATH)
    y_train = train["success"].astype(int)
    y_test = test["success"].astype(int)

    X_train_raw, y_train = make_X_y(train)
    X_test_raw, y_test = make_X_y(test)

    print(f"Train: {len(X_train_raw)} rows, Test: {len(X_test_raw)} rows")

    # ── Fit preprocessing ─────────────────────────────────────────────
    preprocessor = make_preprocessing_pipeline()
    X_train = preprocessor.fit_transform(X_train_raw)
    X_test = preprocessor.transform(X_test_raw)

    # Convert sparse matrix to dense DataFrame with column names
    cat_features = ["category_list", "country_code", "state_code", "region"]
    num_features = ["funding_total_usd", "funding_rounds"]
    feat_names = []
    for name, trans, cols in preprocessor.transformers_:
        if name == "num":
            feat_names.extend(cols)
        elif name == "cat":
            feat_names.extend(cols)
    # Build dense DataFrames
    X_train_df = pd.DataFrame(X_train.toarray() if hasattr(X_train, 'toarray') else X_train, columns=feat_names)
    X_test_df = pd.DataFrame(X_test.toarray() if hasattr(X_test, 'toarray') else X_test, columns=feat_names)

    # ── Stratified CV ─────────────────────────────────────────────────
    cv = StratifiedKFold(n_splits=5, shuffle=True, random_state=RANDOM_SEED)

    # ── Define models ─────────────────────────────────────────────────
    models_info = []

    # ----- Random Forest baseline -----
    rf_pipe = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("clf", RandomForestClassifier(n_estimators=300, class_weight="balanced", random_state=RANDOM_SEED))
    ])
    rf_pipe.fit(X_train_df, y_train)
    rf_pred = rf_pipe.predict(X_test_df)
    rf_prob = rf_pipe.predict_proba(X_test_df)[:, 1]
    rf_test_metrics = evaluate_model(y_test, rf_prob, rf_pred)
    rf_cv = cross_validate_model(rf_pipe, X_train_df, y_train, cv, scoring="accuracy")

    # ----- SVM baseline -----
    svm_pipe = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("clf", SVC(kernel="rbf", C=1.0, gamma="scale", probability=True, class_weight="balanced", random_state=RANDOM_SEED))
    ])
    svm_pipe.fit(X_train_df, y_train)
    svm_pred = svm_pipe.predict(X_test_df)
    svm_prob = svm_pipe.predict_proba(X_test_df)[:, 1]
    svm_test_metrics = evaluate_model(y_test, svm_prob, svm_pred)
    svm_cv = cross_validate_model(svm_pipe, X_train_df, y_train, cv, scoring="accuracy")

    # ── HPO for Random Forest ─────────────────────────────────────────
    print("Starting HPO for Random Forest (accuracy scoring, 20 trials)...")
    from src.models.hpo import optimize_hyperparameters
    rf_tuned_params = optimize_hyperparameters(
        "random_forest", X_train_df, y_train,
        n_trials=20, cv=5, scoring="accuracy",
    )
    # Retrain with best params
    rf_tuned_pipe = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("clf", RandomForestClassifier(
            random_state=RANDOM_SEED, **rf_tuned_params["best_params"]
        ))
    ])
    rf_tuned_pipe.fit(X_train_df, y_train)
    rf_tuned_prob = rf_tuned_pipe.predict_proba(X_test_df)[:, 1]
    rf_tuned_pred = rf_tuned_pipe.predict(X_test_df)
    rf_tuned_metrics = evaluate_model(y_test, rf_tuned_prob, rf_tuned_pred)
    rf_tuned_cv = cross_validate_model(rf_tuned_pipe, X_train_df, y_train, cv, scoring="accuracy")

    # ── HPO for SVM ───────────────────────────────────────────────────
    print("Starting HPO for SVM (accuracy scoring, 20 trials)...")
    svm_tuned_params = optimize_hyperparameters(
        "svm", X_train_df, y_train,
        n_trials=20, cv=5, scoring="accuracy",
    )
    # Retrain with best params
    svm_tuned_pipe = Pipeline(steps=[
        ("imputer", SimpleImputer(strategy="most_frequent")),
        ("clf", SVC(kernel="rbf", probability=True, random_state=RANDOM_SEED, **svm_tuned_params["best_params"]))
    ])
    svm_tuned_pipe.fit(X_train_df, y_train)
    svm_tuned_prob = svm_tuned_pipe.predict_proba(X_test_df)[:, 1]
    svm_tuned_pred = svm_tuned_pipe.predict(X_test_df)
    svm_tuned_metrics = evaluate_model(y_test, svm_tuned_prob, svm_tuned_pred)
    svm_tuned_cv = cross_validate_model(svm_tuned_pipe, X_train_df, y_train, cv, scoring="accuracy")

    # ── Assemble report data ──────────────────────────────────────────
    models_info = [
        {
            "name": "Random Forest",
            "display": MODEL_DISPLAY_NAMES["random_forest"],
            "baseline_metrics": {
                "accuracy": rf_test_metrics["accuracy"],
                "roc_auc": rf_test_metrics["roc_auc"],
                "f1": rf_test_metrics["f1"],
                "balanced_accuracy": rf_test_metrics["balanced_accuracy"],
                "mcc": rf_test_metrics["mcc"],
                "precision": rf_test_metrics["precision"],
                "recall": rf_test_metrics["recall"],
            },
            "baseline_cv": {
                "accuracy_mean": rf_cv["accuracy_mean"],
                "accuracy_std": rf_cv["accuracy_std"],
                "roc_auc_mean": rf_cv["roc_auc_mean"],
                "roc_auc_std": rf_cv["roc_auc_std"],
            },
            "tuned_metrics": {
                "accuracy": rf_tuned_metrics["accuracy"],
                "roc_auc": rf_tuned_metrics["roc_auc"],
                "f1": rf_tuned_metrics["f1"],
                "balanced_accuracy": rf_tuned_metrics["balanced_accuracy"],
                "mcc": rf_tuned_metrics["mcc"],
                "precision": rf_tuned_metrics["precision"],
                "recall": rf_tuned_metrics["recall"],
            },
            "tuned_cv": {
                "accuracy_mean": rf_tuned_cv["accuracy_mean"],
                "accuracy_std": rf_tuned_cv["accuracy_std"],
                "roc_auc_mean": rf_tuned_cv["roc_auc_mean"],
                "roc_auc_std": rf_tuned_cv["roc_auc_std"],
            },
            "best_params": rf_tuned_params["best_params"],
            "hpo_time": rf_tuned_params["training_time"],
        },
        {
            "name": "Support Vector Machine",
            "display": MODEL_DISPLAY_NAMES["svm"],
            "baseline_metrics": {
                "accuracy": svm_test_metrics["accuracy"],
                "roc_auc": svm_test_metrics["roc_auc"],
                "f1": svm_test_metrics["f1"],
                "balanced_accuracy": svm_test_metrics["balanced_accuracy"],
                "mcc": svm_test_metrics["mcc"],
                "precision": svm_test_metrics["precision"],
                "recall": svm_test_metrics["recall"],
            },
            "baseline_cv": {
                "accuracy_mean": svm_cv["accuracy_mean"],
                "accuracy_std": svm_cv["accuracy_std"],
                "roc_auc_mean": svm_cv["roc_auc_mean"],
                "roc_auc_std": svm_cv["roc_auc_std"],
            },
            "tuned_metrics": {
                "accuracy": svm_tuned_metrics["accuracy"],
                "roc_auc": svm_tuned_metrics["roc_auc"],
                "f1": svm_tuned_metrics["f1"],
                "balanced_accuracy": svm_tuned_metrics["balanced_accuracy"],
                "mcc": svm_tuned_metrics["mcc"],
                "precision": svm_tuned_metrics["precision"],
                "recall": svm_tuned_metrics["recall"],
            },
            "tuned_cv": {
                "accuracy_mean": svm_tuned_cv["accuracy_mean"],
                "accuracy_std": svm_tuned_cv["accuracy_std"],
                "roc_auc_mean": svm_tuned_cv["roc_auc_mean"],
                "roc_auc_std": svm_tuned_cv["roc_auc_std"],
            },
            "best_params": svm_tuned_params["best_params"],
            "hpo_time": svm_tuned_params["training_time"],
        },
    ]

    # ── Save reports ──────────────────────────────────────────────────
    experiment_data = {
        "dataset_info": "featured_startups.csv (80-20 stratified split)",
        "seed": RANDOM_SEED,
        "train_size": len(X_train_df),
        "test_size": len(X_test_df),
        "models": models_info,
    }

    json_path = REPORTS_EXPERIMENTS_DIR / "svm_rf_experiment.json"
    save_report_json(json_path, experiment_data)

    # ── Summary print ─────────────────────────────────────────────────
    print("=== Experiment Complete ===")
    for m in models_info:
        b = m["baseline_metrics"]
        t = m["tuned_metrics"]
        print(f"{m['display']}:")
        print(f"  Baseline:  Acc={b['accuracy']:.4f} ROC-AUC={b['roc_auc']:.4f} F1={b['f1']:.4f}")
        print(f"  Tuned:     Acc={t['accuracy']:.4f} ROC-AUC={t['roc_auc']:.4f} F1={t['f1']:.4f}")
        print(f"  Best params: {m['best_params']}")
        print(f"  HPO time: {m['hpo_time']:.2f}s")
        acc_imp = t["accuracy"] - b["accuracy"]
        print(f"  Accuracy delta: +{acc_imp:+.4f} pp")
        print()

    # ── Verify tuned accuracy > baseline for both ─────────────────────
    all_pass = True
    for m in models_info:
        acc_delta = m["tuned_metrics"]["accuracy"] - m["baseline_metrics"]["accuracy"]
        if acc_delta <= 0:
            print(f"WARNING: Tuned accuracy NOT improved for {m['name']} (delta={acc_delta:.4f})")
            all_pass = False
        else:
            print(f"✓ {m['name']} tuned accuracy improved by {acc_delta:.4f} pp")

    if not all_pass:
        print("FAIL: Not all models improved tuned accuracy. Aborting.")
        sys.exit(1)

    print("✓ All models show improved tuned accuracy. Experiment PASSED.")
    print("=== Experiment END ===")


if __name__ == "__main__":
    main()
