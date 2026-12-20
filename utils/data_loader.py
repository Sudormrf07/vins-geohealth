import csv
import logging
import re
from math import isfinite
from pathlib import Path

import pandas as pd


logger = logging.getLogger(__name__)

COUNTRY_COLUMNS = (
    "country",
    "population",
    "life_expectancy",
    "health_expenditure",
    "air_quality",
    "water_access",
    "forest_cover",
    "malaria_prevalence",
    "diabetes_prevalence",
)
NUMERIC_COLUMNS = COUNTRY_COLUMNS[1:]
PERCENTAGE_COLUMNS = (
    "water_access",
    "forest_cover",
    "malaria_prevalence",
    "diabetes_prevalence",
)

SAMPLE_COUNTRY_DATA = (
    {
        "country": "Brazil",
        "population": 212_000_000,
        "life_expectancy": 75.8,
        "health_expenditure": 9.5,
        "air_quality": 12.2,
        "water_access": 98.0,
        "forest_cover": 58.0,
        "malaria_prevalence": 1.1,
        "diabetes_prevalence": 10.6,
    },
    {
        "country": "Ghana",
        "population": 34_000_000,
        "life_expectancy": 64.5,
        "health_expenditure": 4.5,
        "air_quality": 22.8,
        "water_access": 85.0,
        "forest_cover": 21.0,
        "malaria_prevalence": 9.2,
        "diabetes_prevalence": 4.6,
    },
    {
        "country": "India",
        "population": 1_450_000_000,
        "life_expectancy": 72.0,
        "health_expenditure": 3.3,
        "air_quality": 44.6,
        "water_access": 95.0,
        "forest_cover": 24.0,
        "malaria_prevalence": 0.1,
        "diabetes_prevalence": 10.5,
    },
    {
        "country": "Kenya",
        "population": 56_000_000,
        "life_expectancy": 63.6,
        "health_expenditure": 4.5,
        "air_quality": 18.6,
        "water_access": 68.2,
        "forest_cover": 8.0,
        "malaria_prevalence": 8.3,
        "diabetes_prevalence": 3.3,
    },
    {
        "country": "Nigeria",
        "population": 232_000_000,
        "life_expectancy": 54.5,
        "health_expenditure": 3.8,
        "air_quality": 26.1,
        "water_access": 78.1,
        "forest_cover": 10.0,
        "malaria_prevalence": 20.5,
        "diabetes_prevalence": 3.7,
    },
)
_ILLUSTRATIVE_HEALTH_EXPENDITURE_BY_COUNTRY = {
    row["country"].casefold(): row["health_expenditure"] for row in SAMPLE_COUNTRY_DATA
}
_ILLUSTRATIVE_FOREST_COVER_BY_COUNTRY = {
    row["country"].casefold(): row["forest_cover"] for row in SAMPLE_COUNTRY_DATA
}

WORLD_BANK_LIFE_EXPECTANCY_FILENAME = "life_expectancy_world_bank.csv"
WORLD_BANK_POPULATION_FILENAME = "population_world_bank.csv"
WORLD_BANK_HEALTH_EXPENDITURE_FILENAME = "health_expenditure_world_bank.csv"
WORLD_BANK_WATER_ACCESS_FILENAME = "water_access_world_bank.csv"
WORLD_BANK_FOREST_COVER_FILENAME = "forest_cover_world_bank.csv"
OWID_AIR_QUALITY_FILENAME = "air_quality_owid.csv"
WORLD_BANK_LIFE_EXPECTANCY_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "demographics"
    / "real_data"
    / WORLD_BANK_LIFE_EXPECTANCY_FILENAME
)
WORLD_BANK_POPULATION_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "demographics"
    / "real_data"
    / WORLD_BANK_POPULATION_FILENAME
)
WORLD_BANK_HEALTH_EXPENDITURE_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "demographics"
    / "real_data"
    / WORLD_BANK_HEALTH_EXPENDITURE_FILENAME
)
WORLD_BANK_WATER_ACCESS_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "environment"
    / "real_data"
    / WORLD_BANK_WATER_ACCESS_FILENAME
)
WORLD_BANK_FOREST_COVER_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "environment"
    / "real_data"
    / WORLD_BANK_FOREST_COVER_FILENAME
)
OWID_AIR_QUALITY_PATH = (
    Path(__file__).resolve().parents[1]
    / "data"
    / "environment"
    / "real_data"
    / OWID_AIR_QUALITY_FILENAME
)
WORLD_BANK_LIFE_EXPECTANCY_COLUMNS = (
    "country_name",
    "country_code",
    "year",
    "life_expectancy",
)
WORLD_BANK_POPULATION_COLUMNS = (
    "country_name",
    "country_code",
    "year",
    "population",
)
WORLD_BANK_HEALTH_EXPENDITURE_COLUMNS = (
    "country_name",
    "country_code",
    "year",
    "health_expenditure",
)
WORLD_BANK_WATER_ACCESS_COLUMNS = (
    "country_name",
    "country_code",
    "year",
    "water_access",
)
WORLD_BANK_FOREST_COVER_COLUMNS = (
    "country_name",
    "country_code",
    "year",
    "forest_cover",
)
LATEST_LIFE_EXPECTANCY_COLUMNS = (
    "Country Name",
    "Country Code",
    "Life Expectancy",
    "Latest Year",
)
LATEST_POPULATION_COLUMNS = (
    "Country Name",
    "Country Code",
    "Population",
    "Latest Year",
)
LATEST_HEALTH_EXPENDITURE_COLUMNS = (
    "Country Name",
    "Country Code",
    "Health Expenditure",
    "Latest Year",
)
LATEST_WATER_ACCESS_COLUMNS = (
    "Country Name",
    "Country Code",
    "Latest Available Year",
    "Water Access Percentage",
)
LATEST_FOREST_COVER_COLUMNS = (
    "Country Name",
    "Country Code",
    "Latest Available Year",
    "Forest Cover Percentage",
)
OWID_AIR_QUALITY_COLUMNS = (
    "country_name",
    "country_code",
    "year",
    "pm25_value",
)
LATEST_OWID_AIR_QUALITY_COLUMNS = (
    "Country Name",
    "Country Code",
    "Latest Available Year",
    "PM2.5 Value",
)

_WORLD_BANK_AGGREGATE_CODES = frozenset(
    {
        "AFE",
        "AFW",
        "ARB",
        "CEB",
        "CSS",
        "EAP",
        "EAR",
        "EAS",
        "ECA",
        "ECS",
        "EMU",
        "EUU",
        "FCS",
        "HIC",
        "HPC",
        "IBD",
        "IBT",
        "IDA",
        "IDB",
        "IDX",
        "LAC",
        "LCN",
        "LDC",
        "LIC",
        "LMC",
        "LMY",
        "LTE",
        "MEA",
        "MIC",
        "MNA",
        "NAC",
        "OED",
        "OSS",
        "PRE",
        "PSS",
        "PST",
        "SAS",
        "SSA",
        "SSF",
        "SST",
        "TEA",
        "TEC",
        "TLA",
        "TMN",
        "TSA",
        "TSS",
        "UMC",
        "WLD",
        "XZN",
    }
)
_WORLD_BANK_AGGREGATE_NAMES = frozenset(
    {
        "world",
        "high income",
        "low income",
        "upper middle income",
        "lower middle income",
        "middle income",
        "low & middle income",
        "east asia & pacific",
        "europe & central asia",
        "latin america & caribbean",
        "middle east & north africa",
        "north america",
        "south asia",
        "sub-saharan africa",
    }
)

_COUNTRY_NAME_ALIASES = frozenset({"country name", "country", "economy"})
_COUNTRY_CODE_ALIASES = frozenset(
    {"country code", "country iso code", "iso3", "iso3 code", "iso a3"}
)
_YEAR_ALIASES = frozenset({"year", "time", "time period", "period"})
_LIFE_EXPECTANCY_ALIASES = frozenset(
    {
        "life expectancy",
        "life expectancy value",
        "life expectancy at birth",
        "life expectancy at birth total",
        "life expectancy at birth total years",
        "life expectancy at birth years",
        "life expectancy years",
    }
)
_POPULATION_ALIASES = frozenset(
    {
        "population",
        "population value",
        "population total",
        "population total value",
        "population people",
    }
)
_HEALTH_EXPENDITURE_ALIASES = frozenset(
    {
        "health expenditure",
        "health expenditure value",
        "current health expenditure",
        "current health expenditure of gdp",
        "current health expenditure percent of gdp",
        "current health expenditure percentage of gdp",
    }
)
_WATER_ACCESS_ALIASES = frozenset(
    {
        "water access",
        "water access value",
        "water access percentage",
        "basic drinking water services",
        "people using at least basic drinking water services percent of population",
    }
)
_FOREST_COVER_ALIASES = frozenset(
    {
        "forest cover",
        "forest cover value",
        "forest cover percentage",
        "forest area",
        "forest area percent of land area",
        "forest area percentage of land area",
    }
)
_OWID_AIR_QUALITY_ALIASES = frozenset(
    {
        "pm2 5 air pollution mean annual exposure micrograms per cubic meter",
        "pm25 air pollution mean annual exposure micrograms per cubic meter",
        "pm2 5 mean annual exposure",
        "pm25 mean annual exposure",
        "pm2 5 value",
        "pm25 value",
        "air quality",
    }
)
_OWID_AGGREGATE_NAMES = _WORLD_BANK_AGGREGATE_NAMES | frozenset(
    {
        "africa",
        "asia",
        "europe",
        "oceania",
        "south america",
        "central america",
        "european union",
        "world (excluding antarctica)",
    }
)
_HEALTH_EXPENDITURE_INDICATOR_CODE = "SH.XPD.CHEX.GD.ZS"
_WATER_ACCESS_INDICATOR_CODE = "SH.H2O.BASW.ZS"
_FOREST_COVER_INDICATOR_CODE = "AG.LND.FRST.ZS"
_INDICATOR_NAME_ALIASES = frozenset({"indicator name", "indicator"})
_INDICATOR_CODE_ALIASES = frozenset({"indicator code"})
_MISSING_VALUE_MARKERS = frozenset({"", "..", "na", "n/a", "null", "-"})


def _validate_country_data(data: pd.DataFrame) -> pd.DataFrame:
    required_columns = [
        column
        for column in COUNTRY_COLUMNS
        if column not in ("health_expenditure", "forest_cover")
    ]
    missing_columns = [column for column in required_columns if column not in data]
    if missing_columns:
        raise ValueError(
            "Country dataset is missing required columns: "
            + ", ".join(missing_columns)
        )
    if data.empty:
        raise ValueError("Country dataset must contain at least one country.")

    data = data.copy()
    if data["country"].isna().any():
        raise ValueError("Country names must not be empty.")
    data["country"] = data["country"].astype(str).str.strip()
    if data["country"].eq("").any():
        raise ValueError("Country names must not be empty.")
    if "health_expenditure" not in data:
        data["health_expenditure"] = (
            data["country"]
            .str.casefold()
            .map(_ILLUSTRATIVE_HEALTH_EXPENDITURE_BY_COUNTRY)
            .fillna(5.0)
        )
    if "forest_cover" not in data:
        data["forest_cover"] = (
            data["country"]
            .str.casefold()
            .map(_ILLUSTRATIVE_FOREST_COVER_BY_COUNTRY)
            .fillna(30.0)
        )
    data = data.loc[:, COUNTRY_COLUMNS].copy()

    for column in NUMERIC_COLUMNS:
        data[column] = pd.to_numeric(data[column], errors="raise")
        if data[column].isna().any():
            raise ValueError(f"Country dataset contains missing values in {column}.")
        if not data[column].map(lambda value: isfinite(float(value))).all():
            raise ValueError(f"{column} values must be finite.")

    if data["country"].str.casefold().duplicated().any():
        raise ValueError("Country dataset must contain each country only once.")
    if (data["population"] < 0).any():
        raise ValueError("Population values must not be negative.")
    if (data["life_expectancy"] <= 0).any():
        raise ValueError("Life expectancy values must be greater than zero.")
    if (data["health_expenditure"] < 0).any():
        raise ValueError("Health expenditure values must not be negative.")
    if (data["air_quality"] < 0).any():
        raise ValueError("Air quality values must not be negative.")
    for column in PERCENTAGE_COLUMNS:
        if not data[column].between(0, 100).all():
            raise ValueError(f"{column} values must be between 0 and 100.")

    return data.sort_values("country", key=lambda values: values.str.casefold()).reset_index(
        drop=True
    )


def _integrate_latest_world_bank_values(
    country_data: pd.DataFrame,
    latest_data: pd.DataFrame,
    *,
    indicator: str,
    country_value_column: str,
    world_bank_value_column: str,
    world_bank_year_column: str = "Latest Year",
    source: str = "World Bank",
) -> pd.DataFrame:
    latest = latest_data.copy()
    latest["_country_key"] = (
        latest["Country Name"].astype("string").str.strip().str.casefold()
    )
    if latest["_country_key"].duplicated().any():
        raise ValueError(f"{source} {indicator} data has ambiguous country names.")

    integrated = country_data.copy()
    integrated["_country_key"] = (
        integrated["country"].astype("string").str.strip().str.casefold()
    )
    value_by_country = latest.set_index("_country_key")
    matched = integrated["_country_key"].isin(value_by_country.index)
    if not matched.any():
        raise ValueError(
            f"{source} {indicator} data has no countries in common "
            "with the country indicator dataset."
        )

    matched_keys = integrated.loc[matched, "_country_key"]
    integrated.loc[matched, country_value_column] = (
        matched_keys.map(value_by_country[world_bank_value_column]).astype(float)
    )
    years = matched_keys.map(value_by_country[world_bank_year_column]).astype(int)
    latest_years = {
        country: year
        for country, year in zip(integrated.loc[matched, "country"], years)
    }
    real_countries = integrated.loc[matched, "country"].tolist()
    integrated = integrated.drop(columns="_country_key")
    integrated.attrs[f"{country_value_column}_source"] = source
    integrated.attrs[f"{country_value_column}_real_countries"] = real_countries
    integrated.attrs[f"{country_value_column}_latest_years"] = latest_years
    return integrated


def load_country_data(
    data_dir: str | Path | None = None,
    *,
    use_real_world_bank_life_expectancy: bool = False,
    use_real_world_bank_population: bool = False,
    use_real_world_bank_health_expenditure: bool = False,
    use_real_world_bank_water_access: bool = False,
    use_real_world_bank_forest_cover: bool = False,
    use_real_owid_air_quality: bool = False,
) -> pd.DataFrame:
    """Load normalized country indicators, creating an illustrative CSV if needed.

    Real data should be normalized to ``processed/country_indicators.csv`` using
    the columns in ``COUNTRY_COLUMNS``. The bundled fallback is illustrative only.
    World Bank integrations are opt-in to preserve behavior in other analyses
    that continue to use the original country dataset. The water-access option
    replaces the existing value with the latest basic drinking water services
    observation when available. Forest-cover data is similarly opt-in, with
    illustrative values retained when source observations are unavailable.
    OWID PM2.5 data is also opt-in so other callers retain existing values.
    """
    root = (
        Path(data_dir)
        if data_dir is not None
        else Path(__file__).resolve().parents[1] / "data"
    )
    processed_dir = root / "processed"
    country_file = processed_dir / "country_indicators.csv"
    sample_file = processed_dir / "sample_country_indicators.csv"

    if country_file.is_file():
        source_file = country_file
        is_sample_data = False
    else:
        if not sample_file.is_file():
            processed_dir.mkdir(parents=True, exist_ok=True)
            pd.DataFrame(SAMPLE_COUNTRY_DATA, columns=COUNTRY_COLUMNS).to_csv(
                sample_file, index=False
            )
        source_file = sample_file
        is_sample_data = True

    country_data = _validate_country_data(pd.read_csv(source_file))
    country_data.attrs["is_sample_data"] = is_sample_data
    if use_real_world_bank_life_expectancy:
        world_bank_file = (
            root / "demographics" / "real_data" / WORLD_BANK_LIFE_EXPECTANCY_FILENAME
        )
        try:
            latest_data = load_latest_world_bank_life_expectancy_data(world_bank_file)
            country_data = _integrate_latest_world_bank_values(
                country_data,
                latest_data,
                indicator="life expectancy",
                country_value_column="life_expectancy",
                world_bank_value_column="Life Expectancy",
            )
        except (OSError, ValueError) as error:
            logger.warning(
                "World Bank life expectancy is unavailable; using illustrative "
                "values where needed: %s",
                error,
            )
            country_data.attrs["life_expectancy_load_error"] = str(error)
    if use_real_world_bank_population:
        world_bank_file = (
            root / "demographics" / "real_data" / WORLD_BANK_POPULATION_FILENAME
        )
        try:
            latest_data = load_latest_world_bank_population_data(world_bank_file)
            country_data = _integrate_latest_world_bank_values(
                country_data,
                latest_data,
                indicator="population",
                country_value_column="population",
                world_bank_value_column="Population",
            )
        except (OSError, ValueError) as error:
            logger.warning(
                "World Bank population is unavailable; using illustrative "
                "values where needed: %s",
                error,
            )
            country_data.attrs["population_load_error"] = str(error)
    if use_real_world_bank_health_expenditure:
        world_bank_file = (
            root
            / "demographics"
            / "real_data"
            / WORLD_BANK_HEALTH_EXPENDITURE_FILENAME
        )
        try:
            latest_data = load_latest_world_bank_health_expenditure_data(
                world_bank_file
            )
            country_data = _integrate_latest_world_bank_values(
                country_data,
                latest_data,
                indicator="health expenditure",
                country_value_column="health_expenditure",
                world_bank_value_column="Health Expenditure",
            )
        except (OSError, ValueError) as error:
            logger.warning(
                "World Bank health expenditure is unavailable; using illustrative "
                "values where needed: %s",
                error,
            )
            country_data.attrs["health_expenditure_load_error"] = str(error)
    if use_real_world_bank_water_access:
        world_bank_file = (
            root / "environment" / "real_data" / WORLD_BANK_WATER_ACCESS_FILENAME
        )
        try:
            latest_data = load_latest_world_bank_water_access_data(world_bank_file)
            country_data = _integrate_latest_world_bank_values(
                country_data,
                latest_data,
                indicator="basic drinking water services",
                country_value_column="water_access",
                world_bank_value_column="Water Access Percentage",
                world_bank_year_column="Latest Available Year",
            )
        except (OSError, ValueError) as error:
            logger.warning(
                "World Bank water access is unavailable; using illustrative "
                "values where needed: %s",
                error,
            )
            country_data.attrs["water_access_load_error"] = str(error)
    if use_real_world_bank_forest_cover:
        world_bank_file = (
            root / "environment" / "real_data" / WORLD_BANK_FOREST_COVER_FILENAME
        )
        try:
            latest_data = load_latest_world_bank_forest_cover_data(world_bank_file)
            country_data = _integrate_latest_world_bank_values(
                country_data,
                latest_data,
                indicator="forest cover",
                country_value_column="forest_cover",
                world_bank_value_column="Forest Cover Percentage",
                world_bank_year_column="Latest Available Year",
            )
        except (OSError, ValueError) as error:
            logger.warning(
                "World Bank forest cover is unavailable; using illustrative "
                "values where needed: %s",
                error,
            )
            country_data.attrs["forest_cover_load_error"] = str(error)
    if use_real_owid_air_quality:
        air_quality_file = (
            root / "environment" / "real_data" / OWID_AIR_QUALITY_FILENAME
        )
        try:
            latest_data = load_latest_owid_air_quality_data(air_quality_file)
            country_data = _integrate_latest_world_bank_values(
                country_data,
                latest_data,
                indicator="PM2.5 air quality",
                country_value_column="air_quality",
                world_bank_value_column="PM2.5 Value",
                world_bank_year_column="Latest Available Year",
                source="Our World in Data",
            )
        except (OSError, ValueError) as error:
            logger.warning(
                "Our World in Data PM2.5 air quality is unavailable; using "
                "illustrative values where needed: %s",
                error,
            )
            country_data.attrs["air_quality_load_error"] = str(error)
    return country_data


def _normalize_column_name(column: object) -> str:
    normalized = re.sub(r"[^a-z0-9]+", " ", str(column).casefold())
    return " ".join(normalized.split())


def _year_from_header(column: object) -> int | None:
    match = re.fullmatch(
        r"(\d{4})(?:\s*\[\s*YR\1\s*\])?",
        str(column).strip(),
        flags=re.IGNORECASE,
    )
    return int(match.group(1)) if match else None


def _find_header_row(source_file: Path) -> int:
    try:
        with source_file.open(encoding="utf-8-sig", newline="") as csv_file:
            for row_number, row in enumerate(csv.reader(csv_file)):
                if row_number >= 50:
                    break
                normalized = {_normalize_column_name(column) for column in row}
                has_country_name = bool(normalized & _COUNTRY_NAME_ALIASES)
                has_country_code = bool(normalized & _COUNTRY_CODE_ALIASES)
                has_time = bool(normalized & _YEAR_ALIASES) or any(
                    _year_from_header(column) is not None for column in row
                )
                if has_country_name and has_country_code and has_time:
                    year_headers = [
                        year
                        for column in row
                        if (year := _year_from_header(column)) is not None
                    ]
                    if len(year_headers) != len(set(year_headers)):
                        raise ValueError(
                            "World Bank CSV contains multiple columns for the same year."
                        )
                    return row_number
    except UnicodeDecodeError as error:
        raise ValueError(
            "World Bank CSV must use UTF-8 encoding."
        ) from error

    raise ValueError(
        "Could not identify a CSV header containing Country Name, Country Code, "
        "and Year or year columns."
    )


def _find_column(
    data: pd.DataFrame,
    aliases: frozenset[str],
    label: str,
    *,
    required: bool = True,
) -> str | None:
    matches = [
        column
        for column in data.columns
        if _normalize_column_name(column) in aliases
    ]
    if len(matches) > 1:
        raise ValueError(
            f"World Bank CSV has ambiguous {label} columns: "
            + ", ".join(str(column) for column in matches)
            + "."
        )
    if not matches:
        if required:
            raise ValueError(f"World Bank CSV is missing the {label} column.")
        return None
    return str(matches[0])


def _find_life_expectancy_column(data: pd.DataFrame) -> str | None:
    specific_matches = [
        column
        for column in data.columns
        if _normalize_column_name(column) in _LIFE_EXPECTANCY_ALIASES
    ]
    if len(specific_matches) > 1:
        raise ValueError(
            "World Bank CSV has multiple life expectancy value columns: "
            + ", ".join(str(column) for column in specific_matches)
            + "."
        )
    if specific_matches:
        return str(specific_matches[0])
    return _find_column(
        data,
        frozenset({"value"}),
        "Life Expectancy Value",
        required=False,
    )


def _filter_life_expectancy_indicator(
    data: pd.DataFrame,
    indicator_name_column: str | None,
    indicator_code_column: str | None,
) -> pd.DataFrame:
    if indicator_name_column is None and indicator_code_column is None:
        return data

    matches = pd.Series(False, index=data.index)
    if indicator_name_column is not None:
        names = data[indicator_name_column].astype("string").str.strip()
        matches |= names.str.contains("life expectancy", case=False, na=False)
    if indicator_code_column is not None:
        codes = (
            data[indicator_code_column]
            .astype("string")
            .str.casefold()
            .str.replace(r"[^a-z0-9]", "", regex=True)
        )
        matches |= codes.eq("spdynle00in").fillna(False)

    filtered = data.loc[matches].copy()
    if filtered.empty:
        raise ValueError(
            "World Bank CSV contains indicator metadata but no life expectancy "
            "records were found."
        )
    return filtered


def _validated_identifiers(
    data: pd.DataFrame,
    country_name_column: str,
    country_code_column: str,
) -> tuple[pd.Series, pd.Series]:
    country_names = data[country_name_column].astype("string").str.strip()
    if country_names.isna().any() or country_names.eq("").any():
        raise ValueError("Country Name contains missing values.")

    country_codes = (
        data[country_code_column].astype("string").str.strip().str.upper()
    )
    if country_codes.isna().any() or country_codes.eq("").any():
        raise ValueError("Country Code contains missing values.")
    return country_names, country_codes


def _validate_world_bank_life_expectancy_data(data: pd.DataFrame) -> pd.DataFrame:
    missing_columns = [
        column for column in WORLD_BANK_LIFE_EXPECTANCY_COLUMNS if column not in data
    ]
    if missing_columns:
        raise ValueError(
            "World Bank life expectancy records are missing columns: "
            + ", ".join(missing_columns)
            + "."
        )
    if data.empty:
        raise ValueError("World Bank CSV contains no life expectancy observations.")

    country_names, country_codes = _validated_identifiers(
        data, "country_name", "country_code"
    )
    year_strings = data["year"].astype("string").str.strip()
    year_digits = year_strings.str.extract(
        r"^(?:YR)?(\d{4})(?:\.0+)?$", flags=re.IGNORECASE, expand=False
    )
    years = pd.to_numeric(year_digits, errors="coerce")
    if years.isna().any():
        raise ValueError("Year contains missing or invalid four-digit years.")

    raw_values = data["life_expectancy"].astype("string").str.strip()
    missing_values = raw_values.isna() | raw_values.str.casefold().isin(
        _MISSING_VALUE_MARKERS
    )
    if missing_values.any():
        raise ValueError("Life Expectancy Value contains missing values.")
    values = pd.to_numeric(raw_values, errors="coerce")
    if values.isna().any():
        raise ValueError("Life Expectancy Value must contain numeric values.")
    if not values.map(lambda value: isfinite(float(value))).all():
        raise ValueError("Life Expectancy Value must contain finite values.")
    if (values <= 0).any():
        raise ValueError("Life Expectancy Value must be greater than zero.")

    records = pd.DataFrame(
        {
            "country_name": country_names,
            "country_code": country_codes,
            "year": years.astype(int),
            "life_expectancy": values.astype(float),
        },
        index=data.index,
    )
    duplicate_records = records.duplicated(
        subset=["country_code", "year"], keep=False
    )
    if duplicate_records.any():
        examples = (
            records.loc[duplicate_records, ["country_code", "year"]]
            .drop_duplicates()
            .head(3)
            .to_dict(orient="records")
        )
        raise ValueError(
            "Duplicate records found for Country Code and Year: "
            f"{examples}."
        )

    return records.sort_values(
        ["country_name", "year"],
        key=lambda values: (
            values.str.casefold()
            if values.name == "country_name"
            else values
        ),
    ).reset_index(drop=True)


def _parse_world_bank_life_expectancy_csv(
    source_file: Path,
) -> tuple[pd.DataFrame, int]:
    header_row = _find_header_row(source_file)
    try:
        data = pd.read_csv(
            source_file,
            header=header_row,
            dtype="string",
            encoding="utf-8-sig",
            skip_blank_lines=False,
        )
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as error:
        raise ValueError(f"Could not parse World Bank CSV: {error}") from error

    country_name_column = _find_column(data, _COUNTRY_NAME_ALIASES, "Country Name")
    country_code_column = _find_column(data, _COUNTRY_CODE_ALIASES, "Country Code")
    year_column = _find_column(data, _YEAR_ALIASES, "Year", required=False)
    value_column = _find_life_expectancy_column(data)
    indicator_name_column = _find_column(
        data, _INDICATOR_NAME_ALIASES, "Indicator Name", required=False
    )
    indicator_code_column = _find_column(
        data, _INDICATOR_CODE_ALIASES, "Indicator Code", required=False
    )
    data = _filter_life_expectancy_indicator(
        data, indicator_name_column, indicator_code_column
    )

    if year_column is not None and value_column is not None:
        records = data.loc[
            :, [country_name_column, country_code_column, year_column, value_column]
        ].copy()
        records.columns = WORLD_BANK_LIFE_EXPECTANCY_COLUMNS
        raw_values = records["life_expectancy"].astype("string").str.strip()
        missing_values = raw_values.isna() | raw_values.str.casefold().isin(
            _MISSING_VALUE_MARKERS
        )
        skipped_values = int(missing_values.sum())
        records = records.loc[~missing_values].copy()
        return (
            _validate_world_bank_life_expectancy_data(records),
            skipped_values,
        )

    year_columns = [
        (column, year)
        for column in data.columns
        if (year := _year_from_header(column)) is not None
    ]
    if not year_columns:
        raise ValueError(
            "World Bank CSV must contain either Year and Life Expectancy Value "
            "columns or year-named value columns."
        )
    if len({year for _, year in year_columns}) != len(year_columns):
        raise ValueError("World Bank CSV contains multiple columns for the same year.")

    country_names, country_codes = _validated_identifiers(
        data, country_name_column, country_code_column
    )
    records_by_year: list[pd.DataFrame] = []
    skipped_values = 0
    for column, year in year_columns:
        raw_values = data[column].astype("string").str.strip()
        missing_values = raw_values.isna() | raw_values.str.casefold().isin(
            _MISSING_VALUE_MARKERS
        )
        values = pd.to_numeric(raw_values.mask(missing_values), errors="coerce")
        invalid_values = values.isna() & ~missing_values
        if invalid_values.any():
            invalid_value = raw_values.loc[invalid_values].iloc[0]
            raise ValueError(
                f"Life expectancy values for {year} must be numeric; "
                f"found {invalid_value!r}."
            )
        skipped_values += int(missing_values.sum())
        observed_values = ~missing_values
        if observed_values.any():
            records_by_year.append(
                pd.DataFrame(
                    {
                        "country_name": country_names.loc[observed_values],
                        "country_code": country_codes.loc[observed_values],
                        "year": year,
                        "life_expectancy": values.loc[observed_values],
                    }
                )
            )

    if records_by_year:
        records = pd.concat(records_by_year, ignore_index=True)
    else:
        records = pd.DataFrame(columns=WORLD_BANK_LIFE_EXPECTANCY_COLUMNS)
    return _validate_world_bank_life_expectancy_data(records), skipped_values


def load_world_bank_life_expectancy_data(
    data_path: str | Path | None = None,
) -> pd.DataFrame:
    """Load and validate World Bank life expectancy records without merging them.

    Both long-form records and standard World Bank wide year columns are
    normalized to country_name, country_code, year, and life_expectancy.
    """
    source_file = (
        WORLD_BANK_LIFE_EXPECTANCY_PATH
        if data_path is None
        else Path(data_path)
    )
    if not source_file.is_file():
        logger.warning(
            "World Bank life expectancy CSV is unavailable: %s", source_file
        )
        raise FileNotFoundError(
            f"World Bank life expectancy CSV not found: {source_file}"
        )

    logger.info("Loading World Bank life expectancy CSV: %s", source_file)
    try:
        data, skipped_values = _parse_world_bank_life_expectancy_csv(source_file)
    except ValueError as error:
        logger.error(
            "Invalid World Bank life expectancy CSV %s: %s", source_file, error
        )
        raise

    logger.info(
        "Loaded %s World Bank life expectancy observations; skipped %s missing "
        "wide-format values.",
        len(data),
        skipped_values,
    )
    return data


def load_latest_world_bank_life_expectancy_data(
    data_path: str | Path | None = None,
) -> pd.DataFrame:
    """Return each country's latest available life expectancy observation.

    Aggregate regions and income groups are excluded. The output columns are
    ``Country Name``, ``Country Code``, ``Life Expectancy``, and ``Latest Year``.
    """
    observations = load_world_bank_life_expectancy_data(data_path)
    is_aggregate = (
        observations["country_code"].isin(_WORLD_BANK_AGGREGATE_CODES)
        | observations["country_name"]
        .astype("string")
        .str.strip()
        .str.casefold()
        .isin(_WORLD_BANK_AGGREGATE_NAMES)
    )
    countries = observations.loc[~is_aggregate].copy()
    if countries.empty:
        raise ValueError(
            "World Bank CSV contains no country-level life expectancy observations."
        )

    latest = (
        countries.sort_values(["country_code", "year"])
        .drop_duplicates("country_code", keep="last")
        .loc[:, ["country_name", "country_code", "life_expectancy", "year"]]
        .rename(
            columns={
                "country_name": "Country Name",
                "country_code": "Country Code",
                "life_expectancy": "Life Expectancy",
                "year": "Latest Year",
            }
        )
        .sort_values("Country Name", key=lambda values: values.str.casefold())
        .reset_index(drop=True)
    )
    return latest.loc[:, LATEST_LIFE_EXPECTANCY_COLUMNS]


def _find_population_column(data: pd.DataFrame) -> str | None:
    specific_matches = [
        column
        for column in data.columns
        if _normalize_column_name(column) in _POPULATION_ALIASES
    ]
    if len(specific_matches) > 1:
        raise ValueError(
            "World Bank CSV has multiple population value columns: "
            + ", ".join(str(column) for column in specific_matches)
            + "."
        )
    if specific_matches:
        return str(specific_matches[0])
    return _find_column(
        data,
        frozenset({"value"}),
        "Population Value",
        required=False,
    )


def _filter_population_indicator(
    data: pd.DataFrame,
    indicator_name_column: str | None,
    indicator_code_column: str | None,
) -> pd.DataFrame:
    if indicator_name_column is None and indicator_code_column is None:
        return data

    matches = pd.Series(False, index=data.index)
    if indicator_name_column is not None:
        names = data[indicator_name_column].map(_normalize_column_name)
        matches |= names.isin({"population", "population total"})
    if indicator_code_column is not None:
        codes = (
            data[indicator_code_column]
            .astype("string")
            .str.casefold()
            .str.replace(r"[^a-z0-9]", "", regex=True)
        )
        matches |= codes.eq("sppoptotl").fillna(False)

    filtered = data.loc[matches].copy()
    if filtered.empty:
        raise ValueError(
            "World Bank CSV contains indicator metadata but no population "
            "records were found."
        )
    return filtered


def _validate_world_bank_population_data(data: pd.DataFrame) -> pd.DataFrame:
    missing_columns = [
        column for column in WORLD_BANK_POPULATION_COLUMNS if column not in data
    ]
    if missing_columns:
        raise ValueError(
            "World Bank population records are missing columns: "
            + ", ".join(missing_columns)
            + "."
        )
    if data.empty:
        raise ValueError("World Bank CSV contains no population observations.")

    country_names, country_codes = _validated_identifiers(
        data, "country_name", "country_code"
    )
    year_strings = data["year"].astype("string").str.strip()
    year_digits = year_strings.str.extract(
        r"^(?:YR)?(\d{4})(?:\.0+)?$", flags=re.IGNORECASE, expand=False
    )
    years = pd.to_numeric(year_digits, errors="coerce")
    if years.isna().any():
        raise ValueError("Year contains missing or invalid four-digit years.")

    raw_values = data["population"].astype("string").str.strip()
    missing_values = raw_values.isna() | raw_values.str.casefold().isin(
        _MISSING_VALUE_MARKERS
    )
    if missing_values.any():
        raise ValueError("Population Value contains missing values.")
    values = pd.to_numeric(raw_values, errors="coerce")
    if values.isna().any():
        raise ValueError("Population Value must contain numeric values.")
    if not values.map(lambda value: isfinite(float(value))).all():
        raise ValueError("Population Value must contain finite values.")
    if (values <= 0).any():
        raise ValueError("Population Value must be greater than zero.")

    records = pd.DataFrame(
        {
            "country_name": country_names,
            "country_code": country_codes,
            "year": years.astype(int),
            "population": values.astype(float),
        },
        index=data.index,
    )
    duplicate_records = records.duplicated(
        subset=["country_code", "year"], keep=False
    )
    if duplicate_records.any():
        examples = (
            records.loc[duplicate_records, ["country_code", "year"]]
            .drop_duplicates()
            .head(3)
            .to_dict(orient="records")
        )
        raise ValueError(
            "Duplicate records found for Country Code and Year: "
            f"{examples}."
        )

    return records.sort_values(
        ["country_name", "year"],
        key=lambda values: (
            values.str.casefold()
            if values.name == "country_name"
            else values
        ),
    ).reset_index(drop=True)


def _parse_world_bank_population_csv(source_file: Path) -> tuple[pd.DataFrame, int]:
    header_row = _find_header_row(source_file)
    try:
        data = pd.read_csv(
            source_file,
            header=header_row,
            dtype="string",
            encoding="utf-8-sig",
            skip_blank_lines=False,
        )
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as error:
        raise ValueError(f"Could not parse World Bank CSV: {error}") from error

    country_name_column = _find_column(data, _COUNTRY_NAME_ALIASES, "Country Name")
    country_code_column = _find_column(data, _COUNTRY_CODE_ALIASES, "Country Code")
    year_column = _find_column(data, _YEAR_ALIASES, "Year", required=False)
    value_column = _find_population_column(data)
    indicator_name_column = _find_column(
        data, _INDICATOR_NAME_ALIASES, "Indicator Name", required=False
    )
    indicator_code_column = _find_column(
        data, _INDICATOR_CODE_ALIASES, "Indicator Code", required=False
    )
    data = _filter_population_indicator(
        data, indicator_name_column, indicator_code_column
    )

    if year_column is not None and value_column is not None:
        records = data.loc[
            :, [country_name_column, country_code_column, year_column, value_column]
        ].copy()
        records.columns = WORLD_BANK_POPULATION_COLUMNS
        raw_values = records["population"].astype("string").str.strip()
        missing_values = raw_values.isna() | raw_values.str.casefold().isin(
            _MISSING_VALUE_MARKERS
        )
        skipped_values = int(missing_values.sum())
        records = records.loc[~missing_values].copy()
        return _validate_world_bank_population_data(records), skipped_values

    year_columns = [
        (column, year)
        for column in data.columns
        if (year := _year_from_header(column)) is not None
    ]
    if not year_columns:
        raise ValueError(
            "World Bank CSV must contain either Year and Population Value "
            "columns or year-named value columns."
        )
    if len({year for _, year in year_columns}) != len(year_columns):
        raise ValueError("World Bank CSV contains multiple columns for the same year.")

    country_names, country_codes = _validated_identifiers(
        data, country_name_column, country_code_column
    )
    records_by_year: list[pd.DataFrame] = []
    skipped_values = 0
    for column, year in year_columns:
        raw_values = data[column].astype("string").str.strip()
        missing_values = raw_values.isna() | raw_values.str.casefold().isin(
            _MISSING_VALUE_MARKERS
        )
        values = pd.to_numeric(raw_values.mask(missing_values), errors="coerce")
        invalid_values = values.isna() & ~missing_values
        if invalid_values.any():
            invalid_value = raw_values.loc[invalid_values].iloc[0]
            raise ValueError(
                f"Population values for {year} must be numeric; "
                f"found {invalid_value!r}."
            )
        skipped_values += int(missing_values.sum())
        observed_values = ~missing_values
        if observed_values.any():
            records_by_year.append(
                pd.DataFrame(
                    {
                        "country_name": country_names.loc[observed_values],
                        "country_code": country_codes.loc[observed_values],
                        "year": year,
                        "population": values.loc[observed_values],
                    }
                )
            )

    if records_by_year:
        records = pd.concat(records_by_year, ignore_index=True)
    else:
        records = pd.DataFrame(columns=WORLD_BANK_POPULATION_COLUMNS)
    return _validate_world_bank_population_data(records), skipped_values


def load_world_bank_population_data(
    data_path: str | Path | None = None,
) -> pd.DataFrame:
    """Load and validate World Bank population observations without merging them."""
    source_file = WORLD_BANK_POPULATION_PATH if data_path is None else Path(data_path)
    if not source_file.is_file():
        logger.warning("World Bank population CSV is unavailable: %s", source_file)
        raise FileNotFoundError(
            f"World Bank population CSV not found: {source_file}"
        )

    logger.info("Loading World Bank population CSV: %s", source_file)
    try:
        data, skipped_values = _parse_world_bank_population_csv(source_file)
    except ValueError as error:
        logger.error(
            "Invalid World Bank population CSV %s: %s", source_file, error
        )
        raise

    logger.info(
        "Loaded %s World Bank population observations; skipped %s missing "
        "wide-format values.",
        len(data),
        skipped_values,
    )
    return data


def load_latest_world_bank_population_data(
    data_path: str | Path | None = None,
) -> pd.DataFrame:
    """Return each country's latest available population and its data year."""
    observations = load_world_bank_population_data(data_path)
    is_aggregate = (
        observations["country_code"].isin(_WORLD_BANK_AGGREGATE_CODES)
        | observations["country_name"]
        .astype("string")
        .str.strip()
        .str.casefold()
        .isin(_WORLD_BANK_AGGREGATE_NAMES)
    )
    countries = observations.loc[~is_aggregate].copy()
    if countries.empty:
        raise ValueError(
            "World Bank CSV contains no country-level population observations."
        )

    latest = (
        countries.sort_values(["country_code", "year"])
        .drop_duplicates("country_code", keep="last")
        .loc[:, ["country_name", "country_code", "population", "year"]]
        .rename(
            columns={
                "country_name": "Country Name",
                "country_code": "Country Code",
                "population": "Population",
                "year": "Latest Year",
            }
        )
        .sort_values("Country Name", key=lambda values: values.str.casefold())
        .reset_index(drop=True)
    )
    return latest.loc[:, LATEST_POPULATION_COLUMNS]


def _find_health_expenditure_column(data: pd.DataFrame) -> str | None:
    matches = [
        column
        for column in data.columns
        if _normalize_column_name(column) in _HEALTH_EXPENDITURE_ALIASES
    ]
    if len(matches) > 1:
        raise ValueError(
            "World Bank CSV has multiple health expenditure value columns: "
            + ", ".join(str(column) for column in matches)
            + "."
        )
    if matches:
        return str(matches[0])
    return _find_column(
        data,
        frozenset({"value"}),
        "Health Expenditure Value",
        required=False,
    )


def _filter_health_expenditure_indicator(
    data: pd.DataFrame,
    indicator_name_column: str | None,
    indicator_code_column: str | None,
) -> pd.DataFrame:
    if indicator_name_column is None and indicator_code_column is None:
        return data

    matches = pd.Series(False, index=data.index)
    if indicator_name_column is not None:
        names = data[indicator_name_column].map(_normalize_column_name)
        matches |= names.eq("current health expenditure of gdp").fillna(False)
    if indicator_code_column is not None:
        codes = (
            data[indicator_code_column]
            .astype("string")
            .str.casefold()
            .str.replace(r"[^a-z0-9]", "", regex=True)
        )
        expected_code = re.sub(
            r"[^a-z0-9]", "", _HEALTH_EXPENDITURE_INDICATOR_CODE.casefold()
        )
        matches |= codes.eq(expected_code).fillna(False)

    filtered = data.loc[matches].copy()
    if filtered.empty:
        raise ValueError(
            "World Bank CSV contains indicator metadata but no current health "
            "expenditure records were found."
        )
    return filtered


def _validate_world_bank_health_expenditure_data(data: pd.DataFrame) -> pd.DataFrame:
    missing_columns = [
        column
        for column in WORLD_BANK_HEALTH_EXPENDITURE_COLUMNS
        if column not in data
    ]
    if missing_columns:
        raise ValueError(
            "World Bank health expenditure records are missing columns: "
            + ", ".join(missing_columns)
            + "."
        )
    if data.empty:
        raise ValueError(
            "World Bank CSV contains no health expenditure observations."
        )

    country_names, country_codes = _validated_identifiers(
        data, "country_name", "country_code"
    )
    year_strings = data["year"].astype("string").str.strip()
    year_digits = year_strings.str.extract(
        r"^(?:YR)?(\d{4})(?:\.0+)?$", flags=re.IGNORECASE, expand=False
    )
    years = pd.to_numeric(year_digits, errors="coerce")
    if years.isna().any():
        raise ValueError("Year contains missing or invalid four-digit years.")

    raw_values = data["health_expenditure"].astype("string").str.strip()
    missing_values = raw_values.isna() | raw_values.str.casefold().isin(
        _MISSING_VALUE_MARKERS
    )
    if missing_values.any():
        raise ValueError("Health Expenditure Value contains missing values.")
    values = pd.to_numeric(raw_values, errors="coerce")
    if values.isna().any():
        raise ValueError("Health Expenditure Value must contain numeric values.")
    if not values.map(lambda value: isfinite(float(value))).all():
        raise ValueError("Health Expenditure Value must contain finite values.")
    if (values < 0).any():
        raise ValueError("Health Expenditure Value must not be negative.")

    records = pd.DataFrame(
        {
            "country_name": country_names,
            "country_code": country_codes,
            "year": years.astype(int),
            "health_expenditure": values.astype(float),
        },
        index=data.index,
    )
    duplicate_records = records.duplicated(
        subset=["country_code", "year"], keep=False
    )
    if duplicate_records.any():
        examples = (
            records.loc[duplicate_records, ["country_code", "year"]]
            .drop_duplicates()
            .head(3)
            .to_dict(orient="records")
        )
        raise ValueError(
            "Duplicate records found for Country Code and Year: "
            f"{examples}."
        )

    return records.sort_values(
        ["country_name", "year"],
        key=lambda values: (
            values.str.casefold()
            if values.name == "country_name"
            else values
        ),
    ).reset_index(drop=True)


def _parse_world_bank_health_expenditure_csv(
    source_file: Path,
) -> tuple[pd.DataFrame, int]:
    header_row = _find_header_row(source_file)
    try:
        data = pd.read_csv(
            source_file,
            header=header_row,
            dtype="string",
            encoding="utf-8-sig",
            skip_blank_lines=False,
        )
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as error:
        raise ValueError(f"Could not parse World Bank CSV: {error}") from error

    country_name_column = _find_column(data, _COUNTRY_NAME_ALIASES, "Country Name")
    country_code_column = _find_column(data, _COUNTRY_CODE_ALIASES, "Country Code")
    year_column = _find_column(data, _YEAR_ALIASES, "Year", required=False)
    value_column = _find_health_expenditure_column(data)
    indicator_name_column = _find_column(
        data, _INDICATOR_NAME_ALIASES, "Indicator Name", required=False
    )
    indicator_code_column = _find_column(
        data, _INDICATOR_CODE_ALIASES, "Indicator Code", required=False
    )
    data = _filter_health_expenditure_indicator(
        data, indicator_name_column, indicator_code_column
    )

    if year_column is not None and value_column is not None:
        records = data.loc[
            :, [country_name_column, country_code_column, year_column, value_column]
        ].copy()
        records.columns = WORLD_BANK_HEALTH_EXPENDITURE_COLUMNS
        raw_values = records["health_expenditure"].astype("string").str.strip()
        missing_values = raw_values.isna() | raw_values.str.casefold().isin(
            _MISSING_VALUE_MARKERS
        )
        skipped_values = int(missing_values.sum())
        records = records.loc[~missing_values].copy()
        return (
            _validate_world_bank_health_expenditure_data(records),
            skipped_values,
        )

    year_columns = [
        (column, year)
        for column in data.columns
        if (year := _year_from_header(column)) is not None
    ]
    if not year_columns:
        raise ValueError(
            "World Bank CSV must contain either Year and Health Expenditure Value "
            "columns or year-named value columns."
        )
    if len({year for _, year in year_columns}) != len(year_columns):
        raise ValueError("World Bank CSV contains multiple columns for the same year.")

    country_names, country_codes = _validated_identifiers(
        data, country_name_column, country_code_column
    )
    records_by_year: list[pd.DataFrame] = []
    skipped_values = 0
    for column, year in year_columns:
        raw_values = data[column].astype("string").str.strip()
        missing_values = raw_values.isna() | raw_values.str.casefold().isin(
            _MISSING_VALUE_MARKERS
        )
        values = pd.to_numeric(raw_values.mask(missing_values), errors="coerce")
        invalid_values = values.isna() & ~missing_values
        if invalid_values.any():
            invalid_value = raw_values.loc[invalid_values].iloc[0]
            raise ValueError(
                f"Health expenditure values for {year} must be numeric; "
                f"found {invalid_value!r}."
            )
        skipped_values += int(missing_values.sum())
        observed_values = ~missing_values
        if observed_values.any():
            records_by_year.append(
                pd.DataFrame(
                    {
                        "country_name": country_names.loc[observed_values],
                        "country_code": country_codes.loc[observed_values],
                        "year": year,
                        "health_expenditure": values.loc[observed_values],
                    }
                )
            )

    if records_by_year:
        records = pd.concat(records_by_year, ignore_index=True)
    else:
        records = pd.DataFrame(columns=WORLD_BANK_HEALTH_EXPENDITURE_COLUMNS)
    return _validate_world_bank_health_expenditure_data(records), skipped_values


def load_world_bank_health_expenditure_data(
    data_path: str | Path | None = None,
) -> pd.DataFrame:
    """Load and validate World Bank current health expenditure observations."""
    source_file = (
        WORLD_BANK_HEALTH_EXPENDITURE_PATH if data_path is None else Path(data_path)
    )
    if not source_file.is_file():
        logger.warning(
            "World Bank health expenditure CSV is unavailable: %s", source_file
        )
        raise FileNotFoundError(
            f"World Bank health expenditure CSV not found: {source_file}"
        )

    logger.info("Loading World Bank health expenditure CSV: %s", source_file)
    try:
        data, skipped_values = _parse_world_bank_health_expenditure_csv(source_file)
    except ValueError as error:
        logger.error(
            "Invalid World Bank health expenditure CSV %s: %s", source_file, error
        )
        raise

    logger.info(
        "Loaded %s World Bank health expenditure observations; skipped %s missing "
        "wide-format values.",
        len(data),
        skipped_values,
    )
    return data


def load_latest_world_bank_health_expenditure_data(
    data_path: str | Path | None = None,
) -> pd.DataFrame:
    """Return each country's latest health expenditure value and observation year."""
    observations = load_world_bank_health_expenditure_data(data_path)
    is_aggregate = (
        observations["country_code"].isin(_WORLD_BANK_AGGREGATE_CODES)
        | observations["country_name"]
        .astype("string")
        .str.strip()
        .str.casefold()
        .isin(_WORLD_BANK_AGGREGATE_NAMES)
    )
    countries = observations.loc[~is_aggregate].copy()
    if countries.empty:
        raise ValueError(
            "World Bank CSV contains no country-level health expenditure "
            "observations."
        )

    latest = (
        countries.sort_values(["country_code", "year"])
        .drop_duplicates("country_code", keep="last")
        .loc[
            :,
            ["country_name", "country_code", "health_expenditure", "year"],
        ]
        .rename(
            columns={
                "country_name": "Country Name",
                "country_code": "Country Code",
                "health_expenditure": "Health Expenditure",
                "year": "Latest Year",
            }
        )
        .sort_values("Country Name", key=lambda values: values.str.casefold())
        .reset_index(drop=True)
    )
    return latest.loc[:, LATEST_HEALTH_EXPENDITURE_COLUMNS]


def _find_water_access_column(data: pd.DataFrame) -> str | None:
    specific_matches = [
        column
        for column in data.columns
        if _normalize_column_name(column) in _WATER_ACCESS_ALIASES
    ]
    if len(specific_matches) > 1:
        raise ValueError(
            "World Bank CSV has multiple water access value columns: "
            + ", ".join(str(column) for column in specific_matches)
            + "."
        )
    if specific_matches:
        return str(specific_matches[0])
    return _find_column(
        data,
        frozenset({"value"}),
        "Water Access Percentage",
        required=False,
    )


def _filter_water_access_indicator(
    data: pd.DataFrame,
    indicator_name_column: str | None,
    indicator_code_column: str | None,
) -> pd.DataFrame:
    if indicator_name_column is None and indicator_code_column is None:
        return data

    name_matches = pd.Series(False, index=data.index)
    if indicator_name_column is not None:
        names = data[indicator_name_column].map(_normalize_column_name)
        name_matches = names.isin(_WATER_ACCESS_ALIASES)
    if indicator_code_column is not None:
        codes = (
            data[indicator_code_column]
            .astype("string")
            .str.casefold()
            .str.replace(r"[^a-z0-9]", "", regex=True)
        )
        expected_code = re.sub(
            r"[^a-z0-9]", "", _WATER_ACCESS_INDICATOR_CODE.casefold()
        )
        code_matches = codes.eq(expected_code).fillna(False)
        missing_codes = codes.isna() | codes.eq("").fillna(False)
        matches = code_matches | (missing_codes & name_matches)
    else:
        matches = name_matches

    filtered = data.loc[matches].copy()
    if filtered.empty:
        raise ValueError(
            "World Bank CSV contains indicator metadata but no basic drinking "
            "water services records were found."
        )
    return filtered


def _validate_world_bank_water_access_data(data: pd.DataFrame) -> pd.DataFrame:
    missing_columns = [
        column for column in WORLD_BANK_WATER_ACCESS_COLUMNS if column not in data
    ]
    if missing_columns:
        raise ValueError(
            "World Bank water access records are missing columns: "
            + ", ".join(missing_columns)
            + "."
        )
    if data.empty:
        raise ValueError("World Bank CSV contains no water access observations.")

    country_names, country_codes = _validated_identifiers(
        data, "country_name", "country_code"
    )
    year_strings = data["year"].astype("string").str.strip()
    year_digits = year_strings.str.extract(
        r"^(?:YR)?(\d{4})(?:\.0+)?$", flags=re.IGNORECASE, expand=False
    )
    years = pd.to_numeric(year_digits, errors="coerce")
    if years.isna().any():
        raise ValueError("Year contains missing or invalid four-digit years.")

    raw_values = data["water_access"].astype("string").str.strip()
    missing_values = raw_values.isna() | raw_values.str.casefold().isin(
        _MISSING_VALUE_MARKERS
    )
    if missing_values.any():
        raise ValueError("Water Access Percentage contains missing values.")
    values = pd.to_numeric(raw_values, errors="coerce")
    if values.isna().any():
        raise ValueError("Water Access Percentage must contain numeric values.")
    if not values.map(lambda value: isfinite(float(value))).all():
        raise ValueError("Water Access Percentage must contain finite values.")
    if not values.between(0, 100).all():
        raise ValueError("Water Access Percentage must be between 0 and 100.")

    records = pd.DataFrame(
        {
            "country_name": country_names,
            "country_code": country_codes,
            "year": years.astype(int),
            "water_access": values.astype(float),
        },
        index=data.index,
    )
    duplicate_records = records.duplicated(
        subset=["country_code", "year"], keep=False
    )
    if duplicate_records.any():
        examples = (
            records.loc[duplicate_records, ["country_code", "year"]]
            .drop_duplicates()
            .head(3)
            .to_dict(orient="records")
        )
        raise ValueError(
            "Duplicate records found for Country Code and Year: "
            f"{examples}."
        )

    return records.sort_values(
        ["country_name", "year"],
        key=lambda values: (
            values.str.casefold()
            if values.name == "country_name"
            else values
        ),
    ).reset_index(drop=True)


def _parse_world_bank_water_access_csv(
    source_file: Path,
) -> tuple[pd.DataFrame, int]:
    header_row = _find_header_row(source_file)
    try:
        data = pd.read_csv(
            source_file,
            header=header_row,
            dtype="string",
            encoding="utf-8-sig",
            skip_blank_lines=False,
        )
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as error:
        raise ValueError(f"Could not parse World Bank CSV: {error}") from error

    country_name_column = _find_column(data, _COUNTRY_NAME_ALIASES, "Country Name")
    country_code_column = _find_column(data, _COUNTRY_CODE_ALIASES, "Country Code")
    year_column = _find_column(data, _YEAR_ALIASES, "Year", required=False)
    value_column = _find_water_access_column(data)
    indicator_name_column = _find_column(
        data, _INDICATOR_NAME_ALIASES, "Indicator Name", required=False
    )
    indicator_code_column = _find_column(
        data, _INDICATOR_CODE_ALIASES, "Indicator Code", required=False
    )
    data = _filter_water_access_indicator(
        data, indicator_name_column, indicator_code_column
    )

    if year_column is not None and value_column is not None:
        records = data.loc[
            :, [country_name_column, country_code_column, year_column, value_column]
        ].copy()
        records.columns = WORLD_BANK_WATER_ACCESS_COLUMNS
        raw_values = records["water_access"].astype("string").str.strip()
        missing_values = raw_values.isna() | raw_values.str.casefold().isin(
            _MISSING_VALUE_MARKERS
        )
        skipped_values = int(missing_values.sum())
        records = records.loc[~missing_values].copy()
        return _validate_world_bank_water_access_data(records), skipped_values

    year_columns = [
        (column, year)
        for column in data.columns
        if (year := _year_from_header(column)) is not None
    ]
    if not year_columns:
        raise ValueError(
            "World Bank CSV must contain either Year and Water Access Percentage "
            "columns or year-named value columns."
        )
    if len({year for _, year in year_columns}) != len(year_columns):
        raise ValueError("World Bank CSV contains multiple columns for the same year.")

    country_names, country_codes = _validated_identifiers(
        data, country_name_column, country_code_column
    )
    records_by_year: list[pd.DataFrame] = []
    skipped_values = 0
    for column, year in year_columns:
        raw_values = data[column].astype("string").str.strip()
        missing_values = raw_values.isna() | raw_values.str.casefold().isin(
            _MISSING_VALUE_MARKERS
        )
        values = pd.to_numeric(raw_values.mask(missing_values), errors="coerce")
        invalid_values = values.isna() & ~missing_values
        if invalid_values.any():
            invalid_value = raw_values.loc[invalid_values].iloc[0]
            raise ValueError(
                f"Water access values for {year} must be numeric; "
                f"found {invalid_value!r}."
            )
        skipped_values += int(missing_values.sum())
        observed_values = ~missing_values
        if observed_values.any():
            records_by_year.append(
                pd.DataFrame(
                    {
                        "country_name": country_names.loc[observed_values],
                        "country_code": country_codes.loc[observed_values],
                        "year": year,
                        "water_access": values.loc[observed_values],
                    }
                )
            )

    if records_by_year:
        records = pd.concat(records_by_year, ignore_index=True)
    else:
        records = pd.DataFrame(columns=WORLD_BANK_WATER_ACCESS_COLUMNS)
    return _validate_world_bank_water_access_data(records), skipped_values


def load_world_bank_water_access_data(
    data_path: str | Path | None = None,
) -> pd.DataFrame:
    """Load and validate World Bank basic drinking water access observations."""
    source_file = (
        WORLD_BANK_WATER_ACCESS_PATH if data_path is None else Path(data_path)
    )
    if not source_file.is_file():
        logger.warning("World Bank water access CSV is unavailable: %s", source_file)
        raise FileNotFoundError(
            f"World Bank water access CSV not found: {source_file}"
        )

    logger.info("Loading World Bank water access CSV: %s", source_file)
    try:
        data, skipped_values = _parse_world_bank_water_access_csv(source_file)
    except ValueError as error:
        logger.error("Invalid World Bank water access CSV %s: %s", source_file, error)
        raise

    logger.info(
        "Loaded %s World Bank water access observations; skipped %s missing "
        "wide-format values.",
        len(data),
        skipped_values,
    )
    return data


def load_latest_world_bank_water_access_data(
    data_path: str | Path | None = None,
) -> pd.DataFrame:
    """Return each country's latest available water access value and data year."""
    observations = load_world_bank_water_access_data(data_path)
    is_aggregate = (
        observations["country_code"].isin(_WORLD_BANK_AGGREGATE_CODES)
        | observations["country_name"]
        .astype("string")
        .str.strip()
        .str.casefold()
        .isin(_WORLD_BANK_AGGREGATE_NAMES)
    )
    countries = observations.loc[~is_aggregate].copy()
    if countries.empty:
        raise ValueError(
            "World Bank CSV contains no country-level water access observations."
        )

    latest = (
        countries.sort_values(["country_code", "year"])
        .drop_duplicates("country_code", keep="last")
        .loc[:, ["country_name", "country_code", "year", "water_access"]]
        .rename(
            columns={
                "country_name": "Country Name",
                "country_code": "Country Code",
                "year": "Latest Available Year",
                "water_access": "Water Access Percentage",
            }
        )
        .sort_values("Country Name", key=lambda values: values.str.casefold())
        .reset_index(drop=True)
    )
    return latest.loc[:, LATEST_WATER_ACCESS_COLUMNS]


def _find_forest_cover_column(data: pd.DataFrame) -> str | None:
    specific_matches = [
        column
        for column in data.columns
        if _normalize_column_name(column) in _FOREST_COVER_ALIASES
    ]
    if len(specific_matches) > 1:
        raise ValueError(
            "World Bank CSV has multiple forest cover value columns: "
            + ", ".join(str(column) for column in specific_matches)
            + "."
        )
    if specific_matches:
        return str(specific_matches[0])
    return _find_column(
        data,
        frozenset({"value"}),
        "Forest Cover Percentage",
        required=False,
    )


def _filter_forest_cover_indicator(
    data: pd.DataFrame,
    indicator_name_column: str | None,
    indicator_code_column: str | None,
) -> pd.DataFrame:
    if indicator_name_column is None and indicator_code_column is None:
        return data

    name_matches = pd.Series(False, index=data.index)
    if indicator_name_column is not None:
        names = data[indicator_name_column].map(_normalize_column_name)
        name_matches = names.isin(_FOREST_COVER_ALIASES)
    if indicator_code_column is not None:
        codes = (
            data[indicator_code_column]
            .astype("string")
            .str.casefold()
            .str.replace(r"[^a-z0-9]", "", regex=True)
        )
        expected_code = re.sub(
            r"[^a-z0-9]", "", _FOREST_COVER_INDICATOR_CODE.casefold()
        )
        code_matches = codes.eq(expected_code).fillna(False)
        missing_codes = codes.isna() | codes.eq("").fillna(False)
        matches = code_matches | (missing_codes & name_matches)
    else:
        matches = name_matches

    filtered = data.loc[matches].copy()
    if filtered.empty:
        raise ValueError(
            "World Bank CSV contains indicator metadata but no forest area "
            "records were found."
        )
    return filtered


def _validate_world_bank_forest_cover_data(data: pd.DataFrame) -> pd.DataFrame:
    missing_columns = [
        column for column in WORLD_BANK_FOREST_COVER_COLUMNS if column not in data
    ]
    if missing_columns:
        raise ValueError(
            "World Bank forest cover records are missing columns: "
            + ", ".join(missing_columns)
            + "."
        )
    if data.empty:
        raise ValueError("World Bank CSV contains no forest cover observations.")

    country_names, country_codes = _validated_identifiers(
        data, "country_name", "country_code"
    )
    year_strings = data["year"].astype("string").str.strip()
    year_digits = year_strings.str.extract(
        r"^(?:YR)?(\d{4})(?:\.0+)?$", flags=re.IGNORECASE, expand=False
    )
    years = pd.to_numeric(year_digits, errors="coerce")
    if years.isna().any():
        raise ValueError("Year contains missing or invalid four-digit years.")

    raw_values = data["forest_cover"].astype("string").str.strip()
    missing_values = raw_values.isna() | raw_values.str.casefold().isin(
        _MISSING_VALUE_MARKERS
    )
    if missing_values.any():
        raise ValueError("Forest Cover Percentage contains missing values.")
    values = pd.to_numeric(raw_values, errors="coerce")
    if values.isna().any():
        raise ValueError("Forest Cover Percentage must contain numeric values.")
    if not values.map(lambda value: isfinite(float(value))).all():
        raise ValueError("Forest Cover Percentage must contain finite values.")
    if not values.between(0, 100).all():
        raise ValueError("Forest Cover Percentage must be between 0 and 100.")

    records = pd.DataFrame(
        {
            "country_name": country_names,
            "country_code": country_codes,
            "year": years.astype(int),
            "forest_cover": values.astype(float),
        },
        index=data.index,
    )
    duplicate_records = records.duplicated(
        subset=["country_code", "year"], keep=False
    )
    if duplicate_records.any():
        examples = (
            records.loc[duplicate_records, ["country_code", "year"]]
            .drop_duplicates()
            .head(3)
            .to_dict(orient="records")
        )
        raise ValueError(
            "Duplicate records found for Country Code and Year: "
            f"{examples}."
        )

    return records.sort_values(
        ["country_name", "year"],
        key=lambda values: (
            values.str.casefold()
            if values.name == "country_name"
            else values
        ),
    ).reset_index(drop=True)


def _parse_world_bank_forest_cover_csv(
    source_file: Path,
) -> tuple[pd.DataFrame, int]:
    header_row = _find_header_row(source_file)
    try:
        data = pd.read_csv(
            source_file,
            header=header_row,
            dtype="string",
            encoding="utf-8-sig",
            skip_blank_lines=False,
        )
    except (pd.errors.EmptyDataError, pd.errors.ParserError) as error:
        raise ValueError(f"Could not parse World Bank CSV: {error}") from error

    country_name_column = _find_column(data, _COUNTRY_NAME_ALIASES, "Country Name")
    country_code_column = _find_column(data, _COUNTRY_CODE_ALIASES, "Country Code")
    year_column = _find_column(data, _YEAR_ALIASES, "Year", required=False)
    value_column = _find_forest_cover_column(data)
    indicator_name_column = _find_column(
        data, _INDICATOR_NAME_ALIASES, "Indicator Name", required=False
    )
    indicator_code_column = _find_column(
        data, _INDICATOR_CODE_ALIASES, "Indicator Code", required=False
    )
    data = _filter_forest_cover_indicator(
        data, indicator_name_column, indicator_code_column
    )

    if year_column is not None and value_column is not None:
        records = data.loc[
            :, [country_name_column, country_code_column, year_column, value_column]
        ].copy()
        records.columns = WORLD_BANK_FOREST_COVER_COLUMNS
        raw_values = records["forest_cover"].astype("string").str.strip()
        missing_values = raw_values.isna() | raw_values.str.casefold().isin(
            _MISSING_VALUE_MARKERS
        )
        skipped_values = int(missing_values.sum())
        records = records.loc[~missing_values].copy()
        return _validate_world_bank_forest_cover_data(records), skipped_values

    year_columns = [
        (column, year)
        for column in data.columns
        if (year := _year_from_header(column)) is not None
    ]
    if not year_columns:
        raise ValueError(
            "World Bank CSV must contain either Year and Forest Cover Percentage "
            "columns or year-named value columns."
        )
    if len({year for _, year in year_columns}) != len(year_columns):
        raise ValueError("World Bank CSV contains multiple columns for the same year.")

    country_names, country_codes = _validated_identifiers(
        data, country_name_column, country_code_column
    )
    records_by_year: list[pd.DataFrame] = []
    skipped_values = 0
    for column, year in year_columns:
        raw_values = data[column].astype("string").str.strip()
        missing_values = raw_values.isna() | raw_values.str.casefold().isin(
            _MISSING_VALUE_MARKERS
        )
        values = pd.to_numeric(raw_values.mask(missing_values), errors="coerce")
        invalid_values = values.isna() & ~missing_values
        if invalid_values.any():
            invalid_value = raw_values.loc[invalid_values].iloc[0]
            raise ValueError(
                f"Forest cover values for {year} must be numeric; "
                f"found {invalid_value!r}."
            )
        skipped_values += int(missing_values.sum())
        observed_values = ~missing_values
        if observed_values.any():
            records_by_year.append(
                pd.DataFrame(
                    {
                        "country_name": country_names.loc[observed_values],
                        "country_code": country_codes.loc[observed_values],
                        "year": year,
                        "forest_cover": values.loc[observed_values],
                    }
                )
            )

    if records_by_year:
        records = pd.concat(records_by_year, ignore_index=True)
    else:
        records = pd.DataFrame(columns=WORLD_BANK_FOREST_COVER_COLUMNS)
    return _validate_world_bank_forest_cover_data(records), skipped_values


def load_world_bank_forest_cover_data(
    data_path: str | Path | None = None,
) -> pd.DataFrame:
    """Load and validate World Bank forest area observations."""
    source_file = (
        WORLD_BANK_FOREST_COVER_PATH if data_path is None else Path(data_path)
    )
    if not source_file.is_file():
        logger.warning("World Bank forest cover CSV is unavailable: %s", source_file)
        raise FileNotFoundError(
            f"World Bank forest cover CSV not found: {source_file}"
        )

    logger.info("Loading World Bank forest cover CSV: %s", source_file)
    try:
        data, skipped_values = _parse_world_bank_forest_cover_csv(source_file)
    except ValueError as error:
        logger.error("Invalid World Bank forest cover CSV %s: %s", source_file, error)
        raise

    logger.info(
        "Loaded %s World Bank forest cover observations; skipped %s missing "
        "wide-format values.",
        len(data),
        skipped_values,
    )
    return data


def load_latest_world_bank_forest_cover_data(
    data_path: str | Path | None = None,
) -> pd.DataFrame:
    """Return each country's latest forest cover value and observation year."""
    observations = load_world_bank_forest_cover_data(data_path)
    is_aggregate = (
        observations["country_code"].isin(_WORLD_BANK_AGGREGATE_CODES)
        | observations["country_name"]
        .astype("string")
        .str.strip()
        .str.casefold()
        .isin(_WORLD_BANK_AGGREGATE_NAMES)
    )
    countries = observations.loc[~is_aggregate].copy()
    if countries.empty:
        raise ValueError(
            "World Bank CSV contains no country-level forest cover observations."
        )

    latest = (
        countries.sort_values(["country_code", "year"])
        .drop_duplicates("country_code", keep="last")
        .loc[:, ["country_name", "country_code", "year", "forest_cover"]]
        .rename(
            columns={
                "country_name": "Country Name",
                "country_code": "Country Code",
                "year": "Latest Available Year",
                "forest_cover": "Forest Cover Percentage",
            }
        )
        .sort_values("Country Name", key=lambda values: values.str.casefold())
        .reset_index(drop=True)
    )
    return latest.loc[:, LATEST_FOREST_COVER_COLUMNS]


def _find_owid_column(
    data: pd.DataFrame,
    aliases: frozenset[str],
    label: str,
    *,
    required: bool = True,
) -> str | None:
    matches = [
        column
        for column in data.columns
        if _normalize_column_name(column) in aliases
    ]
    if len(matches) > 1:
        raise ValueError(
            "Our World in Data CSV has ambiguous "
            f"{label} columns: {', '.join(str(column) for column in matches)}."
        )
    if not matches:
        if required:
            raise ValueError(f"Our World in Data CSV is missing the {label} column.")
        return None
    return str(matches[0])


def _validate_owid_air_quality_data(data: pd.DataFrame) -> pd.DataFrame:
    missing_columns = [
        column for column in OWID_AIR_QUALITY_COLUMNS if column not in data
    ]
    if missing_columns:
        raise ValueError(
            "Our World in Data PM2.5 records are missing columns: "
            + ", ".join(missing_columns)
            + "."
        )
    if data.empty:
        raise ValueError("Our World in Data CSV contains no PM2.5 observations.")

    country_names = data["country_name"].astype("string").str.strip()
    country_codes = data["country_code"].astype("string").str.strip().str.upper()
    country_codes = country_codes.mask(
        country_codes.isna() | country_codes.eq(""), pd.NA
    )
    year_strings = data["year"].astype("string").str.strip()
    year_digits = year_strings.str.extract(
        r"^(?:YR)?(\d{4})(?:\.0+)?$", flags=re.IGNORECASE, expand=False
    )
    years = pd.to_numeric(year_digits, errors="coerce")

    raw_values = data["pm25_value"].astype("string").str.strip()
    missing_values = raw_values.isna() | raw_values.str.casefold().isin(
        _MISSING_VALUE_MARKERS
    )
    values = pd.to_numeric(raw_values.mask(missing_values), errors="coerce")
    valid_measurements = values.map(
        lambda value: pd.notna(value)
        and isfinite(float(value))
        and float(value) >= 0
    )
    valid_rows = (
        country_names.notna()
        & country_names.ne("")
        & years.notna()
        & valid_measurements
    )
    if not valid_rows.any():
        raise ValueError(
            "Our World in Data CSV contains no valid country-level PM2.5 "
            "observations."
        )

    records = pd.DataFrame(
        {
            "country_name": country_names.loc[valid_rows],
            "country_code": country_codes.loc[valid_rows],
            "year": years.loc[valid_rows].astype(int),
            "pm25_value": values.loc[valid_rows].astype(float),
        }
    ).reset_index(drop=True)
    records["_country_key"] = records["country_name"].str.casefold()

    duplicate_groups = records.groupby(
        ["_country_key", "year"], sort=False
    )["pm25_value"].nunique()
    if (duplicate_groups > 1).any():
        raise ValueError(
            "Our World in Data CSV contains conflicting duplicate PM2.5 "
            "records for a country and year."
        )

    records["_has_code"] = records["country_code"].notna()
    records = (
        records.sort_values(
            ["_country_key", "year", "_has_code"],
            ascending=[True, True, False],
            kind="mergesort",
        )
        .drop_duplicates(["_country_key", "year"], keep="first")
        .sort_values(
            ["country_name", "year"],
            key=lambda values: (
                values.str.casefold()
                if values.name == "country_name"
                else values
            ),
        )
        .reset_index(drop=True)
    )
    return records.loc[:, OWID_AIR_QUALITY_COLUMNS]


def load_owid_air_quality_data(
    data_path: str | Path | None = None,
) -> pd.DataFrame:
    """Load and validate long-format Our World in Data PM2.5 observations.

    Rows with missing identifiers, years, or measurements and measurements
    that are nonnumeric, non-finite, or negative are skipped. Missing country
    codes are retained as missing values and do not prevent country matching.
    Identical duplicate country-year observations are collapsed; conflicting
    duplicate measurements are rejected.
    """
    source_file = OWID_AIR_QUALITY_PATH if data_path is None else Path(data_path)
    if not source_file.is_file():
        logger.warning("Our World in Data PM2.5 CSV is unavailable: %s", source_file)
        raise FileNotFoundError(
            f"Our World in Data PM2.5 CSV not found: {source_file}"
        )

    logger.info("Loading Our World in Data PM2.5 CSV: %s", source_file)
    try:
        raw_data = pd.read_csv(
            source_file,
            dtype="string",
            encoding="utf-8-sig",
        )
    except (UnicodeDecodeError, pd.errors.EmptyDataError, pd.errors.ParserError) as error:
        raise ValueError(f"Could not parse Our World in Data CSV: {error}") from error

    country_name_column = _find_owid_column(
        raw_data, _COUNTRY_NAME_ALIASES | frozenset({"entity"}), "Entity"
    )
    country_code_column = _find_owid_column(
        raw_data, _COUNTRY_CODE_ALIASES | frozenset({"code"}), "Code", required=False
    )
    year_column = _find_owid_column(raw_data, _YEAR_ALIASES, "Year")
    value_column = _find_owid_column(
        raw_data, _OWID_AIR_QUALITY_ALIASES, "PM2.5 Value"
    )
    raw_records = pd.DataFrame(
        {
            "country_name": raw_data[country_name_column],
            "country_code": (
                raw_data[country_code_column]
                if country_code_column is not None
                else pd.Series(pd.NA, index=raw_data.index, dtype="string")
            ),
            "year": raw_data[year_column],
            "pm25_value": raw_data[value_column],
        },
        index=raw_data.index,
    )
    records = _validate_owid_air_quality_data(raw_records)
    logger.info(
        "Loaded %s valid Our World in Data PM2.5 observations.",
        len(records),
    )
    return records


def load_latest_owid_air_quality_data(
    data_path: str | Path | None = None,
) -> pd.DataFrame:
    """Return each country’s latest available PM2.5 exposure and year."""
    observations = load_owid_air_quality_data(data_path)
    country_codes = observations["country_code"].astype("string")
    is_aggregate = (
        country_codes.isin(_WORLD_BANK_AGGREGATE_CODES)
        | country_codes.str.startswith("OWID_", na=False)
        | observations["country_name"]
        .astype("string")
        .str.strip()
        .str.casefold()
        .isin(_OWID_AGGREGATE_NAMES)
    )
    countries = observations.loc[~is_aggregate].copy()
    if countries.empty:
        raise ValueError(
            "Our World in Data CSV contains no country-level PM2.5 observations."
        )

    countries["_country_key"] = countries["country_name"].str.casefold()
    latest = (
        countries.sort_values(["_country_key", "year"])
        .drop_duplicates("_country_key", keep="last")
        .loc[:, ["country_name", "country_code", "year", "pm25_value"]]
        .rename(
            columns={
                "country_name": "Country Name",
                "country_code": "Country Code",
                "year": "Latest Available Year",
                "pm25_value": "PM2.5 Value",
            }
        )
        .sort_values("Country Name", key=lambda values: values.str.casefold())
        .reset_index(drop=True)
    )
    return latest.loc[:, LATEST_OWID_AIR_QUALITY_COLUMNS]