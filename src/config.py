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

"""Configuration management.

Loads the YAML configuration and overlays environment variables from a ``.env``
file (when present). All runtime configuration is centralised here so that the
application is fully configuration-driven.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from pathlib import Path
from typing import Any

import yaml
from dotenv import load_dotenv

from src.logging_config import get_logger
from src.paths import CONFIG_FILE, PROJECT_ROOT

logger = get_logger(__name__)


@dataclass
class TargetConfig:
    """Configuration describing how the binary success target is derived."""

    source_column: str = "status"
    derived_column: str = "success"
    success_labels: list[str] = field(default_factory=lambda: ["acquired", "ipo"])
    failure_labels: list[str] = field(default_factory=lambda: ["closed"])
    drop_labels: list[str] = field(default_factory=lambda: ["operating"])


@dataclass
class FeaturesConfig:
    """Configuration listing the feature groups used by the pipeline."""

    numeric_features: list[str] = field(
        default_factory=lambda: ["funding_total_usd", "funding_rounds"]
    )
    categorical_features: list[str] = field(
        default_factory=lambda: ["category_list", "country_code", "state_code", "region"]
    )
    date_features: list[str] = field(
        default_factory=lambda: ["founded_at", "first_funding_at", "last_funding_at"]
    )
    ignored_columns: list[str] = field(
        default_factory=lambda: ["permalink", "name", "homepage_url", "city", "status"]
    )
    engineered_features: list[str] = field(
        default_factory=lambda: [
            "company_age_years",
            "time_to_first_funding_days",
            "funding_duration_days",
            "funding_duration_years",
            "avg_funding_per_round",
            "funding_frequency",
            "funding_total_log",
            "funding_rounds_log",
            "funding_stage",
        ]
    )
    split_scheme: str = "80-20"


@dataclass
class DataConfig:
    """Configuration for data locations and split behaviour."""

    raw_dir: str = "datasets/raw"
    processed_dir: str = "datasets/processed"
    test_size: float = 0.2
    val_size: float = 0.1
    stratify: bool = True
    target: TargetConfig = field(default_factory=TargetConfig)
    features: FeaturesConfig = field(default_factory=FeaturesConfig)


@dataclass
class ModelConfig:
    """Configuration for model training defaults."""

    primary_model: str = "xgboost"
    primary_metric: str = "roc_auc"
    metric_mode: str = "max"
    random_seed: int = 42
    cv_folds: int = 5
    hpo_trials: int = 30
    hpo_top_n: int = 3


@dataclass
class TrackingConfig:
    """Configuration for MLflow experiment tracking."""

    tracking_uri: str = "mlruns"
    experiment_name: str = "startup_success_prediction"
    run_name: str = "baseline_run"


@dataclass
class APIConfig:
    """Configuration for the FastAPI service."""

    host: str = "0.0.0.0"
    port: int = 5001
    reload: bool = True


@dataclass
class AppConfig:
    """Top-level application configuration object."""

    data: DataConfig = field(default_factory=DataConfig)
    model: ModelConfig = field(default_factory=ModelConfig)
    tracking: TrackingConfig = field(default_factory=TrackingConfig)
    api: APIConfig = field(default_factory=APIConfig)
    raw: dict[str, Any] = field(default_factory=dict)

    @property
    def target_column(self) -> str:
        """The binary target column produced during preparation."""
        return self.data.target.derived_column

    @property
    def feature_columns(self) -> list[str]:
        """All modelled features (numeric + categorical + date-derived)."""
        return (
            self.data.features.numeric_features
            + self.data.features.categorical_features
            + self.data.features.date_features
        )

    @classmethod
    def from_dict(cls, data: dict[str, Any]) -> "AppConfig":
        """Build an :class:`AppConfig` from a raw dictionary."""
        data_section = data.get("data", {})
        return cls(
            data=DataConfig(
                target=TargetConfig(**data_section.get("target", {})),
                features=FeaturesConfig(**data_section.get("features", {})),
                raw_dir=data_section.get("raw_dir", DataConfig.raw_dir),
                processed_dir=data_section.get("processed_dir", DataConfig.processed_dir),
                test_size=data_section.get("test_size", DataConfig.test_size),
                val_size=data_section.get("val_size", DataConfig.val_size),
                stratify=data_section.get("stratify", DataConfig.stratify),
            ),
            model=ModelConfig(**data.get("model", {})),
            tracking=TrackingConfig(**data.get("tracking", {})),
            api=APIConfig(**data.get("api", {})),
            raw=data,
        )


_config: AppConfig | None = None


def _load_yaml() -> dict[str, Any]:
    if not CONFIG_FILE.exists():
        logger.warning("Config file %s not found, using defaults.", CONFIG_FILE)
        return {}
    with CONFIG_FILE.open("r", encoding="utf-8") as handle:
        return yaml.safe_load(handle) or {}


def init_config(env_file: str | Path | None = None) -> AppConfig:
    """Load ``.env`` variables and the YAML configuration into a singleton."""
    global _config
    env_path = Path(env_file) if env_file else PROJECT_ROOT / ".env"
    if env_path.exists():
        load_dotenv(env_path)
    _config = AppConfig.from_dict(_load_yaml())
    logger.info("Configuration initialised (experiment=%s).", _config.tracking.experiment_name)
    return _config


def get_config() -> AppConfig:
    """Return the singleton config, initialising it on first use."""
    if _config is None:
        return init_config()
    return _config
