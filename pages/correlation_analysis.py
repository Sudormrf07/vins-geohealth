import plotly.express as px
import streamlit as st

from utils.correlations import (
    build_correlation_interpretation,
    calculate_pearson_correlation,
    format_indicator_label,
    get_numeric_indicators,
)
from utils.data_loader import load_country_data


st.title("Indicator Correlation Analysis")
st.write(
    "Explore the linear relationship between two health, environmental, or "
    "demographic indicators across countries."
)

country_data = load_country_data(
    use_real_world_bank_health_expenditure=True,
    use_real_world_bank_water_access=True,
    use_real_world_bank_forest_cover=True,
    use_real_owid_air_quality=True,
)
is_sample_data = country_data.attrs.get("is_sample_data", False)
if is_sample_data:
    st.caption(
        "The country set is illustrative. Available real indicator data replaces "
        "matching values; unmatched values remain illustrative. Correlation does "
        "not imply causation."
    )
else:
    st.caption("Correlations describe association, not causation.")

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

indicators = get_numeric_indicators(country_data)
if len(indicators) < 2:
    st.warning("At least two numeric indicators are needed for correlation analysis.")
    st.stop()

indicator_labels = {
    indicator: format_indicator_label(indicator) for indicator in indicators
}
selection_columns = st.columns(2)
x_indicator = selection_columns[0].selectbox(
    "X-axis indicator",
    options=indicators,
    index=0,
    format_func=lambda indicator: indicator_labels[indicator],
)
y_indicator = selection_columns[1].selectbox(
    "Y-axis indicator",
    options=indicators,
    index=1,
    format_func=lambda indicator: indicator_labels[indicator],
)

if x_indicator == y_indicator:
    st.warning("Choose two different indicators to calculate their correlation.")
    st.stop()

try:
    result = calculate_pearson_correlation(
        country_data, x_indicator, y_indicator
    )
except ValueError as error:
    st.warning(str(error))
    st.stop()

if result.omitted_rows:
    st.info(
        f"Excluded {result.omitted_rows} of {len(country_data)} countries with "
        "missing or non-finite values for one or both selected indicators."
    )

plot_data = result.paired_data.copy()
hover_data = []
if (
    "health_expenditure" in (x_indicator, y_indicator)
    and not health_expenditure_error
):
    plot_data["health_expenditure_latest_year"] = plot_data["country"].map(
        country_data.attrs.get("health_expenditure_latest_years", {})
    )
    hover_data.append("health_expenditure_latest_year")
if "water_access" in (x_indicator, y_indicator) and not water_access_error:
    plot_data["water_access_latest_available_year"] = plot_data["country"].map(
        country_data.attrs.get("water_access_latest_years", {})
    )
    hover_data.append("water_access_latest_available_year")
if "forest_cover" in (x_indicator, y_indicator) and not forest_cover_error:
    plot_data["forest_cover_latest_available_year"] = plot_data["country"].map(
        country_data.attrs.get("forest_cover_latest_years", {})
    )
    hover_data.append("forest_cover_latest_available_year")
if "air_quality" in (x_indicator, y_indicator) and not air_quality_error:
    plot_data["air_quality_latest_available_year"] = plot_data["country"].map(
        country_data.attrs.get("air_quality_latest_years", {})
    )
    hover_data.append("air_quality_latest_available_year")

figure = px.scatter(
    plot_data,
    x=x_indicator,
    y=y_indicator,
    hover_name="country" if "country" in result.paired_data else None,
    hover_data=hover_data,
    labels={
        x_indicator: indicator_labels[x_indicator],
        y_indicator: indicator_labels[y_indicator],
        "health_expenditure_latest_year": "Health Expenditure Latest Year",
        "water_access_latest_available_year": "Water Access Latest Available Year",
        "forest_cover_latest_available_year": "Forest Cover Latest Available Year",
        "air_quality_latest_available_year": "Air Quality Latest Available Year",
    },
    title=(
        f"{indicator_labels[x_indicator]} and "
        f"{indicator_labels[y_indicator]}"
    ),
)
figure.update_layout(
    xaxis_title=indicator_labels[x_indicator],
    yaxis_title=indicator_labels[y_indicator],
)
st.plotly_chart(figure, use_container_width=True)

summary_columns = st.columns(3)
summary_columns[0].metric("Pearson correlation (r)", f"{result.coefficient:.3f}")
summary_columns[1].metric("Correlation strength", result.strength)
summary_columns[2].metric("Relationship", result.relationship)
st.caption(f"Based on {result.observations} countries with complete indicator values.")

st.info(
    build_correlation_interpretation(
        x_indicator,
        y_indicator,
        result,
        is_sample_data
        and not any(
            country_data.attrs.get(f"{indicator}_real_countries")
            for indicator in (x_indicator, y_indicator)
        ),
    )
)
