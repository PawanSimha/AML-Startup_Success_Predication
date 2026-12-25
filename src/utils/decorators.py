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

"""Generic utility helpers shared across the project."""

from __future__ import annotations

import functools
import time
from typing import Any, Callable, TypeVar

from src.logging_config import get_logger

logger = get_logger(__name__)

T = TypeVar("T")


def log_errors(func: Callable[..., T]) -> Callable[..., T]:
    """Decorator that logs any exception raised by the wrapped callable.

    The exception is logged with its full traceback before being re-raised,
    preserving the original error for callers while ensuring failures are
    always captured in ``logs/app.log`` and ``logs/errors.log``.
    """

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> T:
        try:
            return func(*args, **kwargs)
        except Exception as exc:  # noqa: BLE001
            logger.exception("Operation %s failed: %s", func.__qualname__, exc)
            raise

    return wrapper


def timer(func: Callable[..., T]) -> Callable[..., T]:
    """Decorator that logs the execution time (and failures) of a callable."""

    @functools.wraps(func)
    def wrapper(*args: Any, **kwargs: Any) -> T:
        start = time.perf_counter()
        logger.debug("Starting %s", func.__qualname__)
        try:
            result = func(*args, **kwargs)
        except Exception as exc:  # noqa: BLE001
            elapsed = time.perf_counter() - start
            logger.exception(
                "%s failed after %.3fs: %s", func.__qualname__, elapsed, exc
            )
            raise
        elapsed = time.perf_counter() - start
        logger.info("%s completed in %.3fs", func.__qualname__, elapsed)
        return result

    return wrapper


def memoize(func: Callable[..., T]) -> Callable[..., T]:
    """Simple in-memory memoisation decorator."""
    return functools.lru_cache(maxsize=None)(func)  # type: ignore[return-value]


def flatten_dict(nested: dict[str, Any], parent_key: str = "", sep: str = ".") -> dict[str, Any]:
    """Flatten a nested dictionary into dot-delimited keys (for MLflow logging)."""
    items: dict[str, Any] = {}
    for key, value in nested.items():
        new_key = f"{parent_key}{sep}{key}" if parent_key else str(key)
        if isinstance(value, dict):
            items.update(flatten_dict(value, new_key, sep=sep))
        else:
            items[new_key] = value
    return items
