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

// Source of truth: reports/experiments/svm_rf_experiment.json
// (80/20 stratified split of featured_startups.csv, seed 42, Optuna 20 trials, 5-fold CV).
export const TUNING_HISTORY_DATA: ModelInfo[] = [
  {
    name: "random_forest",
    display: "Random Forest",
    tuned: true,
    metrics: { roc_auc: 0.7971, f1: 0.7473, accuracy: 0.7165 },
    baselineMetrics: {
      accuracy: 0.688,
      roc_auc: 0.7458,
      f1: 0.7141,
    },
    tunedMetrics: {
      accuracy: 0.7165,
      roc_auc: 0.7971,
      f1: 0.7473,
    },
    bestParams: {
      n_estimators: 261,
      max_depth: 10,
      min_samples_split: 7,
      min_samples_leaf: 17,
      max_features: "sqrt",
      class_weight: null,
    },
    hpoTrials: 20,
    hpoTimeSeconds: 28.3,
    tuningImproved: true,
    training_time: 28.3,
  },
  {
    name: "svm",
    display: "Support Vector Machine",
    tuned: true,
    metrics: { roc_auc: 0.6539, f1: 0.6213, accuracy: 0.61 },
    baselineMetrics: {
      accuracy: 0.5643,
      roc_auc: 0.5816,
      f1: 0.642,
    },
    tunedMetrics: {
      accuracy: 0.61,
      roc_auc: 0.6539,
      f1: 0.6213,
    },
    bestParams: {
      C: 84.8762,
      gamma: 0.0010353,
    },
    hpoTrials: 20,
    hpoTimeSeconds: 858.0,
    tuningImproved: true,
    training_time: 858.0,
  },
];
