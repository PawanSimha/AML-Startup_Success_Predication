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
from fastapi import FastAPI
from fastapi.testclient import TestClient

from src.exceptions import (
    AppException,
    ConfigurationError,
    DatasetError,
    ModelLoadError,
    PredictionError,
    ProblemDetail,
    ValidationError,
    _generic_exception_handler,
    register_exception_handlers,
)


@pytest.fixture
def app_with_handlers():
    app = FastAPI()
    register_exception_handlers(app)

    @app.get("/raise/{name}")
    def raise_exception(name: str):
        exc_map = {
            "validation": ValidationError("bad input", errors=[{"field": "country_code", "msg": "invalid"}]),
            "prediction": PredictionError("model failed", instance="/predict"),
            "model_load": ModelLoadError("model not found"),
            "configuration": ConfigurationError("missing env var"),
            "dataset": DatasetError("file not found"),
        }
        raise exc_map.get(name, AppException("unknown"))

    return app


def test_problem_detail_serialization():
    pd = ProblemDetail(
        type="about:blank",
        title="Validation Failed",
        status=422,
        detail="bad input",
        instance="/predict",
        errors=[{"field": "x", "msg": "required"}],
    )
    data = pd.model_dump(exclude_none=True)
    assert data["status"] == 422
    assert data["title"] == "Validation Failed"


def test_validation_error_response(app_with_handlers):
    with TestClient(app_with_handlers) as client:
        resp = client.get("/raise/validation")
    assert resp.status_code == 422
    body = resp.json()
    assert body["title"] == "Validation Failed"
    assert body["status"] == 422
    assert len(body["errors"]) == 1


def test_prediction_error_response(app_with_handlers):
    with TestClient(app_with_handlers) as client:
        resp = client.get("/raise/prediction")
    assert resp.status_code == 500
    assert resp.json()["title"] == "Prediction Failed"


def test_model_load_error_response(app_with_handlers):
    with TestClient(app_with_handlers) as client:
        resp = client.get("/raise/model_load")
    assert resp.status_code == 503
    assert resp.json()["title"] == "Model Not Available"


def test_configuration_error_response(app_with_handlers):
    with TestClient(app_with_handlers) as client:
        resp = client.get("/raise/configuration")
    assert resp.status_code == 500
    assert resp.json()["title"] == "Configuration Error"


def test_dataset_error_response(app_with_handlers):
    with TestClient(app_with_handlers) as client:
        resp = client.get("/raise/dataset")
    assert resp.status_code == 500
    assert resp.json()["title"] == "Dataset Error"


def test_generic_exception_handler_direct():
    from fastapi import Request
    request = Request({"type": "http", "method": "GET", "path": "/crash", "headers": [], "scheme": "http", "server": ("test", 80)})
    resp = _generic_exception_handler(request, RuntimeError("unexpected"))
    assert resp.status_code == 500
    body = resp.body.decode()
    assert "Internal Server Error" in body


def test_to_problem_detail():
    exc = ValidationError("oops", errors=[{"field": "x", "msg": "bad"}], instance="/test")
    pd = exc.to_problem_detail()
    assert pd.status == 422
    assert pd.detail == "oops"
    assert pd.errors == [{"field": "x", "msg": "bad"}]
    assert pd.instance == "/test"
