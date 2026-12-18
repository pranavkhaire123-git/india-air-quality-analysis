import pandas as pd
from src.air_quality_analysis import add_season, build_summaries, quality_audit


def sample_data():
    return pd.DataFrame({
        "Date": pd.to_datetime(["2019-01-01", "2019-10-01", "2019-06-01", "2019-01-02"]),
        "City": ["A", "A", "B", "A"],
        "AQI": [250, 180, 210, 100],
        "PM10": [80, 50, 70, 40],
    })


def test_season_assignment():
    out = add_season(sample_data())
    assert out["Season"].tolist() == ["Winter", "Post-monsoon", "Monsoon", "Winter"]


def test_city_season_priority_formula():
    summaries = build_summaries(sample_data())
    row = summaries["city_season_priority"].query("City == 'A' and Season == 'Winter'").iloc[0]
    assert row["mean_aqi"] == 175
    assert row["bad_day_pct"] == 50
    assert row["priority_score"] == 8750


def test_quality_audit_reports_missingness():
    df = sample_data()
    df.loc[0, "PM10"] = float("nan")
    missing, by_city = quality_audit(df)
    pm10_pct = missing.loc[missing["column"] == "PM10", "missing_pct"].iloc[0]
    assert pm10_pct == 25
    assert set(by_city["City"]) == {"A", "B"}
