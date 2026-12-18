# Analysis walkthrough

The executable analysis is maintained in `src/air_quality_analysis.py`.

1. Download `city_day.csv` from the Kaggle dataset linked in the root README.
2. Save it to `data/raw/city_day.csv`.
3. Run the pipeline from the repository root:

   ```bash
   python src/air_quality_analysis.py --input data/raw/city_day.csv --output outputs
   ```

4. Review the CSV outputs before interpreting any result:
   - `tables_missingness.csv`
   - `tables_city_quality.csv`
   - `city_aqi.csv`
   - `city_month_aqi.csv`
   - `city_season_priority.csv`
   - `city_bad_day_pct.csv`
   - `pollutant_aqi_correlation.csv`
   - `lockdown_comparison.csv`
5. Inspect generated figures under `outputs/figures/`.
6. Run unit tests with `pytest -q`.

The script intentionally does not fill pollutant gaps or infer causal effects from the 2020 comparison.
