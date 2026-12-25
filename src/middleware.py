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

"""FastAPI middleware for request ID tracking and structured logging.

Every request gets a request ID (accepted from an incoming ``X-Request-ID``
header or generated), which is exposed through a context variable so that
every log line emitted while serving the request carries the same ID. The
logging middleware records the request start, completion status, latency, and
any unhandled exception.
"""

from __future__ import annotations

import time
import uuid

from starlette.middleware.base import BaseHTTPMiddleware, RequestResponseEndpoint
from starlette.requests import Request
from starlette.responses import Response

from src.logging_config import get_logger, request_id_var

logger = get_logger(__name__)


def _request_extra(request: Request, **fields: object) -> dict[str, object]:
    """Build a consistent structured-logging payload for a request."""
    request_id = getattr(request.state, "request_id", None) or request_id_var.get()
    extra: dict[str, object] = {
        "request_id": request_id,
        "method": request.method,
        "endpoint": request.url.path,
        "query": request.url.query,
        "client": request.client.host if request.client else "unknown",
    }
    extra.update(fields)
    return extra


class RequestIdMiddleware(BaseHTTPMiddleware):
    """Attach a unique request ID to every request and its log context."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        incoming = request.headers.get("X-Request-ID")
        request_id = incoming or str(uuid.uuid4())
        request.state.request_id = request_id
        token = request_id_var.set(request_id)
        try:
            logger.debug(
                "Request ID assigned: %s (%s %s)",
                request_id, request.method, request.url.path,
                extra=_request_extra(request),
            )
            response = await call_next(request)
            response.headers["X-Request-ID"] = request_id
            return response
        finally:
            request_id_var.reset(token)


class LoggingMiddleware(BaseHTTPMiddleware):
    """Log request lifecycle, status, latency, and unhandled errors."""

    async def dispatch(self, request: Request, call_next: RequestResponseEndpoint) -> Response:
        start = time.perf_counter()
        logger.info(
            "request started: %s %s%s",
            request.method,
            request.url.path,
            f"?{request.url.query}" if request.url.query else "",
            extra=_request_extra(request),
        )
        try:
            response = await call_next(request)
        except Exception as exc:  # noqa: BLE001
            elapsed_ms = (time.perf_counter() - start) * 1000
            logger.exception(
                "request failed with unhandled exception: %s %s (%.2f ms) -> %s",
                request.method, request.url.path, elapsed_ms, exc,
                extra=_request_extra(request, latency_ms=round(elapsed_ms, 2)),
            )
            raise

        elapsed_ms = (time.perf_counter() - start) * 1000
        status_code = response.status_code
        extra = _request_extra(
            request,
            status_code=status_code,
            latency_ms=round(elapsed_ms, 2),
            content_length=response.headers.get("content-length", ""),
        )
        message = "request completed: %s %s -> %d (%.2f ms)"
        args = (request.method, request.url.path, status_code, elapsed_ms)
        if status_code >= 500:
            logger.error(message, *args, extra=extra)
        elif status_code >= 400:
            logger.warning(message, *args, extra=extra)
        else:
            logger.info(message, *args, extra=extra)
        return response
