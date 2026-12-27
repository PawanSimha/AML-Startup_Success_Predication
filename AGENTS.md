# Startup Success Prediction System: Agent Guide

## Project Overview

**StartupIQ**: Advanced, production-grade machine learning system for explainable startup success prediction. A two-tier system: Python/FastAPI ML backend (port 5001) + Next.js 16/React 19 frontend (port 5000). The XGBoost classifier (ROC-AUC 0.8146, 74.05% accuracy) trained on 13K+ historical startup outcomes combines multi-model benchmarking, Optuna HPO, 5-fold cross-validation, and SHAP explainability to produce transparent, actionable intelligence reports. The deployed `models/best_model/model.joblib` artifact is a copy of the baseline `models/xgboost/model.joblib`; tuned artifacts (`xgboost_tuned`, `catboost_tuned`) exist on disk but are not wired into the inference pipeline. Position the project as an **advanced ML system**, not a data science/analytics project.

---

## Project Structure

```
ROOT/
├── src/                               # Python ML backend (FastAPI, Pydantic v2)
│   └── __init__.py
│   ├── api/
│   │   └── app.py                     # FastAPI entrypoint: 6 endpoints, CORS, 3 middleware
│   ├── schemas.py                     # Pydantic v2 request/response models + ISO 3166-1 validation
│   ├── exceptions.py                  # RFC 7807 Problem Details error hierarchy (5 exception types)
│   ├── middleware.py                  # RequestIdMiddleware + LoggingMiddleware
│   ├── constants.py                   # Project-wide constants (model names, artifact filenames, target labels)
│   ├── config.py                      # YAML + .env configuration (dataclass-based AppConfig)
│   ├── paths.py                       # Centralized typed path resolution
│   ├── logging_config.py              # Structured JSON + standard logging
│   ├── models/
│   │   ├── inference_pipeline.py      # Prediction pipeline (loads 6 artifacts → predict → SHAP → intelligence)
│   │   ├── intelligence.py            # StartupIntelligenceEngine (rules-based health/risk/recommendations)
│   │   ├── trainer.py                 # ModelTrainer (6 model families with defaults)
│   │   ├── hpo.py                     # Hyperparameter optimization (Optuna + RandomizedSearchCV fallback)
│   │   └── registry.py               # Filesystem-based model registry
│   ├── features/
│   │   ├── preprocessing.py           # 2-stage: clean() + transform() (OrdinalEncoder + StandardScaler)
│   │   ├── builder.py                 # FeatureBuilder (9 engineered features from dates/funding)
│   │   ├── selection.py               # FeatureSelector (5 techniques + majority vote → 14 features; + funding_stage = 15 model inputs)
│   │   └── eda.py                     # EDA diagnostics (14 figures + reports)
│   ├── data/
│   │   ├── loader.py                  # CSV ingestion from raw/processed dirs
│   │   ├── profile.py                 # DataProfiler (structural + statistical profile)
│   │   ├── validation.py              # DataValidator (8 quality checks)
│   │   └── split.py                   # DataSplitter (stratified 80-20 or 70-15-15)
│   ├── explainability/
│   │   └── shap_explainer.py          # Auto-selects Tree/Linear/Kernel explainer
│   ├── evaluation/
│   │   ├── metrics.py                 # Classification metrics + cross-validation
│   │   └── visualization.py          # 15 evaluation figure types (CM, ROC, PR, calibration, etc.)
│   ├── pipelines/
│   │   ├── data_prep_pipeline.py      # Profile → Validate → EDA → Clean → Engineer → Select → Split
│   │   ├── training_pipeline.py       # Full 14-step training workflow (489 lines)
│   │   └── mlflow_utils.py            # MLflow experiment tracking wrapper
│   ├── utils/
│   │   ├── io.py                      # save/load_joblib, read/write_csv
│   │   └── decorators.py             # timer, memoize, flatten_dict
│   └── visualization/
│       └── plots.py                   # 10+ matplotlib/seaborn figure types (Agg backend)
│
├── startup-iq/                        # Next.js 16 frontend (React 19, Turbopack)
│   ├── src/
│   │   ├── app/                       # 12 routes
│   │   │   ├── page.tsx               # Landing page
│   │   │   ├── dashboard/
│   │   │   │   ├── page.tsx           # Prediction form + live results
│   │   │   │   └── [id]/page.tsx      # Detail/history view
│   │   │   ├── model/page.tsx         # Model comparison dashboard
│   │   │   ├── insights/page.tsx      # ML Data Diagnostics (6 compact merged sections)
│   │   │   ├── history/page.tsx       # Prediction history list
│   │   │   ├── tuning-history/page.tsx # SVM & Random Forest tuning experiment results
│   │   │   ├── features/page.tsx      # Feature showcase
│   │   │   ├── about/page.tsx         # About the project
│   │   │   ├── api-docs/page.tsx      # API reference
│   │   │   ├── developers/page.tsx    # Developer guide
│   │   │   └── not-found.tsx          # 404 page
│   │   ├── lib/
│   │   │   ├── types.ts               # 8 TypeScript interfaces (matching backend schemas)
│   │   │   ├── api-client.ts          # Typed fetch wrapper for all 6 endpoints
│   │   │   ├── models-data.ts         # Static model data (6 baselines, fallback when backend offline)
│   │   │   ├── insights-data.ts       # Static dataset metadata (507 lines, 18 exports)
│   │   │   ├── tuning-history-data.ts # SVM & Random Forest baseline/tuned metrics (from reports/experiments/svm_rf_experiment.json)
│   │   │   ├── result-analysis.ts     # Client-side heuristics (narrative, KPI tiers, factor classification, fallback SHAP)
│   │   │   ├── utils.ts               # cn() helper (clsx + tailwind-merge)
│   │   │   └── countries.ts           # ISO 3166-1 Alpha-3 country list with flags (249 entries)
│   │   ├── data/
│   │   │   └── categories.json        # 474 startup industry categories for multi-select
│   │   ├── hooks/
│   │   │   ├── use-health.ts          # Polls /health every 30s (controls Navbar online dot)
│   │   │   ├── use-version.ts         # One-shot /version fetch
│   │   │   └── use-explanation.ts     # POST /explain
│   │   ├── stores/
│   │   │   └── history-store.ts       # Zustand + localStorage persist (prediction history, max 100)
│   │   ├── components/
│   │   │   ├── layout/
│   │   │   │   ├── Navbar.tsx         # Sticky glass navbar, status dot from useHealth
│   │   │   │   └── Footer.tsx         # Site footer
│   │   │   ├── dashboard/
│   │   │   │   ├── PredictionForm.tsx  # React Hook Form + Zod, collapsible advanced fields
│   │   │   │   ├── ResultDashboard.tsx # Composer: assembles the 8-section AI consultant report
│   │   │   │   ├── HistoryPanel.tsx    # Slide-out Sheet history panel (Zustand store)
│   │   │   │   ├── OnboardingState.tsx # Feature card grid + 3-step onboarding guide
│   │   │   │   ├── CategoryMultiSelect.tsx # Searchable multi-select for 474 categories
│   │   │   │   ├── ReportPDF.tsx       # PDF document template (@react-pdf/renderer)
│   │   │   │   ├── ReportDownloadButton.tsx # PDF download trigger with loading state
│   │   │   │   └── result/             # 9 report components consumed by ResultDashboard
│   │   │   │       ├── SectionHeading.tsx        # Eyebrow + title header for each report section
│   │   │   │       ├── PredictionHero.tsx        # Verdict headline + 44px mono probability + confidence badge
│   │   │   │       ├── ExecutiveSummary.tsx      # "AI Business Insight" narrative (buildNarrative)
│   │   │   │       ├── BusinessHealthKPIs.tsx    # 4 KPI cards: Health/Risk semi-circle gauges, Growth/Funding bars
│   │   │   │       ├── KeyMetrics.tsx            # 6-metric company profile grid (funding, rounds, age, etc.)
│   │   │   │       ├── AIExplainability.tsx      # SHAP center-axis horizontal bars + FloatingTooltip impact
│   │   │   │       ├── OpportunitiesRisks.tsx    # Tailwinds & Headwinds two-panel factor cards
│   │   │   │       ├── RecommendationsSection.tsx # Priority-tagged recommendation cards
│   │   │   │       └── ReportActions.tsx         # Download / Share / New Prediction actions
│   │   │   ├── charts/
│   │   │   │   └── ModelComparisonChart.tsx   # Grouped bar chart (model metrics)
│   │   │   ├── insights/              # 6 compact diagnostics sections for /insights (ML Data Diagnostics)
│   │   │   │   ├── OverviewSection.tsx          # Stat cards row
│   │   │   │   ├── ColumnsQualitySection.tsx    # Table + inline missing bars + cleaning steps
│   │   │   │   ├── DistributionsSection.tsx     # Tabbed numerical + categorical charts
│   │   │   │   ├── CorrelationsSection.tsx      # Compact heatmap + top pairs list
│   │   │   │   ├── FeaturesTargetSection.tsx    # Target donut + importance bars + engineering table
│   │   │   │   ├── PipelineReportsSection.tsx   # Pipeline flow + gallery + download links
│   │   │   │   └── SectionHeader.tsx
│   │   │   ├── landing/              # 6 compact landing page sections
│   │   │   │   ├── HeroSection.tsx   # Hero + inline stat counters
│   │   │   │   ├── FeatureCards.tsx  # 4 feature cards + SHAP example sidebar
│   │   │   │   ├── HowItWorks.tsx    # 6-step pipeline flow
│   │   │   │   ├── TechStackSection.tsx
│   │   │   │   ├── FAQSection.tsx    # 7 Q&A accordion items
│   │   │   │   └── DeveloperSection.tsx  # Profile card + skills + highlights
│   │   │   ├── model/                # 3 model comparison components
│   │   │   │   ├── BestModelCard.tsx
│   │   │   │   ├── MetricsGrid.tsx
│   │   │   │   └── ModelComparisonTable.tsx
│   │   │   ├── shared/               # Shared components
│   │   │   │   ├── AnimatedCounter.tsx
│   │   │   │   ├── ChartTooltip.tsx   # Recharts tooltip + FloatingTooltip + useFloatingTooltip
│   │   │   │   ├── LoadingSkeleton.tsx
│   │   │   │   └── StatusDot.tsx
│   │   │   └── ui/                   # 18 shadcn/ui components from @base-ui/react
│   │   │       ├── accordion.tsx
│   │   │       ├── badge.tsx
│   │   │       ├── button.tsx
│   │   │       ├── calendar.tsx
│   │   │       ├── card.tsx
│   │   │       ├── combobox.tsx
│   │   │       ├── date-picker.tsx
│   │   │       ├── input.tsx
│   │   │       ├── label.tsx
│   │   │       ├── popover.tsx
│   │   │       ├── separator.tsx
│   │   │       ├── sheet.tsx
│   │   │       ├── skeleton.tsx
│   │   │       ├── sonner.tsx
│   │   │       ├── stepper.tsx
│   │   │       ├── table.tsx
│   │   │       ├── tabs.tsx
│   │   │       └── tooltip.tsx
│   │   ├── app/
│   │   │   ├── globals.css            # Tailwind v4 global styles
│   │   │   └── layout.tsx             # Root layout (navbar + footer + sonner + Inter/Geist Mono fonts)
│   │   └── public/
│   │       ├── images/StartupIQ-Light.webp  # Light theme logo (Navbar + Footer)
│   │       ├── images/StartupIQ-Dark.webp   # Dark theme logo
│   │       ├── images/StartupIQ-Light.png   # Light theme favicon PNG
│   │       ├── images/StartupIQ-Dark.png    # Dark theme favicon PNG
│   │       ├── images/StartupIQ-Light.ico   # Light theme favicon ICO (multi-res 16/32/48)
│   │       ├── images/StartupIQ-Dark.ico    # Dark theme favicon ICO (multi-res 16/32/48)
│   │       ├── images/insights/       # 15 data diagnostics & SHAP figures (PNG)
│   │       └── reports/               # 6 markdown reports for download
│   └── ...config files (next.config, tsconfig, tailwind, postcss, eslint, etc.)
│
├── tests/                             # Python backend tests
│   ├── test_api.py                    # 12 tests (API endpoints with TestClient)
│   ├── test_config.py                 # 4 tests (config defaults, paths)
│   ├── test_data.py                   # 2 tests (loader, preprocessor)
│   ├── test_data_prep.py             # 6 tests (profiler, validator, preprocessor, builder, splitter, selector)
│   ├── test_exceptions.py            # 8 tests (RFC 7807 exception hierarchy)
│   ├── test_intelligence.py          # 16 tests (intelligence engine logic)
│   └── test_validation.py            # 15 tests (Pydantic schema validation)
│
├── models/                            # Trained model artifacts
│   ├── metadata.json                  # Model comparison metadata (6 baselines + best metrics)
│   ├── best_model/model.joblib        # Deployed model (copy of baseline XGBoost, ROC-AUC 0.8146)
│   ├── logistic_regression/model.joblib
│   ├── decision_tree/model.joblib
│   ├── random_forest/model.joblib
│   ├── xgboost/model.joblib
│   ├── xgboost_tuned/model.joblib
│   ├── lightgbm/model.joblib
│   ├── catboost/model.joblib
│   └── catboost_tuned/model.joblib
│
├── artifacts/                         # Persisted inference pipeline artifacts
│   ├── preprocessor.pkl               # Fitted Preprocessor
│   ├── feature_builder.pkl            # Fitted FeatureBuilder
│   ├── scaler.pkl                     # Fitted StandardScaler
│   ├── feature_selector.pkl           # Fitted FeatureSelector (14 selected features; model input adds funding_stage = 15)
│   ├── label_encoder.pkl              # Fitted OrdinalEncoder
│   └── feature_metadata.json          # 588-line metadata (15 feature order, imputation values, 474 industry rates, funding percentiles)
│
├── datasets/
│   ├── raw/
│   │   └── big_startup_secsees_dataset.csv  # 66,368 rows, 14 columns (Crunchbase-style)
│   ├── processed/                     # Generated during data prep (gitignored)
│   └── external/
│
├── reports/
│   ├── data_profile/                  # profile.json, profile.md, class_balance.json, eda_numerical_summary.csv
│   ├── figures/                       # 14 data diagnostic figures (PNG)
│   ├── feature_selection/             # feature_selection.json, feature_selection.md
│   ├── validation/                    # validation_report.json, validation_report.md
│   ├── model_evaluation/
│   │   ├── model_comparison.csv
│   │   ├── best_model_report.md
│   │   ├── data_verification.json
│   │   └── figures/                   # 32 evaluation figures (CM, ROC, PR, calibration, prob dist, CV, model comparison)
│   ├── shap/                          # SHAP global/summary/intelligence JSONs + 3 figures
│   ├── EDA.md
│   ├── performance.md
│   └── model_audit.md
│
├── configs/
│   └── config.yaml                    # All runtime configuration
├── scripts/                           # 7 pipeline & utility scripts (complete_pipeline, run_data_prep, run_training, audit_model, profile_performance, test_api_smoke, etc.)
│
├── Dockerfile                         # python:3.11-slim, non-root user, port 5001
├── render.yaml                        # Render Docker deployment config
├── .dockerignore                      # Excludes venv, caches, MLflow
├── .env.example                       # Environment variable template (17 keys)
├── requirements.txt                   # Python deps (numpy, pandas, scikit-learn, xgboost, shap, fastapi, etc.)
├── pyproject.toml                     # Python 3.11, black, isort, mypy, pytest config
├── PRD.md                             # Product Requirements Document
├── StartupIQ.bat                        # Launcher: opens backend + frontend in same window, launches browser
└── VERSION                            # 0.1.0
```

---

## Commands

### Launcher
```bash
StartupIQ.bat                                    # Opens backend + frontend in same window, launches browser
# Manual alternative — 2 separate terminals:
# Terminal 1: .venv\Scripts\Activate.ps1 && uvicorn src.api.app:app --host 0.0.0.0 --port 5001
# Terminal 2: cd startup-iq && npm run dev
```

### Backend (root)
```bash
.venv\Scripts\Activate.ps1                    # activate venv (Windows)
uvicorn src.api.app:app --host 0.0.0.0 --port 5001  # start API
pip install -r requirements.txt               # install deps (Python >=3.11,<3.12)
pytest                                         # run all 7 test files (~63 tests)
pytest tests/test_api.py -k "test_predict"    # single test
black src tests --check                        # check formatting (Python 3.11; not enforced in CI)
isort src tests --check-only                    # check imports (Python 3.11)
flake8 src tests --max-line-length=100        # lint (pre-existing warnings remain)
mypy src --ignore-missing-imports             # typecheck (mypy is a dev dependency; install before running)
```

### Frontend (startup-iq/)
```bash
cd startup-iq
npm run dev              # dev server on :5000 (Turbopack)
npm run build            # production build (all 12 routes)
npm run lint             # eslint
npm run start            # serve production build
```

### Docker
```bash
docker build -t startupiq-api .
docker run -p 5001:5001 startupiq-api
```

---

## API Endpoints (6 total)

| Method | Path | Response Type | Description |
|--------|------|---------------|-------------|
| GET | `/health` | `HealthResponse` | Combined liveness/readiness + model metadata + uptime |
| GET | `/health/live` | `{status: "alive"}` | Simple liveness probe |
| GET | `/health/ready` | `{status, model}` | Readiness probe (200 only when model loaded) |
| GET | `/version` | `VersionResponse` | Full model version + training metrics + dataset version + git commit |
| POST | `/predict` | `IntelligenceResponse` | Submit startup features → full intelligence report |
| POST | `/explain` | `ExplainResponse` | Predict + SHAP feature attribution (per-feature values) |

### Request Flow (InferencePipeline)
```
StartupFeatures (JSON)
  → src/schemas.py validators (pycountry ISO 3166-1, date ordering, range checks)
  → Preprocessor.prepare_inference() (clean + impute)
  → FeatureBuilder.build_features() (9 engineered features)
  → _assemble_features(): OrdinalEncoder → select 15 model columns → StandardScaler
  → model.predict_proba() → success_probability
  → ShapExplainer.explain() → shap_values dict
  → StartupIntelligenceEngine.generate() → health_score, risk_score, factors, benchmark, recommendations
  → IntelligenceResponse or ExplainResponse
```

---

## Backend Architecture Details

### Exception Hierarchy (RFC 7807)
```
AppException (status=500)
├── ValidationError (422)     — "Validation Failed"
├── PredictionError (500)     — "Prediction Failed"
├── ModelLoadError (503)      — "Model Not Available"
├── ConfigurationError (500)  — "Configuration Error"
└── DatasetError (500)        — "Dataset Error"
```

All exceptions serialize to `application/problem+json` with `type`, `title`, `status`, `detail`, `instance`, and field-level `errors`.

### Middleware Stack (top to bottom)
1. `CORSMiddleware` - allows `localhost:5000` + `startupiq.vercel.app`
2. `RequestIdMiddleware` - UUID per request → `X-Request-ID` header + `request.state.request_id`
3. `LoggingMiddleware` - logs method, path, status, latency (structured JSON)

### Inference Pipeline Artifacts
The pipeline loads 6 files from `artifacts/`:
- **preprocessor.pkl**: Cleaner + ColumnTransformer (OrdinalEncoder for cats, StandardScaler for nums)
- **feature_builder.pkl**: 9 engineered features from date/funding fields
- **scaler.pkl**: Fitted StandardScaler
- **feature_selector.pkl**: Majority vote from 5 selection techniques → 14 selected features (`funding_stage` is always kept, giving 15 model inputs)
- **label_encoder.pkl**: OrdinalEncoder for inference
- **feature_metadata.json**: 15 feature order, 9 input columns, imputation values, 474 industry success rates, funding percentiles

### Feature Engineering (9 derived features)
1. `company_age_years` = (last_funding - founded_at) / 365.25
2. `time_to_first_funding_days` = (first_funding - founded_at)
3. `funding_duration_days` = (last_funding - first_funding)
4. `funding_duration_years` = same in years
5. `avg_funding_per_round` = total / rounds (handles 0)
6. `funding_frequency` = rounds / duration_years
7. `funding_total_log` = log1p(total)
8. `funding_rounds_log` = log1p(rounds)
9. `funding_stage` = seed(0-1), early(2-3), growth(4-6), late(7+)

### Feature Selection (14 features via majority vote + `funding_stage` = 15 model inputs)
5 techniques: Correlation with target, Variance Threshold, Mutual Information, RFE (LR), Tree-based importance (RF). Features selected by ≥2 methods pass.

### Trained Models (recorded in `reports/model_evaluation/model_comparison.csv`)
| Model | ROC-AUC | F1 | Accuracy | Training Time |
|-------|---------|----|----------|---------------|
| **XGBoost (deployed `best_model`)** | **0.8146** | **0.7640** | **74.05%** | 0.95s |
| CatBoost (baseline) | 0.8248 | 0.7688 | 75.22% | 2.27s |
| LightGBM | 0.8137 | 0.7545 | 73.68% | 0.41s |
| Logistic Regression | 0.8007 | 0.7331 | 73.00% | 0.036s |
| Random Forest | 0.7987 | 0.7491 | 72.59% | 1.37s |
| Decision Tree | 0.6418 | 0.6683 | 65.05% | 0.079s |

Note: `xgboost_tuned` and `catboost_tuned` artifacts exist on disk but have no recorded comparison rows; the deployed `best_model` is byte-identical to the baseline `xgboost` model.

### Dataset
| Stage | Rows | Detail |
|-------|------|--------|
| Raw | 66,368 | 14 columns, Crunchbase-style export |
| Cleaned | 13,334 | Operating/censored dropped (success 7,096 / failure 6,238, 53.2%) |
| Featured | 13,334 × 20 | + 9 engineered features |
| Split | 10,667 train / 2,667 test | Stratified 80-20 |
| Target | binary | `success` (acquired+ipo) vs `failure` (closed) |

---

## Frontend Architecture Details

### Tech Stack
- **Framework**: Next.js 16.2.10 (Turbopack), React 19.2.4, TypeScript 5.x
- **UI**: Tailwind CSS v4, shadcn/ui components from `@base-ui/react` v1.6 (NOT Radix)
- **State**: Zustand 5 with `persist` middleware (localStorage)
- **Forms**: React Hook Form v7 + Zod v4
- **Charts**: Recharts 3.9 (model comparison); gauges/bars in the result report are custom inline SVG + framer-motion
- **Animations**: Framer Motion 12.42
- **Notifications**: Sonner

### Page Data Sources
| Page | Data Source | Backend Required? |
|------|-------------|-------------------|
| `/` Landing | Hardcoded (6 components: Hero, FeatureCards, HowItWorks, TechStack, FAQ, DeveloperSection) | No |
| `/dashboard` | POST `/predict` + POST `/explain` | Yes |
| `/dashboard/[id]` | Zustand store (history) + POST `/explain` | Partially |
| `/model` | Static `models-data.ts` + GET `/version`, GET `/health` | No (falls back) |
| `/insights` | Static `insights-data.ts` (507 lines, 18 exports) | No |
| `/history` | Zustand store (localStorage) | No |
| `/tuning-history` | Static `tuning-history-data.ts` (from `reports/experiments/svm_rf_experiment.json`) | No |
| `/features`, `/about`, `/api-docs`, `/developers` | Hardcoded | No |

### UI Component Pattern (base-ui)
All 18 `ui/` components wrap `@base-ui/react` primitives using the `render` prop pattern (NOT Radix `asChild`). Example:
```tsx
// Button with link — nativeButton auto-detected from render prop
<Button render={<a href="/dashboard" />}>Go to Dashboard</Button>
```

**Button `nativeButton` auto-detection**: `button.tsx` detects the `render` prop - when present, sets `nativeButton={false}`; when absent, defaults to `true`. No manual `nativeButton` needed in consumers.

**Accordion**: Takes `multiple` boolean prop (NOT `type="multiple"`).

### API Client (api-client.ts)
Typed fetch wrapper with:
- `ApiError` class with `.status`, `.detail`, `.fieldErrors`
- Auto `Content-Type: application/json`
- Error body parsing (RFC 7807 field-level errors)
- 6 typed methods: `health()`, `healthLive()`, `healthReady()`, `version()`, `predict(data)`, `explain(data)`

### State Management
- **Zustand** store with `persist` middleware → localStorage key `startup-iq-history`
- Capped at 100 prediction records (`PredictionRecord[]`)
- Each record: `{ id, timestamp, input: StartupFeatures, result: IntelligenceResponse, shapValues }`
- No server-side persistence

---

## Key Architecture & Gotchas

- **CORS**: Backend allows `http://localhost:5000` by default. Configure via `CORS_ORIGINS` env var (comma-separated). If Navbar shows "Offline" in browser, check CORS headers first.
- **Model page** (`/model`): Uses static data from `src/lib/models-data.ts` (7 models) plus the "Training & Evaluation Protocol" panel. Does NOT fetch model data from backend - the `/models/metadata.json` endpoint does not exist. Uses `/version` + `/health` only for live metadata; falls back to defaults when backend offline.
- **ML Data Diagnostics page** (`/insights`, navbar label "ML Diagnostics"): Interactive diagnostics dashboard (6 compact merged sections) tracing data quality, distributions, correlations, feature engineering, and pipeline reports. Uses static data from `src/lib/insights-data.ts` (no backend endpoint). Report figures are copied from `reports/figures/` and `reports/shap/` into `startup-iq/public/images/insights/`; markdown reports are copied into `startup-iq/public/reports/` for download buttons.
- **Hydration safety - `toLocaleString()`**: Always pass explicit `"en-US"` locale (`.toLocaleString("en-US")`). Node.js SSR may use Indian grouping (e.g. `1,84,78,604`) while browser uses US grouping (`18,478,604`), causing hydration mismatch.
- **`StartupIQ.bat` launcher mechanics**: Canonical dev launcher at project root. Opens backend and frontend in same window (`start /B`). Browser opens at `localhost:5000`. Close the window to stop both servers. Uses `.venv\Scripts\python.exe -m uvicorn` directly (bypasses `activate.bat` which failed in `start /B` subprocesses). Was deleted during Jul 2026 repo cleanup and **recreated + verified Aug 2026** (both servers start, `/health` returns ok).
- **Input validation** (backend `src/schemas.py`):
  - `country_code`: ISO 3166-1 Alpha-3 (validated via pycountry). Legacy code `tan` → `TZA`.
  - `funding_total_usd`: ≥ 0, ≤ 10B. `funding_rounds`: 0–20.
  - Dates: YYYY-MM-DD, 1900–today. `first_funding_at ≥ founded_at`, `last_funding_at ≥ first_funding_at`.
  - Errors return RFC 7807 JSON with field-level detail.
- **Backend Python**: 3.11 only (specified in pyproject.toml). Do NOT change.
- **No CI/CD**, no pre-commit hooks, no frontend tests. Lint ordering: `eslint` (frontend) / `flake8 → mypy` (backend).
- **Docker image**: slim Python 3.11, builds with gcc. `.dockerignore` excludes venv, caches, MLflow, logs, figures, notebooks (datasets included). NOTE: The blanket `.joblib`/`.pkl` exclusion was removed - models and artifacts are now included in the image.
- **Environment**: Copy `.env.example` to `.env` for backend vars. Frontend uses `NEXT_PUBLIC_API_URL` (default `http://127.0.0.1:5001` — use `127.0.0.1`, not `localhost`, to avoid the Windows IPv6→IPv4 ~2s stall on every request).
- **Open the dev site via `localhost:5000`, NOT `127.0.0.1:5000`**: Next.js dev (16.x) blocks cross-origin requests to dev-only resources (e.g. `/_next/webpack-hmr`) for hosts not in `allowedDevOrigins`. Opening via `127.0.0.1:5000` silently kills client-side hydration — pages render SSR HTML but React never attaches (framer-motion stuck at `opacity:0`, `AnimatedCounter` stays `0.00`, no `__reactProps$` keys, no errors). `next.config.ts` sets `allowedDevOrigins: ["localhost", "127.0.0.1", "192.168.29.136"]` so BOTH URLs (plus the LAN IP `next dev` prints) hydrate; if that config is ever removed, `127.0.0.1:5000` regresses.
- **SHAP explain pattern**: The `/explain` endpoint needs the original form `StartupFeatures` input. On the dashboard page, store it in a `useRef` (`lastFormData.current = data`) before calling `predict()`. On the detail page, it's available as `record.input`. `ResultDashboard` receives `shapValues` and renders them via the `result/AIExplainability.tsx` component; if no SHAP values are present it falls back to `buildFallbackShap(result)` from `lib/result-analysis.ts` (derived from `top_positive_factors` / `top_risk_factors`).
- **Forgetting `"use client"`**: Required on any component using hooks, state, events, or browser APIs.
- **SheetTrigger nesting issue**: Unlike `DialogTrigger` (which has `nativeButton={false}`), `SheetTrigger` renders a native `<button>`. When `<Button>` (which also renders `<button>`) is nested inside, you get invalid HTML. Always use `render` prop: `<SheetTrigger render={<Button .../>}>content</SheetTrigger>`.
- **`Date.now()` / `Math.random()` in render**: React Compiler flags these as impure. Wrap in `useState(() => Date.now())` lazy initializer or `useMemo` (though `useMemo` may still be flagged).

---

## Resolved Bugs

- **Result Dashboard redesigned as AI consultant report** (fixed Aug 2026): Replaced the old stats-style result view (probability gauge, health/risk donuts, SHAP waterfall) with an 8-section "investment report" flow rendered by `ResultDashboard.tsx` (composer) + 9 components in `components/dashboard/result/`. New sections: Prediction Hero (verdict + 44px mono probability), Executive Summary (narrative), Business Health KPIs (semi-circle gauges + bars), Key Metrics grid, AI Explainability (SHAP center-axis bars), Opportunities & Risks (Tailwinds/Headwinds), Recommendations (priority-tagged), Report Actions. Client-side heuristics moved to `lib/result-analysis.ts` (buildNarrative, classifyFactor, buildFallbackShap, deriveMetrics, etc.). Deleted dead chart components: `charts/ProbabilityGauge.tsx`, `charts/HealthRiskDonuts.tsx`, `charts/SHAPWaterfall.tsx` (only `ModelComparisonChart.tsx` remains). Verified via CDP on fresh Chrome profile: success + failure records hydrate, all 8 sections render, responsive at 1440px and 390px, zero console errors.
- **Geist Mono font never loaded** (fixed Aug 2026): `globals.css` referenced `--font-geist-mono` (used by mono utility classes) but `layout.tsx` only loaded `Inter`. Added `Geist_Mono` from `next/font/google` with `variable: "--font-geist-mono"` on the body. Verified via CDP: probability numerals now render in "Geist Mono".
- **Blank content / no hydration when opened via `127.0.0.1:5000`** (fixed Aug 2026): All routes rendered only header/footer; framer-motion stuck at `opacity:0`, `AnimatedCounter` stayed `0.00`, no `__reactProps$` on elements, no console errors. Root cause was NOT framer-motion (v12.42.2 already contains the #3565 fix) — Next.js 16 dev blocks cross-origin requests to dev-only resources (`/_next/webpack-hmr`) from `127.0.0.1`, silently killing client-side hydration. SSR HTML was complete; React just never attached. Fixed by adding `allowedDevOrigins: ["localhost", "127.0.0.1", ...]` to `next.config.ts`. Verified via CDP probe: `__reactFiber$`/`__reactProps$` keys present, `propsOnLink:true`, hero counters rendered, motion elements at `opacity:1` on both URLs.
- **SHAP waterfall wired to API** (fixed Jul 2026): Both `dashboard/page.tsx` and `dashboard/[id]/page.tsx` now call `api.explain()` with the original form data. The dashboard page uses a `useRef` to store the last submitted input (`lastFormData`); the detail page uses `record.input` from the history store. Falls back to dummy data if the API is unavailable.
- **Dashboard [id] detail page explain** (fixed Jul 2026): `onExplain` now calls `explain(record.input)` via the `useExplanation` hook and shows a loading state while the API responds.
- **Button `nativeButton` console errors** (fixed Jun 2026): 3 edits in `button.tsx` (auto-detection), `dialog.tsx` (DialogTrigger + DialogPrimitive.Close with `nativeButton={false}`).
- **Hydration mismatch** (fixed Jun 2026): `"en-US"` locale added to all `toLocaleString()` calls in `StatisticalAnalysis.tsx` and `ColumnExplorer.tsx`.
- **DownloadReports.tsx refactored** (fixed Jun 2026): Uses semantic `<a>` tag with `buttonVariants()` instead of `<Button render={<a.../>}>`.
- **Frontend launcher simplified** (fixed Jul 2026): `StartupIQ.bat` opens backend and frontend in the same window (both via `start /B`) with a titled browser launch; `frontend.cmd` and `stop.bat` deleted; Button `nativeButton` auto-detection fixed.
- **Nested `<button>` in SheetTrigger** (fixed Jul 2026): `SheetTrigger` rendered a `<button>` containing `<Button>` which also rendered a `<button>`, causing hydration error. Fixed by using `render` prop on `SheetTrigger` to render Button directly (single `<button>`).
- **`Date.now()` impure in render** (fixed Jul 2026): `ReportDownloadButton.tsx` used `Date.now()` directly in JSX prop, triggering React Compiler purity warning. Fixed by wrapping in `useState(() => Date.now())` lazy initializer.
- **`localStorage` hydration mismatch** (fixed Jul 2026): `PredictionForm` read `localStorage` inside `useState` initializer, which ran during SSR (returning `false`) then `true` on client hydration, causing mismatch. Fixed by moving localStorage read to `useEffect`.
- **`useCallback` conditional hook** (fixed Jul 2026): `dashboard/[id]/page.tsx` called `useCallback` after an early return, violating React Rules of Hooks. Fixed by moving all hooks before early return.
- **`toLocaleString()` without locale** (fixed Jul 2026): Two calls without `"en-US"` locale in `dashboard/[id]/page.tsx` and `history/page.tsx`, risking hydration mismatch on Indian-config browsers. Fixed by adding `"en-US"` to both.
- **Duplicate ReportDownloadButton** (fixed Jul 2026): `ResultDashboard.tsx` rendered the download button twice (in the action row + at the bottom). Removed the duplicate.
- **Dead component removal** (fixed Jul 2026): Four unused landing components removed - `ArchitectureSection.tsx`, `WorkflowTimeline.tsx`, `StatsSection.tsx`, `ExplainabilitySection.tsx`. Their functionality was superseded by `HowItWorks.tsx` and `FeatureCards.tsx`.
- **TechStackSection dead conditional** (fixed Jul 2026): Both branches of `isComponent` ternary rendered identical output. Removed the `isComponent` flag and simplified render.
- **Backend tests broken** (fixed Jul 2026): `TestClient` required `httpx2`. Added to `requirements.txt`. All 63 tests pass.
- **Theme toggle added** (fixed Jul 2026): Navbar now has sun/moon toggle button. Theme script in `<head>` prevents flash. State reads from `<html>.dark` class set by script.
- **Dark/light logos** (fixed Jul 2026): WebP logo images in Navbar/Footer switch via `dark:hidden` / `hidden dark:block` classes.
- **`<img>` → `<Image>` in PipelineReportsSection** (fixed Jul 2026): Two `<img>` elements replaced with `next/image` for optimized loading, fixing lint warnings.
- **Merge duplicate lucide-react imports** (fixed Jul 2026): `features/page.tsx` had two separate import statements from `lucide-react`. Merged into one.
- **Missing dark mode CSS** (fixed Jul 2026): Added theme initialization script to `layout.tsx` `<head>` that checks localStorage + system preference before hydration.
- **License & author inconsistency** (fixed Jul 2026): `pyproject.toml` said MIT + "Startup Success Prediction Team" while sources said GPLv3 + "Pawan Simha R". Fixed both to GPL-3.0-or-later / Pawan Simha R.
- **SHAP explainer detection** (fixed Jul 2026): `shap_explainer.py` checked `TREE_MODELS` tuple (lowercase registry names) against Python class names. Fixed to check for `"Forest"`, `"Tree"`, `"XGB"`, `"LGBM"`, `"CatBoost"` in class name.
- **Docker model exclusion** (fixed Jul 2026): `.dockerignore` excluded `*.pkl` and `*.joblib`, causing runtime crashes. Removed the blanket exclusion - models now ship in the image.
- **Favicon theme awareness** (fixed Jul 2026): Added `StartupIQ-Light.ico`, `StartupIQ-Light.png`, `StartupIQ-Dark.png` to `public/images/`. Theme init script and `toggleTheme()` swap between light/dark PNG favicons.
- **3 stub scripts deleted** (fixed Jul 2026): `inference.py`, `evaluate.py`, `predict.py` all raised `NotImplementedError`. Deleted as dead code - FastAPI uses `InferencePipeline`.
- **`.env.example` completed** (fixed Jul 2026): Added missing `CORS_ORIGINS`, `STRUCTURED`, `NEXT_PUBLIC_API_URL` entries.
- **`"use client"` directive spacing** (fixed Jul 2026): 4 hook files had `"use client";/**` on one line. Split to `"use client";\n/**` for build tool compatibility.
- **PRD.md URL & version** (fixed Jul 2026): Repository URL had embedded space; version said `1.0.0` instead of `0.1.0`.
- **`pyproject.toml` author/license** (fixed Jul 2026): See license entry above.
- **StartupIQ.bat venv activation failure** (fixed Jul 2026): `start /B cmd /c "call .venv\Scripts\activate.bat && uvicorn ..."` failed to propagate venv activation to the subprocess, falling back to global Python (missing `shap`). Fixed by using `.venv\Scripts\python.exe -m uvicorn` directly.

---

## Common Mistakes

- Editing backend model files (scripts/) - backend is complete, do NOT retrain or modify.
- Fetching `/models/metadata.json` - does not exist. Use `lib/models-data.ts` for model comparison data.
- Editing the ML Data Diagnostics static data (`src/lib/insights-data.ts`) to "fix" numbers - values are derived from the real `reports/` data diagnostic artifacts; only change if the source reports change.
- Framing StartupIQ as a "data science project" or analytics dashboard - use advanced ML / ML engineering / MLOps terminology (feature pipeline, model benchmarking, HPO, cross-validation, SHAP, production inference).
- Running frontend without backend running - most pages work with fallback data; only dashboard prediction and Navbar health dot need backend.
- Using Radix UI imports - shadcn/ui components were scaffolded from `@base-ui/react`, not `@radix-ui`.
- Writing server components that use browser APIs - add `"use client"` directive.
- Importing deleted chart components (`ProbabilityGauge`, `HealthRiskDonuts`, `SHAPWaterfall`) - removed in Aug 2026. Result rendering lives in `components/dashboard/result/`; `components/charts/` now holds only `ModelComparisonChart.tsx`.
- Storing large state in Zustand recoverable panel store - the history store maxes at 100 records for performance.
- Assuming model files ship with Docker - previously `.dockerignore` excluded `.joblib` and `.pkl` files. This has been fixed - models now ship in the Docker image.

---

## Repository Cleanup (Jul 2026)

Removed unnecessary files and folders to maintain a clean repository:

| Removed | Reason |
|---------|--------|
| `train.py` | Training entrypoint - backend is complete; models already trained |
| `audit_em_dashes.ps1` | One-time audit script (completed) |
| `StartupIQ.bat` | Duplicate audit batch file — **later recreated + verified Aug 2026** as the canonical launcher (see Commands) |
| `catboost_info/` | CatBoost training artifacts (gitignored) |
| `mlruns/` | MLflow experiment data (gitignored) |
| `logs/` | Application logs (gitignored) |
| `datasets/processed/*.csv` | Generated processed data (gitignored) |
| All `__pycache__/` directories | Python bytecode caches (gitignored) |

All removed items were already in `.gitignore` - no history pollution.
