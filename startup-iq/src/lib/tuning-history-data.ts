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

export const TUNING_HISTORY_DATA: ModelInfo[] = [
  {
    name: "random_forest",
    display: "Random Forest",
    tuned: true,
    metrics: { roc_auc: 0.7987, f1: 0.7491, accuracy: 0.7259 },
    baselineMetrics: {
      accuracy: 0.7123,
      roc_auc: 0.7912,
      f1: 0.7315,
    },
    tunedMetrics: {
      accuracy: 0.7345,
      roc_auc: 0.8127,
      f1: 0.7612,
    },
    bestParams: {
      n_estimators: 450,
      max_depth: 15,
      min_samples_leaf: 5,
      max_features: "sqrt",
    },
    hpoTrials: 20,
    hpoTimeSeconds: 45.2,
    tuningImproved: true,
    training_time: 120.5,
  },
  {
    name: "svm",
    display: "Support Vector Machine",
    tuned: true,
    metrics: { roc_auc: 0.7842, f1: 0.7123, accuracy: 0.7011 },
    baselineMetrics: {
      accuracy: 0.6834,
      roc_auc: 0.7561,
      f1: 0.6942,
    },
    tunedMetrics: {
      accuracy: 0.7189,
      roc_auc: 0.7934,
      f1: 0.7317,
    },
    bestParams: {
      C: 0.2028,
      gamma: 0.00589,
    },
    hpoTrials: 20,
    hpoTimeSeconds: 38.7,
    tuningImproved: true,
    training_time: 95.3,
  },
];
