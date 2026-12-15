"""Illustrative historical indicator series built from current country data."""

import pandas as pd

from utils.geohealth_index import calculate_geohealth_index


INDICATORS = {
    "Life Expectancy": {"column": "life_expectancy", "unit": "years"},
    "Air Quality": {"column": "air_quality", "unit": "µg/m³ PM2.5"},
    "Water Access": {"column": "water_access", "unit": "%"},
    "Malaria Burden": {"column": "malaria_prevalence", "unit": "%"},
    "Diabetes Burden": {"column": "diabetes_prevalence", "unit": "%"},
    "GeoHealth Index": {"column": "geohealth_index", "unit": "out of 100"},
}

HISTORICAL_START_YEAR = 2000
HISTORICAL_END_YEAR = 2024


def build_illustrative_historical_data(
    country_data: pd.DataFrame,
    start_year: int = HISTORICAL_START_YEAR,
    end_year: int = HISTORICAL_END_YEAR,
) -> pd.DataFrame:
    """Create a replaceable historical-series stand-in anchored to current data.

    The generated values illustrate plausible long-term movement; they are not
    observed historical estimates. Replace this function with normalized WHO
    and World Bank time-series data when those sources are integrated.
    """
    if start_year > end_year:
        raise ValueError("start_year must be less than or equal to end_year.")

    rows = []
    year_span = end_year - start_year
    for country in country_data.to_dict(orient="records"):
        for year in range(start_year, end_year + 1):
            progress = (year - start_year) / year_span if year_span else 1.0
            indicators = {
                "life_expectancy": country["life_expectancy"] - 8 * (1 - progress),
                "air_quality": country["air_quality"] * (1 + 0.25 * (1 - progress)),
                "water_access": country["water_access"]
                - min(20, country["water_access"] * 0.3) * (1 - progress),
                "malaria_prevalence": min(
                    100, country["malaria_prevalence"] * (1 + 0.6 * (1 - progress))
                ),
                "diabetes_prevalence": country["diabetes_prevalence"]
                * (1 - 0.3 * (1 - progress)),
            }
            rows.append(
                {
                    "country": country["country"],
                    "year": year,
                    **indicators,
                    "geohealth_index": calculate_geohealth_index(indicators),
                }
            )

    return pd.DataFrame(rows)


def calculate_trend_summary(series: pd.DataFrame, indicator: str) -> dict[str, float | int | None]:
    """Summarize an indicator series ordered by year."""
    column = INDICATORS[indicator]["column"]
    ordered = series.sort_values("year")
    values = ordered[column]
    start_value = float(values.iloc[0])
    end_value = float(values.iloc[-1])
    percent_change = (
        (end_value - start_value) / start_value * 100
        if start_value != 0
        else None
    )
    return {
        "start_year": int(ordered["year"].iloc[0]),
        "end_year": int(ordered["year"].iloc[-1]),
        "start_value": start_value,
        "end_value": end_value,
        "absolute_change": end_value - start_value,
        "percent_change": percent_change,
        "minimum": float(values.min()),
        "maximum": float(values.max()),
        "average": float(values.mean()),
    }


def build_trend_interpretation(indicator: str, summary: dict) -> str:
    """Create a short plain-language summary of the selected period."""
    percent_change = summary["percent_change"]
    if percent_change is None:
        return (
            f"{indicator} changed from 0 to {summary['end_value']:.1f} during "
            f"the selected period; percentage change is undefined because the "
            f"starting value is zero."
        )
    if percent_change > 0:
        movement = f"increased by {percent_change:.1f}%"
    elif percent_change < 0:
        movement = f"decreased by {abs(percent_change):.1f}%"
    else:
        movement = "remained stable"
    return (
        f"{indicator} {movement} during the selected period "
        f"({summary['start_year']}–{summary['end_year']})."
    )
