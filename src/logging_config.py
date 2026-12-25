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

"""Logging configuration for the Startup Success Prediction System.

Provides a single ``get_logger`` entry-point that returns a configured logger
writing to both the console and the ``logs/`` directory. When the environment
variable ``STRUCTURED=true`` is set, JSON-formatted logs are emitted for
production use.
"""

from __future__ import annotations

import logging
import os
import sys
from contextvars import ContextVar
from logging.handlers import RotatingFileHandler
from pathlib import Path

from pythonjsonlogger.json import JsonFormatter

from src.constants import PROJECT_NAME
from src.paths import LOGS_DIR

_DEFAULT_FORMAT = (
    "%(asctime)s | %(levelname)-8s | [%(request_id)s] | %(name)s | "
    "%(message)s"
)
_DATE_FORMAT = "%Y-%m-%d %H:%M:%S"

_LOG_LEVEL_ENV = "LOG_LEVEL"
_STRUCTURED_ENV = "STRUCTURED"

# Every log line emitted while handling a request picks up the active request ID.
request_id_var: ContextVar[str] = ContextVar("request_id", default="-")

_configured_root = False


def get_request_id() -> str:
    """Return the current request ID (or ``-`` outside a request)."""
    return request_id_var.get()


class RequestIdFilter(logging.Filter):
    """Inject the active request ID into every log record."""

    def filter(self, record: logging.LogRecord) -> bool:
        if not hasattr(record, "request_id"):
            record.request_id = request_id_var.get()
        return True


class ExtraJsonFormatter(JsonFormatter):
    """JSON formatter that includes fields passed via ``extra=``."""

    _STANDARD_ATTRS = frozenset(
        logging.LogRecord("", 0, "", 0, "", (), None).__dict__.keys()
    ) | {"message", "asctime", "taskName"}

    def add_fields(self, log_record, record, message_dict):
        super().add_fields(log_record, record, message_dict)
        log_record["logger"] = record.name
        log_record["level"] = record.levelname
        log_record["timestamp"] = self.formatTime(record, self.datefmt)
        log_record["request_id"] = getattr(record, "request_id", request_id_var.get())
        for key, value in record.__dict__.items():
            if key not in self._STANDARD_ATTRS and key not in log_record:
                log_record[key] = value
        if hasattr(record, "extra") and isinstance(record.extra, dict):
            for key, value in record.extra.items():
                log_record[key] = value


def _ensure_log_dir() -> Path:
    LOGS_DIR.mkdir(parents=True, exist_ok=True)
    return LOGS_DIR


def configure_logging(level: int = logging.INFO) -> None:
    """Configure the root logger once for the whole application.

    Writes all records to stdout + ``logs/app.log`` and ERROR+ records to
    ``logs/errors.log`` so failures can be isolated quickly.
    """
    global _configured_root
    if _configured_root:
        return

    env_value = os.getenv(_LOG_LEVEL_ENV)
    if env_value:
        level = getattr(logging, env_value.upper(), level)

    structured = os.getenv(_STRUCTURED_ENV, "").lower() in ("true", "1", "yes")

    root = logging.getLogger()
    root.setLevel(level)

    if structured:
        _configure_structured(root, level)
    else:
        _configure_standard(root, level)

    root.propagate = False
    _configured_root = True


def _configure_standard(root: logging.Logger, level: int) -> None:
    formatter = logging.Formatter(_DEFAULT_FORMAT, datefmt=_DATE_FORMAT)
    _add_handlers(root, formatter, level)


def _configure_structured(root: logging.Logger, level: int) -> None:
    formatter = ExtraJsonFormatter(
        fmt="%(timestamp)s %(level)s %(name)s %(message)s",
        datefmt=_DATE_FORMAT,
    )
    _add_handlers(root, formatter, level)


def _add_handlers(
    root: logging.Logger,
    formatter: logging.Formatter,
    level: int,
) -> None:
    request_filter = RequestIdFilter()

    console = logging.StreamHandler(sys.stdout)
    console.setFormatter(formatter)
    console.setLevel(level)
    console.addFilter(request_filter)
    root.addHandler(console)

    log_file = _ensure_log_dir() / "app.log"
    file_handler = RotatingFileHandler(
        log_file, maxBytes=10 * 1024 * 1024, backupCount=5, encoding="utf-8"
    )
    file_handler.setFormatter(formatter)
    file_handler.setLevel(level)
    file_handler.addFilter(request_filter)
    root.addHandler(file_handler)

    error_file = _ensure_log_dir() / "errors.log"
    error_handler = RotatingFileHandler(
        error_file, maxBytes=10 * 1024 * 1024, backupCount=5, encoding="utf-8"
    )
    error_handler.setFormatter(formatter)
    error_handler.setLevel(logging.ERROR)
    error_handler.addFilter(request_filter)
    root.addHandler(error_handler)


def get_logger(name: str) -> logging.Logger:
    """Return a module-level logger with the project root logger configured."""
    configure_logging()
    return logging.getLogger(f"{PROJECT_NAME}.{name}")
