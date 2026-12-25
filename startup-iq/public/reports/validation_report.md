# Data Validation Report

- **Rows inspected:** 66,368
- **Summary:** {'total': 14, 'errors': 2, 'warnings': 12, 'info': 0}

| Check | Column | Count | Severity | Detail |
| --- | --- | --- | --- | --- |
| missing | name | 1 | warning | 0.0% missing |
| missing | homepage_url | 5058 | warning | 7.6% missing |
| missing | category_list | 3148 | warning | 4.7% missing |
| missing | country_code | 6958 | warning | 10.5% missing |
| missing | state_code | 8547 | warning | 12.9% missing |
| missing | region | 8030 | warning | 12.1% missing |
| missing | city | 8028 | warning | 12.1% missing |
| missing | founded_at | 15221 | warning | 22.9% missing |
| missing | first_funding_at | 24 | warning | 0.0% missing |
| impossible_date | founded_at | 3 | error | 3 dates beyond current year 2026 |
| impossible_date | founded_at | 105 | warning | 105 dates before 1900 |
| impossible_date | last_funding_at | 2 | error | 2 dates beyond current year 2026 |
| outlier | funding_total_usd | 4869 | warning | 4869 IQR(k=3.0) outliers outside [-28657506, 38993130] |
| outlier | funding_rounds | 1730 | warning | 1730 IQR(k=3.0) outliers outside [-2, 5] |