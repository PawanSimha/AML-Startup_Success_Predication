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

"""Filesystem and (de)serialisation I/O helpers."""

from __future__ import annotations

import joblib
import pandas as pd
from pathlib import Path

from src.logging_config import get_logger

logger = get_logger(__name__)


def save_joblib(obj: object, path: str | Path) -> Path:
    """Persist an arbitrary object with joblib, creating parent dirs."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    joblib.dump(obj, path)
    logger.info("Saved object to %s", path)
    return path


def load_joblib(path: str | Path) -> object:
    """Load a joblib-serialised object."""
    path = Path(path)
    if not path.exists():
        raise FileNotFoundError(f"Artifact not found: {path}")
    logger.info("Loaded object from %s", path)
    return joblib.load(path)


def read_csv(path: str | Path, **kwargs: object) -> pd.DataFrame:
    """Read a CSV into a DataFrame with a consistent logging message."""
    path = Path(path)
    logger.info("Reading CSV from %s", path)
    return pd.read_csv(path, **kwargs)  # type: ignore[arg-type]


def write_csv(df: pd.DataFrame, path: str | Path, **kwargs: object) -> Path:
    """Write a DataFrame to CSV, creating parent directories."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(path, index=False, **kwargs)  # type: ignore[call-overload]
    logger.info("Wrote %d rows to %s", len(df), path)
    return path
