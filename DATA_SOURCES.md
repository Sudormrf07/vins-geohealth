VINS GEOHEALTH DATA SOURCES

PURPOSE

This document describes the data sources used and planned for use within the Vins GeoHealth platform.

CURRENT DATA SOURCES

Country life expectancy in Country Explorer, Country Comparison, and Rankings
uses the latest available country-level value from the World Bank World
Development Indicators dataset, indicator `SP.DYN.LE00.IN` (Life expectancy at
birth, total, years). The source file is
`data/demographics/real_data/life_expectancy_world_bank.csv`.

Population in Country Explorer, Country Comparison, and Rankings uses the
latest available country-level value from World Bank World Development
Indicators indicator `SP.POP.TOTL` (Population, total). The source file is
`data/demographics/real_data/population_world_bank.csv`. Each displayed
population value includes its latest observation year.

Current health expenditure in Country Explorer, Country Comparison, Rankings,
and Correlation Analysis uses the latest available value from World Bank
indicator `SH.XPD.CHEX.GD.ZS` (Current health expenditure, % of GDP). The source
file is `data/demographics/real_data/health_expenditure_world_bank.csv`.
Displayed values are accompanied by their latest observation year.

Basic drinking water services in Country Explorer, Country Comparison,
Rankings, and Correlation Analysis uses the latest available value from World
Bank indicator `SH.H2O.BASW.ZS` (People using at least basic drinking water
services, % of population). The source file is
`data/environment/real_data/water_access_world_bank.csv`. Displayed values are
accompanied by their latest observation year and are used as the water-access
input to the GeoHealth Index.

Forest cover in Country Explorer, Country Comparison, Rankings, and Correlation
Analysis uses the latest available value from World Bank indicator
`AG.LND.FRST.ZS` (Forest area, % of land area). The source file is
`data/environment/real_data/forest_cover_world_bank.csv`. Displayed values are
accompanied by their latest observation year. Forest cover is not included in
the GeoHealth Index.

Air quality in Country Explorer, Country Comparison, Rankings, and Correlation
Analysis uses the latest available country-level value from Our World in Data's
annual mean PM2.5 exposure dataset. The source file is
`data/environment/real_data/air_quality_owid.csv`. Values are PM2.5 mean annual
exposure in µg/m³, and the latest observation year is displayed where
applicable. Country Explorer, Country Comparison, Rankings, and Correlation
Analysis opt into this integration. Unmatched countries retain their existing
illustrative air-quality value; if the dataset is missing or invalid, all
existing values are retained and a warning is shown. Air quality remains an
input to the existing GeoHealth Index; its formula is unchanged.

Other country indicators, environmental values, and disease-map values remain
illustrative unless explicitly documented otherwise. They are not intended to
represent official statistics.

PLANNED HEALTH DATA SOURCES

World Health Organization (WHO)

Potential indicators:

- Life Expectancy
- HIV/AIDS
- Tuberculosis
- Malaria
- Cholera
- Hepatitis
- Diabetes
- Cancer
- Mortality Indicators

Our World in Data

Potential indicators:

- Disease Burden
- Health Trends
- Population Health Metrics

United Nations (UN Data)

Potential indicators:

- Population Statistics
- Demographic Indicators
- Development Indicators

PLANNED ENVIRONMENTAL DATA SOURCES

World Bank Open Data

Potential future indicators:

- CO₂ Emissions
- Access to Clean Water
- Access to Sanitation
- Climate Indicators

Our World in Data

Potential indicators:

- Environmental Trends
- Climate Metrics

United Nations Environment Programme (UNEP)

Potential indicators:

- Environmental Sustainability
- Ecosystem Indicators

DATA MANAGEMENT PRINCIPLES

The Vins GeoHealth platform aims to:

- Use publicly available and reputable datasets
- Maintain transparency regarding data sources
- Clearly identify illustrative data
- Document data integrations and their limitations

LIFE EXPECTANCY INTEGRATION

`utils.data_loader.load_world_bank_life_expectancy_data()` parses and validates
both standard wide-format World Bank exports (year columns) and long-format
observations. `load_latest_world_bank_life_expectancy_data()` removes World Bank
regional, income, and other aggregate entries, ignores missing annual cells,
and returns one latest observation per country with the columns Country Name,
Country Code, Life Expectancy, and Latest Year.

The three country pages opt in to joining these observations to their existing
country-indicator data by country name. Countries with no match retain their
existing life-expectancy value. If the file is absent, malformed, or has no
matching countries, those pages show a warning and keep the existing values.
Life expectancy replacement remains opt-in; callers that do not request it keep
their existing life-expectancy values. This integration does not change the
GeoHealth Index formula.

POPULATION INTEGRATION

`utils.data_loader.load_world_bank_population_data()` parses and validates
World Bank wide-format year columns and long-format observations.
`load_latest_world_bank_population_data()` selects the latest available value
for each country and excludes World Bank regional, income, and other aggregate
entries. The opt-in country-data integration joins by country name, replacing
matching population values while retaining existing values for unmatched
countries. The three country pages show the population observation year and
warn when the bundled dataset cannot be used; unmatched population values
remain illustrative.

HEALTH EXPENDITURE INTEGRATION

`utils.data_loader.load_world_bank_health_expenditure_data()` parses and
validates standard World Bank wide exports and long-form observations for
`SH.XPD.CHEX.GD.ZS`. `load_latest_world_bank_health_expenditure_data()` returns
the latest available value per country and excludes World, income groups, and
regional aggregates. Country Explorer, Country Comparison, Rankings, and
Correlation Analysis opt in to the integration. Unmatched countries retain
illustrative values; missing or invalid source data triggers a visible warning
and uses those fallback values. Health expenditure is not currently included
in the GeoHealth Index formula.

WATER ACCESS INTEGRATION

`utils.data_loader.load_world_bank_water_access_data()` parses and validates
World Bank wide-format year columns and long-format observations for
`SH.H2O.BASW.ZS`. `load_latest_world_bank_water_access_data()` excludes World,
income groups, and regional aggregates, and returns each country's latest
percentage and observation year. Country Explorer, Country Comparison,
Rankings, and Correlation Analysis opt in to this integration. The year's
value appears in the country-detail metrics, comparison table, ranking table,
and correlation scatter hover data. Unmatched countries retain their existing
illustrative value; absent or invalid source data triggers a visible warning
and keeps fallback values. Integrated water access feeds the existing
20%-weighted water component of the GeoHealth Index; its formula is unchanged.

FOREST COVER INTEGRATION

`utils.data_loader.load_world_bank_forest_cover_data()` parses and validates
World Bank wide-format year columns and long-format observations for
`AG.LND.FRST.ZS`. `load_latest_world_bank_forest_cover_data()` excludes World,
income groups, and regional aggregates, and returns each country's latest
percentage and observation year. Country Explorer, Country Comparison,
Rankings, and Correlation Analysis opt in to this integration. The observation
year appears with country details, in comparison and ranking tables, and in
correlation scatter hover data. Unmatched countries retain illustrative forest
cover values; absent or invalid source data triggers a visible warning and
keeps those fallback values. Forest cover does not affect the GeoHealth Index.

AIR QUALITY INTEGRATION

`utils.data_loader.load_owid_air_quality_data()` parses the long-format
Our World in Data source and normalizes it to country name, country code, year,
and PM2.5 value. Missing country codes are accepted; missing identifiers or
years and missing, nonnumeric, non-finite, or negative measurements are
skipped. Identical duplicate country-year observations are collapsed, while
conflicting duplicates are rejected. The latest-value loader excludes known
regional, income, and OWID aggregate entities and returns Country Name,
Country Code, Latest Available Year, and PM2.5 Value.

Country Explorer, Country Comparison, Rankings, and Correlation Analysis opt
into the integration. Matching values replace existing illustrative air-quality
values by country name; unmatched countries keep their values. Latest years are
shown in country details, comparison and ranking tables, and correlation
scatter hover data. A missing, invalid, or non-matching source produces a
user-facing warning and preserves the illustrative values. This changes only
the air-quality input data; GeoHealth Index weights and scoring anchors remain
unchanged.

FUTURE IMPROVEMENTS

- Automated data updates
- Structured data pipelines
- Standardized country matching
- Historical data integration
- Data quality verification

DISCLAIMER

The availability of indicators may vary across data providers.

Users should always consult the original source where official statistics are required.