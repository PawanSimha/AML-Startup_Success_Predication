# Exploratory Data Analysis Report

- **Rows:** 66,368
- **Columns:** 15

## Target Distribution (`status`)

- operating: 53,034 (79.9%)
- closed: 6,238 (9.4%)
- acquired: 5,549 (8.4%)
- ipo: 1,547 (2.3%)

## Generated Figures

![missing_values](figures/missing_values.png)
![correlation_matrix](figures/correlation_matrix.png)
![target_distribution](figures/target_distribution.png)
![funding_distribution](figures/funding_distribution.png)
![funding_distribution_log](figures/funding_distribution_log.png)
![funding_rounds_distribution](figures/funding_rounds_distribution.png)
![industry_distribution](figures/industry_distribution.png)
![country_distribution](figures/country_distribution.png)
![state_distribution](figures/state_distribution.png)
![scatter_funding_vs_rounds](figures/scatter_funding_vs_rounds.png)
![box_funding](figures/box_funding.png)
![box_funding_rounds](figures/box_funding_rounds.png)

## Notes

- Funding is highly right-skewed; log-scale visualisation used.
- `funding_total_usd` stored as text with '-' for missing.
- Dates contain impossible future years; handled in cleaning.