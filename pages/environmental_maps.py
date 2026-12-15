"""Interactive environmental indicator maps using normalized country data."""

from math import isfinite
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


INDICATORS = (
    "Air Quality",
    "Water Access",
    "CO₂ Emissions",
    "Forest Cover",
    "Sanitation Access",
)
ENVIRONMENT_DATA_COLUMNS = ("indicator", "country", "iso_alpha", "value", "unit")
ENVIRONMENT_DATA_FILE = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "environment"
    / "environmental_indicators.csv"
)


def _prepare_environment_data(data: pd.DataFrame) -> pd.DataFrame:
    """Normalize source data and omit records that cannot be mapped or shown."""
    missing_columns = [
        column for column in ENVIRONMENT_DATA_COLUMNS if column not in data.columns
    ]
    if missing_columns:
        raise ValueError(
            "Environmental dataset is missing required columns: "
            + ", ".join(missing_columns)
        )

    prepared = data.loc[:, ENVIRONMENT_DATA_COLUMNS].copy()
    for column in ("indicator", "country"):
        prepared[column] = prepared[column].astype("string").str.strip()
    prepared["iso_alpha"] = (
        prepared["iso_alpha"].astype("string").str.strip().str.upper()
    )
    prepared["unit"] = prepared["unit"].fillna("").astype(str).str.strip()

    values = pd.to_numeric(prepared["value"], errors="coerce")
    valid_values = values.notna() & values.map(
        lambda value: isfinite(float(value)) if pd.notna(value) else False
    )
    valid_rows = (
        prepared["indicator"].notna()
        & prepared["indicator"].ne("")
        & prepared["country"].notna()
        & prepared["country"].ne("")
        & prepared["iso_alpha"].str.fullmatch(r"[A-Z]{3}", na=False)
        & valid_values
        & values.ge(0)
    )
    prepared = prepared.loc[valid_rows].copy()
    prepared["value"] = values.loc[valid_rows].astype(float)
    prepared.loc[prepared["unit"].eq(""), "unit"] = "units"
    return prepared.reset_index(drop=True)


def load_environment_data(
    data_path: str | Path | None = None,
) -> pd.DataFrame:
    """Load environmental data in a format ready for illustrative or live sources.

    Replacement data should contain indicator, country, iso_alpha, value, and
    unit columns. World Bank or WHO records can be transformed into this
    normalized format before being loaded.
    """
    source_file = ENVIRONMENT_DATA_FILE if data_path is None else Path(data_path)
    if not source_file.is_file():
        raise FileNotFoundError(f"Environmental dataset not found: {source_file}")
    return _prepare_environment_data(pd.read_csv(source_file))


def build_environment_map(data: pd.DataFrame, indicator: str) -> go.Figure:
    """Create a world choropleth for one supported environmental indicator."""
    if indicator not in INDICATORS:
        raise ValueError(f"Unsupported environmental indicator selection: {indicator}")

    data = _prepare_environment_data(data)
    indicator_data = data.loc[data["indicator"].eq(indicator)].copy()
    if indicator_data.empty:
        raise ValueError(f"No mappable data is available for {indicator}.")

    units = indicator_data["unit"].unique()
    if len(units) != 1:
        raise ValueError(f"{indicator} data must use one consistent unit.")
    unit = units[0]
    colorbar_title = f"{indicator} ({unit})" if unit else indicator
    figure = px.choropleth(
        indicator_data,
        locations="iso_alpha",
        locationmode="ISO-3",
        color="value",
        hover_name="country",
        custom_data=["country", "unit"],
        color_continuous_scale="YlGnBu",
        labels={"value": colorbar_title},
        title=f"{indicator} by Country",
    )
    figure.update_traces(
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            "Indicator value: %{z:,.1f} %{customdata[1]}"
            "<extra></extra>"
        )
    )
    figure.update_geos(
        projection_type="natural earth",
        showcoastlines=True,
        showcountries=True,
        showframe=False,
    )
    figure.update_layout(coloraxis_colorbar_title=colorbar_title)
    return figure


def render_environmental_maps() -> None:
    """Render the environmental indicator selector and interactive world map."""
    st.title("Environmental Maps")
    st.write("Explore environmental indicators by country around the world.")
    st.caption(
        "The included country values are illustrative examples, not observed "
        "measurements. Replace data/environment/environmental_indicators.csv "
        "with normalized World Bank or WHO data to use reported indicators."
    )

    data = load_environment_data()
    indicator = st.selectbox("Select an environmental indicator", options=INDICATORS)
    if indicator not in INDICATORS:
        st.error("Select one of the supported indicators to view its map.")
        return

    indicator_data = data.loc[data["indicator"].eq(indicator)]
    if indicator_data.empty:
        st.info(f"No mappable country data is available for {indicator}.")
        return

    figure = build_environment_map(data, indicator)
    st.plotly_chart(
        figure,
        use_container_width=True,
        config={"scrollZoom": True},
    )


if __name__ == "__main__":
    render_environmental_maps()
