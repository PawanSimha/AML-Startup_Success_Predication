# StartupIQ --- AI-powered startup success prediction with explainable intelligence.
# Copyright (C) 2026 Pawan Simha R
#
# This program is free software: you can redistribute it and/or modify
# it under the terms of the GNU General Public License as published by
# the Free Software Foundation, either version 3 of the License, or
# (at your option) any later version.
#
# This program is distributed in the hope that it will be useful,
# but WITHOUT ANY WARRANTY; without even the implied warranty of
# MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
# GNU General Public License for more details.
#
# You should have received a copy of the GNU General Public License
# along with this program.  If not, see <https://www.gnu.org/licenses/>.

"""FastAPI application entrypoint.

Serves the Startup Success Prediction System. On startup it loads the persisted
inference pipeline (best model + preprocessing artifacts). ``/predict`` returns a
full explainable intelligence assessment; ``/explain`` additionally returns the
SHAP attribution. Both are production-shaped: typed schemas, health checks,
logging, and graceful error handling.
"""

from __future__ import annotations

import json
import os
import time
from contextlib import asynccontextmanager
from functools import lru_cache

from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.openapi.utils import get_openapi

from src.constants import BEST_MODEL_NAME, PROJECT_NAME, PROJECT_VERSION
from src.exceptions import (
    AppException,
    ModelLoadError,
    PredictionError,
    ValidationError,
    register_exception_handlers,
)
from src.logging_config import get_logger, get_request_id
from src.middleware import LoggingMiddleware, RequestIdMiddleware
from src.models.inference_pipeline import InferencePipeline
from src.paths import MODELS_DIR, PROJECT_ROOT
from src.schemas import (
    ExplainResponse,
    HealthResponse,
    IntelligenceResponse,
    StartupFeatures,
)

logger = get_logger(__name__)

MODEL_NAME = os.getenv("MODEL_NAME", BEST_MODEL_NAME)

_VERSION_FILE = PROJECT_ROOT / "VERSION"
_MODEL_META_FILE = MODELS_DIR / "metadata.json"

_START_TIME = time.time()


def _load_version() -> str:
    try:
        version = _VERSION_FILE.read_text(encoding="utf-8").strip()
        logger.debug("Loaded application version '%s' from %s.", version, _VERSION_FILE)
        return version
    except Exception as exc:  # noqa: BLE001
        logger.warning(
            "Could not read VERSION file %s (%s); using built-in version %s.",
            _VERSION_FILE, exc, PROJECT_VERSION,
        )
        return PROJECT_VERSION


@lru_cache(maxsize=1)
def _load_model_metadata() -> dict:
    try:
        metadata = json.loads(_MODEL_META_FILE.read_text(encoding="utf-8"))
        logger.debug("Loaded model metadata from %s.", _MODEL_META_FILE)
        return metadata
    except Exception as exc:  # noqa: BLE001
        logger.warning(
            "Could not load model metadata %s (%s); returning empty metadata.",
            _MODEL_META_FILE, exc,
        )
        return {}


_APP_VERSION = _load_version()


_REQUEST_EXAMPLE = {
    "funding_total_usd": 5000000.0,
    "funding_rounds": 3,
    "country_code": "USA",
    "category_list": "software|saas",
    "state_code": "CA",
    "region": "San Francisco Bay Area",
    "founded_at": "2012-01-01",
    "first_funding_at": "2013-06-01",
    "last_funding_at": "2020-01-01",
}

_RESPONSE_EXAMPLE = {
    "startup_health_score": 74,
    "success_probability": 61.7,
    "predicted_outcome": "Likely Successful",
    "confidence": "Medium",
    "investor_risk_score": 26,
    "top_positive_factors": [
        "Company age (maturity)", "Funding duration", "Industry category",
    ],
    "top_risk_factors": [
        "Total funding amount", "Average funding per round",
        "Geographic market (city/region)",
    ],
    "industry_benchmark": "Above Average (75% vs 53% industry avg)",
    "funding_assessment": "Adequate - above median funding",
    "recommendations": [
        "Diversify investor base before Series B",
        "Expand to secondary markets to reduce geographic risk",
    ],
    "model_name": "best_model",
    "explainable": True,
}

_EXPLAIN_RESPONSE_EXAMPLE = {
    "model_name": "best_model",
    "success_probability": 0.617,
    "shap_values": {
        "funding_total_usd": 0.042, "funding_rounds": 0.015,
        "company_age_years": 0.083, "funding_duration_days": 0.021,
        "primary_category": 0.031,
    },
    "intelligence": _RESPONSE_EXAMPLE,
}


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan: load the inference pipeline on startup."""
    app.state.pipeline = None
    logger.info(
        "FastAPI application starting (version=%s, configured_model=%s).",
        _APP_VERSION, MODEL_NAME,
    )
    try:
        logger.info("Loading inference pipeline and model artifacts for '%s'.", MODEL_NAME)
        app.state.pipeline = InferencePipeline(model_name=MODEL_NAME)
        logger.info(
            "Inference pipeline ready (model=%s, features=%d, uptime_started=%.3f).",
            MODEL_NAME, len(app.state.pipeline.model_features), _START_TIME,
        )
    except Exception as exc:  # noqa: BLE001
        logger.exception("Failed to load inference pipeline: %s", exc)
    yield
    logger.info("FastAPI app shutting down (model=%s).", MODEL_NAME)


app = FastAPI(
    title=PROJECT_NAME,
    version=PROJECT_VERSION,
    summary=(
        "StartupIQ — advanced machine learning startup success prediction "
        "with explainable intelligence."
    ),
    description=(
        "Advanced machine learning inference service that predicts the probability "
        "of startup success and returns a rich, explainable **Startup Intelligence "
        "Report** including health score (0–100), risk score, top positive/negative "
        "factors, industry benchmark comparison, funding assessment, and actionable "
        "recommendations.\n\n"
        "The production model is an XGBoost classifier (ROC-AUC 0.8146, 74.05% "
        "accuracy on the held-out test split). The training pipeline benchmarks "
        "6 model families, supports Optuna hyperparameter optimization over "
        "5-fold stratified cross-validation, and tracks experiments with MLflow. "
        "Predictions are explained via auto-routed SHAP feature attribution. "
        "Input validation follows ISO 3166-1 Alpha-3 for country codes "
        "and RFC 3339 for date formats."
    ),
    contact={"name": "Pawan Simha R", "url": "https://github.com/PawanSimha"},
    license_info={"name": "GPL-3.0-or-later", "url": "https://www.gnu.org/licenses/gpl-3.0.html"},
    lifespan=lifespan,
    openapi_tags=[
        {"name": "Health", "description": "Liveness, readiness, and version probes."},
        {"name": "Prediction", "description": "Startup success prediction and intelligence."},
        {"name": "Explanation",
         "description": "Prediction with full SHAP feature attribution."},
    ],
)

register_exception_handlers(app)

_cors_origins = [
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS",
        "http://localhost:5000,http://127.0.0.1:5000,https://startupiq.vercel.app",
    ).split(",")
    if origin.strip()
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=_cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --------------------------------------------------------------------------- #
# Middleware
# Added in reverse execution order: the last added runs outermost.
# RequestIdMiddleware is outermost so every downstream log line carries the ID.
# --------------------------------------------------------------------------- #
app.add_middleware(LoggingMiddleware)
app.add_middleware(RequestIdMiddleware)
logger.info(
    "Middleware configured: RequestId -> Logging -> CORS (origins=%s).",
    ",".join(_cors_origins),
)


# --------------------------------------------------------------------------- #
# Override default OpenAPI schema to enrich with examples.
# --------------------------------------------------------------------------- #
def custom_openapi() -> dict:
    if app.openapi_schema:
        return app.openapi_schema
    schema = get_openapi(
        title=app.title,
        version=app.version,
        summary=app.summary,
        description=app.description,
        routes=app.routes,
        tags=app.openapi_tags,
        contact=app.contact,
        license_info=app.license_info,
    )
    app.openapi_schema = schema
    return schema


app.openapi = custom_openapi  # type: ignore[method-assign]


# --------------------------------------------------------------------------- #
# Dependencies
# --------------------------------------------------------------------------- #
def _summarise_payload(payload: StartupFeatures) -> dict[str, object]:
    """Return a compact, log-safe summary of an incoming prediction payload."""
    return {
        "funding_total_usd": payload.funding_total_usd,
        "funding_rounds": payload.funding_rounds,
        "country_code": payload.country_code,
        "category_list": payload.category_list,
        "state_code": payload.state_code,
        "region": payload.region,
        "founded_at": payload.founded_at,
        "first_funding_at": payload.first_funding_at,
        "last_funding_at": payload.last_funding_at,
    }


def _get_pipeline() -> InferencePipeline:
    """Return the loaded inference pipeline or raise a 503."""
    pipeline = getattr(app.state, "pipeline", None)
    if pipeline is None:
        logger.error(
            "Inference pipeline requested before it finished loading (request_id=%s).",
            get_request_id(),
        )
        raise ModelLoadError(
            "Inference pipeline not loaded. The model may still be initialising."
        )
    return pipeline


# --------------------------------------------------------------------------- #
# Endpoints
# --------------------------------------------------------------------------- #


@app.get(
    "/health",
    response_model=HealthResponse,
    tags=["Health"],
    summary="Health check probe",
    description="Returns service status, model load state, version, and model metadata.",
    response_description="Service health status with model details.",
)
def health() -> HealthResponse:
    """Combined liveness/readiness probe with model metadata."""
    pipe: InferencePipeline | None = getattr(app.state, "pipeline", None)
    loaded = pipe is not None
    meta = _load_model_metadata()
    best = meta.get("best_metrics", {})
    uptime = time.time() - _START_TIME
    logger.debug(
        "Health probe: status=%s loaded=%s model=%s uptime=%.1fs",
        "ok" if loaded else "degraded", loaded,
        pipe.model_name if pipe is not None else "", uptime,
    )
    return HealthResponse(
        status="ok" if loaded else "degraded",
        model_loaded=loaded,
        model_name=pipe.model_name if pipe is not None else "",
        model_version=meta.get("model_version", ""),
        training_date=meta.get("training_date", ""),
        roc_auc=best.get("roc_auc", 0.0),
        version=_APP_VERSION,
        uptime_seconds=round(uptime, 1),
    )


@app.get(
    "/health/live",
    tags=["Health"],
    summary="Liveness probe",
    description="Simple liveness probe for container orchestrators.",
    response_description="200 OK if the process is alive.",
)
def health_live() -> dict:
    """Kubernetes/Render liveness probe."""
    logger.debug("Liveness probe received.")
    return {"status": "alive"}


@app.get(
    "/health/ready",
    tags=["Health"],
    summary="Readiness probe",
    description="Readiness probe — reports ready only when the model is loaded.",
    response_description="200 OK if the model is loaded and ready.",
)
def health_ready() -> dict:
    """Kubernetes/Render readiness probe."""
    pipe = getattr(app.state, "pipeline", None)
    if pipe is None:
        logger.error("Readiness probe failed: model not loaded yet.")
        raise ModelLoadError("Model not loaded yet.")
    logger.debug("Readiness probe passed (model=%s).", pipe.model_name)
    return {"status": "ready", "model": pipe.model_name}


@app.get(
    "/version",
    tags=["Health"],
    summary="Model version info",
    description="Returns full model version metadata including training metrics.",
    response_description="Model version details.",
)
def version() -> dict:
    """Return the full model metadata including version and training metrics."""
    meta = _load_model_metadata()
    logger.debug("Version endpoint served (app_version=%s, model_version=%s).",
                 _APP_VERSION, meta.get("model_version", ""))
    return {
        "app_version": _APP_VERSION,
        "model_version": meta.get("model_version", ""),
        "model_name": meta.get("best_model", ""),
        "training_metrics": meta.get("best_metrics", {}),
        "dataset_version": meta.get("dataset_version", ""),
        "git_commit": meta.get("git_commit", ""),
    }


@app.post(
    "/predict",
    response_model=IntelligenceResponse,
    tags=["Prediction"],
    summary="Startup Intelligence Report",
    description=(
        "Submit startup attributes and receive a full intelligence assessment: "
        "health score, predicted outcome, confidence, risk score, top contributing "
        "factors, industry benchmark, funding assessment, and recommendations."
    ),
    response_description="Startup Intelligence Report.",
    responses={
        422: {"description": "Validation error (invalid input format or values)."},
        500: {"description": "Internal prediction error."},
        503: {"description": "Model not loaded (service still initialising)."},
    },
)
def predict(payload: StartupFeatures) -> IntelligenceResponse:
    """Return a full Startup Intelligence assessment for one startup."""
    pipeline = _get_pipeline()
    request_id = get_request_id()
    logger.info(
        "POST /predict request received (request_id=%s, model=%s, payload=%s).",
        request_id, pipeline.model_name, _summarise_payload(payload),
    )
    try:
        record = payload.to_model_row()
        logger.debug("POST /predict model row prepared (request_id=%s, columns=%s).",
                     request_id, sorted(record.keys()))
        result = pipeline.explain(record)
        intelligence = result["intelligence"]
        response = IntelligenceResponse(**intelligence, model_name=pipeline.model_name)
        logger.info(
            "POST /predict succeeded (request_id=%s, probability=%.4f, outcome=%s, "
            "health=%s, risk=%s).",
            request_id,
            result["success_probability"],
            response.predicted_outcome,
            response.startup_health_score,
            response.investor_risk_score,
        )
        return response
    except (AppException, HTTPException):
        raise
    except ValueError as exc:
        logger.warning(
            "POST /predict invalid input after schema validation (request_id=%s): %s",
            request_id, exc,
        )
        raise ValidationError(f"Invalid input: {exc}")
    except Exception as exc:  # noqa: BLE001
        logger.exception(
            "POST /predict failed (request_id=%s, model=%s): %s",
            request_id, pipeline.model_name, exc,
        )
        raise PredictionError("Internal prediction error.")


@app.post(
    "/explain",
    response_model=ExplainResponse,
    tags=["Explanation"],
    summary="Startup Prediction with SHAP Explanation",
    description=(
        "Same as /predict but additionally returns the raw SHAP feature attribution "
        "values showing how each feature contributed to the prediction."
    ),
    response_description="Prediction with SHAP values.",
    responses={
        422: {"description": "Validation error (invalid input format or values)."},
        500: {"description": "Internal explanation error."},
        503: {"description": "Model not loaded (service still initialising)."},
    },
)
def explain(payload: StartupFeatures) -> ExplainResponse:
    """Return the SHAP attribution plus the intelligence assessment."""
    pipeline = _get_pipeline()
    request_id = get_request_id()
    logger.info(
        "POST /explain request received (request_id=%s, model=%s, payload=%s).",
        request_id, pipeline.model_name, _summarise_payload(payload),
    )
    try:
        record = payload.to_model_row()
        logger.debug("POST /explain model row prepared (request_id=%s, columns=%s).",
                     request_id, sorted(record.keys()))
        result = pipeline.explain(record)
        response = ExplainResponse(
            model_name=pipeline.model_name,
            success_probability=result["success_probability"],
            shap_values=result["shap_values"],
            intelligence=IntelligenceResponse(
                **result["intelligence"], model_name=pipeline.model_name
            ),
        )
        logger.info(
            "POST /explain succeeded (request_id=%s, probability=%.4f, shap_features=%d, "
            "outcome=%s).",
            request_id, response.success_probability, len(response.shap_values),
            response.intelligence.predicted_outcome,
        )
        return response
    except (AppException, HTTPException):
        raise
    except ValueError as exc:
        logger.warning(
            "POST /explain invalid input after schema validation (request_id=%s): %s",
            request_id, exc,
        )
        raise ValidationError(f"Invalid input: {exc}")
    except Exception as exc:  # noqa: BLE001
        logger.exception(
            "POST /explain failed (request_id=%s, model=%s): %s",
            request_id, pipeline.model_name, exc,
        )
        raise PredictionError("Internal explanation error.")
