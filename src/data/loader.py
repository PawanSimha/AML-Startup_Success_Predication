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

"""Data loading utilities.

Provides a thin, typed wrapper around pandas-based CSV ingestion. This module
is intentionally limited to *loading* data; no cleaning, transformation, or
feature engineering is performed here (deferred to dedicated modules).
"""

from __future__ import annotations

from pathlib import Path
from typing import Optional

import pandas as pd

from src.logging_config import get_logger
from src.paths import DEFAULT_RAW_DATASET, RAW_DATA_DIR
from src.utils.io import read_csv

logger = get_logger(__name__)


class DataLoader:
    """Loads raw and processed datasets from the project data directories."""

    def __init__(self, raw_dir: Path = RAW_DATA_DIR) -> None:
        self.raw_dir = Path(raw_dir)

    def load_raw(self, filename: Optional[str] = None, **kwargs: object) -> pd.DataFrame:
        """Load a raw dataset by filename (defaults to the repository dataset)."""
        path = DEFAULT_RAW_DATASET if filename is None else self.raw_dir / filename
        if not path.exists():
            raise FileNotFoundError(f"Raw dataset not found: {path}")
        logger.info("Loading raw dataset: %s", path)
        return read_csv(path, **kwargs)

    def load_processed(self, filename: str, processed_dir: Optional[Path] = None) -> pd.DataFrame:
        """Load a previously processed dataset from the processed directory."""
        from src.paths import PROCESSED_DATA_DIR

        target = (processed_dir or PROCESSED_DATA_DIR) / filename
        if not target.exists():
            raise FileNotFoundError(f"Processed dataset not found: {target}")
        logger.info("Loading processed dataset: %s", target)
        return read_csv(target)

    def peek(self, n: int = 5) -> pd.DataFrame:
        """Return the first ``n`` rows of the default raw dataset for inspection."""
        df = self.load_raw()
        logger.info("Previewing %d rows of raw data.", n)
        return df.head(n)
