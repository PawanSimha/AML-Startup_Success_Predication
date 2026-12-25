# Performance Profile Report

**Date:** 2026-07-10 11:33:40
**Model:** best_model

---

## Results

| Metric | Value | Target | Status |
|--------|-------|--------|--------|
| Model Load Time (s) | 0.015 | 2.0 | :white_check_mark: |
| Avg Inference Latency (ms) | 117.62 | 50.0 | :x: |
| P50 Inference Latency (ms) | 114.41 | 50.0 | :x: |
| P95 Inference Latency (ms) | 190.1 | 200.0 | :white_check_mark: |
| P99 Inference Latency (ms) | 211.93 | 200.0 | :x: |
| Max Inference Latency (ms) | 251.61 | 200.0 | :x: |
| Avg SHAP Latency (ms) | 228.83 | 200.0 | :x: |
| P95 SHAP Latency (ms) | 250.73 | 200.0 | :x: |
| Total Artifact Size (MB) | 0.97 | 500.0 | :white_check_mark: |

---

## Conclusion

**3/9 performance targets met.**

### Non-functional requirements

- **Average inference:** < 50 ms :x:
- **Maximum inference:** < 200 ms :x:
- **SHAP explanation:** < 200 ms avg :x:
- **Model load:** < 2 s :white_check_mark:
- **Memory usage:** < 500 MB :white_check_mark:
