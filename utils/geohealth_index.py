"""Vins GeoHealth Index scoring.

The index is a preliminary, equally weighted composite of five indicators:
air quality (annual mean PM2.5, µg/m³), water access (%),
life expectancy (years), malaria prevalence (%), and diabetes prevalence (%).
Higher scores always indicate more favorable conditions.

Each indicator is linearly normalized to 0–100 and clipped at its stated
anchors. Air quality and disease burdens are inverted; water access is already
a percentage; life expectancy is mapped between 50 and 85 years. The five
component scores each contribute 20% to the final score.
Ratings are Excellent (80–100), Good (60–<80), Moderate (40–<60),
Poor (20–<40), and Critical (0–<20).

These anchors and equal weights are transparent starting assumptions, not a
validated public-health model. They should be revisited alongside dataset
definitions, reference populations, uncertainty, and expert review when real
datasets are integrated. In particular, prevalence measures are only comparable
when their populations, time periods, and case definitions align.
"""

from collections.abc import Mapping
from math import isfinite


INDICATOR_KEYS = (
    "air_quality",
    "water_access",
    "life_expectancy",
    "malaria_prevalence",
    "diabetes_prevalence",
)

WEIGHTS = {indicator: 0.2 for indicator in INDICATOR_KEYS}


def _validated_value(indicators: Mapping[str, object], key: str) -> float:
    if key not in indicators:
        raise ValueError(f"Missing required GeoHealth Index indicator: {key}.")
    try:
        value = float(indicators[key])
    except (TypeError, ValueError) as error:
        raise ValueError(f"{key} must be a finite number.") from error
    if not isfinite(value):
        raise ValueError(f"{key} must be a finite number.")
    return value


def _bounded_score(value: float, lower: float, upper: float) -> float:
    return max(0.0, min(100.0, (value - lower) / (upper - lower) * 100.0))


def calculate_geohealth_index(indicators: Mapping[str, object]) -> float:
    """Return a 0–100 composite score from normalized country indicators.

    Required keys and units are ``air_quality`` (PM2.5 µg/m³),
    ``water_access`` (%), ``life_expectancy`` (years),
    ``malaria_prevalence`` (%), and ``diabetes_prevalence`` (%).
    """
    values = {
        key: _validated_value(indicators, key)
        for key in INDICATOR_KEYS
    }

    if values["air_quality"] < 0:
        raise ValueError("air_quality must not be negative.")
    if values["life_expectancy"] <= 0:
        raise ValueError("life_expectancy must be greater than zero.")
    for key in ("water_access", "malaria_prevalence", "diabetes_prevalence"):
        if not 0 <= values[key] <= 100:
            raise ValueError(f"{key} must be between 0 and 100.")

    component_scores = {
        "air_quality": 100.0 - _bounded_score(values["air_quality"], 0.0, 50.0),
        "water_access": values["water_access"],
        "life_expectancy": _bounded_score(
            values["life_expectancy"], 50.0, 85.0
        ),
        "malaria_prevalence": 100.0
        - _bounded_score(values["malaria_prevalence"], 0.0, 20.0),
        "diabetes_prevalence": 100.0
        - _bounded_score(values["diabetes_prevalence"], 0.0, 20.0),
    }
    return sum(
        component_scores[key] * WEIGHTS[key] for key in INDICATOR_KEYS
    )


def get_geohealth_rating(score: float) -> str:
    """Return the index category for a score between 0 and 100."""
    try:
        value = float(score)
    except (TypeError, ValueError) as error:
        raise ValueError("score must be a finite number between 0 and 100.") from error
    if not isfinite(value) or not 0 <= value <= 100:
        raise ValueError("score must be a finite number between 0 and 100.")

    if value >= 80:
        return "Excellent"
    if value >= 60:
        return "Good"
    if value >= 40:
        return "Moderate"
    if value >= 20:
        return "Poor"
    return "Critical"