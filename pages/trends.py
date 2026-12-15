import plotly.express as px
import streamlit as st

from utils.data_loader import load_country_data
from utils.trends import (
    HISTORICAL_END_YEAR,
    HISTORICAL_START_YEAR,
    INDICATORS,
    build_illustrative_historical_data,
    build_trend_interpretation,
    calculate_trend_summary,
)


def format_indicator_value(indicator: str, value: float) -> str:
    """Format a trend value with its indicator's display unit."""
    formatted = f"{value:.1f}"
    unit = INDICATORS[indicator]["unit"]
    if indicator == "GeoHealth Index":
        return f"{formatted} / 100"
    if unit == "%":
        return f"{formatted}%"
    return f"{formatted} {unit}"


st.title("Health and Environmental Trends")
st.write(
    "Explore illustrative historical changes in health and environmental "
    "indicators by country."
)

country_data = load_country_data()
if country_data.attrs.get("is_sample_data", False):
    st.caption(
        "Current country values are illustrative sample data. Historical lines "
        "are modeled examples, not observed measurements."
    )
else:
    st.caption(
        "Historical lines are modeled examples anchored to the current country "
        "dataset, not observed measurements."
    )

historical_data = build_illustrative_historical_data(country_data)
countries = country_data["country"].tolist()
selection_columns = st.columns(3)
selected_country = selection_columns[0].selectbox("Country", countries)
selected_indicator = selection_columns[1].selectbox(
    "Indicator", list(INDICATORS)
)
selected_years = selection_columns[2].slider(
    "Year range",
    min_value=HISTORICAL_START_YEAR,
    max_value=HISTORICAL_END_YEAR,
    value=(HISTORICAL_START_YEAR, HISTORICAL_END_YEAR),
    step=1,
)

indicator_column = INDICATORS[selected_indicator]["column"]
selected_data = historical_data.loc[
    historical_data["country"].eq(selected_country)
    & historical_data["year"].between(*selected_years)
].sort_values("year")
summary = calculate_trend_summary(selected_data, selected_indicator)

axis_label = (
    f"{selected_indicator} (PM2.5 µg/m³)"
    if selected_indicator == "Air Quality"
    else (
        f"{selected_indicator} (0–100)"
        if selected_indicator == "GeoHealth Index"
        else f"{selected_indicator} ({INDICATORS[selected_indicator]['unit']})"
    )
)
figure = px.line(
    selected_data,
    x="year",
    y=indicator_column,
    markers=True,
    labels={"year": "Year", indicator_column: axis_label},
    title=f"{selected_indicator} in {selected_country}",
    hover_data={indicator_column: ":.2f"},
)
figure.update_layout(
    xaxis_title="Year",
    yaxis_title=axis_label,
    hovermode="x unified",
)
st.plotly_chart(figure, use_container_width=True)

st.subheader("Trend summary")
summary_columns = st.columns(5)
summary_columns[0].metric(
    f"Start ({summary['start_year']})",
    format_indicator_value(selected_indicator, summary["start_value"]),
)
summary_columns[1].metric(
    f"End ({summary['end_year']})",
    format_indicator_value(selected_indicator, summary["end_value"]),
)
summary_columns[2].metric(
    "Percentage change",
    (
        f"{summary['percent_change']:+.1f}%"
        if summary["percent_change"] is not None
        else "N/A"
    ),
)
summary_columns[3].metric(
    "Period average",
    format_indicator_value(selected_indicator, summary["average"]),
)
summary_columns[4].metric(
    "Period range",
    (
        f"{format_indicator_value(selected_indicator, summary['minimum'])} – "
        f"{format_indicator_value(selected_indicator, summary['maximum'])}"
    ),
)
st.info(build_trend_interpretation(selected_indicator, summary))
