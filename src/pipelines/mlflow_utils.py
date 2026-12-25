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

"""MLflow experiment-tracking helper.

Thin, resilient wrapper around MLflow used by the training pipeline to log
parameters, metrics, models, and artifacts. The tracking URI defaults to the
local ``mlruns/`` directory defined in configuration.
"""

from __future__ import annotations

from pathlib import Path
from typing import Any

import mlflow
import mlflow.sklearn
import pandas as pd

from src.config import get_config
from src.logging_config import get_logger
from src.utils.decorators import flatten_dict

logger = get_logger(__name__)


class MLflowTracker:
    """Wraps MLflow run lifecycle and logging calls."""

    def __init__(self, experiment_name: str | None = None) -> None:
        self.config = get_config()
        self.tracking_uri = self.config.tracking.tracking_uri
        mlflow.set_tracking_uri(self.tracking_uri)
        name = experiment_name or self.config.tracking.experiment_name
        mlflow.set_experiment(name)
        logger.info("MLflow tracker initialised (uri=%s, experiment=%s).", self.tracking_uri, name)

    def start_run(self, run_name: str | None = None, tags: dict[str, Any] | None = None):
        """Start an MLflow run and return the active run context manager."""
        run_name = run_name or self.config.tracking.run_name
        logger.info("Starting MLflow run '%s'.", run_name)
        return mlflow.start_run(run_name=run_name, tags=tags or {})

    def log_params(self, params: dict[str, Any]) -> None:
        """Log a (possibly nested) parameter dictionary, flattened."""
        flat = flatten_dict(params)
        mlflow.log_params(flat)
        logger.info("Logged %d parameters to MLflow.", len(flat))

    def log_metrics(self, metrics: dict[str, float], step: int | None = None) -> None:
        """Log scalar metrics to MLflow."""
        mlflow.log_metrics({k: float(v) for k, v in metrics.items()}, step=step)
        logger.info("Logged %d metrics to MLflow.", len(metrics))

    def log_model(self, model: Any, name: str, input_example: pd.DataFrame | None = None) -> None:
        """Log a fitted model artifact to the active run."""
        mlflow.sklearn.log_model(model, artifact_path=name, input_example=input_example)
        logger.info("Logged model '%s' to MLflow.", name)

    def log_artifact(self, path: str | Path) -> None:
        """Log a local file (figure/report) as an MLflow artifact."""
        path = str(path)
        if Path(path).exists():
            mlflow.log_artifact(path)
            logger.info("Logged artifact %s to MLflow.", path)
