"""Interactive disease maps using a replaceable, normalized country dataset."""

from math import isfinite
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st


DISEASES = (
    "Malaria",
    "HIV/AIDS",
    "Tuberculosis",
    "Cholera",
    "Diabetes",
    "Cancer",
)
DISEASE_DATA_COLUMNS = ("disease", "country", "iso_alpha", "burden", "unit")
DISEASE_DATA_FILE = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "diseases"
    / "disease_burden.csv"
)

SAMPLE_COUNTRY_NAMES = {
    "BRA": "Brazil",
    "CAN": "Canada",
    "CHN": "China",
    "COD": "Democratic Republic of the Congo",
    "EGY": "Egypt",
    "FRA": "France",
    "GHA": "Ghana",
    "IND": "India",
    "KEN": "Kenya",
    "NGA": "Nigeria",
    "USA": "United States",
    "ZAF": "South Africa",
}
SAMPLE_BURDEN_VALUES = {
    "Malaria": {
        "BRA": 38,
        "CAN": 2,
        "CHN": 4,
        "COD": 96,
        "EGY": 3,
        "FRA": 1,
        "GHA": 83,
        "IND": 29,
        "KEN": 72,
        "NGA": 94,
        "USA": 1,
        "ZAF": 24,
    },
    "HIV/AIDS": {
        "BRA": 35,
        "CAN": 14,
        "CHN": 12,
        "COD": 26,
        "EGY": 8,
        "FRA": 16,
        "GHA": 31,
        "IND": 22,
        "KEN": 64,
        "NGA": 68,
        "USA": 30,
        "ZAF": 92,
    },
    "Tuberculosis": {
        "BRA": 24,
        "CAN": 3,
        "CHN": 43,
        "COD": 55,
        "EGY": 18,
        "FRA": 4,
        "GHA": 32,
        "IND": 83,
        "KEN": 37,
        "NGA": 58,
        "USA": 3,
        "ZAF": 76,
    },
    "Cholera": {
        "BRA": 8,
        "CAN": 0,
        "CHN": 2,
        "COD": 54,
        "EGY": 12,
        "FRA": 0,
        "GHA": 51,
        "IND": 43,
        "KEN": 44,
        "NGA": 61,
        "USA": 0,
        "ZAF": 18,
    },
    "Diabetes": {
        "BRA": 47,
        "CAN": 39,
        "CHN": 45,
        "COD": 14,
        "EGY": 69,
        "FRA": 31,
        "GHA": 20,
        "IND": 42,
        "KEN": 16,
        "NGA": 18,
        "USA": 72,
        "ZAF": 37,
    },
    "Cancer": {
        "BRA": 37,
        "CAN": 59,
        "CHN": 54,
        "COD": 12,
        "EGY": 29,
        "FRA": 67,
        "GHA": 16,
        "IND": 28,
        "KEN": 15,
        "NGA": 19,
        "USA": 78,
        "ZAF": 32,
    },
}


def _build_sample_data() -> pd.DataFrame:
    """Build example records in the same tidy format expected from a CSV."""
    records = [
        {
            "disease": disease,
            "country": SAMPLE_COUNTRY_NAMES[iso_alpha],
            "iso_alpha": iso_alpha,
            "burden": burden,
            "unit": "illustrative index (0-100)",
        }
        for disease, country_values in SAMPLE_BURDEN_VALUES.items()
        for iso_alpha, burden in country_values.items()
    ]
    return pd.DataFrame.from_records(records, columns=DISEASE_DATA_COLUMNS)


def _prepare_disease_data(data: pd.DataFrame) -> pd.DataFrame:
    """Normalize source data and omit records that cannot be mapped or shown."""
    missing_columns = [
        column for column in DISEASE_DATA_COLUMNS if column not in data.columns
    ]
    if missing_columns:
        raise ValueError(
            "Disease dataset is missing required columns: "
            + ", ".join(missing_columns)
        )

    prepared = data.loc[:, DISEASE_DATA_COLUMNS].copy()
    prepared["disease"] = prepared["disease"].astype("string").str.strip()
    prepared["country"] = prepared["country"].astype("string").str.strip()
    prepared["iso_alpha"] = (
        prepared["iso_alpha"].astype("string").str.strip().str.upper()
    )
    prepared["unit"] = prepared["unit"].fillna("").astype(str).str.strip()

    burdens = pd.to_numeric(prepared["burden"], errors="coerce")
    valid_burdens = burdens.notna() & burdens.map(
        lambda value: isfinite(float(value)) if pd.notna(value) else False
    )
    valid_rows = (
        prepared["disease"].notna()
        & prepared["disease"].ne("")
        & prepared["country"].notna()
        & prepared["country"].ne("")
        & prepared["iso_alpha"].str.fullmatch(r"[A-Z]{3}", na=False)
        & valid_burdens
        & burdens.ge(0)
    )
    prepared = prepared.loc[valid_rows].copy()
    prepared["burden"] = burdens.loc[valid_rows].astype(float)
    prepared.loc[prepared["unit"].eq(""), "unit"] = "units"
    return prepared.reset_index(drop=True)


def load_disease_data(
    data_path: str | Path | None = None,
) -> pd.DataFrame:
    """Load normalized disease data, using illustrative records when no CSV exists.

    A replacement CSV should contain disease, country, iso_alpha, burden, and
    unit columns, with one country record per disease. WHO or Our World in Data
    records can be transformed into this format before being loaded.
    """
    if data_path is None:
        source_file = DISEASE_DATA_FILE
        if source_file.is_file():
            data = pd.read_csv(source_file)
            is_sample_data = False
        else:
            data = _build_sample_data()
            is_sample_data = True
    else:
        source_file = Path(data_path)
        if not source_file.is_file():
            raise FileNotFoundError(f"Disease dataset not found: {source_file}")
        data = pd.read_csv(source_file)
        is_sample_data = False

    prepared = _prepare_disease_data(data)
    prepared.attrs["is_sample_data"] = is_sample_data
    return prepared


def build_disease_map(data: pd.DataFrame, disease: str) -> go.Figure:
    """Create a world choropleth for one supported disease."""
    if disease not in DISEASES:
        raise ValueError(f"Unsupported disease selection: {disease}")

    data = _prepare_disease_data(data)
    disease_data = data.loc[data["disease"].eq(disease)].copy()
    if disease_data.empty:
        raise ValueError(f"No mappable data is available for {disease}.")

    units = disease_data["unit"].unique()
    if len(units) != 1:
        raise ValueError(f"{disease} data must use one consistent burden unit.")
    unit = units[0]
    colorbar_title = f"Burden ({unit})" if unit else "Disease burden"
    figure = px.choropleth(
        disease_data,
        locations="iso_alpha",
        locationmode="ISO-3",
        color="burden",
        hover_name="country",
        custom_data=["country", "unit"],
        color_continuous_scale="YlOrRd",
        labels={"burden": colorbar_title},
        title=f"Illustrative {disease} burden by country",
    )
    figure.update_traces(
        hovertemplate=(
            "<b>%{customdata[0]}</b><br>"
            "Burden: %{z:,.1f} %{customdata[1]}"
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


def render_disease_maps() -> None:
    """Render the disease selector and interactive global choropleth."""
    st.title("Disease Maps")
    st.write("Explore illustrative disease burden by country around the world.")

    data = load_disease_data()
    if data.attrs.get("is_sample_data", False):
        st.caption(
            "The map uses simulated illustrative burden indices (0–100), not "
            "observed disease measurements. Add a normalized dataset at "
            "data/diseases/disease_burden.csv to replace these examples."
        )

    disease = st.selectbox("Select a disease", options=DISEASES)
    if disease not in DISEASES:
        st.error("Select one of the supported diseases to view its map.")
        return

    disease_data = data.loc[data["disease"].eq(disease)]
    if disease_data.empty:
        st.info(f"No mappable country data is available for {disease}.")
        return

    figure = build_disease_map(data, disease)
    st.plotly_chart(
        figure,
        use_container_width=True,
        config={"scrollZoom": True},
    )


if __name__ == "__main__":
    render_disease_maps()
