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

"""Model registry helper.

Abstracts model persistence and metadata so that trained artifacts can be
saved, listed, and loaded consistently. A pluggable backend (local filesystem
or MLflow Model Registry) can be selected based on configuration.
"""

from __future__ import annotations

import time
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Optional

from src.constants import (
    LATEST_MODEL_FILENAME,
    PREPROCESSOR_FILENAME,
    PROJECT_VERSION,
)
from src.logging_config import get_logger
from src.paths import MODELS_DIR
from src.utils.io import load_joblib, save_joblib

logger = get_logger(__name__)


@dataclass
class ModelArtifact:
    """Metadata describing a registered model artifact."""

    name: str
    version: str
    metrics: dict[str, float] = field(default_factory=dict)
    path: str = ""
    created_at: str = field(default_factory=lambda: time.strftime("%Y-%m-%dT%H:%M:%S"))

    def to_dict(self) -> dict[str, Any]:
        """Serialise the artifact metadata to a plain dictionary."""
        return {
            "name": self.name,
            "version": self.version,
            "metrics": self.metrics,
            "path": self.path,
            "created_at": self.created_at,
        }


class ModelRegistry:
    """Local filesystem-backed registry for model artifacts."""

    def __init__(self, registry_dir: Path = MODELS_DIR) -> None:
        self.registry_dir = Path(registry_dir)
        self.registry_dir.mkdir(parents=True, exist_ok=True)

    def register(self, model: Any, name: str,
                 metrics: Optional[dict[str, float]] = None,
                 version: Optional[str] = None) -> ModelArtifact:
        """Persist a model and return its registry metadata."""
        version = version or PROJECT_VERSION
        artifact = ModelArtifact(
            name=name,
            version=version,
            metrics=metrics or {},
            path=str(self.registry_dir / name / LATEST_MODEL_FILENAME),
        )
        model_path = self.registry_dir / name / LATEST_MODEL_FILENAME
        save_joblib(model, model_path)
        logger.info("Registered model '%s' v%s at %s", name, version, model_path)
        return artifact

    def load(self, name: str) -> Any:
        """Load the latest registered model by name."""
        model_path = self.registry_dir / name / LATEST_MODEL_FILENAME
        return load_joblib(model_path)

    def register_preprocessor(self, preprocessor: Any, name: str) -> Path:
        """Persist the fitted preprocessor alongside the model."""
        path = self.registry_dir / name / PREPROCESSOR_FILENAME
        return save_joblib(preprocessor, path)

    def load_preprocessor(self, name: str) -> Any:
        """Load a fitted preprocessor by model name."""
        return load_joblib(self.registry_dir / name / PREPROCESSOR_FILENAME)

