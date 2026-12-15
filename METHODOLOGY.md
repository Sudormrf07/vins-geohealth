VINS GEOHEALTH INDEX METHODOLOGY

OVERVIEW

The Vins GeoHealth Index is a composite indicator developed for the Vins GeoHealth platform.

Its purpose is to provide a simplified measure of environmental and public health conditions across countries.

The index combines selected environmental and health indicators into a single score ranging from 0 to 100.

Higher scores indicate more favorable GeoHealth conditions.

CURRENT INDICATORS

Environmental Indicators

- Air Quality
- Basic drinking water services (% of population), using the latest available
  World Bank value for indicator `SH.H2O.BASW.ZS` when available; unmatched
  countries retain illustrative values.

Health Indicators

- Life Expectancy
- Malaria Burden
- Diabetes Burden

World Bank health expenditure (% of GDP) is available in country exploration,
comparison, rankings, and correlation analysis, but is not part of the current
GeoHealth Index calculation.

World Bank forest area (% of land area) is available in country exploration,
comparison, rankings, and correlation analysis. It is not part of the
GeoHealth Index calculation or its weighting.

SCORING APPROACH

Each indicator is normalized to a common scale.

The current implementation applies equal weighting across all indicators.

Current Weights

- Air Quality: 20%
- Water Access: 20%
- Life Expectancy: 20%
- Malaria Burden: 20%
- Diabetes Burden: 20%

Water access is the existing water component of the index; the World Bank
integration changes its source for matched countries, not its normalization or
weight. Values remain percentages on a 0–100 scale.

SCORE CATEGORIES

80 - 100 : Excellent

60 - 79 : Good

40 - 59 : Moderate

20 - 39 : Poor

0 - 19 : Critical

CURRENT LIMITATIONS

- Uses illustrative datasets
- Equal weighting of all indicators
- Limited indicator coverage
- No regional weighting adjustments

FUTURE IMPROVEMENTS

- Incorporate WHO datasets
- Incorporate World Bank datasets
- Expand environmental indicators
- Expand disease indicators
- Improve weighting methodology

DISCLAIMER

The Vins GeoHealth Index is an educational and analytical tool and should not be interpreted as an official health or environmental ranking system.