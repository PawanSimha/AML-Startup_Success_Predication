# StartupIQ - Project Context

> Canonical reference for StartupIQ, an advanced production-grade machine learning system. Every number in this file has been verified against the actual repository. Version `0.1.0` (GPL-3.0-or-later, Copyright 2026 Pawan Simha R).

---

## 1. What This Project Is

**StartupIQ** is an advanced machine learning system with explainable intelligence. It answers: *"Given a startup's funding history, geography, and industry, how likely is it to succeed (acquired/IPO) vs. fail (closed)?"*

The system is a two-tier ML application:

- **Backend** (port 5001): Python 3.11 / FastAPI ML service
- **Frontend** (port 5000): Next.js 16 / React 19 web app

The production model is an **XGBoost classifier with ROC-AUC 0.8146** (the deployed `best_model` artifact is byte-identical to the baseline `xgboost` model), trained on 13,334 historical startup outcomes, combined with SHAP explainability to produce transparent intelligence reports.

---

## 2. Verified Project Facts

### Versioning & License
| Item | Value | Source |
|------|-------|--------|
| Version | `0.1.0` | `VERSION`, `pyproject.toml`, `PRD.md` |
| License | GPL-3.0-or-later | `LICENSE`, `pyproject.toml` |
| Author | Pawan Simha R (2026) | `pyproject.toml` |
| Python | `>=3.11,<3.12` | `pyproject.toml` |

### Best Model (Production)
| Metric | Value |
|--------|-------|
| Algorithm | XGBoost (baseline artifact deployed as `best_model`) |
| ROC-AUC | 0.8146 |
| F1 | 0.7640 |
| Accuracy | 74.05% |
| Training time | 0.95s |
| Artifact | `models/best_model/model.joblib` |

Sources: `models/metadata.json`, `reports/model_evaluation/best_model_report.md`, `reports/model_evaluation/model_comparison.csv`.

### Model Inventory (9 joblib files on disk)
6 baselines + 2 tuned + 1 best:
`logistic_regression`, `decision_tree`, `random_forest`, `xgboost`, `lightgbm`, `catboost`, `xgboost_tuned`, `catboost_tuned`, `best_model`.

- `models/metadata.json` contains the 6 baseline metrics + best metrics (NOT tuned entries).
- `models/best_model/model.joblib` is byte-identical to `models/xgboost/model.joblib`; `xgboost_tuned`/`catboost_tuned` are on disk but not wired into the pipeline.
- Frontend model-comparison data lives in `startup-iq/src/lib/models-data.ts` (6 baseline models) - the backend has no `/models/metadata.json` endpoint. SVM/RF tuning results live in `startup-iq/src/lib/tuning-history-data.ts`, sourced from `reports/experiments/svm_rf_experiment.json`.

### Dataset
| Stage | Rows | Detail |
|-------|------|--------|
| Raw | 66,368 | 14 columns, Crunchbase-style export |
| Cleaned | 13,334 | Operating/censored dropped; success 7,096 (53.2%) / failure 6,238 |
| Featured | 13,334 × 20 | 9 engineered features added |
| Split | 10,667 / 2,667 | Stratified 80-20 train/test (`datasets/processed/train.csv`, `test.csv`) |

Raw CSV: `datasets/raw/big_startup_secsees_dataset.csv`. 14 columns: `permalink, name, homepage_url, category_list, status, country_code, state_code, region, city, funding_total_usd, funding_rounds, founded_at, first_funding_at, last_funding_at`.

### Features
- **9 engineered features** from date/funding fields (company_age_years, time_to_first_funding_days, funding_duration_days, funding_duration_years, avg_funding_per_round, funding_frequency, funding_total_log, funding_rounds_log, funding_stage).
- **15-feature model input** (`feature_order` in `artifacts/feature_metadata.json`); 14 features selected by majority vote across 5 techniques + `funding_stage`.
- `feature_selector.pkl` / `feature_metadata.json` `selected_features` list 14 selected features; `feature_order` adds `funding_stage` for 15 model inputs.
- 5 selection techniques: correlation, variance threshold, mutual information, RFE (LR), tree importance (RF).

### Frontend Reference Data (verified counts)
| Item | Actual | File |
|------|--------|------|
| Countries (ISO 3166-1 Alpha-3 + flags) | **249** | `startup-iq/src/lib/countries.ts` |
| Industry categories | **474** | `startup-iq/src/data/categories.json` |
| Industry success rates | **474** | `artifacts/feature_metadata.json` |
| Insights page figures | **15** PNG | `startup-iq/public/images/insights/` |
| SHAP figures | **3** PNG (+ 3 JSON) | `reports/shap/` |
| Reports for download | 6 markdown | `startup-iq/public/reports/` |
| Hooks | 3 | `startup-iq/src/hooks/` |
| Result report components | 9 | `startup-iq/src/components/dashboard/result/` |
| shadcn/ui components | 18 | `startup-iq/src/components/ui/` |

### API (6 endpoints)
| Method | Path | Purpose |
|--------|------|---------|
| GET | `/health` | Liveness/readiness + model metadata + uptime |
| GET | `/health/live` | Simple liveness probe |
| GET | `/health/ready` | Readiness (200 only when model loaded) |
| GET | `/version` | Model version + metrics + dataset version + git commit |
| POST | `/predict` | Full intelligence report |
| POST | `/explain` | Predict + SHAP feature attribution |

Middleware stack (top→bottom): CORSMiddleware → RequestIdMiddleware → LoggingMiddleware.

### Error Handling
RFC 7807 `application/problem+json`. Hierarchy: `AppException(500)` → `ValidationError(422)`, `PredictionError(500)`, `ModelLoadError(503)`, `ConfigurationError(500)`, `DatasetError(500)`.

### Tests (63 total, all passing)
| File | Count | Focus |
|------|-------|-------|
| test_api.py | 12 | Endpoints via TestClient |
| test_config.py | 4 | Config defaults, paths |
| test_data.py | 2 | Loader, preprocessor |
| test_data_prep.py | 6 | Profiler, validator, builder, splitter, selector |
| test_exceptions.py | 8 | RFC 7807 hierarchy |
| test_intelligence.py | 16 | Intelligence engine |
| test_validation.py | 15 | Pydantic schema |

---

## 3. Architecture

### Request Flow (InferencePipeline)
```
StartupFeatures (JSON)
  → schemas.py validators (pycountry ISO 3166-1, date ordering, range checks)
  → Preprocessor.prepare_inference() (clean + impute)
  → FeatureBuilder.build_features() (9 engineered features)
  → _assemble_features(): OrdinalEncoder → select 15 model columns → StandardScaler
  → model.predict_proba() → success_probability
  → ShapExplainer.explain() → shap_values dict
  → StartupIntelligenceEngine.generate() → health_score, risk_score, factors, benchmark, recommendations
  → IntelligenceResponse | ExplainResponse
```

### Inference Artifacts (6 files in `artifacts/`)
`preprocessor.pkl`, `feature_builder.pkl`, `scaler.pkl`, `feature_selector.pkl`, `label_encoder.pkl`, `feature_metadata.json`.

### Frontend Architecture
- **Stack**: Next.js 16.2.10 (Turbopack), React 19.2.4, TypeScript, Tailwind v4, `@base-ui/react` v1.6 (NOT Radix), Zustand 5 (persist → localStorage), React Hook Form + Zod, Recharts 3.9, Framer Motion, Sonner. Fonts: Inter (`--font-sans`) + Geist Mono (`--font-geist-mono`) via `next/font/google` in `layout.tsx`.
- **12 routes**: `/`, `/dashboard`, `/dashboard/[id]`, `/model`, `/insights`, `/history`, `/tuning-history`, `/features`, `/about`, `/api-docs`, `/developers`, 404.
- **Positioning**: public-facing copy frames StartupIQ as an **advanced, production-grade ML system** (feature engineering, multi-model benchmarking, Optuna HPO, 5-fold CV, MLflow, SHAP, MLOps serving) - avoid "data science project" / analytics framing.
- **Nav labels**: `/insights` is labelled **ML Diagnostics** (page title "ML Data Diagnostics"); `/model` includes a "Training & Evaluation Protocol" panel.
- **State**: history store caps at 100 `PredictionRecord[]` in localStorage key `startup-iq-history`.
- **Health polling**: `use-health.ts` polls `/health` every 30s (controls Navbar online dot).
- **Result report**: `ResultDashboard.tsx` is a composer assembling an 8-section "AI consultant report" from 9 components in `components/dashboard/result/` (PredictionHero, ExecutiveSummary, BusinessHealthKPIs, KeyMetrics, AIExplainability, OpportunitiesRisks, RecommendationsSection, ReportActions, SectionHeading). Client-side heuristics live in `lib/result-analysis.ts` (`buildNarrative`, `classifyFactor`, `buildFallbackShap`, `deriveMetrics`). Fallback SHAP derives from `top_positive_factors`/`top_risk_factors` when `/explain` is unavailable.

### Page Data Sources
| Page | Source | Backend needed? |
|------|--------|-----------------|
| `/` | Hardcoded components | No |
| `/dashboard` | POST `/predict` + `/explain` | Yes |
| `/dashboard/[id]` | Zustand store + POST `/explain` | Partially |
| `/model` | Static `models-data.ts` + training protocol panel | No |
| `/insights` | Static `insights-data.ts` (ML data diagnostics) | No |
| `/history` | Zustand store | No |
| `/tuning-history` | Static `tuning-history-data.ts` (SVM/RF experiment) | No |
| `/features`, `/about`, `/api-docs`, `/developers` | Hardcoded | No |

---

## 4. Configuration & Deployment

### Config (`configs/config.yaml` verified values)
- Split: 80-20 (test_size 0.2), val_size 0.1, seed 42
- CV folds: 5, HPO trials: 15, top-n: 2
- Primary model: xgboost
- Ignored columns: `permalink, name, homepage_url, city, status`

### Environment
- Copy `.env.example` → `.env` (17 keys incl. `CORS_ORIGINS`, `STRUCTURED`, `NEXT_PUBLIC_API_URL`).
- CORS default: `http://localhost:5000`, `http://127.0.0.1:5000` + `https://startupiq.vercel.app`.

### Docker / Render
- `Dockerfile`: python:3.11-slim, non-root user, port 5001.
- `.dockerignore` excludes `.venv`, `__pycache__`, `.pytest_cache`, `.mypy_cache`, `.mlflow`, `logs`, `reports/figures`, `notebooks`, `.git`, `.env`, `.gitignore`. **Datasets are NOT excluded** - models & artifacts ship in the image (blanket `.joblib`/`.pkl` exclusion was removed).

### Launcher
`StartupIQ.bat` opens backend + frontend in the **same window** (both via `start /B`), launches browser at `localhost:5000`. Uses `.venv\Scripts\python.exe -m uvicorn` directly. Was removed during the Jul 2026 repo cleanup, then **recreated + verified Aug 2026** (both servers start, `/health` returns ok).

---

## 5. Reports & Artifacts Inventory

| Directory | Contents |
|-----------|----------|
| `reports/data_profile/` | profile.json, profile.md, class_balance.json, eda_numerical_summary.csv |
| `reports/figures/` | 14 pipeline diagnostic figures (PNG) |
| `reports/feature_selection/` | feature_selection.json, feature_selection.md |
| `reports/validation/` | validation_report.json, validation_report.md |
| `reports/model_evaluation/` | model_comparison.csv, best_model_report.md, data_verification.json, 32 figures |
| `reports/shap/` | 3 JSON + 3 figures |
| `reports/` | EDA.md (data diagnostics), performance.md, model_audit.md, `experiments/svm_rf_experiment.{json,md}` |
| `models/` | 9 model dirs + metadata.json |
| `artifacts/` | 6 inference artifacts |
| `scripts/` | 8 scripts (run.py, complete_pipeline, run_data_prep, run_training, audit_model, profile_performance, run_svm_rf_experiment, test_api_smoke) |

---

## 6. Key Gotchas & Conventions (summary)

- **CORS**: If Navbar shows "Offline" in browser, check CORS headers first.
- **Hydration safety**: Always use `.toLocaleString("en-US")` - Node SSR may use Indian grouping otherwise.
- **`"use client"`** required on any component using hooks/state/browser APIs.
- **SheetTrigger nesting**: use `render` prop: `<SheetTrigger render={<Button .../>}>` (no nested `<button>`).
- **Result view**: `ResultDashboard` renders SHAP via `result/AIExplainability.tsx`; falls back to `buildFallbackShap(result)` from `lib/result-analysis.ts` when `shapValues` is empty. Old chart components (`ProbabilityGauge`, `HealthRiskDonuts`, `SHAPWaterfall`) were deleted Aug 2026 — `components/charts/` holds only `ModelComparisonChart.tsx`.
- **Backend complete**: Do NOT retrain or modify model files/scripts.
- **Do NOT edit `insights-data.ts`** numbers - values derived from real `reports/` data diagnostics artifacts.
- **Python 3.11 only** - do not change.
- **No CI/CD, no pre-commit hooks, no frontend tests.** Lint: eslint (frontend) / flake8 → mypy (backend).
- **Known correct values** (avoid regressing in future edits): 249 countries, 474 categories, 474 industry rates, 15 insights figures, 3 SHAP figures, 9 model files, 63 tests, 6 endpoints, 15 feature model input (14 selected + `funding_stage`), 13,334 modeling rows (10,667 train / 2,667 test), deployed model ROC-AUC 0.8146 / accuracy 74.05%, 12 frontend routes.
