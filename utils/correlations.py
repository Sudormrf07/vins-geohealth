"""Reusable helpers for pairwise indicator correlation analysis."""

from dataclasses import dataclass
import math

import pandas as pd


INDICATOR_LABELS = {
    "population": "Population",
    "life_expectancy": "Life Expectancy (years)",
    "health_expenditure": "Health Expenditure (% of GDP)",
    "air_quality": "Air Quality (PM2.5 µg/m³)",
    "water_access": "Water Access (%)",
    "forest_cover": "Forest Cover (% of land area)",
    "malaria_prevalence": "Malaria Burden (%)",
    "diabetes_prevalence": "Diabetes Burden (%)",
}

CORRELATION_STRENGTH_THRESHOLDS = (
    (0.2, "Very Weak"),
    (0.4, "Weak"),
    (0.6, "Moderate"),
    (0.8, "Strong"),
    (1.0, "Very Strong"),
)


@dataclass(frozen=True)
class CorrelationResult:
    """Pearson correlation statistics and the complete paired observations."""

    coefficient: float
    strength: str
    relationship: str
    observations: int
    omitted_rows: int
    paired_data: pd.DataFrame


def get_numeric_indicators(data: pd.DataFrame) -> list[str]:
    """Return selectable numeric columns, excluding the country identifier."""
    if not isinstance(data, pd.DataFrame):
        raise ValueError("Country data must be a pandas DataFrame.")
    return [
        column
        for column in data.columns
        if column != "country" and pd.api.types.is_numeric_dtype(data[column])
    ]


def format_indicator_label(indicator: str) -> str:
    """Return a display label, with a readable fallback for new data sources."""
    if indicator in INDICATOR_LABELS:
        return INDICATOR_LABELS[indicator]
    return indicator.replace("_", " ").strip().title()


def _correlation_strength(coefficient: float) -> str:
    magnitude = abs(coefficient)
    for threshold, category in CORRELATION_STRENGTH_THRESHOLDS:
        if magnitude < threshold:
            return category
    return "Very Strong"


def calculate_pearson_correlation(
    data: pd.DataFrame, x_indicator: str, y_indicator: str
) -> CorrelationResult:
    """Calculate Pearson's r over complete, finite pairs of selected indicators.

    Rows with missing or non-finite values in either selected indicator are
    excluded. At least two complete observations and variation in both columns
    are required for Pearson's coefficient to be defined.
    """
    if not isinstance(data, pd.DataFrame):
        raise ValueError("Country data must be a pandas DataFrame.")
    if not isinstance(x_indicator, str) or not isinstance(y_indicator, str):
        raise ValueError("Choose two valid numeric indicators.")
    if x_indicator == y_indicator:
        raise ValueError("Choose two different indicators.")

    missing_columns = [
        indicator
        for indicator in (x_indicator, y_indicator)
        if indicator not in data.columns
    ]
    if missing_columns:
        raise ValueError(
            "Selected indicator is not available: " + ", ".join(missing_columns)
        )

    values = {}
    for indicator in (x_indicator, y_indicator):
        converted = pd.to_numeric(data[indicator], errors="coerce")
        if (
            not pd.api.types.is_numeric_dtype(data[indicator])
            and converted.notna().sum() == 0
        ):
            raise ValueError(f"{indicator} does not contain numeric data.")
        values[indicator] = converted

    x_values = values[x_indicator]
    y_values = values[y_indicator]
    finite_pairs = (
        x_values.map(
            lambda value: pd.notna(value) and math.isfinite(value)
        )
        & y_values.map(
            lambda value: pd.notna(value) and math.isfinite(value)
        )
    )
    paired_data = pd.DataFrame(
        {
            x_indicator: x_values.loc[finite_pairs],
            y_indicator: y_values.loc[finite_pairs],
        }
    )
    if "country" in data.columns:
        paired_data.insert(0, "country", data.loc[finite_pairs, "country"])
    paired_data = paired_data.reset_index(drop=True)

    if len(paired_data) < 2:
        raise ValueError(
            "At least two countries with complete values for both indicators "
            "are required."
        )

    coefficient = paired_data[x_indicator].corr(
        paired_data[y_indicator], method="pearson"
    )
    if pd.isna(coefficient):
        raise ValueError(
            "Pearson correlation is undefined when either selected indicator "
            "has no variation."
        )

    coefficient = float(coefficient)
    relationship = (
        "Positive"
        if coefficient > 0
        else "Negative"
        if coefficient < 0
        else "No linear relationship"
    )
    return CorrelationResult(
        coefficient=coefficient,
        strength=_correlation_strength(coefficient),
        relationship=relationship,
        observations=len(paired_data),
        omitted_rows=len(data) - len(paired_data),
        paired_data=paired_data,
    )


def build_correlation_interpretation(
    x_indicator: str, y_indicator: str, result: CorrelationResult, is_sample_data: bool
) -> str:
    """Create a concise, non-causal interpretation of the current dataset."""
    data_description = "current sample dataset" if is_sample_data else "current dataset"
    x_label = format_indicator_label(x_indicator).split(" (", maxsplit=1)[0].lower()
    y_label = format_indicator_label(y_indicator).split(" (", maxsplit=1)[0].lower()

    if result.relationship == "Positive":
        association = (
            f"Countries with higher {x_label} tend to have higher {y_label}"
        )
    elif result.relationship == "Negative":
        association = (
            f"Countries with higher {x_label} tend to have lower {y_label}"
        )
    else:
        association = (
            f"No linear relationship between {x_label} and {y_label} is apparent"
        )

    if result.relationship == "No linear relationship":
        return (
            f"{association} in the {data_description}. "
            "Correlation describes association, not causation."
        )
    return (
        f"{association} in the {data_description} "
        f"({result.strength.lower()} {result.relationship.lower()} association). "
        "Correlation describes association, not causation."
    )
