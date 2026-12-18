"""Reproducible analysis for India's city-day air-quality dataset."""
from __future__ import annotations

import argparse
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
from scipy import stats

DATE = "Date"
CITY = "City"
AQI = "AQI"
POLLUTANTS = ["PM2.5", "PM10", "NO", "NO2", "NOx", "NH3", "CO", "SO2", "O3", "Benzene", "Toluene", "Xylene"]
SEASON_MONTHS = {
    "Winter": [12, 1, 2],
    "Pre-monsoon": [3, 4, 5],
    "Monsoon": [6, 7, 8, 9],
    "Post-monsoon": [10, 11],
}


def load_data(path: str | Path) -> pd.DataFrame:
    df = pd.read_csv(path)
    required = {DATE, CITY, AQI}
    missing = required - set(df.columns)
    if missing:
        raise ValueError(f"Missing required columns: {sorted(missing)}")
    df[DATE] = pd.to_datetime(df[DATE], errors="coerce")
    df[AQI] = pd.to_numeric(df[AQI], errors="coerce")
    for col in POLLUTANTS:
        if col in df:
            df[col] = pd.to_numeric(df[col], errors="coerce")
    return df


def add_season(df: pd.DataFrame) -> pd.DataFrame:
    out = df.copy()
    month_to_season = {m: s for s, months in SEASON_MONTHS.items() for m in months}
    out["Season"] = out[DATE].dt.month.map(month_to_season)
    return out


def quality_audit(df: pd.DataFrame) -> tuple[pd.DataFrame, pd.DataFrame]:
    missing = (df.isna().mean() * 100).rename("missing_pct").reset_index(names="column")
    by_city = (
        df.groupby(CITY, dropna=False)
        .agg(rows=(CITY, "size"), valid_aqi=(AQI, "count"))
        .reset_index()
    )
    by_city["missing_aqi_pct"] = (1 - by_city["valid_aqi"] / by_city["rows"]) * 100
    return missing, by_city


def build_summaries(df: pd.DataFrame) -> dict[str, pd.DataFrame]:
    valid = df.dropna(subset=[DATE, CITY, AQI]).copy()
    valid = add_season(valid)
    city = valid.groupby(CITY)[AQI].agg(["count", "mean", "median"]).reset_index()
    city = city.sort_values("mean", ascending=False)
    monthly = valid.assign(Month=valid[DATE].dt.month).groupby([CITY, "Month"])[AQI].mean().reset_index()
    city_season = valid.groupby([CITY, "Season"]).agg(
        valid_days=(AQI, "count"),
        mean_aqi=(AQI, "mean"),
        bad_days=(AQI, lambda s: int((s > 200).sum())),
    ).reset_index()
    city_season["bad_day_pct"] = city_season["bad_days"] / city_season["valid_days"] * 100
    city_season["priority_score"] = city_season["bad_day_pct"] * city_season["mean_aqi"]
    city_season = city_season.sort_values("priority_score", ascending=False)
    bad_pct = valid.assign(bad=valid[AQI] > 200).groupby(CITY)["bad"].mean().mul(100).rename("pct_days_aqi_gt_200").reset_index()
    corr_cols = [c for c in [AQI] + POLLUTANTS if c in valid.columns]
    corr = valid[corr_cols].corr(numeric_only=True)
    return {
        "city_aqi": city,
        "city_month_aqi": monthly,
        "city_season_priority": city_season,
        "city_bad_day_pct": bad_pct,
        "pollutant_aqi_correlation": corr.reset_index(names="pollutant"),
    }


def lockdown_comparison(df: pd.DataFrame) -> pd.DataFrame:
    """Compare Mar-Jun 2020 with the same month/day window in 2015-2019 by city."""
    x = df.dropna(subset=[DATE, CITY, AQI]).copy()
    x["year"] = x[DATE].dt.year
    x["month"] = x[DATE].dt.month
    x["day"] = x[DATE].dt.day
    lockdown = x[(x["year"] == 2020) & (x["month"].between(3, 6))]
    baseline = x[(x["year"].between(2015, 2019)) & (x["month"].between(3, 6))]
    base = baseline.groupby([CITY, "month", "day"])[AQI].mean().groupby(CITY).mean()
    current = lockdown.groupby([CITY, "month", "day"])[AQI].mean().groupby(CITY).mean()
    paired = pd.concat([current.rename("aqi_2020"), base.rename("aqi_2015_2019")], axis=1).dropna()
    paired["difference_2020_minus_baseline"] = paired["aqi_2020"] - paired["aqi_2015_2019"]
    paired = paired.reset_index()
    if len(paired) >= 2:
        test = stats.ttest_rel(paired["aqi_2020"], paired["aqi_2015_2019"])
        differences = paired["difference_2020_minus_baseline"]
        paired.attrs["paired_t_statistic"] = float(test.statistic)
        paired.attrs["p_value"] = float(test.pvalue)
        paired.attrs["mean_difference"] = float(differences.mean())
        paired.attrs["cohens_dz"] = float(differences.mean() / differences.std(ddof=1)) if differences.std(ddof=1) else np.nan
    return paired


def make_figures(summaries: dict[str, pd.DataFrame], out: Path) -> None:
    figdir = out / "figures"
    figdir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid")

    city = summaries["city_aqi"].head(15).sort_values("mean")
    plt.figure(figsize=(10, 7))
    sns.barplot(data=city, x="mean", y=CITY)
    plt.xlabel("Mean AQI")
    plt.ylabel("")
    plt.title("15 cities with highest mean AQI")
    plt.tight_layout()
    plt.savefig(figdir / "city_aqi_ranking.png", dpi=180)
    plt.close()

    pivot = summaries["city_month_aqi"].pivot(index=CITY, columns="Month", values=AQI)
    plt.figure(figsize=(12, 9))
    sns.heatmap(pivot, cmap="YlOrRd", linewidths=0.15)
    plt.title("Mean AQI by city and month")
    plt.tight_layout()
    plt.savefig(figdir / "city_month_heatmap.png", dpi=180)
    plt.close()

    corr = summaries["pollutant_aqi_correlation"].set_index("pollutant")
    plt.figure(figsize=(10, 8))
    sns.heatmap(corr, cmap="coolwarm", center=0, annot=True, fmt=".2f")
    plt.title("AQI and pollutant correlation matrix")
    plt.tight_layout()
    plt.savefig(figdir / "pollutant_correlation.png", dpi=180)
    plt.close()


def run(input_path: str | Path, output_path: str | Path) -> dict[str, pd.DataFrame]:
    out = Path(output_path)
    table_dir = out / "tables"
    table_dir.mkdir(parents=True, exist_ok=True)
    df = load_data(input_path)
    missing, city_quality = quality_audit(df)
    summaries = build_summaries(df)
    lockdown = lockdown_comparison(df)
    missing.to_csv(table_dir / "missingness.csv", index=False)
    city_quality.to_csv(table_dir / "city_data_quality.csv", index=False)
    for name, table in summaries.items():
        table.to_csv(table_dir / f"{name}.csv", index=False)
    lockdown.to_csv(table_dir / "lockdown_comparison.csv", index=False)
    make_figures(summaries, out)
    print(f"Rows: {len(df):,} | Cities: {df[CITY].nunique(dropna=True)}")
    print("Top city-season priorities:")
    print(summaries["city_season_priority"].head(5).to_string(index=False))
    if "p_value" in lockdown.attrs:
        print(f"Paired t-test p-value: {lockdown.attrs['p_value']:.6g}")
        print(f"Mean paired difference: {lockdown.attrs['mean_difference']:.2f} AQI points")
        print(f"Cohen's dz: {lockdown.attrs['cohens_dz']:.3f}")
    return summaries


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="data/raw/city_day.csv")
    parser.add_argument("--output", default="outputs")
    args = parser.parse_args()
    run(args.input, args.output)
