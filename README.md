Vins GeoHealth

Global Environmental and Public Health Intelligence Platform

OVERVIEW

Vins GeoHealth is a web-based platform developed to explore, compare, and analyze environmental and public health indicators across countries worldwide.

The platform integrates environmental indicators, communicable diseases, non-communicable diseases, and population health metrics to help users better understand global GeoHealth patterns and relationships.

Vins GeoHealth was designed with a particular focus on Environmental Health and Public Health research, education, and data-driven decision-making.

FEATURES

Country Explorer
- View country-specific environmental and health indicators
- Explore communicable and non-communicable disease data
- Display the Vins GeoHealth Index

Country Comparison
- Compare multiple countries side by side
- Visualize differences using charts and metrics

Global Rankings
- Rank countries by selected indicators
- Compare GeoHealth Index performance globally

Correlation Analysis
- Explore relationships between health, environmental, and demographic indicators

Disease Maps
- Visualize communicable and non-communicable disease burdens on interactive world maps

Environmental Maps
- Visualize environmental indicators on interactive world maps

Trend Analysis
- Explore changes in indicators over time

CURRENT PROJECT STATUS

Version 1
- Country Explorer
- Environmental Indicators
- Communicable Diseases
- Non-Communicable Diseases
- Vins GeoHealth Index

Version 2
- Country Comparison
- Global Rankings
- Disease Maps
- Environmental Maps
- Trend Analysis
- Correlation Analysis

Future Development
- Real WHO Data Integration
- Additional World Bank Data Integration
- Advanced Environmental Health Analytics
- AI-Assisted Insights

REAL-DATA INTEGRATIONS

Air Quality in Country Explorer, Country Comparison, Rankings, and Correlation
Analysis uses Our World in Data's latest available annual mean PM2.5 exposure
from `data/environment/real_data/air_quality_owid.csv`. The latest observation
year is displayed where applicable. Countries without a matching observation,
or when the dataset is unavailable, retain the existing illustrative value and
the interface explains that fallback. Replacing the air-quality input does not
change the GeoHealth Index calculation.

TECHNOLOGY STACK

- Python
- Streamlit
- Pandas
- NumPy
- Plotly

PROJECT STRUCTURE

pages/
utils/
data/
assets/

DISCLAIMER

Country life expectancy, population, health expenditure, basic drinking water
services, and forest cover use the latest available World Bank values when their
datasets are available. Air quality in Country Explorer, Country Comparison,
Rankings, and Correlation Analysis uses the latest available Our World in Data
annual mean PM2.5 exposure. Observation years are shown where applicable;
unmatched or unavailable source values remain illustrative. Water access and
air quality remain inputs to the existing GeoHealth Index; its calculation is
unchanged. Health expenditure and forest cover do not contribute to the index.
Other bundled indicators may be illustrative examples for demonstration
purposes.
Future releases may integrate additional verified datasets from the World
Health Organization (WHO), World Bank, and Our World in Data.

PROJECT GOAL

To provide a centralized platform for exploring the relationship between environmental conditions and public health outcomes across countries worldwide.


AUTHOR

[Atsu Ahakutor Vincent]
BSc Environmental and Public Health Student