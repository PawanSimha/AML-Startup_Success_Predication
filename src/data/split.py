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

"""Dataset splitting.

Reusable, configuration-driven splitting into train / validation / test sets.
Supports 80-20 and 70-15-15 schemes and stratified splitting on the target
column. Outputs are written to ``datasets/processed/``.
"""

from __future__ import annotations

from pathlib import Path
from typing import Literal

import pandas as pd
from sklearn.model_selection import train_test_split

from src.config import get_config
from src.constants import TARGET_COLUMN
from src.logging_config import get_logger
from src.paths import PROCESSED_DATA_DIR
from src.utils.io import write_csv

logger = get_logger(__name__)

SplitScheme = Literal["80-20", "70-15-15"]


class DataSplitter:
    """Splits a prepared DataFrame into train/val/test with stratification."""

    def __init__(self, scheme: SplitScheme = "80-20",
                 target_column: str = TARGET_COLUMN,
                 random_seed: int = 42,
                 stratify: bool = True) -> None:
        self.scheme = scheme
        self.target_column = target_column
        self.random_seed = random_seed
        self.stratify = stratify

    def split(self, df: pd.DataFrame) -> dict[str, pd.DataFrame]:
        """Return a dict with ``train``, ``val``, ``test`` DataFrames."""
        if self.target_column not in df.columns:
            raise KeyError(f"Target column '{self.target_column}' not found.")
        strat = df[self.target_column] if self.stratify else None

        if self.scheme == "80-20":
            train, test = train_test_split(
                df, test_size=0.2, random_state=self.random_seed, stratify=strat
            )
            return {"train": train, "val": pd.DataFrame(), "test": test}

        if self.scheme == "70-15-15":
            rest, test = train_test_split(
                df, test_size=0.15, random_state=self.random_seed, stratify=strat
            )
            val_ratio = 0.15 / 0.85
            train, val = train_test_split(
                rest, test_size=val_ratio, random_state=self.random_seed,
                stratify=rest[self.target_column] if self.stratify else None,
            )
            return {"train": train, "val": val, "test": test}

        raise ValueError(f"Unsupported scheme '{self.scheme}'.")

    def split_and_save(self, df: pd.DataFrame,
                       out_dir: Path = PROCESSED_DATA_DIR) -> dict[str, Path]:
        """Split ``df`` and write each partition as CSV; return written paths."""
        out_dir = Path(out_dir)
        out_dir.mkdir(parents=True, exist_ok=True)
        splits = self.split(df)
        paths: dict[str, Path] = {}
        for name, part in splits.items():
            if part.empty and name == "val":
                logger.info("Scheme %s has no validation set.", self.scheme)
                continue
            path = out_dir / f"{name}.csv"
            write_csv(part, path)
            paths[name] = path
            logger.info("Wrote %s split: %d rows -> %s", name, len(part), path)
        return paths


def run_split(df: pd.DataFrame | None = None,
              scheme: SplitScheme = "80-20") -> dict[str, Path]:
    """Convenience: split a prepared dataset and persist the partitions."""
    from src.data.loader import DataLoader
    from src.features.builder import FeatureBuilder
    from src.features.preprocessing import Preprocessor

    if df is None:
        raw = DataLoader().load_raw()
        cleaned = Preprocessor().clean(raw)
        df = FeatureBuilder().build_features(cleaned)
    cfg = get_config()
    splitter = DataSplitter(
        scheme=scheme,
        target_column=cfg.target_column,
        random_seed=cfg.model.random_seed,
        stratify=cfg.data.stratify,
    )
    return splitter.split_and_save(df)


if __name__ == "__main__":
    from src.config import init_config

    init_config()
    run_split()
