import streamlit as st

from utils.data_loader import load_country_data
from utils.geohealth_index import calculate_geohealth_index, get_geohealth_rating


st.title("Country Explorer")
st.write("Explore health and environmental indicators for individual countries.")
st.caption(
    "Air Quality is annual mean PM2.5 concentration (µg/m³); "
    "water access, forest cover, and prevalence values are percentages."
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
selected_country = st.selectbox("Select a country", countries)
country = country_data.loc[country_data["country"] == selected_country].iloc[0]

geohealth_score = calculate_geohealth_index(country.to_dict())
st.metric("Vins GeoHealth Index", f"{geohealth_score:.1f} / 100")
st.caption(f"Rating: {get_geohealth_rating(geohealth_score)}")

with st.expander("How the GeoHealth Index is calculated"):
    st.write(
        "Five component scores are each weighted equally (20%). Air quality "
        "uses annual mean PM2.5 (0 µg/m³ = 100; 50 µg/m³ or above = 0). "
        "Water access uses its percentage directly. Life expectancy is scaled "
        "from 50 years (0) to 85 years (100). Malaria and diabetes prevalence "
        "are each inverted from 0% (100) to 20% or above (0). Values outside "
        "these scoring anchors are clipped to 0–100."
    )
    st.write(
        "Ratings: Excellent (80–100), Good (60–<80), Moderate (40–<60), "
        "Poor (20–<40), and Critical (0–<20). These equal weights and anchors "
        "are provisional assumptions, not a validated clinical or public-health "
        "measure; refine them when comparable real datasets and expert review "
        "are available."
    )

metrics = [
    ("Country Name", country["country"]),
    ("Population", f'{country["population"]:,.0f}'),
    ("Life Expectancy", f'{country["life_expectancy"]:.1f} years'),
    ("Health Expenditure", f'{country["health_expenditure"]:.1f}% of GDP'),
    ("Air Quality", f'{country["air_quality"]:.1f} µg/m³'),
    ("Water Access", f'{country["water_access"]:.1f}%'),
    ("Forest Cover (% of land area)", f'{country["forest_cover"]:.1f}%'),
    ("Malaria Prevalence", f'{country["malaria_prevalence"]:.1f}%'),
    ("Diabetes Prevalence", f'{country["diabetes_prevalence"]:.1f}%'),
]
latest_year = country_data.attrs.get("life_expectancy_latest_years", {}).get(
    selected_country
)
if latest_year is not None:
    metrics.append(("Life Expectancy Latest Year", str(latest_year)))
population_latest_year = country_data.attrs.get("population_latest_years", {}).get(
    selected_country
)
if population_latest_year is not None:
    metrics.append(("Population Latest Year", str(population_latest_year)))
health_expenditure_latest_year = country_data.attrs.get(
    "health_expenditure_latest_years", {}
).get(selected_country)
if health_expenditure_latest_year is not None:
    metrics.append(
        ("Health Expenditure Latest Year", str(health_expenditure_latest_year))
    )
water_access_latest_year = country_data.attrs.get(
    "water_access_latest_years", {}
).get(selected_country)
if water_access_latest_year is not None:
    metrics.append(
        ("Water Access Latest Available Year", str(water_access_latest_year))
    )
forest_cover_latest_year = country_data.attrs.get(
    "forest_cover_latest_years", {}
).get(selected_country)
if forest_cover_latest_year is not None:
    metrics.append(
        ("Forest Cover Latest Available Year", str(forest_cover_latest_year))
    )
air_quality_latest_year = country_data.attrs.get(
    "air_quality_latest_years", {}
).get(selected_country)
if air_quality_latest_year is not None:
    metrics.append(("Air Quality Latest Available Year", str(air_quality_latest_year)))
else:
    st.info(
        f"No Our World in Data PM2.5 observation is available for {selected_country}; "
        "the displayed air-quality value is illustrative."
    )

for offset in range(0, len(metrics), 3):
    columns = st.columns(3)
    for column, (label, value) in zip(columns, metrics[offset : offset + 3]):
        column.metric(label, value)
