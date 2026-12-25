# Dataset Profile Report

- **Rows:** 66,368
- **Columns:** 14
- **Duplicate rows:** 0
- **Memory usage:** 58.32 MB

## Column Overview

| Column | Dtype | Missing % | Unique | Constant | ID | Numeric | Categorical | Date | Bool |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| permalink | object | 0.0 | 66368 | False | True | False | False | False | False |
| name | object | 0.002 | 66103 | False | True | False | False | False | False |
| homepage_url | object | 7.621 | 61192 | False | True | False | False | False | False |
| category_list | object | 4.743 | 27297 | False | False | False | True | False | False |
| funding_total_usd | object | 0.0 | 18896 | False | False | False | True | False | False |
| status | object | 0.0 | 4 | False | False | False | False | False | False |
| country_code | object | 10.484 | 138 | False | False | False | True | False | False |
| state_code | object | 12.878 | 312 | False | False | False | True | False | False |
| region | object | 12.099 | 1093 | False | False | False | True | False | False |
| city | object | 12.096 | 5112 | False | False | False | True | False | False |
| funding_rounds | int64 | 0.0 | 19 | False | False | True | False | False | False |
| founded_at | object | 22.934 | 3979 | False | False | False | False | True | False |
| first_funding_at | object | 0.036 | 4818 | False | False | False | False | True | False |
| last_funding_at | object | 0.0 | 4518 | False | False | False | False | True | False |

## Target Candidates

### `status`
- operating: 53,034
- closed: 6,238
- acquired: 5,549
- ipo: 1,547

## Numeric Summary

| Column | Min | Max | Mean | Std | Median | Skew |
| --- | --- | --- | --- | --- | --- | --- |
| funding_rounds | 1 | 19 | 1.73 | 1.36 | 1 | 3.0452 |