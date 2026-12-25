# Feature Selection Report

## Recommended Features (majority vote, >=2 methods)

`category_list`, `funding_total_usd`, `country_code`, `state_code`, `region`, `funding_rounds`, `company_age_years`, `time_to_first_funding_days`, `funding_duration_days`, `funding_duration_years`, `avg_funding_per_round`, `funding_frequency`, `funding_total_log`, `funding_rounds_log`

## Correlation with Target

- funding_total_log: 0.4114
- funding_total_usd: 0.3319
- funding_rounds_log: 0.3257
- funding_rounds: 0.3141
- funding_duration_days: 0.2821
- funding_duration_years: 0.2821
- company_age_years: 0.2201
- avg_funding_per_round: 0.2115
- time_to_first_funding_days: 0.1688
- country_code: 0.1654
- category_list: -0.0892
- state_code: -0.0217
- funding_frequency: 0.0057
- region: 0.0048

## Mutual Information (top)

- funding_total_usd: 0.1124
- funding_total_log: 0.1061
- avg_funding_per_round: 0.0996
- company_age_years: 0.0844
- category_list: 0.0817
- country_code: 0.0709
- region: 0.0697
- funding_frequency: 0.0686
- funding_duration_years: 0.0685
- funding_duration_days: 0.0684
- funding_rounds_log: 0.0597
- state_code: 0.0579
- funding_rounds: 0.0515
- time_to_first_funding_days: 0.0436

## Tree-based Importance (top)

- category_list: 0.1376
- funding_total_usd: 0.1142
- funding_total_log: 0.1126
- company_age_years: 0.1115
- time_to_first_funding_days: 0.0952
- avg_funding_per_round: 0.0859
- region: 0.0771
- state_code: 0.0633
- country_code: 0.0482
- funding_duration_days: 0.0476
- funding_duration_years: 0.0422
- funding_frequency: 0.0306
- funding_rounds: 0.0176
- funding_rounds_log: 0.0162

## Variance Threshold

- Dropped: none
- RFE selected: ['category_list', 'funding_total_usd', 'country_code', 'state_code', 'region', 'funding_rounds', 'company_age_years', 'time_to_first_funding_days', 'funding_duration_days', 'funding_duration_years', 'avg_funding_per_round', 'funding_frequency', 'funding_total_log', 'funding_rounds_log']