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

"""Pydantic schemas for data validation and the API contract.

These schemas define the request/response shapes for the prediction and
explanation endpoints. ``StartupFeatures`` reflects the raw fields a user would
provide about a startup; ``IntelligenceResponse`` is the full explainable
assessment returned by the service.
"""

from __future__ import annotations

from datetime import date, datetime
from typing import Any, Optional

import pycountry
from pydantic import BaseModel, Field, field_validator, model_validator

from src.constants import POSITIVE_LABEL


_LEGACY_COUNTRY_MAP: dict[str, str] = {
    "tan": "TZA",
}

_TODAY = date.today()


def _normalise_country(code: str) -> str:
    """Normalise a country code to ISO 3166-1 Alpha-3, mapping legacy codes."""
    raw = code.strip().upper()
    mapped = _LEGACY_COUNTRY_MAP.get(raw.lower(), raw)
    try:
        country = pycountry.countries.get(alpha_3=mapped)
        if country is not None:
            return country.alpha_3
    except LookupError:
        pass
    return mapped


class StartupFeatures(BaseModel):
    """Raw input features for a single startup prediction request."""

    funding_total_usd: float = Field(..., ge=0.0, le=10_000_000_000.0,
                                     description="Total funding raised (USD).")
    funding_rounds: int = Field(..., ge=0, le=20,
                                description="Number of funding rounds.")
    country_code: str = Field(..., min_length=2, max_length=3,
                              description="ISO 3166-1 Alpha-3 country code.")
    category_list: str = Field(..., min_length=1,
                               description="Pipe-separated industry categories.")
    state_code: Optional[str] = Field(default=None, description="State/region code.")
    region: Optional[str] = Field(default=None, description="Region/city name.")
    founded_at: str = Field(..., description="Founding date (YYYY-MM-DD).")
    first_funding_at: Optional[str] = Field(default=None,
                                            description="First funding date (YYYY-MM-DD).")
    last_funding_at: Optional[str] = Field(default=None,
                                           description="Last funding date (YYYY-MM-DD).")

    @field_validator("country_code")
    @classmethod
    def validate_country_code(cls, v: str) -> str:
        normalised = _normalise_country(v)
        try:
            country = pycountry.countries.get(alpha_3=normalised)
            if country is None:
                raise ValueError(f"Invalid ISO 3166-1 Alpha-3 code: '{v}'")
        except LookupError:
            raise ValueError(f"Invalid ISO 3166-1 Alpha-3 code: '{v}'")
        return normalised

    @field_validator("category_list")
    @classmethod
    def validate_category_list(cls, v: str) -> str:
        if not v.strip():
            raise ValueError("category_list must not be empty")
        return v.strip().lower()

    @field_validator("founded_at", "first_funding_at", "last_funding_at")
    @classmethod
    def validate_date(cls, v: Optional[str]) -> Optional[str]:
        if v is None:
            return None
        try:
            dt = datetime.strptime(v.strip(), "%Y-%m-%d").date()
        except ValueError:
            raise ValueError(f"Invalid date format '{v}' (expected YYYY-MM-DD)")
        if dt.year < 1900:
            raise ValueError(f"Date '{v}' is before 1900")
        if dt > _TODAY:
            raise ValueError(f"Date '{v}' is in the future")
        return v.strip()

    @model_validator(mode="after")
    def validate_date_order(self) -> "StartupFeatures":
        errors: list[str] = []
        dates: dict[str, Optional[str]] = {
            "founded_at": self.founded_at,
            "first_funding_at": self.first_funding_at,
            "last_funding_at": self.last_funding_at,
        }
        parsed: dict[str, Optional[date]] = {}
        for name, val in dates.items():
            if val is not None:
                parsed[name] = datetime.strptime(val, "%Y-%m-%d").date()
            else:
                parsed[name] = None

        ff = parsed.get("first_funding_at")
        founded = parsed.get("founded_at")
        if ff is not None and founded is not None and ff < founded:
            errors.append("first_funding_at must be >= founded_at")

        lf = parsed.get("last_funding_at")
        if lf is not None and ff is not None and lf < ff:
            errors.append("last_funding_at must be >= first_funding_at")

        if errors:
            raise ValueError("; ".join(errors))
        return self

    def to_model_row(self) -> dict[str, Any]:
        """Convert the schema to a dictionary suitable for DataFrame inference.

        Fills optional columns with defaults when not provided so the
        preprocessing pipeline (trained on all columns) does not fail.
        """
        data = self.model_dump(exclude_none=True)
        _OPTIONAL_DEFAULTS = {"state_code": "unknown", "region": "unknown"}
        for col, default in _OPTIONAL_DEFAULTS.items():
            if col not in data:
                data[col] = default
        return data


class IntelligenceResponse(BaseModel):
    """Full explainable intelligence assessment for a startup."""

    startup_health_score: int = Field(..., ge=0, le=100, description="Health score 0-100.")
    success_probability: float = Field(..., ge=0.0, le=100.0,
                                       description="Predicted probability of success (percentage).")
    predicted_outcome: str = Field(..., description="Human-readable outcome label.")
    confidence: str = Field(..., description="Confidence tier (High/Medium/Low).")
    investor_risk_score: int = Field(..., ge=0, le=100, description="Investor risk score 0-100.")
    top_positive_factors: list[str] = Field(default_factory=list)
    top_risk_factors: list[str] = Field(default_factory=list)
    industry_benchmark: str = Field(default="", description="Industry benchmark comparison.")
    funding_assessment: str = Field(default="")
    recommendations: list[str] = Field(default_factory=list)
    model_name: str = Field(..., description="Model that produced the assessment.")
    explainable: bool = True


class PredictionResponse(BaseModel):
    """Minimal prediction response (probability + label)."""

    success_probability: float = Field(..., ge=0.0, le=1.0)
    prediction: int = Field(..., description=f"Class label (1={POSITIVE_LABEL} success)")
    model_name: str = Field(..., description="Name of the model that produced the prediction")
    explainable: bool = Field(default=False, description="Whether SHAP values are available")


class HealthResponse(BaseModel):
    """Health-check response."""

    status: str = "ok"
    model_loaded: bool = False
    model_name: str = ""
    model_version: str = ""
    training_date: str = ""
    roc_auc: float = 0.0
    version: str
    uptime_seconds: float = 0.0


class ExplainResponse(BaseModel):
    """Prediction response with SHAP attribution."""

    model_name: str = Field(..., description="Model that produced the prediction.")
    success_probability: float = Field(..., ge=0.0, le=1.0,
                                       description="Raw success probability (0–1).")
    shap_values: dict[str, float] = Field(...,
                                          description="SHAP feature attribution values.")
    intelligence: IntelligenceResponse


class DatasetSchema(BaseModel):
    """Descriptive schema for dataset columns (used in docs/validation)."""

    columns: list[str]
    n_rows: int
    target: Optional[str] = None
