# StartupIQ - Product Requirements Document

| Field | Detail |
|-------|--------|
| **Product Name** | StartupIQ |
| **Version** | 0.1.0 |
| **Status** | Production Ready |
| **Repository** | [github.com/PawanSimha/StartupIQ-Startup_Success_Prediction_System](https://github.com/PawanSimha/StartupIQ-Startup_Success_Prediction_System) |
| **Owner** | Pawan Simha R |
| **Last Updated** | 2026-08-02 |

---

## Executive Summary

StartupIQ is an advanced, production-grade machine learning system that replaces intuition-based decision making with transparent, model-driven intelligence. It benchmarks 6 model families, exposes Optuna HPO over 5-fold stratified cross-validation (with a documented SVM/RF tuning experiment), and serves an **XGBoost classifier** (ROC-AUC 0.8146, 74.05% accuracy) trained on 13K+ historical startup outcomes; the deployed `best_model` artifact is the baseline XGBoost model. Combined with **SHAP explainability**, MLflow tracking, and a versioned model registry, the system produces per-startup intelligence reports including health scores, risk scores, industry benchmarks, and actionable recommendations - all served through a production-grade REST API and a polished Next.js dashboard.

We are building this because startup investors and founders lack an accessible, explainable tool that quantifies venture viability with transparent reasoning.

---

## Problem Statement

**The core pain point is information asymmetry and cognitive bias in early-stage investment decisions.**

- Angel investors and VCs collectively review **thousands of startups annually** with minimal systematic, model-based support
- Traditional evaluation relies on **heuristics, gut feel, and pattern matching** - inherently subjective and inconsistent
- Existing ML solutions are **black boxes** - they output a score without explaining *why*, making them unusable for fiduciary decision making
- Founders have **no objective benchmark** to assess their own company's strengths and weaknesses relative to market peers
- The startup ecosystem generates **rich structured data** (funding history, timelines, geography, industry) that remains underutilized for machine learning

StartupIQ solves this by delivering **explainable, probabilistic assessments** grounded in 13K+ historical outcomes, with every prediction decomposed into per-feature contributions via SHAP.

---

## Target Personas

| Persona | Description | Primary Use Case | Key Needs |
|---------|-------------|------------------|-----------|
| **Angel / VC Investor** | Evaluates 50-500+ startups/year across deal flow | Submit startup attributes → receive health/risk scores + SHAP factors → make informed go/no-go decisions | Speed, transparency, consistency, industry benchmarking |
| **Startup Founder** | Seeking funding or self-assessing company health | Benchmark against industry peers, identify top risk factors, get actionable recommendations | Actionable insights, comparison data, concrete recommendations |
| **ML Engineer / Researcher** | Studies advanced ML explainability, model evaluation, and startup ecosystem dynamics | Inspect model benchmarking, validation protocol, feature pipeline, interactive diagnostics, SHAP explainability panel | Reproducible pipeline, rich evaluation, model interpretability |

---

## Success Metrics (OKRs / KPIs)

| Category | Metric | Target | Measurement Source |
|----------|--------|--------|--------------------|
| **Model Quality** | ROC-AUC | ≥ 0.83 | Test set evaluation (`reports/model_evaluation/`) |
| **Model Quality** | Accuracy | ≥ 76% | Test set evaluation |
| **Model Quality** | F1 Score | ≥ 0.77 | Test set evaluation |
| **Performance** | API P50 latency | < 500ms | Inference pipeline timing |
| **Performance** | API P95 latency | < 2s | Inference pipeline timing |
| **Reliability** | Uptime | ≥ 99.5% | Combined health probe (`/health`, `/health/live`, `/health/ready`) |
| **Data Quality** | Validation coverage | 100% of input fields | Pydantic schema validators |
| **Data Quality** | Error response clarity | RFC 7807 `application/problem+json` with field-level detail | Exception hierarchy |
| **UX** | Form-to-result time | < 3s (incl. API round-trip) | End-to-end timing on `/dashboard` |
| **UX** | Prediction history retrieval | < 100ms | Zustand `localStorage` read |
| **Adoption** | Distinct prediction inputs | N/A (pre-launch) | Tracking via API logs |

---

## Core Features & Requirements (MoSCoW Method)

### P0 - Must Have (Currently Shipped)

| Feature | Description | Code Location |
|---------|-------------|---------------|
| **Prediction API** | POST `/predict` - accepts `StartupFeatures`, returns `IntelligenceResponse` with probability, health score, risk score, benchmarks, recommendations | `src/api/app.py`, `src/schemas.py`, `src/models/inference_pipeline.py` |
| **SHAP Explanation API** | POST `/explain` - predict + per-feature SHAP attribution values | `src/api/app.py`, `src/explainability/shap_explainer.py` |
| **Health Checks** | GET `/health` (combined), `/health/live`, `/health/ready` - liveness, readiness, model metadata | `src/api/app.py` |
| **ISO 3166-1 Validation** | Country code validated against pycountry with legacy mapping (`tan` → `TZA`) | `src/schemas.py` |
| **RFC 7807 Error Handling** | All errors return `application/problem+json` with field-level detail | `src/exceptions.py` |
| **Input Range Validation** | `funding_total_usd ∈ [0, 10B]`, `funding_rounds ∈ [0, 20]`, date ordering enforced | `src/schemas.py` |
| **Prediction Form** | React Hook Form + Zod v4 with collapsible advanced fields, inline validation | `startup-iq/src/components/dashboard/PredictionForm.tsx` |
| **Result Dashboard** | 8-section "AI consultant report": Prediction Hero (verdict + probability), Executive Summary narrative, Business Health KPI gauges, Key Metrics grid, SHAP Explainability panel, Opportunities & Risks, Recommendations, Report Actions | `startup-iq/src/components/dashboard/ResultDashboard.tsx`, `startup-iq/src/components/dashboard/result/` (9 components) |
| **Prediction History** | Zustand + `localStorage` persist, max 100 records, permalink at `/dashboard/[id]` | `startup-iq/src/stores/history-store.ts` |
| **Multi-Model Benchmark & HPO** | 6 model families benchmarked; top candidates tuned with Optuna (RandomizedSearchCV fallback) over 5-fold stratified CV; MLflow experiment tracking | `src/models/trainer.py`, `src/models/hpo.py`, `src/pipelines/training_pipeline.py`, `src/pipelines/mlflow_utils.py` |
| **Feature Engineering & Selection** | 9 engineered date/funding features + 5 selection techniques (correlation, variance, mutual information, RFE, tree importance) combined by majority vote into 14 selected features + `funding_stage` = 15 model inputs | `src/features/builder.py`, `src/features/selection.py` |
| **Model Comparison** | 6 baseline models with ROC-AUC/F1/Accuracy comparison table, grouped bar chart, and training/evaluation protocol panel; SVM/RF tuning results at `/tuning-history` | `src/models/registry.py`, `startup-iq/src/components/model/`, `startup-iq/src/app/model/page.tsx`, `startup-iq/src/app/tuning-history/page.tsx` |
| **Structured Logging** | Request ID tracing, method/path/status/latency structured JSON logging | `src/middleware.py`, `src/logging_config.py` |
| **CORS** | Pre-configured for `http://localhost:5000`, `http://127.0.0.1:5000` and `startupiq.vercel.app` | `src/api/app.py` |

### P1 - Should Have (Shipped)

| Feature | Description | Code Location |
|---------|-------------|---------------|
| **ML Data Diagnostics Page** | Interactive ML data & feature diagnostics at `/insights` - 6 compact sections (Overview, Columns & Quality, Distributions, Correlations, Features & Target, Pipeline & Reports) | `startup-iq/src/app/insights/page.tsx`, `startup-iq/src/lib/insights-data.ts` |
| **PDF Report Download** | Generate and download prediction report as PDF via `@react-pdf/renderer` | `startup-iq/src/components/dashboard/ReportPDF.tsx`, `ReportDownloadButton.tsx` |
| **Dark Mode Toggle** | Persistent theme switching with system preference detection, dark/light logo swapping, favicon switching | `startup-iq/src/components/layout/Navbar.tsx`, `startup-iq/src/app/layout.tsx` |
| **Developer Profile Section** | Premium profile card on landing page - circular image, bio, skills chips, highlights grid, social links, CTA | `startup-iq/src/components/landing/DeveloperSection.tsx` |
| **404 Page** | Custom not-found page at `/not-found.tsx` | `startup-iq/src/app/not-found.tsx` |
| **API Documentation Page** | Static API reference at `/api-docs` | `startup-iq/src/app/api-docs/page.tsx` |
| **Developers Guide** | Static developer documentation at `/developers` | `startup-iq/src/app/developers/page.tsx` |
| **SHAP Persistence in History** | Store SHAP values within prediction records for offline analysis | `startup-iq/src/stores/history-store.ts` (record includes `shapValues`) |

### P2 - Could Have (Future)

| Feature | Description | Priority Rationale |
|---------|-------------|--------------------|
| **API Key Authentication** | Secure the API with API-key-based auth for production deployment | Enables public API access without exposing to abuse |
| **Drift Monitoring & Scheduled Retraining** | Detect data drift and trigger automatic model retraining | Maintains prediction quality as market conditions evolve |
| **CI/CD Pipeline** | GitHub Actions for automated lint, test, build, deploy | Eliminates manual deployment risk |
| **Batch Prediction Endpoint** | Accept CSV of multiple startups, return bulk intelligence report | Scales to portfolio analysis workflows |
| **Multi-Tenant Accounts** | User accounts with saved portfolios, usage tracking, role-based access | Expands to enterprise/team use cases |
| **Live Startup Data Feeds** | Web scraping or Crunchbase API integration for one-click lookups | Reduces manual data entry friction |

---

## AI & Technical Constraints

### Model Constraints

| Constraint | Specification | Source |
|------------|---------------|--------|
| **Algorithm** | XGBoost (baseline artifact deployed as `best_model`), 15 model inputs (14 selected + `funding_stage`) | `src/models/registry.py`, `artifacts/feature_metadata.json` |
| **Recorded ROC-AUC** | 0.8146 (deployed XGBoost baseline, `model_comparison.csv`) | `reports/model_evaluation/model_comparison.csv`, `reports/model_evaluation/best_model_report.md` |
| **Recorded Accuracy** | 74.05% (deployed XGBoost baseline) | `reports/model_evaluation/model_comparison.csv`, `reports/model_evaluation/best_model_report.md` |
| **Feature Engineering** | 9 derived features from date/funding fields | `src/features/builder.py` |
| **Feature Selection** | 5 techniques - correlation, variance threshold, mutual information, RFE (LR), tree importance (RF) - majority vote | `src/features/selection.py` |
| **SHAP Explainer** | Auto-selects TreeExplainer / LinearExplainer / KernelExplainer based on model type | `src/explainability/shap_explainer.py` |
| **Training Data** | 13,334 rows (post-cleaning, operating rows dropped), ~53% success rate | `datasets/processed/` |
| **Hyperparameter Optimization** | Optuna (preferred) with RandomizedSearchCV fallback | `src/models/hpo.py` |
| **Validation Strategy** | Stratified holdout split + 5-fold stratified cross-validation (seed 42) | `configs/config.yaml`, `src/data/split.py`, `src/models/hpo.py` |
| **Experiment Tracking** | MLflow (configured; `mlruns/` is gitignored output) + filesystem model registry | `src/pipelines/mlflow_utils.py`, `src/models/registry.py` |

### Input Validation Constraints

| Field | Rule | Source |
|-------|------|--------|
| `country_code` | ISO 3166-1 Alpha-3 via pycountry; legacy `tan` → `TZA` | `src/schemas.py:36-38` |
| `funding_total_usd` | ≥ 0, ≤ 10,000,000,000 | `src/schemas.py` |
| `funding_rounds` | ≥ 0, ≤ 20 | `src/schemas.py` |
| `category_list` | Pipe-separated, ≥ 1 category | `src/schemas.py` |
| `founded_at` | YYYY-MM-DD, 1900 ≤ date ≤ today | `src/schemas.py` |
| Date ordering | `first_funding_at ≥ founded_at`, `last_funding_at ≥ first_funding_at` | `src/schemas.py` |

### Infrastructure Constraints

| Constraint | Specification | Source |
|------------|---------------|--------|
| **Python Version** | 3.11 only | `pyproject.toml` |
| **Container Base** | `python:3.11-slim` | `Dockerfile` |
| **CORS Origins** | `http://localhost:5000`, `http://127.0.0.1:5000`, `https://startupiq.vercel.app` (configurable via `CORS_ORIGINS`) | `src/api/app.py` |
| **Error Format** | RFC 7807 `application/problem+json` | `src/exceptions.py` |
| **Logging** | Structured JSON (toggle via `STRUCTURED=true`) + RotatingFileHandler | `src/logging_config.py` |
| **Frontend Build** | Node.js 20+, Next.js 16 Turbopack | `startup-iq/package.json` |
| **State Persistence** | Browser `localStorage` only (Zustand persist), max 100 records | `startup-iq/src/stores/history-store.ts` |
| **No Authentication** | No auth layer - API is open on localhost | `src/api/app.py` (no auth middleware) |
| **Docker Image Note** | `.dockerignore` previously excluded `.joblib`/`.pkl` - now removed; models/artifacts are included in the image | `.dockerignore` |

---

## User Journey / Flow

### Primary Flow: Investor Evaluates a Startup

```
1. LANDING PAGE (/)
    ├── User reads value proposition, feature cards, tech stack, FAQ, developer profile
    └── Clicks "Get Started" → navigates to /dashboard

2. PREDICTION FORM (/dashboard)
   ├── Enters required fields: funding_total_usd, funding_rounds, country_code, founded_at, category_list
   ├── Optionally expands "Advanced" section for first_funding_at, last_funding_at, state_code, region
   ├── Client-side validation (Zod) highlights invalid fields instantly
   └── Clicks "Predict"

3. API PROCESSING (POST /predict)
   ├── Server-side Pydantic validation (ISO 3166-1, range checks, date ordering)
   ├── Preprocessor.clean() → impute missing values from stored metadata
   ├── FeatureBuilder.build_features() → 9 engineered features (age, duration, frequency, log transforms)
   ├── _assemble_features() → OrdinalEncoder → select 15 model columns → StandardScaler
   ├── XGBoost.predict_proba() → success_probability
   ├── ShapExplainer.explain() → per-feature SHAP values
   └── StartupIntelligenceEngine.generate() → health_score, risk_score, confidence, factors, benchmark, recommendations

4. RESULT DASHBOARD (AI consultant report - 8 sections)
   ├── Prediction Hero — verdict headline + 44px mono probability + confidence badge
   ├── Executive Summary — "AI Business Insight" plain-language narrative
   ├── Business Health — Health/Risk semi-circle gauges + Growth/Funding bars
   ├── Key Metrics — company profile grid (funding, rounds, age, time-to-first-funding, location, category)
   ├── AI Explainability — SHAP center-axis horizontal bars with hover impact tooltips
   ├── Opportunities & Risks — Tailwinds / Headwinds factor cards
   ├── Recommendations — priority-tagged actionable next steps
   └── Report Actions — download PDF / share permalink / new prediction

5. POST-PREDICTION ACTIONS
   ├── Download PDF report
   ├── Share via permalink (copies /dashboard/[id] URL)
   ├── View history (slide-out panel from Zustand store)
   ├── Navigate to /model for model comparison
   └── Navigate to /insights for dataset exploration
```

### Secondary Flow: Founder Self-Assessment

Same as primary flow, with emphasis on **industry benchmark comparison** and **recommendations** - the founder focuses on which specific SHAP factors are dragging their score down and what actions to take.

### Tertiary Flow: ML Engineer Exploration

```
/insights → browse 6 sections (Overview → Columns → Distributions → Correlations → Features → Pipeline)
/model → compare 6 model families across metrics
/history → review all past predictions
```

---

## Out of Scope (Non-Goals)

The following are explicitly **not** part of the StartupIQ product scope:

| Non-Goal | Rationale |
|----------|-----------|
| **Real-time streaming predictions** | System is designed for synchronous request-response, not event-driven streaming |
| **User authentication / multi-tenant accounts** | No auth middleware exists; state is local to each browser. Adding accounts would require database, session management, and RBAC |
| **Live startup data feeds** | No web scraping, Crunchbase/TechCrunch API integration. All inputs are user-provided |
| **Portfolio management or tracking** | No dashboard for tracking multiple startups over time as an investment portfolio |
| **Mobile native applications** | Responsive web design only (Tailwind breakpoints). No React Native / Swift / Kotlin |
| **Financial or legal advice** | Predictions are probabilistic assessments with explicit disclaimers. Not a substitute for due diligence |
| **Model training UI** | Training is a separate offline pipeline. No web UI for retraining |
| **Real-time collaboration** | No WebSocket-based shared sessions or multi-user editing |
| **Offline mode** | Frontend requires backend API for predictions; static pages (model, insights, about) work with cached data |
| **Database persistence** | All persistent state is browser `localStorage`. No server-side database (PostgreSQL, etc.) |

---

## Appendices

### A. Data Model - `StartupFeatures` (Input)

| Field | Type | Required | Default | Constraints |
|-------|------|----------|---------|-------------|
| `funding_total_usd` | `float` | Yes | - | ≥ 0, ≤ 10B |
| `funding_rounds` | `int` | Yes | - | 0–20 |
| `country_code` | `str` | Yes | - | ISO 3166-1 Alpha-3 |
| `category_list` | `str` | Yes | - | Pipe-separated, ≥ 1 |
| `founded_at` | `date` | Yes | - | 1900 ≤ date ≤ today |
| `first_funding_at` | `date` | No | `None` | ≥ `founded_at` |
| `last_funding_at` | `date` | No | `None` | ≥ `first_funding_at` |
| `state_code` | `str` | No | `None` | Free text |
| `region` | `str` | No | `None` | Free text |

### B. API Endpoint Summary

| Method | Path | Request Body | Response | Status Codes |
|--------|------|-------------|----------|-------------|
| `GET` | `/health` | - | `HealthResponse` | 200 |
| `GET` | `/health/live` | - | `{ status: "alive" }` | 200 |
| `GET` | `/health/ready` | - | `{ status, model }` | 200 / 503 |
| `GET` | `/version` | - | `VersionResponse` | 200 |
| `POST` | `/predict` | `StartupFeatures` | `IntelligenceResponse` | 200 / 422 / 500 / 503 |
| `POST` | `/explain` | `StartupFeatures` | `ExplainResponse` | 200 / 422 / 500 / 503 |

### C. Exception Hierarchy

```
AppException (status=500)
├── ValidationError (422)     — "Validation Failed"
├── PredictionError (500)     — "Prediction Failed"
├── ModelLoadError (503)      — "Model Not Available"
├── ConfigurationError (500)  — "Configuration Error"
└── DatasetError (500)        — "Dataset Error"
```

All exceptions serialize to `application/problem+json` with `type`, `title`, `status`, `detail`, `instance`, and field-level `errors[]`.

---

*StartupIQ - Copyright (C) 2026 Pawan Simha R. Licensed under GNU GPLv3.*
