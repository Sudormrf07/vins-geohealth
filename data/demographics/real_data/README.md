# World Bank Demographics Integration

## Input files

Place the dataset at:

`data/demographics/real_data/life_expectancy_world_bank.csv`

The loader scans the first 50 rows for a recognizable header, so World Bank
download metadata lines before the header are supported.

Population data is read from:

`data/demographics/real_data/population_world_bank.csv`

The bundled CSV is the World Bank World Development Indicators export for
`SP.POP.TOTL` (Population, total). It includes metadata rows and is loaded
directly; do not replace it with a local file-path reference.

Health expenditure data is read from:

`data/demographics/real_data/health_expenditure_world_bank.csv`

The bundled CSV contains World Bank indicator `SH.XPD.CHEX.GD.ZS` (Current
health expenditure, % of GDP) and its download metadata.

## Supported CSV structures

Long-form files must contain country name, country code, year, and life
expectancy value columns. Common headings include:

```csv
Country Name,Country Code,Year,Life Expectancy Value
Exampleland,EXM,2022,72.4
```

The loader also accepts common aliases such as `Country`, `Economy`, `ISO3`,
`Time`, `Time Period`, `Value`, and World Bank's
`Life expectancy at birth, total (years)` indicator heading.

Standard World Bank wide exports are also supported, for example:

```csv
Country Name,Country Code,Indicator Name,Indicator Code,2021,2022
Exampleland,EXM,"Life expectancy at birth, total (years)",SP.DYN.LE00.IN,72.1,72.4
```

Wide year headings may use `2022` or `2022 [YR2022]`. Optional indicator
metadata is used to select life expectancy records. Blank cells and World
Bank's `..` marker mean that no observation is available for that country and
year; those cells are skipped.

Population exports use the same wide or long layout. The bundled World Bank
wide export has `Indicator Name` and `Indicator Code` metadata for
`Population, total` and `SP.POP.TOTL`. Long-form files can use `Population`,
`Population Value`, or `Value` as the observation column; when indicator
metadata is present, only the total-population indicator is selected.

Health expenditure exports also use wide year columns or long-form
country/code/year/value observations. Indicator metadata is filtered to
`Current health expenditure (% of GDP)` or `SH.XPD.CHEX.GD.ZS`. Long-form value
columns may be headed `Health Expenditure`, `Health Expenditure Value`, or
`Value`.

## Normalized output

`utils.data_loader.load_world_bank_life_expectancy_data()` returns records with
these columns:

- `country_name`
- `country_code`
- `year` (integer)
- `life_expectancy` (numeric years)

`utils.data_loader.load_latest_world_bank_life_expectancy_data()` returns the
latest non-missing observation for each country using these display columns:

- `Country Name`
- `Country Code`
- `Life Expectancy`
- `Latest Year`

The latest-value loader excludes World Bank aggregate codes and aggregate names
such as World, income groups, and regional groupings.

Country Explorer, Country Comparison, and Rankings call `load_country_data()`
with opt-in World Bank life expectancy, population, and health expenditure
flags. Population records are exposed by `load_world_bank_population_data()`
and `load_latest_world_bank_population_data()`, with normalized columns
`country_name`, `country_code`, `year`, `population` and latest-value columns
`Country Name`, `Country Code`, `Population`, `Latest Year`, respectively.

The pages use the latest non-missing population observation for each country,
exclude aggregate groups, and display the observation year. Matching countries
use World Bank population; unmatched countries keep their existing illustrative
values. The World Bank population replacement is opt-in; callers that do not
request it keep their existing population values.

The health-expenditure loaders normalize records to
`country_name`, `country_code`, `year`, and `health_expenditure`; the latest
loader returns `Country Name`, `Country Code`, `Health Expenditure`, and
`Latest Year`. Country Explorer, Country Comparison, and Rankings display the
value and year. Correlation Analysis adds the indicator as an option and shows
the observation year in the point hover details. Health expenditure is not
included in the GeoHealth Index.

## Validation and fallback

The loader rejects missing country names or codes, invalid or missing years,
missing long-form life expectancy values, non-numeric or non-finite values,
non-positive life expectancy values, and duplicate country-code/year records.
For wide files, missing annual cells are skipped as unreported observations;
invalid non-empty values still raise a clear validation error. Valid records
are sorted by country and year.

If a World Bank file is absent or invalid, its raw loader logs a warning and
raises an error. The opt-in country-data loader records the error and retains
the existing values for that indicator; the relevant pages display a warning
in that fallback case. Invalid files do not partially update the corresponding
indicator.
