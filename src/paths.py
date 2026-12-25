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

"""Centralised, typed path resolution for the project.

All filesystem locations used by the application are resolved relative to the
project root so that scripts can be executed from any working directory.
"""

from __future__ import annotations

from pathlib import Path

PROJECT_ROOT: Path = Path(__file__).resolve().parent.parent

DATA_DIR: Path = PROJECT_ROOT / "datasets"
RAW_DATA_DIR: Path = DATA_DIR / "raw"
PROCESSED_DATA_DIR: Path = DATA_DIR / "processed"
EXTERNAL_DATA_DIR: Path = DATA_DIR / "external"

CONFIG_DIR: Path = PROJECT_ROOT / "configs"
SRC_DIR: Path = PROJECT_ROOT / "src"
NOTEBOOKS_DIR: Path = PROJECT_ROOT / "notebooks"
SCRIPTS_DIR: Path = PROJECT_ROOT / "scripts"
DOCS_DIR: Path = PROJECT_ROOT / "docs"

MODELS_DIR: Path = PROJECT_ROOT / "models"
ARTIFACTS_DIR: Path = PROJECT_ROOT / "artifacts"
MLRUNS_DIR: Path = PROJECT_ROOT / "mlruns"
LOGS_DIR: Path = PROJECT_ROOT / "logs"
TESTS_DIR: Path = PROJECT_ROOT / "tests"

# Reports produced during the data-understanding / preparation phase.
REPORTS_DIR: Path = PROJECT_ROOT / "reports"
REPORTS_DATA_PROFILE_DIR: Path = REPORTS_DIR / "data_profile"
REPORTS_EXPERIMENTS_DIR: Path = REPORTS_DIR / "experiments"
REPORTS_FIGURES_DIR: Path = REPORTS_DIR / "figures"
REPORTS_FEATURE_SELECTION_DIR: Path = REPORTS_DIR / "feature_selection"
REPORTS_VALIDATION_DIR: Path = REPORTS_DIR / "validation"
REPORTS_MODEL_EVAL_DIR: Path = REPORTS_DIR / "model_evaluation"
REPORTS_MODEL_EVAL_FIGURES_DIR: Path = REPORTS_MODEL_EVAL_DIR / "figures"
REPORTS_SHAP_DIR: Path = REPORTS_DIR / "shap"

# Primary dataset file discovered in the repository.
DEFAULT_RAW_DATASET: Path = RAW_DATA_DIR / "big_startup_secsees_dataset.csv"

CONFIG_FILE: Path = CONFIG_DIR / "config.yaml"


def ensure_dirs() -> None:
    """Create all output directories if they do not yet exist."""
    for directory in (
        RAW_DATA_DIR,
        PROCESSED_DATA_DIR,
        EXTERNAL_DATA_DIR,
        MODELS_DIR,
        ARTIFACTS_DIR,
        MLRUNS_DIR,
        LOGS_DIR,
        REPORTS_DIR,
        REPORTS_DATA_PROFILE_DIR,
        REPORTS_FIGURES_DIR,
        REPORTS_FEATURE_SELECTION_DIR,
        REPORTS_VALIDATION_DIR,
        REPORTS_MODEL_EVAL_DIR,
        REPORTS_MODEL_EVAL_FIGURES_DIR,
        REPORTS_SHAP_DIR,
    ):
        directory.mkdir(parents=True, exist_ok=True)
