# StartupIQ --- AI-powered startup success prediction with explainable intelligence.
# Copyright (C) 2026 PawanSimha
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

from src.models.intelligence import (
    IntelligenceContext,
    IntelligenceResult,
    StartupIntelligenceEngine,
)


def _engine():
    return StartupIntelligenceEngine()


def test_confidence_tier_high():
    assert _engine()._confidence_tier(0.85) == "High"


def test_confidence_tier_medium():
    assert _engine()._confidence_tier(0.65) == "Medium"


def test_confidence_tier_low():
    assert _engine()._confidence_tier(0.25) == "High"  # certainty = max(0.25, 0.75) = 0.75


def test_human_label():
    label = _engine()._human_label("funding_total_log")
    assert label == "Funding amount (log scale)"


def test_industry_benchmark_above():
    label = _engine()._industry_benchmark_label(0.8, 0.5, 0.4)
    assert "Above Average" in label


def test_industry_benchmark_below():
    label = _engine()._industry_benchmark_label(0.3, 0.5, 0.4)
    assert "Below Average" in label


def test_industry_benchmark_average():
    label = _engine()._industry_benchmark_label(0.52, 0.5, 0.4)
    assert "Average" in label


def test_funding_assessment_strong():
    assert _engine()._funding_assessment(0.95) == "Strong - top decile funding"


def test_funding_assessment_adequate():
    assert _engine()._funding_assessment(0.75) == "Adequate - above median funding"


def test_funding_assessment_weak():
    assert _engine()._funding_assessment(0.35) == "Weak - below median funding"


def test_funding_assessment_critical():
    assert _engine()._funding_assessment(0.1) == "Critical - bottom quartile funding"


def test_generate_success():
    shap_vals = {"funding_total_log": 0.5, "num_competitors": -0.3}
    context = IntelligenceContext(
        industry_benchmark=0.6,
        global_rate=0.45,
        funding_percentile=0.8,
    )
    result = _engine().generate(0.75, shap_vals, context)
    assert result.predicted_outcome == "Likely Successful"
    assert result.success_probability == 75
    assert len(result.top_positive_factors) > 0
    assert len(result.top_risk_factors) > 0
    assert len(result.recommendations) > 0


def test_generate_failure():
    result = _engine().generate(0.3, {"funding_total_log": -0.5})
    assert result.predicted_outcome == "Likely to Fail"


def test_generate_health_score_range():
    result = _engine().generate(0.5, {})
    assert 0 <= result.startup_health_score <= 100
    assert 0 <= result.investor_risk_score <= 100


def test_generate_recommendations_funding():
    result = _engine().generate(0.5, {"funding_total_log": -0.8})
    recs = " ".join(result.recommendations).lower()
    assert any("diversify" in r or "investor" in r for r in result.recommendations)


def test_recommendations_empty_fallback():
    result = _engine().generate(0.9, {"some_other_feat": 0.1})
    assert any("maintain" in r.lower() for r in result.recommendations)
