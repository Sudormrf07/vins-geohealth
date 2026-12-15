import pandas as pd

from utils.geohealth_index import calculate_geohealth_index


RANKING_INDICATORS = {
    "GeoHealth Index": "geohealth_index",
    "Population": "population",
    "Life Expectancy": "life_expectancy",
    "Health Expenditure (% of GDP)": "health_expenditure",
    "Water Access": "water_access",
    "Forest Cover (% of land area)": "forest_cover",
    "Air Quality": "air_quality",
    "Malaria Burden": "malaria_prevalence",
    "Diabetes Burden": "diabetes_prevalence",
}

LOWER_IS_BETTER = {
    "air_quality",
    "malaria_prevalence",
    "diabetes_prevalence",
}


def build_ranking_data(country_data: pd.DataFrame, indicator: str) -> pd.DataFrame:
    """Return all countries sorted best-to-worst for the selected indicator."""
    if indicator not in RANKING_INDICATORS.values():
        raise ValueError(f"Unsupported ranking indicator: {indicator}.")

    ranking_data = country_data.copy()
    ranking_data["geohealth_index"] = [
        calculate_geohealth_index(country)
        for country in ranking_data.to_dict(orient="records")
    ]
    ranking_data["_country_sort"] = ranking_data["country"].str.casefold()
    ranking_data = ranking_data.sort_values(
        [indicator, "_country_sort"],
        ascending=[indicator in LOWER_IS_BETTER, True],
    ).drop(columns="_country_sort")
    ranking_data.insert(0, "rank", range(1, len(ranking_data) + 1))
    return ranking_data.reset_index(drop=True)
