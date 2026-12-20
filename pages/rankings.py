import plotly.express as px
import streamlit as st

from utils.data_loader import load_country_data
from utils.rankings import RANKING_INDICATORS, build_ranking_data


DISPLAY_COLUMNS = {
    "rank": "Rank",
    "country": "Country",
    "geohealth_index": "GeoHealth Index",
    "population": "Population",
    "population_latest_year": "Population Latest Year",
    "life_expectancy": "Life Expectancy (years)",
    "life_expectancy_latest_year": "Life Expectancy Latest Year",
    "health_expenditure": "Health Expenditure (% of GDP)",
    "health_expenditure_latest_year": "Health Expenditure Latest Year",
    "water_access": "Water Access (%)",
    "water_access_latest_available_year": "Water Access Latest Available Year",
    "forest_cover": "Forest Cover (% of land area)",
    "forest_cover_latest_available_year": "Forest Cover Latest Available Year",
    "air_quality": "Air Quality (PM2.5 µg/m³)",
    "air_quality_latest_available_year": "Air Quality Latest Available Year",
    "malaria_prevalence": "Malaria Burden (%)",
    "diabetes_prevalence": "Diabetes Burden (%)",
}


def _display_ranking(ranking_data):
    """Show country ranks and their health and environmental indicators."""
    display_data = ranking_data.loc[:, list(DISPLAY_COLUMNS)].rename(
        columns=DISPLAY_COLUMNS
    )
    st.dataframe(
        display_data,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Rank": st.column_config.NumberColumn(format="%d"),
            "GeoHealth Index": st.column_config.NumberColumn(format="%.1f"),
            "Population": st.column_config.NumberColumn(format="%d"),
            "Population Latest Year": st.column_config.NumberColumn(format="%d"),
            "Life Expectancy (years)": st.column_config.NumberColumn(format="%.1f"),
            "Life Expectancy Latest Year": st.column_config.NumberColumn(format="%d"),
            "Health Expenditure (% of GDP)": st.column_config.NumberColumn(
                format="%.1f"
            ),
            "Health Expenditure Latest Year": st.column_config.NumberColumn(
                format="%d"
            ),
            "Water Access (%)": st.column_config.NumberColumn(format="%.1f"),
            "Water Access Latest Available Year": st.column_config.NumberColumn(
                format="%d"
            ),
            "Forest Cover (% of land area)": st.column_config.NumberColumn(
                format="%.1f"
            ),
            "Forest Cover Latest Available Year": st.column_config.NumberColumn(
                format="%d"
            ),
            "Air Quality (PM2.5 µg/m³)": st.column_config.NumberColumn(format="%.1f"),
            "Air Quality Latest Available Year": st.column_config.NumberColumn(
                format="%d"
            ),
            "Malaria Burden (%)": st.column_config.NumberColumn(format="%.1f"),
            "Diabetes Burden (%)": st.column_config.NumberColumn(format="%.1f"),
        },
    )


st.title("Country Rankings")
st.write(
    "Rank countries by the GeoHealth Index or by an individual health or "
    "environmental indicator."
)
st.caption(
    "Air Quality is annual mean PM2.5 concentration. Water Access, Forest Cover, "
    "and disease burdens are percentages. Lower air pollution and disease burdens "
    "rank higher; population, health expenditure, and forest cover rank largest first."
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

selected_label = st.selectbox("Rank countries by", options=list(RANKING_INDICATORS))
selected_indicator = RANKING_INDICATORS[selected_label]
ranking_data = build_ranking_data(country_data, selected_indicator)
ranking_data["life_expectancy_latest_year"] = ranking_data["country"].map(
    country_data.attrs.get("life_expectancy_latest_years", {})
)
ranking_data["population_latest_year"] = ranking_data["country"].map(
    country_data.attrs.get("population_latest_years", {})
)
ranking_data["health_expenditure_latest_year"] = ranking_data["country"].map(
    country_data.attrs.get("health_expenditure_latest_years", {})
)
ranking_data["water_access_latest_available_year"] = ranking_data["country"].map(
    country_data.attrs.get("water_access_latest_years", {})
)
ranking_data["forest_cover_latest_available_year"] = ranking_data["country"].map(
    country_data.attrs.get("forest_cover_latest_years", {})
)
ranking_data["air_quality_latest_available_year"] = ranking_data["country"].map(
    country_data.attrs.get("air_quality_latest_years", {})
)

st.subheader("Global ranking")
_display_ranking(ranking_data)

st.subheader("Interactive ranking chart")
chart = px.bar(
    ranking_data,
    x=selected_indicator,
    y="country",
    orientation="h",
    hover_data={
        "rank": True,
        "geohealth_index": ":.1f",
        selected_indicator: (
            ":,.0f" if selected_indicator == "population" else ":.1f"
        ),
    },
    labels={
        "country": "Country",
        "rank": "Rank",
        selected_indicator: selected_label,
    },
    category_orders={"country": ranking_data["country"].tolist()},
)
chart.update_layout(
    xaxis_title=selected_label,
    yaxis_title=None,
    yaxis={"autorange": "reversed"},
    showlegend=False,
)
st.plotly_chart(chart, use_container_width=True)

top_column, bottom_column = st.columns(2)
with top_column:
    st.subheader("Top 10 countries")
    _display_ranking(ranking_data.head(10))

with bottom_column:
    st.subheader("Bottom 10 countries")
    bottom_ten = ranking_data.tail(10).sort_values("rank", ascending=False)
    _display_ranking(bottom_ten)
