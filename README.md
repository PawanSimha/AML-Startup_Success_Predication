<div align="center">
  <img src="https://github.com/PawanSimha/StartupIQ-Startup_Success_Prediction_System/raw/main/startup-iq/public/images/StartupIQ-Dark.webp" alt="StartupIQ Logo" width="80"/>

  <h1 align="center">StartupIQ</h1>

  <p align="center"><i>Advanced, production-grade machine learning for explainable startup success prediction</i></p>

  <p align="center">
    <img src="https://img.shields.io/badge/Python-3.11-3776AB?style=flat-square&logo=python&logoColor=white" alt="Python 3.11"/>
    <img src="https://img.shields.io/badge/FastAPI-0.115+-009688?style=flat-square&logo=fastapi&logoColor=white" alt="FastAPI 0.115+"/>
    <img src="https://img.shields.io/badge/Next.js-16-000000?style=flat-square&logo=next.js&logoColor=white" alt="Next.js 16"/>
    <img src="https://img.shields.io/badge/React-19-61DAFB?style=flat-square&logo=react&logoColor=black" alt="React 19"/>
    <img src="https://img.shields.io/badge/TypeScript-5.x-3178C6?style=flat-square&logo=typescript&logoColor=white" alt="TypeScript 5.x"/>
    <img src="https://img.shields.io/badge/Tailwind_CSS-v4-06B6D4?style=flat-square&logo=tailwindcss&logoColor=white" alt="Tailwind CSS v4"/>
    <img src="https://img.shields.io/badge/XGBoost-0.8146%20ROC--AUC-EC1C24?style=flat-square" alt="XGBoost 0.8146 ROC-AUC"/>
    <img src="https://img.shields.io/badge/SHAP-0.46-00A86B?style=flat-square" alt="SHAP 0.46"/>
    <img src="https://img.shields.io/badge/Docker-2496ED?style=flat-square&logo=docker&logoColor=white" alt="Docker"/>
    <img src="https://img.shields.io/badge/Tests-63_Passing-22c55e?style=flat-square" alt="Tests 63 Passing"/>
    <img src="https://img.shields.io/badge/License-GPLv3-A12E2E?style=flat-square&logo=gnu&logoColor=white" alt="License GPLv3"/>
  </p>
</div>

---

<p align="center">
  <img src="https://github.com/PawanSimha/StartupIQ-Startup_Success_Prediction_System/raw/main/startup-iq/public/images/ReadMe.webp" alt="StartupIQ Dashboard" width="100%" style="border-radius: 12px; max-width: 900px;"/>
</p>

---

## Product Overview

**The Problem:** Startup evaluation traditionally relies on intuition, heuristics, and gut feel. Investors lack a systematic, model-driven way to assess the thousands of startups they review annually, leading to missed opportunities and misallocated capital.

**StartupIQ** solves this as an **end-to-end advanced machine learning system**. It benchmarks 6 model families, trains a tuned model showcase for SVM and Random Forest with Optuna and 5-fold stratified cross-validation, and serves an **XGBoost classifier** (ROC-AUC 0.8146, 74.05% accuracy) trained on 13K+ historical startup outcomes. The deployed `best_model` artifact is the baseline XGBoost model. Every prediction combines probability estimation with **SHAP explainability**, a rules-based intelligence layer, and production MLOps serving - including health/readiness probes, a versioned model registry, MLflow tracking, and Docker packaging. The result is a transparent, actionable intelligence report served through a polished web dashboard and a production-grade REST API.

---

## ML Engineering Highlights

- **Multi-model benchmark** - Logistic Regression, Decision Tree, Random Forest, XGBoost, LightGBM, and CatBoost compared on ROC-AUC, F1, accuracy, precision, recall, PR-AUC, log loss, and MCC.
- **Hyperparameter optimization** - Optuna-based tuning (with RandomizedSearchCV fallback) over 5-fold stratified cross-validation.
- **Feature engineering & selection** - 9 engineered date/funding features, then 5 selection techniques (correlation, variance threshold, mutual information, RFE, tree importance) combined by majority vote select 14 features (`funding_stage` is always kept for a 15-feature model input).
- **Explainability routing** - SHAP automatically selects `TreeExplainer`, `LinearExplainer`, or kernel fallback based on model family, returning per-feature attributions for every prediction.
- **Reproducible ML lifecycle** - serialized preprocessor/scaler/selector artifacts, metadata manifests, MLflow experiment tracking, filesystem model registry, and deterministic `random_state=42`.
- **MLOps serving** - typed FastAPI inference, Pydantic v2 validation, RFC 7807 errors, structured JSON logging with request IDs, health/readiness checks, and Docker deployment.

---

## Key Features

### Explainable Predictions
- **SHAP feature attribution** - every prediction includes per-feature impact values showing exactly *why* the model made its decision
- **AI consultant report** - 8-section investment-report flow (verdict, executive summary, business health KPIs, key metrics, SHAP explainability, opportunities & risks, recommendations, report actions)
- **SHAP explainability panel** - center-axis horizontal bars of top positive and negative factors with hover impact tooltips
- **Confidence tiers** - High/Medium/Low certainty labels so you know when to trust the output

### Health & Risk Scoring
- **Startup Health Score** (0–100) - composite assessment of startup viability
- **Investor Risk Score** (0–100) - calibrated risk indicator for investment decisions
- **Color-coded thresholds** - instant visual grading (green/amber/red)

### Industry Benchmarking
- Compare predicted outcomes against industry-specific success rates
- Funding percentile assessment relative to the training dataset distribution
- "Above Average" / "Below Average" classification per industry

### Model Benchmarking & Evaluation
- Compare 6 model families (Logistic Regression, Decision Tree, Random Forest, XGBoost, LightGBM, CatBoost) across ROC-AUC, F1, and Accuracy
- **Hyperparameter optimization** with Optuna (RandomizedSearchCV fallback) and **5-fold stratified cross-validation**
- Best model card with live version info from the API
- Training protocol overview: feature pipeline, model search, validation, MLflow tracking, explainer routing, and serving
- Training time and tuning status at a glance

### ML Data & Feature Diagnostics
- **Interactive ML data diagnostics** at [`/insights`](http://localhost:5000/insights) - 6 compact sections tracing the training pipeline from raw records to the feature matrix
- **Columns & Quality** - compact sortable table with inline missing% bars, click-to-expand detail, collapsible cleaning pipeline
- **Distributions** - tabbed numerical (histogram) + categorical (bar + donut) charts
- **Correlations** - heatmap + strongest feature pairs list
- **Features & Target** - target donut, feature importance bars, and engineering transformation table in one view
- **Pipeline & Reports** - data processing flow, thumbnail gallery with lightbox, downloadable reports

### Prediction History
- All predictions are auto-saved to local storage (Zustand + localStorage)
- Slide-out history panel on the dashboard page for quick access
- Review past results at `/history` or share via permalink at `/dashboard/[id]`
- Delete individual records or clear all - capped at 100 entries

### Production-Grade API
- **ISO 3166-1** Alpha-3 country code validation with legacy code mapping (`tan` → `TZA`)
- **RFC 7807** Problem Details error responses with field-level detail
- **Structured JSON logging** (toggle with `STRUCTURED=true`)
- **X-Request-ID** tracing on every response
- **CORS** pre-configured for local frontend development

---

## Architecture

```
┌─────────────────────────────────────────────────────────────┐
│                    Frontend (startup-iq/)                     │
│  ┌─────────┐ ┌──────────┐ ┌──────────┐ ┌─────────────────┐  │
│  │ Landing │ │Dashboard │ │  Model   │ │   History /      │  │
│  │  Page   │ │ + Form   │ │Comparison│ │  API Docs / etc  │  │
│  └────┬────┘ └────┬─────┘ └────┬─────┘ └────────┬────────┘  │
│  ┌──────────────────────────────────────────────────────────┐│
│  │  ML Diagnostics (/insights) — pipeline & data diagnostics ││
│  └───────────────────────────────┬──────────────────────────┘│
│       │           │            │                 │           │
│  ┌────▼───────────▼────────────▼─────────────────▼────────┐ │
│  │              api-client.ts (typed fetch wrapper)        │ │
│  │         ┌─────────────────────────────────────┐         │ │
│  │         │  Zustand store (localStorage persist)│         │ │
│  │         └─────────────────────────────────────┘         │ │
│  └─────────────────────────┬───────────────────────────────┘ │
└────────────────────────────┼─────────────────────────────────┘
                             │ HTTP (localhost:5001)
                             ▼
┌─────────────────────────────────────────────────────────────┐
│                     Backend (FastAPI)                         │
│  ┌──────────┐  ┌──────────┐  ┌────────────────────────────┐  │
│  │  /health │  │ /version │  │     /predict  /explain     │  │
│  │  /live   │  │          │  │   (Pydantic validation)    │  │
│  │  /ready  │  │          │  │ RFC 7807 error handling    │  │
│  └──────────┘  └──────────┘  └─────────────┬──────────────┘  │
│                                             │                 │
│  ┌──────────────────────────────────────────▼────────────────┐│
│  │              InferencePipeline                             ││
│  │  ┌──────────┐ ┌──────────┐ ┌──────────┐ ┌─────────────┐  ││
│  │  │Preprocess│ │Feature   │ │ Scaler   │ │ Feature     │  ││
│  │  │or        │ │Builder   │ │          │ │ Selector    │  ││
│  │  └──────────┘ └──────────┘ └──────────┘ └─────────────┘  ││
│  │  ┌────────────────────────────────────────────────────┐   ││
│  │  │              XGBoost Model + SHAP Explainer         │   ││
│  │  └────────────────────────────────────────────────────┘   ││
│  └───────────────────────────────────────────────────────────┘│
└─────────────────────────────────────────────────────────────┘
```

---

> ![StartupIQ Dashboard](https://img.shields.io/badge/Screenshot-Dashboard-10b981?style=for-the-badge)
> *Prediction dashboard rendering the 8-section AI consultant report (verdict, narrative, KPIs, SHAP drivers, risks, recommendations). Replace with a live screenshot.*

---

## Tech Stack

| Layer | Technology |
|---|---|
| **Frontend Framework** | [Next.js 16](https://nextjs.org) (Turbopack), [React 19](https://react.dev), [TypeScript](https://typescriptlang.org) |
| **Frontend UI** | [Tailwind CSS v4](https://tailwindcss.com), [shadcn/ui](https://ui.shadcn.com) (via `@base-ui/react` v1.6) |
| **Frontend State** | [Zustand 5](https://zustand.docs.pmnd.rs) (localStorage persist) |
| **Frontend Charts** | [Recharts 3.9](https://recharts.org), [Framer Motion 12.42](https://framer.com/motion) |
| **Frontend Forms** | [React Hook Form v7](https://react-hook-form.com) + [Zod v4](https://zod.dev) |
| **Frontend Notifications** | [Sonner](https://sonner.emilkowal.ski) |
| **Backend Framework** | [Python 3.11](https://python.org), [FastAPI 0.115+](https://fastapi.tiangolo.com), [Pydantic v2](https://docs.pydantic.dev), [Uvicorn](https://uvicorn.org) |
| **ML / AI** | [XGBoost](https://xgboost.readthedocs.io), [Scikit-learn](https://scikit-learn.org), [SHAP](https://shap.readthedocs.io), [MLflow](https://mlflow.org), [Optuna](https://optuna.org), [LightGBM](https://lightgbm.readthedocs.io), [CatBoost](https://catboost.ai) |
| **Data** | [NumPy](https://numpy.org), [Pandas](https://pandas.pydata.org), [SciPy](https://scipy.org), [imbalanced-learn](https://imbalanced-learn.org) |
| **Backend Validation** | [pycountry](https://pypi.org/project/pycountry/) (ISO 3166-1) |
| **Backend Visualization** | [Matplotlib](https://matplotlib.org), [Seaborn](https://seaborn.pydata.org), [Plotly](https://plotly.com), [missingno](https://github.com/ResidentMario/missingno) |
| **DevOps** | [Docker](https://docker.com) (python:3.11-slim), [Render](https://render.com) (`render.yaml`) |
| **Backend Testing** | [pytest](https://pytest.org) (63 tests), [flake8](https://flake8.pycqa.org), [mypy](https://mypy-lang.org) (dev dependency) |
| **Frontend Testing** | [ESLint](https://eslint.org) (flat config, `eslint-config-next`) |

---

## Project Structure

```
ROOT/
├── src/                           # Python ML backend (FastAPI)
│   ├── api/app.py                 # 6 endpoints, CORS, 3 middleware layers
│   ├── schemas.py                 # Pydantic v2 models + validators
│   ├── exceptions.py              # RFC 7807 error hierarchy (5 types)
│   ├── middleware.py              # RequestId + Logging middleware
│   ├── constants.py               # Project-wide constants
│   ├── config.py                  # YAML + .env config (dataclass AppConfig)
│   ├── paths.py                   # All filesystem paths
│   ├── logging_config.py          # Structured JSON logging + RotatingFileHandler
│   ├── models/                    # Inference pipeline, intelligence engine, trainer, HPO, registry
│   ├── features/                  # Preprocessor, feature builder, selector, data diagnostics
│   ├── data/                      # Loader, profiler, validator, splitter
│   ├── explainability/            # SHAP explainer (auto-selects Tree/Linear/Kernel)
│   ├── evaluation/                # Metrics, evaluation plots, CV
│   ├── pipelines/                 # Data prep pipeline, training pipeline, MLflow utils
│   ├── utils/                     # I/O helpers, decorators
│   └── visualization/             # Matplotlib/seaborn figure helpers
│
├── startup-iq/                    # Next.js 16 frontend
│   ├── src/
│   │   ├── app/                   # 12 routes (/, /dashboard, /dashboard/[id], /model, /insights,
│   │   │                          #   /history, /tuning-history, /features, /about, /api-docs, /developers, 404)
│   │   ├── lib/                   # Types, API client, static data (models, insights), result-analysis heuristics
│   │   ├── hooks/                 # useHealth, useVersion, useExplanation
│   │   ├── stores/                # Zustand history store (localStorage, max 100)
│   │   └── components/
│   │       ├── layout/            # Navbar (sticky glass + status dot), Footer
│   │       ├── dashboard/         # PredictionForm (React Hook Form + Zod), ResultDashboard composer + result/ (9 report components)
│   │       ├── charts/            # ModelComparisonChart (grouped bar chart)
│   │       ├── insights/          # 6 compact merged sections for /insights page
│   │       ├── landing/           # 6 sections (Hero, FeatureCards, HowItWorks, TechStack, FAQ, DeveloperSection)
│   │       ├── model/             # BestModelCard, MetricsGrid, ModelComparisonTable
│   │       ├── shared/            # AnimatedCounter, ChartTooltip, LoadingSkeleton, StatusDot
│   │       └── ui/                # 18 shadcn/ui components (button, card, accordion, tabs, sheet, etc.)
│   └── public/                    # Data diagnostics & SHAP figures (15), markdown reports (6), sitemap/robots/manifest, favicon assets (ico/png)
│
├── tests/                         # 7 pytest files, ~63 tests
│   ├── test_api.py                # 12 — health, predict, explain, validation errors
│   ├── test_config.py             # 4 — config defaults, paths, utils
│   ├── test_data.py               # 2 — loader, preprocessor
│   ├── test_data_prep.py          # 6 — profiler, validator, builder, splitter, selector
│   ├── test_exceptions.py         # 8 — RFC 7807 exception hierarchy
│   ├── test_intelligence.py       # 16 — confidence, factors, benchmarks, recommendations
│   └── test_validation.py         # 15 — Pydantic schema validation
│
├── models/                        # 9 trained model files (6 baselines + 2 tuned + best_model) + metadata.json
│   ├── metadata.json              # Model comparison data (6 baselines + best metrics)
│   ├── best_model/model.joblib    # Deployed model (copy of baseline XGBoost, ROC-AUC 0.8146)
│   ├── xgboost_tuned/model.joblib
│   ├── catboost_tuned/model.joblib
│   └── {logistic_regression, decision_tree, random_forest, xgboost, lightgbm, catboost}/model.joblib
│
├── artifacts/                     # 6 inference pipeline artifacts
│   ├── preprocessor.pkl           # Cleaner + ColumnTransformer
│   ├── feature_builder.pkl        # Fitted FeatureBuilder
│   ├── scaler.pkl                 # Fitted StandardScaler
│   ├── feature_selector.pkl       # Fitted FeatureSelector (14 selected; + funding_stage = 15 model inputs)
│   ├── label_encoder.pkl          # Fitted OrdinalEncoder
│   └── feature_metadata.json      # 15 feature order, imputation values, 474 industry rates
│
├── datasets/
│   ├── raw/big_startup_secsees_dataset.csv  # 66,368 rows, 14 columns
│   ├── processed/                 # clean_startups.csv, featured_startups.csv, train.csv, test.csv
│   └── external/                  # External data sources (empty)
│
├── reports/                       # All generated reports
│   ├── data_profile/              # profile.json, profile.md, class_balance.json
│   ├── figures/                   # 14 data diagnostic figures (PNG)
│   ├── feature_selection/         # feature_selection.json + .md
│   ├── validation/                # validation_report.json + .md
│   ├── model_evaluation/          # model_comparison.csv, best_model_report.md, 32 figures
│   ├── shap/                      # SHAP global/summary/intelligence JSONs + 3 figures
│   ├── EDA.md (data diagnostics), performance.md, model_audit.md
│
├── configs/config.yaml            # Runtime configuration
├── logs/                          # app.log, training.log
├── mlruns/                        # MLflow tracking output (gitignored; created by training runs)
├── scripts/                       # Pipeline scripts and smoke tests
│
├── Dockerfile                     # python:3.11-slim, non-root, port 5001
├── render.yaml                    # Render Docker deployment
├── .dockerignore                  # Excludes venv, caches, MLflow
├── .env.example                   # 17 environment variables
├── requirements.txt               # 25+ Python dependencies
├── pyproject.toml                 # Python 3.11, black, isort, mypy, pytest
├── StartupIQ.bat                      # Launcher: opens backend + frontend in same window, launches browser
└── VERSION                        # 0.1.0
```

---

## Quick Start

### Prerequisites
- Python 3.11
- Node.js 20+ (for frontend)
- Docker (optional, for containerized deployment)

### Single-Console Launcher (Windows)

```bash
StartupIQ.bat        # Opens backend + frontend in same window, launches browser
```

### Manual - Backend API

```bash
# Set up Python virtual environment
python -m venv .venv
.venv\Scripts\Activate.ps1          # Windows
# source .venv/bin/activate         # macOS/Linux

# Install dependencies
pip install -r requirements.txt

# Optional: copy environment overrides. Not required — defaults work locally
# and no AI/API key is needed (the model and SHAP run locally).
Copy-Item .env.example .env          # PowerShell
# copy .env.example .env             # CMD

# Start the API server
uvicorn src.api.app:app --host 0.0.0.0 --port 5001
```

API at `http://127.0.0.1:5001/docs` (Swagger UI).

### Manual - Frontend Dashboard

```bash
cd startup-iq
npm install
$env:PORT=5000; npm run dev   # PowerShell (http://localhost:5000)
```

### Docker (Backend Only)

```bash
docker build -t startupiq-api .
docker run -p 5001:5001 startupiq-api
```

---

## API Documentation

### Endpoints

| Method | Path | Description | Response |
|--------|------|-------------|----------|
| `GET` | `/health` | Combined liveness/readiness probe with model metadata | `HealthResponse` |
| `GET` | `/health/live` | Simple liveness probe for container orchestrators | `{ status: "alive" }` |
| `GET` | `/health/ready` | Readiness probe - 200 only when model is loaded | `{ status: "ready", model }` |
| `GET` | `/version` | Full model version metadata + training metrics + dataset version + git commit | `VersionResponse` |
| `POST` | `/predict` | Submit startup attributes → full intelligence assessment | `IntelligenceResponse` |
| `POST` | `/explain` | Predict + SHAP feature attribution (all per-feature values) | `ExplainResponse` |

### Make a Prediction

```bash
curl -X POST http://127.0.0.1:5001/predict \
  -H "Content-Type: application/json" \
  -d '{
    "funding_total_usd": 5000000,
    "funding_rounds": 4,
    "country_code": "USA",
    "category_list": "software|saas|ai",
    "founded_at": "2015-03-01",
    "first_funding_at": "2016-01-15",
    "last_funding_at": "2021-06-30"
  }'
```

Response:

```json
{
  "startup_health_score": 74,
  "success_probability": 61.7,
  "predicted_outcome": "Likely Successful",
  "confidence": "Medium",
  "investor_risk_score": 26,
  "top_positive_factors": ["Company age (maturity)", "Funding duration", "Industry category"],
  "top_risk_factors": ["Total funding amount", "Average funding per round", "Geographic market"],
  "industry_benchmark": "Above Average (75% vs 53% industry avg)",
  "funding_assessment": "Adequate — above median funding",
  "recommendations": ["Diversify investor base before Series B", "Expand to secondary markets"],
  "model_name": "best_model",
  "explainable": true
}
```

### Input Validation

All inputs are validated server-side with descriptive RFC 7807 error responses:

| Field | Rules |
|-------|-------|
| `country_code` | ISO 3166-1 Alpha-3 (e.g. `USA`, `GBR`, `TZA`); legacy `tan` → `TZA` |
| `funding_total_usd` | ≥ 0, ≤ 10,000,000,000 |
| `funding_rounds` | ≥ 0, ≤ 20 |
| `category_list` | Pipe-separated, at least one category |
| `founded_at` | YYYY-MM-DD, between 1900 and today |
| Date ordering | `first_funding_at` ≥ `founded_at`, `last_funding_at` ≥ `first_funding_at` |

Invalid input returns **422** with field-level errors in RFC 7807 format:

```json
{
  "type": "https://startupiq.example.com/errors/validation-error",
  "title": "Validation Failed",
  "status": 422,
  "detail": "country_code must be ISO 3166-1 Alpha-3",
  "instance": "http://127.0.0.1:5001/predict",
  "errors": [{ "field": "country_code", "msg": "Invalid ISO 3166-1 Alpha-3 code: 'XX'" }]
}
```

---

## Dataset

The model is trained on `datasets/raw/big_startup_secsees_dataset.csv` - a Crunchbase-style export with:

| Stage | Stat | Value |
|-------|------|-------|
| Raw | Rows | 66,368 |
| Raw | Columns | 14 |
| Cleaned | Rows (operating/censored dropped) | 13,334 |
| Featured | Rows × Columns | 13,334 × 20 (9 engineered features) |
| Split | Train / Test (stratified 80-20) | 10,667 / 2,667 |
| Modeling | Success (acquired / IPO) | 7,096 (53.2%) |
| Modeling | Failure (closed) | 6,238 (46.8%) |
| Target derivation | `status` → binary `success` (acquired+ipo) vs `failure` (closed) | - |

**Raw columns (14):** `permalink`, `name`, `homepage_url`, `category_list`, `status`, `country_code`, `state_code`, `region`, `city`, `funding_total_usd`, `funding_rounds`, `founded_at`, `first_funding_at`, `last_funding_at`

The full ML data diagnostics - column profiles, missingness, distributions, correlations, feature engineering and the visualization gallery - is presented interactively on the **[/insights](http://localhost:5000/insights)** page.

---

## Model Performance

### Deployed Model - XGBoost (`best_model` artifact = baseline XGBoost)
| Metric | Value |
|--------|-------|
| ROC-AUC | **0.8146** |
| F1 Score | **0.7640** |
| Accuracy | **74.05%** |
| Training Time | 0.95s |

> The deployed `models/best_model/model.joblib` is byte-identical to the baseline
> `models/xgboost/model.joblib`. Tuned artifacts (`xgboost_tuned`, `catboost_tuned`)
> are present on disk but are not wired into the inference pipeline.
> The SVM + Random Forest tuning experiment is documented on the `/tuning-history` page.

### Model Comparison

| Model | ROC-AUC | F1 | Accuracy | Training Time |
|-------|---------|----|----------|---------------|
| **XGBoost (deployed)** | **0.8146** | **0.7640** | **74.05%** | 0.95s |
| CatBoost (baseline) | 0.8248 | 0.7688 | 75.22% | 2.27s |
| LightGBM | 0.8137 | 0.7545 | 73.68% | 0.41s |
| Logistic Regression | 0.8007 | 0.7331 | 73.00% | 0.036s |
| Random Forest | 0.7987 | 0.7491 | 72.59% | 1.37s |
| Decision Tree | 0.6418 | 0.6683 | 65.05% | 0.079s |

Interactive comparison charts available at the **[/model](http://localhost:5000/model)** page.

### Feature Engineering (9 derived features)

| Feature | Description |
|---------|-------------|
| `company_age_years` | (last_funding - founded_at) / 365.25 |
| `time_to_first_funding_days` | days from founding to first funding |
| `funding_duration_days` | days from first to last funding |
| `funding_duration_years` | same in years |
| `avg_funding_per_round` | total funding / rounds (handles zero) |
| `funding_frequency` | rounds / duration_years |
| `funding_total_log` | log1p(total funding) |
| `funding_rounds_log` | log1p(funding rounds) |
| `funding_stage` | seed(0-1), early(2-3), growth(4-6), late(7+) |

### Feature Selection (14 features via majority vote + `funding_stage` = 15 model inputs)
5 techniques used: **Correlation with target**, **Variance Threshold**, **Mutual Information**, **RFE (Logistic Regression)**, **Tree-based importance (Random Forest)**. Features selected by ≥2 methods pass the majority vote; `funding_stage` is always kept, giving the 15-column model input.

---

## Development

### Running Tests

```bash
# Backend (63 tests)
pytest                                          # all tests
pytest -v                                       # verbose
pytest tests/test_api.py -k "test_predict"      # single test

# Lint & type checking
flake8 src tests --max-line-length=100           # lint (pre-existing warnings remain)
mypy src --ignore-missing-imports                # type check (mypy is a dev dependency; install before running)

# Frontend
cd startup-iq
npm run lint                                     # eslint
npm run build                                    # production build check
```

### Code Quality

- **Python**: flake8 (line length 100), black, isort, mypy (dev dependencies in `requirements.txt`; not enforced in CI)
- **TypeScript**: strict mode, eslint with flat config + `eslint-config-next`
- **Backend tests**: 63 pytest tests covering API endpoints, data validation, exceptions, config, and intelligence engine

### Environment Variables

No `.env` file or AI/API key is required: the XGBoost model, SHAP explainer, and all artifacts are local. The defaults below are built in; use `.env` only to override them.

| Variable | Default | Description |
|----------|---------|-------------|
| `CORS_ORIGINS` | `http://localhost:5000,http://127.0.0.1:5000,https://startupiq.vercel.app` | Allowed CORS origins |
| `STRUCTURED` | `false` | Enable JSON structured logging |
| `LOG_LEVEL` | `INFO` | Logging level |
| `MODEL_NAME` | `best_model` | Model to load for inference |
| `NEXT_PUBLIC_API_URL` | `http://127.0.0.1:5001` | Backend URL (frontend) |

---

## Deployment

### Docker

```bash
docker build -t startupiq-api .
docker run -p 5001:5001 startupiq-api
```

**Notes:** Models and artifacts (`.pkl`, `.joblib`) are now included in the Docker image - the blanket exclusion was removed from `.dockerignore`.
The `StartupIQ.bat` launcher uses `.venv\Scripts\python.exe -m uvicorn` directly to avoid activation issues on Windows.

### Render

Push to a GitHub repo connected to [Render](https://render.com), or deploy manually using the included `render.yaml`. The service auto-deploys on every push.

---

## Backend Architecture Details

### Exception Hierarchy (RFC 7807 Problem Details)

```
AppException (status=500)
├── ValidationError (422)     — "Validation Failed"
├── PredictionError (500)     — "Prediction Failed"
├── ModelLoadError (503)      — "Model Not Available"
├── ConfigurationError (500)  — "Configuration Error"
└── DatasetError (500)        — "Dataset Error"
```

All exceptions serialize to `application/problem+json` with `type`, `title`, `status`, `detail`, `instance`, and field-level `errors`.

### Middleware Stack

| Layer | Purpose |
|-------|---------|
| 1. CORSMiddleware | Allows `localhost:5000`, `127.0.0.1:5000` + `startupiq.vercel.app` |
| 2. RequestIdMiddleware | UUID per request → `X-Request-ID` header + `request.state.request_id` |
| 3. LoggingMiddleware | Logs method, path, status, latency (structured JSON) |

### Inference Pipeline (end-to-end flow)

```
StartupFeatures (JSON)
  → Schemas validators (pycountry, date ordering, range checks)
  → Preprocessor.prepare_inference() (clean + impute with stored values)
  → FeatureBuilder.build_features() → 9 engineered features
  → _assemble_features(): OrdinalEncoder → select 15 model columns → StandardScaler
  → model.predict_proba() → success_probability
  → ShapExplainer.explain() → shap_values dict
  → StartupIntelligenceEngine.generate() → health, risk, factors, benchmark, recommendations
```

### SHAP Explainer Auto-Detection

| Model Type | Explainer Used |
|-------------|---------------|
| Tree models (XGBoost, RF, LGBM, CatBoost, DT) | `shap.TreeExplainer` |
| Linear models (Logistic Regression) | `shap.LinearExplainer` |
| Fallback | `shap.Explainer` (Kernel) |

---

## Product Roadmap

- [x] Data pipeline (profiling, cleaning, feature engineering, selection)
- [x] Model training (6 families) with hyperparameter optimization
- [x] Evaluation, SHAP explainability, MLflow tracking
- [x] FastAPI inference service with ISO validation, RFC 7807 errors, structured logging
- [x] Model versioning, safety audit, performance profiling
- [x] Docker deployment (Dockerfile + render.yaml)
- [x] Next.js frontend with prediction dashboard, model comparison, history
- [x] **ML Data & Feature Diagnostics page** - interactive pipeline diagnostics (6 compact merged sections)
- [x] **SHAP explanation wired to API** - real SHAP values on dashboard and detail pages
- [x] **Result Dashboard redesigned as AI consultant report** - 8-section investment-report flow with SHAP explainability panel, executive narrative, KPI gauges, opportunities/risks, and priority recommendations (Aug 2026)
- [ ] **Drift monitoring & scheduled retraining** - detect data drift and auto-retrain
- [ ] **API key authentication** - secure the API for production use
- [ ] **CI/CD pipeline** - GitHub Actions for lint, test, build, deploy
- [x] **Dark mode toggle** - persistent theme switching with system preference detection
- [x] **SHAP persistence in history** - store SHAP values with prediction records
- [x] **Favicon/image assets** - theme-aware favicon (PNG/ICO) with dark/light switching via init script
- [x] **License & author consistency** - GPL-3.0-or-later throughout, author set to Pawan Simha R
- [x] **Docker model inclusion** - `.dockerignore` no longer excludes `.joblib`/`.pkl`
- [x] **SHAP explainer detection** - fixed tree model detection for all 5 model families
- [x] **StartupIQ.bat venv fix** - uses `.venv\Scripts\python.exe -m uvicorn` directly instead of `activate.bat` to fix missing `shap` on global Python

## Links

| Platform | URL |
|----------|-----|
| **GitHub** | [github.com/PawanSimha](https://github.com/PawanSimha) |
| **LinkedIn** | [linkedin.com/in/pawansimha](https://www.linkedin.com/in/pawansimha) |
| **X / Twitter** | [x.com/pawansimha](https://x.com/pawansimha) |
| **Google Developer** | [g.dev/pawansimha](https://g.dev/pawansimha) |
| **Google Skills Profile** | [skills.google.com/public_profiles/...](https://www.skills.google.com/public_profiles/9108dded-855b-466a-b261-0a7519d472cf) |
| **Credly Badges** | [credly.com/users/pawansimha/badges](https://www.credly.com/users/pawansimha/badges) |

---

<p align="center">
  <b>Pawan Simha R</b>
  <br />
  <sub>Built with Python . FastAPI . XGBoost . SHAP . Next.js . React . TypeScript . Tailwind CSS</sub>
</p>
