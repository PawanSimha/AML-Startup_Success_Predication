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

import pytest
from fastapi.testclient import TestClient

from src.api.app import app


@pytest.fixture
def client():
    with TestClient(app) as c:
        yield c


_VALID_BODY = {
    "funding_total_usd": 5_000_000,
    "funding_rounds": 4,
    "country_code": "USA",
    "category_list": "software|saas",
    "founded_at": "2015-03-01",
    "first_funding_at": "2016-01-15",
    "last_funding_at": "2021-06-30",
}


def test_health_endpoint(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    body = resp.json()
    for key in ("status", "model_loaded", "model_name", "model_version", "version", "uptime_seconds"):
        assert key in body


def test_health_live(client):
    resp = client.get("/health/live")
    assert resp.status_code == 200
    assert resp.json()["status"] == "alive"


def test_health_ready(client):
    resp = client.get("/health/ready")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ready"


def test_version_endpoint(client):
    resp = client.get("/version")
    assert resp.status_code == 200
    body = resp.json()
    assert "app_version" in body
    assert "model_version" in body


def test_predict_success(client):
    resp = client.post("/predict", json=_VALID_BODY)
    assert resp.status_code == 200
    body = resp.json()
    for key in (
        "success_probability", "predicted_outcome", "startup_health_score",
        "investor_risk_score", "top_positive_factors", "top_risk_factors",
        "industry_benchmark", "funding_assessment", "recommendations",
    ):
        assert key in body, f"missing key: {key}"


def test_predict_probability_range(client):
    resp = client.post("/predict", json=_VALID_BODY)
    p = resp.json()["success_probability"]
    assert 0 <= p <= 100


def test_predict_outcome_valid(client):
    resp = client.post("/predict", json=_VALID_BODY)
    outcome = resp.json()["predicted_outcome"]
    assert outcome in ("Likely Successful", "Likely to Fail")


def test_explain_success(client):
    resp = client.post("/explain", json=_VALID_BODY)
    assert resp.status_code == 200
    body = resp.json()
    assert "shap_values" in body
    assert isinstance(body["shap_values"], dict)


def test_explain_has_intelligence_fields(client):
    resp = client.post("/explain", json=_VALID_BODY)
    body = resp.json()
    assert "intelligence" in body
    for key in ("predicted_outcome", "recommendations", "success_probability"):
        assert key in body["intelligence"]


def test_invalid_country_returns_422(client):
    resp = client.post("/predict", json={**_VALID_BODY, "country_code": "INVALID"})
    assert resp.status_code == 422


def test_missing_required_field_returns_422(client):
    resp = client.post("/predict", json={"funding_total_usd": 1000})
    assert resp.status_code == 422


def test_explain_invalid_input(client):
    resp = client.post("/explain", json={**_VALID_BODY, "founded_at": "bad-date"})
    assert resp.status_code == 422
