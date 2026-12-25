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

"""Quick smoke test for the FastAPI app."""
import json
import subprocess
import sys
import time
import urllib.request
import urllib.error

HOST = "127.0.0.1"
PORT = 18923
BASE = f"http://{HOST}:{PORT}"


def main():
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "src.api.app:app",
         "--host", HOST, "--port", str(PORT)],
        stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    time.sleep(4)

    try:
        # Test health
        req = urllib.request.Request(f"{BASE}/health")
        resp = urllib.request.urlopen(req)
        data = json.loads(resp.read())
        assert resp.status == 200, f"Expected 200, got {resp.status}"
        assert data["status"] == "ok"
        print(f"PASS: /health -> status={data['status']}, version={data['version']}")

        # Test predict
        payload = {
            "funding_total_usd": 5000000.0,
            "funding_rounds": 3,
            "country_code": "USA",
            "category_list": "software|saas",
            "founded_at": "2012-01-01",
            "first_funding_at": "2013-06-01",
            "last_funding_at": "2020-01-01",
        }
        req = urllib.request.Request(
            f"{BASE}/predict",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
        )
        resp = urllib.request.urlopen(req)
        data = json.loads(resp.read())
        assert resp.status == 200
        print(f"PASS: /predict -> health={data['startup_health_score']}, "
              f"outcome={data['predicted_outcome']}")
        assert "startup_health_score" in data
        assert "predicted_outcome" in data
        assert "industry_benchmark" in data
        assert "recommendations" in data
        assert "top_positive_factors" in data
        assert "top_risk_factors" in data
        assert data["model_name"] == "best_model"
        print(f"PASS: All response fields present ({len(data)} keys)")

        # Test explain
        req = urllib.request.Request(
            f"{BASE}/explain",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
        )
        resp = urllib.request.urlopen(req)
        data = json.loads(resp.read())
        assert resp.status == 200
        assert "shap_values" in data
        assert "intelligence" in data
        print(f"PASS: /explain -> shap_values has {len(data['shap_values'])} features")

        # Test validation error (invalid country)
        bad_payload = dict(payload, country_code="XYZ")
        req = urllib.request.Request(
            f"{BASE}/predict",
            data=json.dumps(bad_payload).encode(),
            headers={"Content-Type": "application/json"},
        )
        try:
            urllib.request.urlopen(req)
            print("FAIL: Expected 422 for invalid country")
            sys.exit(1)
        except urllib.error.HTTPError as e:
            assert e.code == 422
            print(f"PASS: Invalid country -> 422 as expected")

        print("\n=== ALL SMOKE TESTS PASSED ===")
    finally:
        proc.terminate()
        proc.wait()


if __name__ == "__main__":
    main()
