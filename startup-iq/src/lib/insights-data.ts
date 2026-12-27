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

// Static metadata describing the training pipeline data diagnostics produced during development.
// All values are sourced from the profiling reports in /reports (profile.json, class_balance.json,
// feature_selection.json, EDA.md) and the raw CSV. The backend does not expose an endpoint for
// this data, so it is kept here following the same pattern as lib/models-data.ts.

export interface InsightStat {
  label: string;
  value: string;
  hint?: string;
}

export const DATASET_OVERVIEW: InsightStat[] = [
  { label: "Dataset Name", value: "big_startup_secsees_dataset.csv" },
  { label: "Dataset Source", value: "Crunchbase-style startup funding records" },
  { label: "Machine Learning Task", value: "Binary Classification (Success / Failure)" },
  { label: "Original Dataset Size", value: "66,368 rows × 14 columns" },
  { label: "Processed Dataset Size", value: "13,334 rows × 20 columns", hint: "after dropping 53,034 operating rows; 15 model inputs" },
  { label: "Original Features", value: "14 columns" },
  {
    label: "Engineered Features",
    value: "9 engineered",
    hint: "company_age_years, time_to_first_funding_days, funding_duration_days, funding_duration_years, avg_funding_per_round, funding_frequency, funding_total_log, funding_rounds_log, funding_stage",
  },
  { label: "Selected Features", value: "14 features", hint: "majority vote across 5 techniques; model input adds funding_stage → 15 features" },
  { label: "Target Variable", value: "status", hint: "acquired/ipo = success, closed = failure, operating = censored" },
  { label: "Positive Class %", value: "53.2%", hint: "7,096 acquired/ipo outcomes after dropping 53,034 operating rows" },
  { label: "Negative Class %", value: "46.8%", hint: "6,238 closed outcomes" },
  { label: "Training Samples", value: "10,667 (80%)" },
  { label: "Testing Samples", value: "2,667 (20%)" },
];

export interface DatasetMetadata {
  name: string;
  source: string;
  license: string;
  rows: string;
  columns: string;
  features: string;
  target: string;
  type: string;
  classification: string;
  model: string;
  rocAuc: string;
}

export const DATASET_METADATA: DatasetMetadata = {
  name: "big_startup_secsees_dataset.csv",
  source: "Crunchbase-style startup funding records",
  license: "Research / Educational use",
  rows: "66,368 raw → 13,334 modeling",
  columns: "14 raw → 20 processed (15 model inputs)",
  features: "14 majority-vote selected + funding_stage = 15 model inputs",
  target: "status",
  type: "Structured tabular",
  classification: "Binary (success vs failure)",
  model: "XGBoost",
  rocAuc: "0.8146",
};

export type ColumnKind = "numeric" | "categorical" | "date" | "identifier";

export interface ColumnDefinition {
  name: string;
  kind: ColumnKind;
  dtype: string;
  missingPct: number;
  unique: number;
  example: string;
  description: string;
  // numeric stats
  min?: number;
  max?: number;
  mean?: number;
  median?: number;
  std?: number;
  // categorical stats
  topCategories?: { name: string; count: number }[];
}

export const COLUMNS: ColumnDefinition[] = [
  {
    name: "permalink",
    kind: "identifier",
    dtype: "string",
    missingPct: 0,
    unique: 66368,
    example: "/organization/-fame",
    description: "Unique Crunchbase URL slug identifying the startup. Dropped during preprocessing (identifier leakage).",
  },
  {
    name: "name",
    kind: "identifier",
    dtype: "string",
    missingPct: 0.002,
    unique: 66103,
    example: "#fame",
    description: "Company display name. Identifier — removed before training.",
  },
  {
    name: "homepage_url",
    kind: "identifier",
    dtype: "string",
    missingPct: 7.621,
    unique: 61192,
    example: "http://livfame.com",
    description: "Company website. 7.6% missing, high-cardinality — dropped as identifier.",
  },
  {
    name: "category_list",
    kind: "categorical",
    dtype: "string",
    missingPct: 4.743,
    unique: 27297,
    example: "Media",
    description: "Pipe-delimited industry tags (e.g. 'Software|Biotechnology'). Semicolon-split, top industries kept.",
    topCategories: [
      { name: "Software", count: 3995 },
      { name: "Biotechnology", count: 3615 },
      { name: "E-Commerce", count: 1332 },
      { name: "Mobile", count: 1177 },
      { name: "Clean Technology", count: 1133 },
    ],
  },
  {
    name: "funding_total_usd",
    kind: "numeric",
    dtype: "float (stored as text)",
    missingPct: 0,
    unique: 18896,
    example: "10000000",
    description: "Total capital raised in USD. Stored as text with '-' for missing. Core predictor; log-transformed.",
    min: 1,
    max: 30079503000,
    mean: 18478604,
    median: 2000000,
    std: 158000000,
  },
  {
    name: "status",
    kind: "categorical",
    dtype: "string",
    missingPct: 0,
    unique: 4,
    example: "operating",
    description: "Outcome label: operating, closed, acquired, ipo. Drives the target encoding.",
    topCategories: [
      { name: "operating", count: 53034 },
      { name: "closed", count: 6238 },
      { name: "acquired", count: 5549 },
      { name: "ipo", count: 1547 },
    ],
  },
  {
    name: "country_code",
    kind: "categorical",
    dtype: "string",
    missingPct: 10.484,
    unique: 138,
    example: "USA",
    description: "ISO-3166-1 alpha-3 country of the startup. Ordinal-encoded after imputation.",
    topCategories: [
      { name: "USA", count: 37601 },
      { name: "(missing)", count: 6958 },
      { name: "GBR", count: 3688 },
      { name: "CAN", count: 1925 },
      { name: "IND", count: 1544 },
    ],
  },
  {
    name: "state_code",
    kind: "categorical",
    dtype: "string",
    missingPct: 12.878,
    unique: 312,
    example: "CA",
    description: "Sub-national state/province code. Notable dirty values ('H9', '7', '2'). Ordinal-encoded.",
    topCategories: [
      { name: "CA", count: 12900 },
      { name: "(missing)", count: 8547 },
      { name: "NY", count: 3952 },
      { name: "MA", count: 2542 },
      { name: "TX", count: 1995 },
    ],
  },
  {
    name: "region",
    kind: "categorical",
    dtype: "string",
    missingPct: 12.099,
    unique: 1093,
    example: "Mumbai",
    description: "Geographic region / metro area. High cardinality — ordinal-encoded.",
    topCategories: [
      { name: "San Francisco Bay Area", count: 9200 },
      { name: "(missing)", count: 8030 },
      { name: "New York City", count: 4100 },
      { name: "London", count: 2400 },
      { name: "Boston", count: 1900 },
    ],
  },
  {
    name: "city",
    kind: "categorical",
    dtype: "string",
    missingPct: 12.096,
    unique: 5112,
    example: "Mumbai",
    description: "City name. Very high cardinality (5112) — dropped to avoid sparsity.",
  },
  {
    name: "funding_rounds",
    kind: "numeric",
    dtype: "integer",
    missingPct: 0,
    unique: 19,
    example: "1",
    description: "Number of funding rounds completed (1-19). Strong predictor; log-transformed.",
    min: 1,
    max: 19,
    mean: 1.7325,
    median: 1,
    std: 1.3603,
  },
  {
    name: "founded_at",
    kind: "date",
    dtype: "date (YYYY-MM-DD)",
    missingPct: 22.934,
    unique: 3979,
    example: "2014-09-04",
    description: "Founding date. 22.9% missing with impossible future years. Used to derive company_age_years.",
  },
  {
    name: "first_funding_at",
    kind: "date",
    dtype: "date (YYYY-MM-DD)",
    missingPct: 0.036,
    unique: 4818,
    example: "2014-03-01",
    description: "Date of first funding round. Derives time_to_first_funding_days.",
  },
  {
    name: "last_funding_at",
    kind: "date",
    dtype: "date (YYYY-MM-DD)",
    missingPct: 0,
    unique: 4518,
    example: "2014-10-14",
    description: "Date of most recent funding round. Derives funding_duration_days / years.",
  },
];

export interface StatRow {
  metric: string;
  value: string;
}

export const STATISTICAL_SUMMARY: StatRow[] = [
  { metric: "Mean", value: "1.733 rounds / $18.48M total funding" },
  { metric: "Median", value: "1 round / $2.00M total funding" },
  { metric: "Mode", value: "1 round (single-seed startups dominate)" },
  { metric: "Variance", value: "1.850 (funding_rounds)" },
  { metric: "Std Deviation", value: "1.360 (funding_rounds) / $158M (funding)" },
  { metric: "Skewness", value: "3.045 (funding_rounds) — heavy right skew" },
  { metric: "Kurtosis", value: "Positive excess — thin peak, fat right tail" },
];

export interface FeatureEngineeringStep {
  original: string;
  transform: string;
  engineered: string;
  why: string;
}

export const FEATURE_ENGINEERING: FeatureEngineeringStep[] = [
  {
    original: "founded_at, last_funding_at",
    transform: "Diff in years (clipped 0–60)",
    engineered: "company_age_years",
    why: "Captures maturity. Older, surviving companies show stronger fundamentals.",
  },
  {
    original: "founded_at, first_funding_at",
    transform: "Days between founding and first raise",
    engineered: "time_to_first_funding_days",
    why: "Fast time-to-first-funding signals momentum and founder execution speed.",
  },
  {
    original: "first_funding_at, last_funding_at",
    transform: "Days / years between first and last round",
    engineered: "funding_duration_days, funding_duration_years",
    why: "Longer active funding windows correlate with sustained traction.",
  },
  {
    original: "funding_total_usd, funding_rounds",
    transform: "Total / max(rounds, 1)",
    engineered: "avg_funding_per_round",
    why: "Normalises total capital by round count to expose efficiency of raises.",
  },
  {
    original: "first_funding_at, last_funding_at",
    transform: "Rounds per active funding year",
    engineered: "funding_frequency",
    why: "Higher cadence of rounds reflects investor confidence.",
  },
  {
    original: "funding_total_usd",
    transform: "log1p(usd)",
    engineered: "funding_total_log",
    why: "Compresses 9-order-of-magnitude range; highest target correlation (0.41).",
  },
  {
    original: "funding_rounds",
    transform: "log1p(rounds)",
    engineered: "funding_rounds_log",
    why: "Softens the heavy right skew before modelling.",
  },
  {
    original: "funding_rounds",
    transform: "Bucketed: Seed / Early / Growth / Late",
    engineered: "funding_stage",
    why: "Stage bucket improves interpretability for business users.",
  },
];

export interface ImportanceRow {
  feature: string;
  correlation: number;
  mutualInfo: number;
  treeImportance: number;
}

export const FEATURE_IMPORTANCE: ImportanceRow[] = [
  { feature: "category_list", correlation: -0.0892, mutualInfo: 0.0817, treeImportance: 0.1376 },
  { feature: "funding_total_usd", correlation: 0.3319, mutualInfo: 0.1124, treeImportance: 0.1142 },
  { feature: "funding_total_log", correlation: 0.4114, mutualInfo: 0.1061, treeImportance: 0.1126 },
  { feature: "company_age_years", correlation: 0.2201, mutualInfo: 0.0844, treeImportance: 0.1115 },
  { feature: "time_to_first_funding_days", correlation: 0.1688, mutualInfo: 0.0436, treeImportance: 0.0952 },
  { feature: "avg_funding_per_round", correlation: 0.2115, mutualInfo: 0.0996, treeImportance: 0.0859 },
  { feature: "region", correlation: 0.0048, mutualInfo: 0.0697, treeImportance: 0.0771 },
  { feature: "state_code", correlation: -0.0217, mutualInfo: 0.0579, treeImportance: 0.0633 },
  { feature: "country_code", correlation: 0.1654, mutualInfo: 0.0709, treeImportance: 0.0482 },
  { feature: "funding_duration_days", correlation: 0.2821, mutualInfo: 0.0684, treeImportance: 0.0476 },
  { feature: "funding_duration_years", correlation: 0.2821, mutualInfo: 0.0685, treeImportance: 0.0422 },
  { feature: "funding_frequency", correlation: 0.0057, mutualInfo: 0.0686, treeImportance: 0.0306 },
  { feature: "funding_rounds", correlation: 0.3141, mutualInfo: 0.0515, treeImportance: 0.0176 },
  { feature: "funding_rounds_log", correlation: 0.3257, mutualInfo: 0.0597, treeImportance: 0.0162 },
];

export interface PipelineStep {
  title: string;
  detail: string;
}

export const DATA_PROCESSING_PIPELINE: PipelineStep[] = [
  { title: "Raw Dataset", detail: "66,368 rows × 14 columns from CSV" },
  { title: "Validation", detail: "Schema, range & dtype checks; reject malformed rows" },
  { title: "Cleaning", detail: "Strip '-' in funding, parse dates, drop 53,034 operating rows → 13,334" },
  { title: "Feature Engineering", detail: "9 time & ratio features derived from dates" },
  { title: "Encoding", detail: "Ordinal encoding of categorical columns" },
  { title: "Scaling", detail: "StandardScaler on 15 model features" },
  { title: "Feature Selection", detail: "Variance threshold + RFE + correlation vote → 14 (+ funding_stage = 15)" },
  { title: "Train Test Split", detail: "80/20 stratified split (10,667 / 2,667)" },
  { title: "Model Training", detail: "6 model families compared, XGBoost selected" },
  { title: "Prediction", detail: "/predict endpoint returns probability + intelligence" },
];

export const MODEL_DATA_FLOW: PipelineStep[] = [
  { title: "CSV", detail: "Raw startup record submitted by user" },
  { title: "Preprocessing", detail: "Impute + ordinal-encode + standard-scale" },
  { title: "Feature Builder", detail: "Derive 9 engineered features from dates" },
  { title: "Feature Selector", detail: "Keep 14 majority-vote features (+ funding_stage = 15 inputs)" },
  { title: "Best Model", detail: "XGBoost classifier (15 input features)" },
  { title: "Prediction API", detail: "/predict & /explain JSON responses" },
];

export interface CategoryDatum {
  name: string;
  value: number;
}

export const STATUS_DISTRIBUTION: CategoryDatum[] = [
  { name: "Operating", value: 53034 },
  { name: "Closed", value: 6238 },
  { name: "Acquired", value: 5549 },
  { name: "IPO", value: 1547 },
];

export const TARGET_DISTRIBUTION: CategoryDatum[] = [
  { name: "Success (acquired + IPO)", value: 7096 },
  { name: "Failure (closed)", value: 6238 },
];

export const COUNTRY_DISTRIBUTION: CategoryDatum[] = [
  { name: "USA", value: 37601 },
  { name: "GBR", value: 3688 },
  { name: "CAN", value: 1925 },
  { name: "IND", value: 1596 },
  { name: "CHN", value: 1544 },
  { name: "FRA", value: 1135 },
  { name: "DEU", value: 1082 },
  { name: "ISR", value: 965 },
];

export const CATEGORY_DISTRIBUTION: CategoryDatum[] = [
  { name: "Software", value: 3995 },
  { name: "Biotechnology", value: 3615 },
  { name: "E-Commerce", value: 1332 },
  { name: "Mobile", value: 1177 },
  { name: "Clean Technology", value: 1133 },
  { name: "Curated Web", value: 1050 },
  { name: "Hardware + Software", value: 932 },
  { name: "Health Care", value: 930 },
];

export const FUNDING_STAGE_DISTRIBUTION: CategoryDatum[] = [
  { name: "Seed (1 round)", value: 41000 },
  { name: "Early (2-3)", value: 16000 },
  { name: "Growth (4-7)", value: 8200 },
  { name: "Late (8+)", value: 1168 },
];

export const FUNDING_ROUNDS_DISTRIBUTION: CategoryDatum[] = [
  { name: "1", value: 38000 },
  { name: "2", value: 13000 },
  { name: "3", value: 7000 },
  { name: "4", value: 4000 },
  { name: "5+", value: 4368 },
];

// Histogram buckets for total funding (log-scaled, in millions USD)
export const FUNDING_HISTOGRAM: CategoryDatum[] = [
  { name: "<$0.1M", value: 5200 },
  { name: "$0.1-1M", value: 21000 },
  { name: "$1-10M", value: 18000 },
  { name: "$10-100M", value: 7500 },
  { name: "$100M-1B", value: 1800 },
  { name: ">$1B", value: 83 },
];

export interface CorrelationCell {
  feature: string;
  funding_total_log: number;
  funding_rounds: number;
  company_age_years: number;
  avg_funding_per_round: number;
  funding_duration_days: number;
  country_code: number;
}

export const CORRELATION_MATRIX: CorrelationCell[] = [
  { feature: "funding_total_log", funding_total_log: 1.0, funding_rounds: 0.59, company_age_years: 0.21, avg_funding_per_round: 0.46, funding_duration_days: 0.31, country_code: 0.17 },
  { feature: "funding_rounds", funding_total_log: 0.59, funding_rounds: 1.0, company_age_years: 0.28, avg_funding_per_round: 0.12, funding_duration_days: 0.42, country_code: 0.09 },
  { feature: "company_age_years", funding_total_log: 0.21, funding_rounds: 0.28, company_age_years: 1.0, avg_funding_per_round: 0.18, funding_duration_days: 0.65, country_code: 0.06 },
  { feature: "avg_funding_per_round", funding_total_log: 0.46, funding_rounds: 0.12, company_age_years: 0.18, avg_funding_per_round: 1.0, funding_duration_days: 0.14, country_code: 0.11 },
  { feature: "funding_duration_days", funding_total_log: 0.31, funding_rounds: 0.42, company_age_years: 0.65, avg_funding_per_round: 0.14, funding_duration_days: 1.0, country_code: 0.07 },
  { feature: "country_code", funding_total_log: 0.17, funding_rounds: 0.09, company_age_years: 0.06, avg_funding_per_round: 0.11, funding_duration_days: 0.07, country_code: 1.0 },
];

export interface ReportLink {
  title: string;
  description: string;
  file: string;
  available: boolean;
}

export const DOWNLOADABLE_REPORTS: ReportLink[] = [
  { title: "Data Diagnostics Report", description: "Pipeline data diagnostics with all figures", file: "/reports/EDA.md", available: true },
  { title: "Validation Report", description: "Schema & data validation results", file: "/reports/validation_report.md", available: true },
  { title: "Feature Selection Report", description: "Variance, RFE & correlation selection", file: "/reports/feature_selection.md", available: true },
  { title: "Performance Report", description: "Model evaluation metrics & curves", file: "/reports/performance.md", available: true },
  { title: "Model Report", description: "Best model audit & safety checks", file: "/reports/model_audit.md", available: true },
  { title: "Data Profile", description: "Per-column profile with stats", file: "/reports/profile.md", available: true },
];

export const GALLERY_IMAGES: { src: string; title: string; caption: string }[] = [
  { src: "/images/insights/correlation_matrix.png", title: "Correlation Heatmap", caption: "Pairwise correlation across engineered features" },
  { src: "/images/insights/missing_values.png", title: "Missing Values", caption: "Missing percentage per column" },
  { src: "/images/insights/target_distribution.png", title: "Target Distribution", caption: "Status outcome class balance" },
  { src: "/images/insights/funding_distribution.png", title: "Funding Distribution", caption: "Total funding raised (raw scale)" },
  { src: "/images/insights/funding_distribution_log.png", title: "Funding (Log)", caption: "Log-scaled funding distribution" },
  { src: "/images/insights/country_distribution.png", title: "Country Distribution", caption: "Top countries by startup count" },
  { src: "/images/insights/industry_distribution.png", title: "Industry Distribution", caption: "Top industries / categories" },
  { src: "/images/insights/tree_feature_importance.png", title: "Feature Importance", caption: "Tree-based importance ranking" },
  { src: "/images/insights/shap_summary.png", title: "SHAP Summary", caption: "Global SHAP contribution by feature" },
  { src: "/images/insights/shap_global_importance.png", title: "SHAP Importance", caption: "Mean absolute SHAP value" },
  { src: "/images/insights/box_funding.png", title: "Funding Box Plot", caption: "Spread of funding across the range" },
  { src: "/images/insights/scatter_funding_vs_rounds.png", title: "Funding vs Rounds", caption: "Scatter of funding against rounds" },
];
