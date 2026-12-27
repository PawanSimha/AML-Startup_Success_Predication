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

"""RFC 7807 Problem Details exception hierarchy for the StartupIQ API.

Every exception carries structured error information that is serialised as a
Problem Details JSON response (RFC 7807) by the global exception handler. All
handled exceptions and validation failures are logged with the active request
ID, HTTP method/path, status code, and field-level details so failures can be
identified directly from ``logs/errors.log`` or ``logs/app.log``.

Exception hierarchy::

    AppException (base)
    ├── ValidationError (422)
    ├── PredictionError (500)
    ├── ModelLoadError (503)
    ├── ConfigurationError (500)
    └── DatasetError (500)
"""

from __future__ import annotations

from typing import Any

from fastapi import FastAPI, Request
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field

from src.logging_config import get_logger, request_id_var

logger = get_logger(__name__)


class ProblemDetail(BaseModel):
    """RFC 7807 Problem Details model."""

    type: str = Field(default="about:blank",
                      description="URI identifying the problem type.")
    title: str = Field(default="", description="Short human-readable summary.")
    status: int = Field(default=500, description="HTTP status code.")
    detail: str = Field(default="", description="Human-readable explanation.")
    instance: str = Field(default="",
                          description="URI identifying the specific occurrence.")
    errors: list[dict[str, str]] = Field(default_factory=list,
                                         description="Field-level errors.")


class AppException(Exception):
    """Base exception for all application-level errors."""

    status: int = 500
    title: str = "Internal Error"
    type_uri: str = "about:blank"

    def __init__(self, detail: str = "",
                 errors: list[dict[str, str]] | None = None,
                 instance: str = "") -> None:
        self.detail = detail
        self.errors = errors or []
        self.instance = instance
        super().__init__(self.detail)

    def to_problem_detail(self, instance: str = "") -> ProblemDetail:
        return ProblemDetail(
            type=self.type_uri,
            title=self.title,
            status=self.status,
            detail=self.detail,
            instance=instance or self.instance,
            errors=self.errors,
        )


class ValidationError(AppException):
    status: int = 422
    title: str = "Validation Failed"
    type_uri: str = "https://startupiq.example.com/errors/validation-error"


class PredictionError(AppException):
    status: int = 500
    title: str = "Prediction Failed"
    type_uri: str = "https://startupiq.example.com/errors/prediction-error"


class ModelLoadError(AppException):
    status: int = 503
    title: str = "Model Not Available"
    type_uri: str = "https://startupiq.example.com/errors/model-load-error"


class ConfigurationError(AppException):
    status: int = 500
    title: str = "Configuration Error"
    type_uri: str = "https://startupiq.example.com/errors/configuration-error"


class DatasetError(AppException):
    status: int = 500
    title: str = "Dataset Error"
    type_uri: str = "https://startupiq.example.com/errors/dataset-error"


# --------------------------------------------------------------------------- #
# Global exception handler
# --------------------------------------------------------------------------- #

def _request_extra(request: Request, **fields: Any) -> dict[str, Any]:
    """Collect request context for structured error logs."""
    extra: dict[str, Any] = {
        "request_id": getattr(request.state, "request_id", request_id_var.get()),
        "method": request.method,
        "endpoint": request.url.path,
        "client": request.client.host if request.client else "unknown",
    }
    extra.update(fields)
    return extra


def _app_exception_handler(request: Request, exc: Exception) -> JSONResponse:
    app_exc = exc if isinstance(exc, AppException) else AppException(str(exc))
    problem = app_exc.to_problem_detail(instance=str(request.url))
    extra = _request_extra(
        request,
        status_code=problem.status,
        title=problem.title,
        exception_type=type(app_exc).__name__,
        detail=problem.detail,
        errors=problem.errors,
    )
    if problem.status >= 500:
        logger.error(
            "Application error [%d %s] on %s %s: %s",
            problem.status, problem.title, request.method, request.url.path,
            problem.detail, extra=extra, exc_info=app_exc,
        )
    else:
        logger.warning(
            "Client/validation error [%d %s] on %s %s: %s",
            problem.status, problem.title, request.method, request.url.path,
            problem.detail, extra=extra,
        )
    return JSONResponse(
        status_code=problem.status,
        content=problem.model_dump(exclude_none=True),
        headers={"Content-Type": "application/problem+json"},
    )


def _generic_exception_handler(
    request: Request, exc: Exception
) -> JSONResponse:
    problem = ProblemDetail(
        type="about:blank",
        title="Internal Server Error",
        status=500,
        detail="An unexpected error occurred.",
        instance=str(request.url),
    )
    logger.exception(
        "Unhandled exception on %s %s: %s: %s",
        request.method, request.url.path, type(exc).__name__, exc,
        extra=_request_extra(
            request,
            status_code=500,
            exception_type=type(exc).__name__,
            exception_message=str(exc),
        ),
    )
    return JSONResponse(
        status_code=500,
        content=problem.model_dump(exclude_none=True),
        headers={"Content-Type": "application/problem+json"},
    )


async def _request_validation_exception_handler(
    request: Request, exc: RequestValidationError
) -> JSONResponse:
    """Return FastAPI/Pydantic request validation failures as RFC 7807 Problem Details."""
    errors = exc.errors()
    simplified = [
        {"field": ".".join(str(part) for part in err.get("loc", ())),
         "msg": err.get("msg", ""), "type": err.get("type", "")}
        for err in errors
    ]
    logger.warning(
        "Request validation failed on %s %s: %d error(s)",
        request.method, request.url.path, len(simplified),
        extra=_request_extra(
            request,
            status_code=422,
            validation_errors=simplified,
        ),
    )
    problem = ValidationError(
        detail="Request validation failed.",
        errors=simplified,
        instance=str(request.url),
    ).to_problem_detail()
    return JSONResponse(
        status_code=422,
        content=problem.model_dump(exclude_none=True),
        headers={"Content-Type": "application/problem+json"},
    )


def register_exception_handlers(app: FastAPI) -> None:
    """Register RFC 7807 exception handlers on the FastAPI application."""
    app.add_exception_handler(AppException, _app_exception_handler)
    app.add_exception_handler(RequestValidationError, _request_validation_exception_handler)
    app.add_exception_handler(Exception, _generic_exception_handler)
