/**
 * StartupIQ --- AI-powered startup success prediction with explainable intelligence.
 * Copyright (C) 2026 PawanSimha
 *
 * This program is free software: you can redistribute it and/or modify
 * it under the terms of the GNU General Public License as published by
 * the Free Software Foundation, either version 3 of the License, or
 * (at your option) any later version.
 *
 * This program is distributed in the hope that it will be useful,
 * but WITHOUT ANY WARRANTY; without even the implied warranty of
 * MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
 * GNU General Public License for more details.
 *
 * You should have received a copy of the GNU General Public License
 * along with this program.  If not, see <https://www.gnu.org/licenses/>.
 */

import type { ModelInfo } from "@/lib/types";

export const ALL_MODELS: ModelInfo[] = [
  {
    name: "xgboost",
    display: "XGBoost",
    tuned: false,
    metrics: { roc_auc: 0.8335, f1: 0.778, accuracy: 0.7678 },
    training_time: 0.95,
  },
  {
    name: "catboost",
    display: "CatBoost",
    tuned: false,
    metrics: { roc_auc: 0.8248, f1: 0.7688, accuracy: 0.7522 },
    training_time: 2.27,
  },
  {
    name: "lightgbm",
    display: "LightGBM",
    tuned: false,
    metrics: { roc_auc: 0.8137, f1: 0.7545, accuracy: 0.7368 },
    training_time: 0.41,
  },
  {
    name: "xgboost_untuned",
    display: "XGBoost (Untuned)",
    tuned: false,
    metrics: { roc_auc: 0.8146, f1: 0.764, accuracy: 0.7405 },
    training_time: 0.95,
  },
  {
    name: "logistic_regression",
    display: "Logistic Regression",
    tuned: false,
    metrics: { roc_auc: 0.8007, f1: 0.7331, accuracy: 0.73 },
    training_time: 0.036,
  },
  {
    name: "random_forest",
    display: "Random Forest",
    tuned: false,
    metrics: { roc_auc: 0.7987, f1: 0.7491, accuracy: 0.7259 },
    training_time: 1.37,
  },
  {
    name: "decision_tree",
    display: "Decision Tree",
    tuned: false,
    metrics: { roc_auc: 0.6418, f1: 0.6683, accuracy: 0.6505 },
    training_time: 0.079,
  },
];

export const BEST_MODEL_NAME = "xgboost";
export const BEST_METRICS = { roc_auc: 0.8335, f1: 0.778, accuracy: 0.7678 };
export const DEFAULT_DATASET_VERSION = "featured_startups.csv";
export const DEFAULT_MODEL_VERSION = "0.1.0";
export const DEFAULT_TRAINING_DATE = "2026-07-10";
