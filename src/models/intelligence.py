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

"""Startup Intelligence Engine.

Transforms a raw model probability and SHAP attribution into a rich, explainable
"intelligence" assessment for a startup: predicted outcome, confidence, a 0-100
health score, an investor-risk score, top positive/negative factors, an industry
benchmark, a funding assessment, and concrete recommendations.

All reasoning is rule-based and documented — no model is trained here.
"""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.config import get_config
from src.logging_config import get_logger
from src.utils.decorators import log_errors

logger = get_logger(__name__)


@dataclass
class IntelligenceContext:
    """Aggregates needed to contextualise a single prediction."""

    industry_benchmark: float = 0.5
    global_rate: float = 0.5
    funding_percentile: float = 0.5
    top_funding_pct: float = 0.9


_HUMAN_FACTOR_LABELS: dict[str, str] = {
    "funding_total_usd": "Total funding amount",
    "funding_rounds": "Number of funding rounds",
    "company_age_years": "Company age (maturity)",
    "time_to_first_funding_days": "Time to first funding",
    "funding_duration_days": "Funding duration",
    "funding_duration_years": "Funding duration in years",
    "avg_funding_per_round": "Average funding per round",
    "funding_frequency": "Funding frequency",
    "funding_total_log": "Funding amount (log scale)",
    "funding_rounds_log": "Funding rounds (log scale)",
    "funding_stage": "Funding stage (seed/early/growth/late)",
    "country_code": "Geographic market (country)",
    "state_code": "Geographic market (state/region)",
    "region": "Geographic market (city/region)",
    "primary_category": "Industry category",
}


@dataclass
class IntelligenceResult:
    """Structured intelligence response for one startup."""

    success_probability: float
    predicted_outcome: str
    confidence: str
    startup_health_score: int
    investor_risk_score: int
    top_positive_factors: list[str] = field(default_factory=list)
    top_risk_factors: list[str] = field(default_factory=list)
    industry_benchmark: str = ""
    funding_assessment: str = ""
    recommendations: list[str] = field(default_factory=list)

    def to_dict(self) -> dict[str, Any]:
        """Serialise the result to a plain dictionary."""
        return {
            "startup_health_score": self.startup_health_score,
            "success_probability": round(self.success_probability, 1),
            "predicted_outcome": self.predicted_outcome,
            "confidence": self.confidence,
            "investor_risk_score": self.investor_risk_score,
            "top_positive_factors": self.top_positive_factors,
            "top_risk_factors": self.top_risk_factors,
            "industry_benchmark": self.industry_benchmark,
            "funding_assessment": self.funding_assessment,
            "recommendations": self.recommendations,
        }


class StartupIntelligenceEngine:
    """Builds an explainable intelligence assessment from a prediction + SHAP."""

    def __init__(self, config=None) -> None:
        self.config = config or get_config()

    # ------------------------------------------------------------------ #
    @staticmethod
    def _confidence_tier(probability: float) -> str:
        """Map probability to a confidence tier."""
        certainty = max(probability, 1.0 - probability)
        if certainty >= 0.7:
            return "High"
        if certainty >= 0.55:
            return "Medium"
        return "Low"

    @staticmethod
    def _human_label(raw_feature: str) -> str:
        """Map raw feature name to a human-readable label."""
        return _HUMAN_FACTOR_LABELS.get(raw_feature, raw_feature.replace("_", " ").title())

    @staticmethod
    def _industry_benchmark_label(prob: float, industry_rate: float, global_rate: float) -> str:
        """Produce a descriptive industry benchmark string."""
        diff = prob - industry_rate
        if diff > 0.1:
            rating = "Above Average"
        elif diff < -0.1:
            rating = "Below Average"
        else:
            rating = "Average"
        return f"{rating} ({prob*100:.0f}% vs {industry_rate*100:.0f}% industry avg)"

    def generate(self, probability: float, shap_values: dict[str, float],
                 context: IntelligenceContext | None = None) -> IntelligenceResult:
        """Produce the intelligence assessment for one prediction.

        Args:
            probability: Predicted success probability in [0, 1].
            shap_values: Feature -> SHAP value for this prediction.
            context: Optional aggregates (industry benchmark, funding percentile).

        Returns:
            An :class:`IntelligenceResult`.
        """
        context = context or IntelligenceContext()
        prob = float(min(max(probability, 0.0), 1.0))
        predicted_outcome = "Likely Successful" if prob >= 0.5 else "Likely to Fail"

        # Health and risk scores blend probability with the magnitude of
        # supporting vs. opposing SHAP evidence.
        positive = sum(v for v in shap_values.values() if v > 0)
        negative = sum(v for v in shap_values.values() if v < 0)
        evidence = positive - negative
        health = int(round(prob * 100 + 5 * evidence))
        risk = 100 - health
        health = max(0, min(100, health))
        risk = max(0, min(100, risk))

        ranked = sorted(shap_values.items(), key=lambda kv: kv[1])
        top_risk_raw = [f for f, _ in ranked[:3] if _ < 0][::-1]
        top_positive_raw = [f for f, _ in ranked[::-1][:3] if _ > 0]
        top_positive = [self._human_label(f) for f in top_positive_raw]
        top_risk = [self._human_label(f) for f in top_risk_raw]

        benchmark_str = self._industry_benchmark_label(
            prob, context.industry_benchmark, context.global_rate
        )
        funding_assessment = self._funding_assessment(context.funding_percentile)
        recommendations = self._recommendations(top_risk_raw, context, shap_values)

        return IntelligenceResult(
            success_probability=prob * 100,
            predicted_outcome=predicted_outcome,
            confidence=self._confidence_tier(prob),
            startup_health_score=health,
            investor_risk_score=risk,
            top_positive_factors=top_positive,
            top_risk_factors=top_risk,
            industry_benchmark=benchmark_str,
            funding_assessment=funding_assessment,
            recommendations=recommendations,
        )

    # ------------------------------------------------------------------ #
    @staticmethod
    def _funding_assessment(funding_pct: float) -> str:
        """Describe the funding position relative to the training distribution."""
        if funding_pct >= 0.9:
            return "Strong - top decile funding"
        if funding_pct >= 0.5:
            return "Adequate - above median funding"
        if funding_pct >= 0.25:
            return "Weak - below median funding"
        return "Critical - bottom quartile funding"

    @staticmethod
    def _recommendations(
        top_risk_factors: list[str],
        context: IntelligenceContext,
        shap_values: dict[str, float] | None = None,
    ) -> list[str]:
        """Generate actionable recommendations from the top risk factors."""
        recs: list[str] = []
        has_funding = "funding_total_usd" in top_risk_factors \
            or "funding_total_log" in top_risk_factors
        if has_funding:
            recs.append("Diversify investor base before Series B")
        if "funding_rounds" in top_risk_factors:
            recs.append("Increase number of funding rounds")
        if "company_age_years" in top_risk_factors:
            recs.append("Accelerate product milestones to offset time-to-exit risk")
        has_geo = "country_code" in top_risk_factors or "region" in top_risk_factors
        if has_geo:
            recs.append("Expand to secondary markets to reduce geographic risk")
        if "funding_stage" in top_risk_factors:
            recs.append("Target growth-stage investors to extend funding runway")
        if "primary_category" in top_risk_factors:
            recs.append("Consider positioning in higher-success-rate industry verticals")
        if not recs:
            recs.append("Maintain momentum; current signals are supportive")
        return recs

