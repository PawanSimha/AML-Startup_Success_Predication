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

export interface StartupFeatures {
  funding_total_usd: number;
  funding_rounds: number;
  country_code: string;
  category_list: string;
  state_code?: string | null;
  region?: string | null;
  founded_at: string;
  first_funding_at?: string | null;
  last_funding_at?: string | null;
}

export interface IntelligenceResponse {
  startup_health_score: number;
  success_probability: number;
  predicted_outcome: "Likely Successful" | "Likely to Fail";
  confidence: "High" | "Medium" | "Low";
  investor_risk_score: number;
  top_positive_factors: string[];
  top_risk_factors: string[];
  industry_benchmark: string;
  funding_assessment: string;
  recommendations: string[];
  model_name: string;
  explainable: boolean;
}

export interface ExplainResponse {
  model_name: string;
  success_probability: number;
  shap_values: Record<string, number>;
  intelligence: IntelligenceResponse;
}

export interface HealthResponse {
  status: string;
  model_loaded: boolean;
  model_name: string;
  model_version: string;
  training_date: string;
  roc_auc: number;
  version: string;
  uptime_seconds: number;
}

export interface VersionResponse {
  app_version: string;
  model_version: string;
  model_name: string;
  training_metrics: {
    roc_auc: number;
    f1: number;
    accuracy: number;
  };
  dataset_version: string;
  git_commit: string;
}

export interface ModelInfo {
  name: string;
  display: string;
  tuned: boolean;
  metrics: {
    roc_auc: number;
    f1: number;
    accuracy: number;
  };
  baselineMetrics?: {
    accuracy: number;
    roc_auc: number;
    f1: number;
  };
  tunedMetrics?: {
    accuracy: number;
    roc_auc: number;
    f1: number;
  };
  bestParams?: Record<string, unknown>;
  hpoTrials?: number;
  hpoTimeSeconds?: number;
  tuningImproved?: boolean;
  training_time: number;
}

export interface AllModelsMetadata {
  models: ModelInfo[];
  best_model: string;
  best_metrics: {
    roc_auc: number;
    f1: number;
    accuracy: number;
  };
  dataset_version: string;
  model_version: string;
  selection_primary_metric: string;
  git_commit: string;
  training_date: string;
}

export interface PredictionRecord {
  id: string;
  timestamp: number;
  input: StartupFeatures;
  result: IntelligenceResponse;
  shapValues?: Record<string, number>;
}
