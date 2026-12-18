# India Air Quality Analysis

**Business question:** Which Indian cities and seasons should be prioritised for air-quality intervention?

An analytical project using the CPCB-derived *Air Quality Data in India (2015–2020)* city-day dataset. The workflow focuses on data quality, exploratory analysis, seasonal comparison and a transparent prioritisation score. It does **not** train machine-learning models.

## Dataset

Download `city_day.csv` from [Kaggle – Air Quality Data in India](https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india). Place it at `data/raw/city_day.csv`.

The raw dataset is intentionally excluded from this repository. Do not commit private or licensed data files.

## Questions explored

- What are the data coverage, missingness and duplicate patterns?
- Which cities record the highest average AQI?
- How do AQI levels vary by city and month/season?
- How did the 2020 lockdown-period AQI compare with the same calendar window in 2015–2019?
- Which pollutants are most associated with AQI?
- Which city-season combinations should receive attention first?

## Method

1. Parse dates and audit missing values, duplicates and invalid AQI values.
2. Keep missing pollutant values missing; do not silently impute them.
3. Summarise AQI by city, month and season.
4. Define a high-pollution day as AQI > 200 (Poor or worse under the dataset's AQI bands).
5. Calculate a transparent priority score:

   `priority_score = percentage_of_valid_days_with_AQI_above_200 × mean_AQI`

6. Compare the lockdown window with matching calendar dates in prior years. This is observational and does not establish that lockdown caused any change.

## Previously calculated headline findings

The initial analysis of the supplied file reported:
- 29,531 rows, 16 columns and 26 cities, covering 2015-01-01 to 2020-07-01.
- Xylene had 61.32% missing values; exact duplicate rows were not found.
- Ahmedabad had the highest city-level mean AQI (452.12 across 1,334 valid days).
- Ahmedabad post-monsoon was the highest-priority city-season segment (mean AQI 597.55; 94.27% of valid days above 200).
- PM10 had the strongest reported Pearson correlation with AQI (r = 0.803).
- For 20 cities with comparable data, the reported mean AQI difference for the 2020 lockdown window versus the same calendar dates in 2015–2019 was -53.17 points (paired t-test p = 0.0022).

These are descriptive results from the earlier analysis run; reproduce them locally with the supplied dataset and review coverage/definitions before using them in external reporting. The lockdown comparison is not causal evidence.

## Project structure

```
.
├── data/
│   └── raw/                 # Add city_day.csv locally (not committed)
├── notebooks/
│   └── analysis_walkthrough.md
├── outputs/
│   ├── figures/             # Generated charts
│   └── tables/              # Generated CSV summaries
├── src/
│   └── air_quality_analysis.py
├── tests/
│   └── test_analysis.py
├── .gitignore
└── requirements.txt
```

## Run

Python 3.10+ recommended.

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python src/air_quality_analysis.py --input data/raw/city_day.csv --output outputs
pytest -q
```

## Limitations

- City coverage and monitoring completeness vary over time.
- AQI is an index; pollutant correlations are not causal explanations.
- The lockdown comparison is affected by weather, seasonality, monitoring coverage and other confounders.
- The priority score is a screening aid, not a regulatory risk assessment.
- AQI > 200 is the project's explicit prioritisation threshold; alternative thresholds can change rankings.

## Author

Pranav Khaire · [GitHub](https://github.com/pranavkhaire123-git)
