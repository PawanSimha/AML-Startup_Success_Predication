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

"""Data preparation pipeline orchestration.

Runs the full data-understanding & preparation workflow end-to-end:

    profile -> validate -> clean -> feature-engineer -> select -> split

Each stage is logged and persists its artifacts to ``reports/`` and
``datasets/processed/``. No model is trained; this module only prepares data
for the subsequent modelling phase.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

from src.config import get_config
from src.data.profile import DataProfiler
from src.data.split import DataSplitter
from src.data.validation import DataValidator
from src.features.builder import FeatureBuilder
from src.features.eda import EDAExplorer
from src.features.preprocessing import Preprocessor
from src.features.selection import FeatureSelector
from src.logging_config import get_logger
from src.paths import PROCESSED_DATA_DIR, REPORTS_DATA_PROFILE_DIR
from src.utils.io import write_csv

logger = get_logger(__name__)


class DataPreparationPipeline:
    """Coordinates the data preparation stages."""

    def __init__(self, processed_dir: Path = PROCESSED_DATA_DIR) -> None:
        self.config = get_config()
        self.processed_dir = Path(processed_dir)
        self.processed_dir.mkdir(parents=True, exist_ok=True)
        self.artifacts: dict[str, Any] = {}

    def run(self) -> dict[str, Any]:
        """Execute all preparation stages and return a summary of artifacts."""
        logger.info("=== DATA PREPARATION PIPELINE START ===")

        # 1. Profile -------------------------------------------------- #
        logger.info("[1/6] Profiling dataset.")
        profiler = DataProfiler()
        raw = profiler.load()
        profile = profiler.profile_dataframe(raw)
        profiler.save(REPORTS_DATA_PROFILE_DIR)
        self.artifacts["profile"] = profile

        # 2. Validation (report only) --------------------------------- #
        logger.info("[2/6] Validating data quality.")
        validator = DataValidator(
            numeric_columns=self.config.data.features.numeric_features,
            categorical_columns=self.config.data.features.categorical_features,
        )
        report = validator.validate(raw)
        validator.save()
        self.artifacts["validation"] = report

        # 3. EDA ------------------------------------------------------ #
        logger.info("[3/6] Running EDA.")
        figures = EDAExplorer().run(raw)
        self.artifacts["eda_figures"] = figures

        # 4. Clean ---------------------------------------------------- #
        logger.info("[4/6] Cleaning dataset.")
        pre = Preprocessor()
        cleaned = pre.clean(raw)
        clean_path = self.processed_dir / "clean_startups.csv"
        write_csv(cleaned, clean_path)
        self.artifacts["clean_path"] = clean_path
        self.artifacts["clean_shape"] = cleaned.shape

        # 5. Feature engineering -------------------------------------- #
        logger.info("[5/6] Engineering features.")
        builder = FeatureBuilder(target_column=self.config.target_column)
        featured = builder.build_features(cleaned)
        featured_path = self.processed_dir / "featured_startups.csv"
        write_csv(featured, featured_path)
        self.artifacts["featured_path"] = featured_path
        self.artifacts["featured_shape"] = featured.shape

        # 6. Feature selection ---------------------------------------- #
        logger.info("[6/6] Selecting features.")
        selector = FeatureSelector(target_column=self.config.target_column)
        selector.run(featured)
        selector.save()
        self.artifacts["selection"] = selector.result

        # 7. Split ---------------------------------------------------- #
        logger.info("[7] Splitting prepared dataset.")
        splitter = DataSplitter(
            scheme=self.config.data.features.split_scheme,  # type: ignore[arg-type]
            target_column=self.config.target_column,
            random_seed=self.config.model.random_seed,
            stratify=self.config.data.stratify,
        )
        paths = splitter.split_and_save(featured)
        self.artifacts["split_paths"] = paths

        logger.info("=== DATA PREPARATION PIPELINE COMPLETE ===")
        return self.artifacts


def run_data_preparation() -> dict[str, Any]:
    """Convenience entry for scripts / CLI."""
    return DataPreparationPipeline().run()


if __name__ == "__main__":
    from src.config import init_config

    init_config()
    run_data_preparation()
