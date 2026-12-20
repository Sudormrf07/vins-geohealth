import pandas as pd
import plotly.express as px
import streamlit as st

from utils.data_loader import load_country_data
from utils.geohealth_index import calculate_geohealth_index


TABLE_INDICATORS = (
    ("Population", "population"),
    ("Population Latest Year", "population_latest_year"),
    ("Life Expectancy", "life_expectancy"),
    ("Life Expectancy Latest Year", "life_expectancy_latest_year"),
    ("Health Expenditure (% of GDP)", "health_expenditure"),
    ("Health Expenditure Latest Year", "health_expenditure_latest_year"),
    ("Air Quality", "air_quality"),
    ("Air Quality Latest Available Year", "air_quality_latest_available_year"),
    ("Water Access", "water_access"),
    ("Water Access Latest Available Year", "water_access_latest_available_year"),
    ("Forest Cover (% of land area)", "forest_cover"),
    ("Forest Cover Latest Available Year", "forest_cover_latest_available_year"),
    ("Malaria Burden", "malaria_prevalence"),
    ("Diabetes Burden", "diabetes_prevalence"),
    ("GeoHealth Index", "geohealth_index"),
)

CHART_LABELS = {
    "population": "Population",
    "life_expectancy": "Life Expectancy (years)",
    "health_expenditure": "Health Expenditure (% of GDP)",
    "air_quality": "Air Quality (PM2.5 µg/m³)",
    "water_access": "Water Access (%)",
    "forest_cover": "Forest Cover (% of land area)",
    "malaria_prevalence": "Malaria Burden (%)",
    "diabetes_prevalence": "Diabetes Burden (%)",
    "geohealth_index": "GeoHealth Index (0–100)",
}


def build_comparison_data(
    country_data: pd.DataFrame, selected_countries: list[str]
) -> pd.DataFrame:
    """Return selected country rows with their GeoHealth Index scores."""
    comparison_data = (
        country_data.set_index("country").loc[selected_countries].reset_index()
    )
    latest_years = country_data.attrs.get("life_expectancy_latest_years", {})
    comparison_data["life_expectancy_latest_year"] = comparison_data["country"].map(
        latest_years
    )
    population_latest_years = country_data.attrs.get("population_latest_years", {})
    comparison_data["population_latest_year"] = comparison_data["country"].map(
        population_latest_years
    )
    health_expenditure_latest_years = country_data.attrs.get(
        "health_expenditure_latest_years", {}
    )
    comparison_data["health_expenditure_latest_year"] = comparison_data[
        "country"
    ].map(health_expenditure_latest_years)
    water_access_latest_years = country_data.attrs.get(
        "water_access_latest_years", {}
    )
    comparison_data["water_access_latest_available_year"] = comparison_data[
        "country"
    ].map(water_access_latest_years)
    forest_cover_latest_years = country_data.attrs.get(
        "forest_cover_latest_years", {}
    )
    comparison_data["forest_cover_latest_available_year"] = comparison_data[
        "country"
    ].map(forest_cover_latest_years)
    air_quality_latest_years = country_data.attrs.get(
        "air_quality_latest_years", {}
    )
    comparison_data["air_quality_latest_available_year"] = comparison_data[
        "country"
    ].map(air_quality_latest_years)
    comparison_data["geohealth_index"] = [
        calculate_geohealth_index(country)
        for country in comparison_data.to_dict(orient="records")
    ]
    return comparison_data


def format_indicator_value(indicator: str, value: float) -> str:
    """Format an indicator with readable precision and its display unit."""
    if indicator == "population":
        return f"{value:,.0f}"
    if indicator == "life_expectancy":
        return f"{value:.1f} years"
    if indicator in (
        "life_expectancy_latest_year",
        "population_latest_year",
        "health_expenditure_latest_year",
        "water_access_latest_available_year",
        "forest_cover_latest_available_year",
        "air_quality_latest_available_year",
    ):
        return "Not available" if pd.isna(value) else f"{int(value)}"
    if indicator == "health_expenditure":
        return f"{value:.1f}% of GDP"
    if indicator == "air_quality":
        return f"{value:.1f} µg/m³"
    if indicator in (
        "water_access",
        "forest_cover",
        "malaria_prevalence",
        "diabetes_prevalence",
    ):
        return f"{value:.1f}%"
    return f"{value:.1f} / 100"


def build_comparison_table(comparison_data: pd.DataFrame) -> pd.DataFrame:
    """Arrange indicators as rows and countries as side-by-side columns."""
    table_rows = []
    for label, indicator in TABLE_INDICATORS:
        row = {"Indicator": label}
        for country in comparison_data.to_dict(orient="records"):
            row[country["country"]] = format_indicator_value(
                indicator, country[indicator]
            )
        table_rows.append(row)
    return pd.DataFrame(table_rows).set_index("Indicator")


st.title("Country Comparison")
st.write(
    "Compare health, environmental, and GeoHealth Index indicators across countries."
)
st.caption(
    "Air Quality is annual mean PM2.5 concentration. Water Access, Forest Cover, "
    "and disease burdens are percentages; forest cover is a percentage of land area."
)

country_data = load_country_data(
    use_real_world_bank_life_expectancy=True,
    use_real_world_bank_population=True,
    use_real_world_bank_health_expenditure=True,
    use_real_world_bank_water_access=True,
    use_real_world_bank_forest_cover=True,
    use_real_owid_air_quality=True,
)
life_expectancy_error = country_data.attrs.get("life_expectancy_load_error")
if life_expectancy_error:
    st.warning(
        "World Bank life expectancy could not be loaded; illustrative values are "
        f"shown instead. {life_expectancy_error}"
    )
else:
    st.caption(
        f"World Bank life expectancy is used for "
        f"{len(country_data.attrs.get('life_expectancy_real_countries', []))} of "
        f"{len(country_data)} countries; unmatched countries retain their existing "
        "values. Other indicators retain their existing data sources."
    )

health_expenditure_error = country_data.attrs.get("health_expenditure_load_error")
if health_expenditure_error:
    st.warning(
        "World Bank health expenditure could not be loaded; illustrative values "
        f"are shown instead. {health_expenditure_error}"
    )
else:
    health_expenditure_years = country_data.attrs.get(
        "health_expenditure_latest_years", {}
    )
    st.caption(
        f"World Bank current health expenditure (% of GDP) is used for "
        f"{len(country_data.attrs.get('health_expenditure_real_countries', []))} "
        f"of {len(country_data)} countries. Latest reported year: "
        f"{max(health_expenditure_years.values())}. Unmatched countries retain "
        "illustrative values."
    )

water_access_error = country_data.attrs.get("water_access_load_error")
if water_access_error:
    st.warning(
        "World Bank basic drinking water services could not be loaded; "
        f"illustrative values are shown instead. {water_access_error}"
    )
else:
    water_access_years = country_data.attrs.get("water_access_latest_years", {})
    st.caption(
        "World Bank basic drinking water services (% of population) is used for "
        f"{len(country_data.attrs.get('water_access_real_countries', []))} of "
        f"{len(country_data)} countries. Latest reported year: "
        f"{max(water_access_years.values())}. Unmatched countries retain "
        "illustrative values."
    )

forest_cover_error = country_data.attrs.get("forest_cover_load_error")
if forest_cover_error:
    st.warning(
        "World Bank forest cover could not be loaded; illustrative values are "
        f"shown instead. {forest_cover_error}"
    )
else:
    forest_cover_years = country_data.attrs.get("forest_cover_latest_years", {})
    st.caption(
        "World Bank forest area (% of land area) is used for "
        f"{len(country_data.attrs.get('forest_cover_real_countries', []))} of "
        f"{len(country_data)} countries. Latest reported year: "
        f"{max(forest_cover_years.values())}. Unmatched countries retain "
        "illustrative values."
    )

population_error = country_data.attrs.get("population_load_error")
if population_error:
    st.warning(
        "World Bank population could not be loaded; illustrative values are "
        f"shown instead. {population_error}"
    )
else:
    population_years = country_data.attrs.get("population_latest_years", {})
    st.caption(
        f"World Bank population is used for "
        f"{len(country_data.attrs.get('population_real_countries', []))} of "
        f"{len(country_data)} countries. Latest data year: "
        f"{max(population_years.values())}."
    )

air_quality_error = country_data.attrs.get("air_quality_load_error")
if air_quality_error:
    st.warning(
        "Our World in Data PM2.5 air quality could not be loaded; illustrative "
        f"values are shown instead. {air_quality_error}"
    )
else:
    air_quality_years = country_data.attrs.get("air_quality_latest_years", {})
    st.caption(
        "Our World in Data annual mean PM2.5 exposure is used for "
        f"{len(country_data.attrs.get('air_quality_real_countries', []))} of "
        f"{len(country_data)} countries. Latest data year: "
        f"{max(air_quality_years.values())}. Unmatched countries retain "
        "illustrative values."
    )

countries = country_data["country"].tolist()
if len(countries) < 2:
    st.warning("At least two countries are needed to make a comparison.")
    st.stop()

selected_countries = st.multiselect(
    "Choose 2–5 countries",
    options=countries,
    default=countries[:5],
    max_selections=5,
    help="Select between two and five countries to compare.",
)

if len(selected_countries) < 2:
    st.info("Select at least two countries to display the comparison.")
    st.stop()

comparison_data = build_comparison_data(country_data, selected_countries)

st.subheader("Comparison table")
st.dataframe(build_comparison_table(comparison_data), use_container_width=True)

st.subheader("Indicator bar chart")
chart_indicator = st.selectbox(
    "Indicator to chart",
    options=list(CHART_LABELS),
    index=list(CHART_LABELS).index("geohealth_index"),
    format_func=lambda indicator: CHART_LABELS[indicator],
)

chart_data = comparison_data.copy()
chart_data["chart_value"] = [
    format_indicator_value(chart_indicator, value)
    for value in chart_data[chart_indicator]
]
figure = px.bar(
    chart_data,
    x="country",
    y=chart_indicator,
    text="chart_value",
    labels={
        "country": "Country",
        chart_indicator: CHART_LABELS[chart_indicator],
    },
)
figure.update_traces(textposition="outside", cliponaxis=False)
figure.update_layout(
    xaxis_title=None,
    yaxis_title=CHART_LABELS[chart_indicator],
    showlegend=False,
)
st.plotly_chart(figure, use_container_width=True)
