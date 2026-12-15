from datetime import datetime
from pathlib import Path

import pandas as pd
import streamlit as st

from utils.data_loader import (
    load_country_data,
    load_world_bank_life_expectancy_data,
)


MODULES = (
    ("🌍", "Country Explorer", "Explore health and environmental indicators for each country."),
    ("⚖️", "Country Comparison", "Compare key indicators side by side across selected countries."),
    ("🏆", "Rankings", "See how countries rank by the GeoHealth Index or individual indicators."),
    ("📈", "Trends", "Explore modeled examples of indicator changes, not observed historical records."),
    ("🩺", "Disease Maps", "Explore illustrative disease-burden indices on a world map."),
    ("🌱", "Environmental Maps", "Map available environmental indicators for represented countries."),
    ("🔗", "Correlation Analysis", "Investigate relationships between environmental and health measures."),
)

LOGO_FILE = Path(__file__).resolve().parents[1] / "assets" / "logo.png"

SCORE_CATEGORIES = (
    ("80-100", "Excellent"),
    ("60-79", "Good"),
    ("40-59", "Moderate"),
    ("20-39", "Poor"),
    ("0-19", "Critical"),
)


def _get_platform_statistics() -> tuple[int, int, int]:
    """Derive coverage and indicator counts from the available datasets."""
    country_data = load_country_data()
    countries = set(country_data["country"])
    disease_indicators = sum(
        column.endswith("_prevalence") for column in country_data.columns
    )

    environmental_file = (
        Path(__file__).resolve().parents[1]
        / "data"
        / "environment"
        / "environmental_indicators.csv"
    )
    environmental_data = pd.read_csv(
        environmental_file, usecols=["country", "indicator"]
    )
    countries.update(environmental_data["country"].dropna().astype(str))

    return (
        len(countries),
        int(environmental_data["indicator"].nunique()),
        disease_indicators,
    )


def _render_module_cards() -> None:
    for offset in range(0, len(MODULES), 3):
        columns = st.columns(3)
        for column, (icon, name, description) in zip(
            columns, MODULES[offset : offset + 3]
        ):
            with column.container(border=True):
                st.markdown(f"#### {icon} {name}")
                st.write(description)


def _render_index_section() -> None:
    with st.container(border=True):
        st.subheader("A single view of environmental and public health")
        st.write(
            "The Vins GeoHealth Index is a composite indicator developed within "
            "Vins GeoHealth. It summarizes five selected environmental and "
            "health indicators in one exploratory score from 0 to 100, with "
            "higher scores representing more favorable conditions."
        )
        columns = st.columns(len(SCORE_CATEGORIES))
        for column, (score_range, category) in zip(columns, SCORE_CATEGORIES):
            column.metric(score_range, category)
        st.caption(
            "The score equally weights air quality, water access, life "
            "expectancy, malaria prevalence, and diabetes prevalence. Its "
            "provisional scoring anchors are not a validated public-health "
            "model; interpret it alongside the underlying indicators and their "
            "data limitations."
        )


def _render_why_section() -> None:
    with st.container(border=True):
        st.write(
            "Environmental and health information often exist in separate "
            "systems. Vins GeoHealth was created to bring these perspectives "
            "together and help users understand how environmental conditions "
            "may influence public health outcomes around the world."
        )
        st.write(
            "Its distinctive approach pairs country-level health indicators "
            "with mapped environmental data and a transparent, exploratory "
            "GeoHealth Index, making it easier to investigate patterns from "
            "multiple perspectives."
        )
        st.write(
            "This is an educational and exploratory platform. Where available, "
            "the country pages use World Bank life expectancy; other bundled "
            "values are illustrative examples, and the index is a "
            "preliminary model; neither should be treated as official "
            "statistics or used as a validated basis for policy or clinical "
            "decisions."
        )


def _render_founder_section() -> None:
    with st.container(border=True):
        founder_column, background_column = st.columns(2)
        with founder_column:
            st.markdown("#### Founder")
            st.write("Atsu Ahakutor Vincent")
            st.markdown("#### Academic Background")
            st.write("BSc Environmental and Public Health Student")
        with background_column:
            st.markdown("#### Interests")
            st.markdown(
                "- Environmental Health\n"
                "- Public Health\n"
                "- GIS\n"
                "- Data Analytics\n"
                "- Python Development"
            )


logo_column, title_column = st.columns([1, 5])
with logo_column:
    st.image(str(LOGO_FILE), width=150)
with title_column:
    st.title("Vins GeoHealth")
    st.subheader("Environmental & Public Health Intelligence")

with st.container(border=True):
    st.markdown("### Welcome to Vins GeoHealth")
    st.write(
        "An interactive research and learning platform for exploring "
        "environmental conditions alongside public health indicators. Use "
        "country-level data, maps, comparisons, and analytics to investigate "
        "patterns across the countries represented in the available datasets."
    )
    st.info(
        "Bundled environmental and disease-map values are illustrative "
        "examples, not official observed statistics. Country life expectancy "
        "uses World Bank data where available and otherwise falls back to "
        "illustrative values. Trend lines are modeled examples rather than "
        "historical observations."
    )
    try:
        world_bank_life_expectancy = load_world_bank_life_expectancy_data()
    except FileNotFoundError as error:
        st.warning(
            f"{error} The existing country dataset remains active; no current "
            "module or GeoHealth Index calculation uses World Bank values."
        )
    except ValueError as error:
        st.error(
            f"{error} The existing country dataset remains active; no World Bank "
            "values have been applied."
        )
    else:
        st.info(
            f"Loaded {len(world_bank_life_expectancy):,} World Bank life "
            "expectancy observations. Country Explorer, Country Comparison, "
            "and Rankings use each country's latest available value."
        )
    st.markdown(
        "**Explore:** Country indicators · Comparisons · Rankings · Maps · "
        "Modeled trends · Correlations"
    )

st.header("Why Vins GeoHealth Exists")
_render_why_section()

st.header("Platform Modules")
_render_module_cards()

st.header("Vins GeoHealth Index")
_render_index_section()

st.header("Platform Statistics")
countries_covered, environmental_indicators, disease_indicators = (
    _get_platform_statistics()
)
statistics = (
    ("Countries Represented", f"{countries_covered:,}"),
    ("Environmental Indicators", f"{environmental_indicators:,}"),
    ("Disease Prevalence Fields", f"{disease_indicators:,}"),
    ("Available Modules", f"{len(MODULES):,}"),
)
columns = st.columns(len(statistics))
for column, (label, value) in zip(columns, statistics):
    column.metric(label, value)
st.caption(
    "Counts reflect the union of countries in the bundled country and "
    "environmental files, the disease-prevalence fields in the country "
    "dataset, and the modules listed above. Non-life-expectancy bundled values "
    "remain illustrative."
)

st.header("Founder / About the Developer")
_render_founder_section()

st.divider()
st.caption(
    f"Vins GeoHealth · Developed by Atsu Ahakutor Vincent · Version 1.0 · "
    f"{datetime.now().year}"
)