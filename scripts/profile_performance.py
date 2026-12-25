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

"""Phase 6: Performance Profiling.

Benchmarks inference latency, SHAP explanation time, model load time,
and memory usage. Outputs a report to reports/performance.md.

Usage:
    python scripts/profile_performance.py
"""

from __future__ import annotations

import time
from pathlib import Path

import numpy as np
import pandas as pd

import sys
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from src.config import init_config
from src.constants import BEST_MODEL_NAME
from src.logging_config import get_logger
from src.models.inference_pipeline import InferencePipeline
from src.paths import REPORTS_DIR
from src.utils.io import load_joblib
from src.paths import ARTIFACTS_DIR, MODELS_DIR

logger = get_logger(__name__)

WARMUP_RUNS = 5
BENCHMARK_RUNS = 200
SHAP_RUNS = 20

_TEST_RECORD = {
    "funding_total_usd": 5000000.0,
    "funding_rounds": 3,
    "country_code": "USA",
    "category_list": "software|saas",
    "state_code": "CA",
    "region": "San Francisco Bay Area",
    "founded_at": "2012-01-01",
    "first_funding_at": "2013-06-01",
    "last_funding_at": "2020-01-01",
}


def _percentile(data: list[float], p: float) -> float:
    return float(np.percentile(data, p))


def main():
    init_config()
    logger.info("=" * 60)
    logger.info("PHASE 6: PERFORMANCE PROFILING")
    logger.info("=" * 60)

    results: dict[str, float | str] = {}

    # --- 1. Model Load Time ---
    logger.info("\n--- 1. Model Load Time ---")
    for _ in range(3):
        t0 = time.perf_counter()
        pipe = InferencePipeline(model_name=BEST_MODEL_NAME)
        t = time.perf_counter() - t0
        logger.info("  Load time: %.3f s", t)
    # Timed run
    t0 = time.perf_counter()
    pipe = InferencePipeline(model_name=BEST_MODEL_NAME)
    load_time = time.perf_counter() - t0
    results["model_load_time_s"] = round(load_time, 3)
    logger.info("  Final load time: %.3f s", load_time)

    # --- 2. Warmup ---
    logger.info("\n--- 2. Warmup (%d runs) ---", WARMUP_RUNS)
    for i in range(WARMUP_RUNS):
        pipe.predict_proba(_TEST_RECORD)
    logger.info("  Warmup complete.")

    # --- 3. Inference Latency ---
    logger.info("\n--- 3. Inference Latency (%d runs) ---", BENCHMARK_RUNS)
    latencies: list[float] = []
    for i in range(BENCHMARK_RUNS):
        t0 = time.perf_counter()
        pipe.predict_proba(_TEST_RECORD)
        latencies.append((time.perf_counter() - t0) * 1000)  # ms
    results["inference_avg_ms"] = round(float(np.mean(latencies)), 2)
    results["inference_p50_ms"] = round(_percentile(latencies, 50), 2)
    results["inference_p95_ms"] = round(_percentile(latencies, 95), 2)
    results["inference_p99_ms"] = round(_percentile(latencies, 99), 2)
    results["inference_max_ms"] = round(float(np.max(latencies)), 2)
    results["inference_min_ms"] = round(float(np.min(latencies)), 2)
    logger.info("  Avg: %.2f ms | P50: %.2f | P95: %.2f | P99: %.2f | Max: %.2f | Min: %.2f",
                results["inference_avg_ms"], results["inference_p50_ms"],
                results["inference_p95_ms"], results["inference_p99_ms"],
                results["inference_max_ms"], results["inference_min_ms"])

    # --- 4. SHAP Explanation Latency ---
    logger.info("\n--- 4. SHAP Explanation Latency (%d runs) ---", SHAP_RUNS)
    shap_latencies: list[float] = []
    for i in range(SHAP_RUNS):
        t0 = time.perf_counter()
        pipe.explain(_TEST_RECORD)
        shap_latencies.append((time.perf_counter() - t0) * 1000)
    results["shap_avg_ms"] = round(float(np.mean(shap_latencies)), 2)
    results["shap_p50_ms"] = round(_percentile(shap_latencies, 50), 2)
    results["shap_p95_ms"] = round(_percentile(shap_latencies, 95), 2)
    results["shap_max_ms"] = round(float(np.max(shap_latencies)), 2)
    logger.info("  Avg: %.2f ms | P50: %.2f | P95: %.2f | Max: %.2f",
                results["shap_avg_ms"], results["shap_p50_ms"],
                results["shap_p95_ms"], results["shap_max_ms"])

    # --- 5. Memory Usage (approximate) ---
    logger.info("\n--- 5. Memory (artifact sizes) ---")
    artifact_dir = ARTIFACTS_DIR
    total_bytes = 0
    artifact_sizes: list[tuple[str, int]] = []
    for f in sorted(artifact_dir.iterdir()):
        if f.is_file():
            sz = f.stat().st_size
            artifact_sizes.append((f.name, sz))
            total_bytes += sz
    model_path = MODELS_DIR / BEST_MODEL_NAME / "model.joblib"
    if model_path.exists():
        sz = model_path.stat().st_size
        artifact_sizes.append((f"models/{BEST_MODEL_NAME}/model.joblib", sz))
        total_bytes += sz
    for name, sz in artifact_sizes:
        logger.info("  %s: %.1f MB", name, sz / 1024 / 1024)
    results["total_artifact_size_mb"] = round(total_bytes / 1024 / 1024, 2)
    logger.info("  Total artifact size: %.2f MB", results["total_artifact_size_mb"])

    # --- Report ---
    logger.info("\n--- Generating Report ---")
    lines = [
        "# Performance Profile Report",
        "",
        f"**Date:** {pd.Timestamp.now().strftime('%Y-%m-%d %H:%M:%S')}",
        f"**Model:** {BEST_MODEL_NAME}",
        "",
        "---",
        "",
        "## Results",
        "",
        "| Metric | Value | Target | Status |",
        "|--------|-------|--------|--------|",
    ]

    checks = [
        ("Model Load Time (s)", results["model_load_time_s"], 2.0, "lower"),
        ("Avg Inference Latency (ms)", results["inference_avg_ms"], 50.0, "lower"),
        ("P50 Inference Latency (ms)", results["inference_p50_ms"], 50.0, "lower"),
        ("P95 Inference Latency (ms)", results["inference_p95_ms"], 200.0, "lower"),
        ("P99 Inference Latency (ms)", results["inference_p99_ms"], 200.0, "lower"),
        ("Max Inference Latency (ms)", results["inference_max_ms"], 200.0, "lower"),
        ("Avg SHAP Latency (ms)", results["shap_avg_ms"], 200.0, "lower"),
        ("P95 SHAP Latency (ms)", results["shap_p95_ms"], 200.0, "lower"),
        ("Total Artifact Size (MB)", results["total_artifact_size_mb"], 500.0, "lower"),
    ]

    statuses = {}
    for label, value, target, direction in checks:
        if direction == "lower":
            passed = value <= target
        else:
            passed = value >= target
        statuses[label] = passed
        icon = ":white_check_mark:" if passed else ":x:"
        lines.append(f"| {label} | {value} | {target} | {icon} |")

    passed_count = sum(1 for v in statuses.values() if v)
    total_count = len(checks)

    lines.extend([
        "",
        "---",
        "",
        "## Conclusion",
        "",
        f"**{passed_count}/{total_count} performance targets met.**",
        "",
        "### Non-functional requirements",
        "",
        "- **Average inference:** < 50 ms "
        + (":white_check_mark:" if results["inference_avg_ms"] <= 50 else ":x:"),
        "- **Maximum inference:** < 200 ms "
        + (":white_check_mark:" if results["inference_max_ms"] <= 200 else ":x:"),
        "- **SHAP explanation:** < 200 ms avg "
        + (":white_check_mark:" if results["shap_avg_ms"] <= 200 else ":x:"),
        "- **Model load:** < 2 s "
        + (":white_check_mark:" if results["model_load_time_s"] <= 2 else ":x:"),
        "- **Memory usage:** < 500 MB "
        + (":white_check_mark:" if results["total_artifact_size_mb"] <= 500 else ":x:"),
        "",
    ])

    report_path = REPORTS_DIR / "performance.md"
    report_path.parent.mkdir(parents=True, exist_ok=True)
    report_path.write_text("\n".join(lines), encoding="utf-8")
    logger.info("Performance report written to %s", report_path)

    sys.exit(0 if all(statuses.values()) else 1)


if __name__ == "__main__":
    main()
