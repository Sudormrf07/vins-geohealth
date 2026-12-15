import tempfile
import unittest
from pathlib import Path

from utils.geohealth_index import calculate_geohealth_index
from utils.data_loader import (
    LATEST_HEALTH_EXPENDITURE_COLUMNS,
    LATEST_FOREST_COVER_COLUMNS,
    LATEST_LIFE_EXPECTANCY_COLUMNS,
    LATEST_POPULATION_COLUMNS,
    WORLD_BANK_HEALTH_EXPENDITURE_COLUMNS,
    WORLD_BANK_FOREST_COVER_COLUMNS,
    WORLD_BANK_LIFE_EXPECTANCY_COLUMNS,
    WORLD_BANK_POPULATION_COLUMNS,
    LATEST_WATER_ACCESS_COLUMNS,
    WORLD_BANK_WATER_ACCESS_COLUMNS,
    load_country_data,
    load_latest_world_bank_health_expenditure_data,
    load_latest_world_bank_forest_cover_data,
    load_latest_world_bank_life_expectancy_data,
    load_latest_world_bank_population_data,
    load_latest_world_bank_water_access_data,
    load_world_bank_health_expenditure_data,
    load_world_bank_forest_cover_data,
    load_world_bank_life_expectancy_data,
    load_world_bank_population_data,
    load_world_bank_water_access_data,
)


class WorldBankDataLoaderTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.directory = Path(self.temporary_directory.name)
        self.csv_file = self.directory / "life_expectancy_world_bank.csv"

    def tearDown(self):
        self.temporary_directory.cleanup()

    def _load_csv(self, content: str):
        self.csv_file.write_text(content, encoding="utf-8")
        return load_world_bank_life_expectancy_data(self.csv_file)

    def test_loads_long_format_after_download_metadata(self):
        data = self._load_csv(
            "Data Source,World Development Indicators\n"
            "Downloaded,2026-01-01\n"
            "Country Name,Country Code,Year,Life Expectancy Value\n"
            "Exampleland,EXM,2022,72.4\n"
        )

        self.assertEqual(tuple(data.columns), WORLD_BANK_LIFE_EXPECTANCY_COLUMNS)
        self.assertEqual(
            data.iloc[0].to_dict(),
            {
                "country_name": "Exampleland",
                "country_code": "EXM",
                "year": 2022,
                "life_expectancy": 72.4,
            },
        )

    def test_supports_common_long_format_column_aliases(self):
        data = self._load_csv(
            "Country,ISO3,Time,Value\n"
            "Exampleland,EXM,2022,72.4\n"
        )

        self.assertEqual(data.iloc[0]["country_name"], "Exampleland")
        self.assertEqual(data.iloc[0]["country_code"], "EXM")
        self.assertEqual(data.iloc[0]["year"], 2022)

    def test_loads_wide_world_bank_format_and_skips_unreported_years(self):
        data = self._load_csv(
            "Country Name,Country Code,Indicator Name,Indicator Code,"
            "2021,2022 [YR2022]\n"
            'Exampleland,EXM,"Life expectancy at birth, total (years)",'
            "SP.DYN.LE00.IN,72.1,72.4\n"
            'Otherland,OTH,"Life expectancy at birth, total (years)",'
            "SP.DYN.LE00.IN,..,68.3\n"
        )

        self.assertEqual(len(data), 3)
        self.assertEqual(data["year"].tolist(), [2021, 2022, 2022])
        self.assertEqual(data["country_code"].tolist(), ["EXM", "EXM", "OTH"])

    def test_latest_values_skip_empty_years_and_remove_aggregates(self):
        self.csv_file.write_text(
            "\n"
            "Data Source,World Development Indicators\n"
            "\n"
            "Country Name,Country Code,Indicator Name,Indicator Code,"
            "2021,2022,2023\n"
            'Alpha,AAA,"Life expectancy at birth, total (years)",'
            "SP.DYN.LE00.IN,71.2,,..\n"
            'Beta,BBB,"Life expectancy at birth, total (years)",'
            "SP.DYN.LE00.IN,..,68.3,\n"
            'World,WLD,"Life expectancy at birth, total (years)",'
            "SP.DYN.LE00.IN,70.0,71.0,72.0\n"
            'Upper middle income,UMC,"Life expectancy at birth, total (years)",'
            "SP.DYN.LE00.IN,70.0,71.0,72.0\n"
            'East Asia & Pacific,EAS,"Life expectancy at birth, total (years)",'
            "SP.DYN.LE00.IN,70.0,71.0,72.0\n",
            encoding="utf-8",
        )

        data = load_latest_world_bank_life_expectancy_data(self.csv_file)

        self.assertEqual(tuple(data.columns), LATEST_LIFE_EXPECTANCY_COLUMNS)
        self.assertEqual(
            data.to_dict(orient="records"),
            [
                {
                    "Country Name": "Alpha",
                    "Country Code": "AAA",
                    "Life Expectancy": 71.2,
                    "Latest Year": 2021,
                },
                {
                    "Country Name": "Beta",
                    "Country Code": "BBB",
                    "Life Expectancy": 68.3,
                    "Latest Year": 2022,
                },
            ],
        )

    def test_selects_life_expectancy_from_indicator_metadata(self):
        data = self._load_csv(
            "Country Name,Country Code,Indicator Name,Indicator Code,Year,Value\n"
            "Exampleland,EXM,Population,SP.POP.TOTL,2022,1000\n"
            "Exampleland,EXM,Life expectancy at birth total,SP.DYN.LE00.IN,"
            "2022,72.4\n"
        )

        self.assertEqual(len(data), 1)
        self.assertEqual(data.iloc[0]["life_expectancy"], 72.4)

    def test_rejects_non_numeric_life_expectancy_values(self):
        with self.assertRaisesRegex(ValueError, "must contain numeric values"):
            self._load_csv(
                "Country Name,Country Code,Year,Life Expectancy Value\n"
                "Exampleland,EXM,2022,unknown\n"
            )

    def test_rejects_missing_country_name(self):
        with self.assertRaisesRegex(ValueError, "Country Name contains missing"):
            self._load_csv(
                "Country Name,Country Code,Year,Life Expectancy Value\n"
                ",EXM,2022,72.4\n"
            )

    def test_rejects_missing_country_code(self):
        with self.assertRaisesRegex(ValueError, "Country Code contains missing"):
            self._load_csv(
                "Country Name,Country Code,Year,Life Expectancy Value\n"
                "Exampleland,,2022,72.4\n"
            )

    def test_skips_missing_long_form_values(self):
        data = self._load_csv(
            "Country Name,Country Code,Year,Life Expectancy Value\n"
            "Exampleland,EXM,2021,\n"
            "Exampleland,EXM,2022,72.4\n"
        )

        self.assertEqual(len(data), 1)
        self.assertEqual(data.iloc[0]["year"], 2022)

    def test_rejects_duplicate_country_year_records(self):
        with self.assertRaisesRegex(ValueError, "Duplicate records"):
            self._load_csv(
                "Country Name,Country Code,Year,Life Expectancy Value\n"
                "Exampleland,EXM,2022,72.4\n"
                "Exampleland,EXM,2022,72.5\n"
            )

    def test_rejects_duplicate_year_columns(self):
        with self.assertRaisesRegex(ValueError, "multiple columns for the same year"):
            self._load_csv(
                "Country Name,Country Code,2022,2022\n"
                "Exampleland,EXM,72.4,72.5\n"
            )

    def test_missing_world_bank_file_does_not_replace_sample_dataset(self):
        with self.assertRaisesRegex(FileNotFoundError, "CSV not found"):
            load_world_bank_life_expectancy_data(
                self.directory / "missing.csv"
            )

        country_data = load_country_data(self.directory / "existing")
        self.assertTrue(country_data.attrs["is_sample_data"])
        self.assertEqual(len(country_data), 5)

    def test_integrates_latest_values_only_when_requested(self):
        real_data_dir = self.directory / "data"
        world_bank_file = (
            real_data_dir
            / "demographics"
            / "real_data"
            / "life_expectancy_world_bank.csv"
        )
        world_bank_file.parent.mkdir(parents=True)
        world_bank_file.write_text(
            "Country Name,Country Code,Year,Life Expectancy Value\n"
            "Brazil,BRA,2022,76.4\n",
            encoding="utf-8",
        )

        illustrative = load_country_data(real_data_dir)
        integrated = load_country_data(
            real_data_dir, use_real_world_bank_life_expectancy=True
        )

        self.assertEqual(
            illustrative.loc[illustrative["country"] == "Brazil", "life_expectancy"]
            .iloc[0],
            75.8,
        )
        self.assertEqual(
            integrated.loc[integrated["country"] == "Brazil", "life_expectancy"]
            .iloc[0],
            76.4,
        )
        self.assertEqual(
            integrated.loc[integrated["country"] == "Ghana", "life_expectancy"]
            .iloc[0],
            64.5,
        )
        self.assertEqual(
            integrated.attrs["life_expectancy_latest_years"], {"Brazil": 2022}
        )

    def test_integration_records_load_error_for_visible_fallback_warning(self):
        country_data = load_country_data(
            self.directory / "missing", use_real_world_bank_life_expectancy=True
        )

        self.assertIn("CSV not found", country_data.attrs["life_expectancy_load_error"])
        self.assertTrue(country_data.attrs["is_sample_data"])
        self.assertEqual(len(country_data), 5)

    def test_invalid_integration_keeps_existing_life_expectancy_values(self):
        real_data_dir = self.directory / "data"
        world_bank_file = (
            real_data_dir
            / "demographics"
            / "real_data"
            / "life_expectancy_world_bank.csv"
        )
        world_bank_file.parent.mkdir(parents=True)
        world_bank_file.write_text("not a World Bank dataset\n", encoding="utf-8")

        country_data = load_country_data(
            real_data_dir, use_real_world_bank_life_expectancy=True
        )

        brazil = country_data.loc[country_data["country"] == "Brazil"].iloc[0]
        self.assertIn(
            "Could not identify a CSV header",
            country_data.attrs["life_expectancy_load_error"],
        )
        self.assertEqual(brazil["life_expectancy"], 75.8)

    def test_population_loader_normalizes_and_selects_latest_country_values(self):
        population_file = self.directory / "population_world_bank.csv"
        population_file.write_text(
            "\n"
            "Data Source,World Development Indicators\n"
            "\n"
            "Country Name,Country Code,Indicator Name,Indicator Code,"
            "2022,2023,2024\n"
            '"Alpha","AAA","Population, total",SP.POP.TOTL,100,110,..\n'
            '"Beta","BBB","Population, total",SP.POP.TOTL,200,,220\n'
            '"World","WLD","Population, total",SP.POP.TOTL,1000,1100,1200\n'
            '"Upper middle income","UMC","Population, total",SP.POP.TOTL,500,550,600\n'
            '"East Asia & Pacific","EAS","Population, total",SP.POP.TOTL,300,330,360\n',
            encoding="utf-8",
        )

        observations = load_world_bank_population_data(population_file)
        latest = load_latest_world_bank_population_data(population_file)

        self.assertEqual(tuple(observations.columns), WORLD_BANK_POPULATION_COLUMNS)
        self.assertEqual(tuple(latest.columns), LATEST_POPULATION_COLUMNS)
        self.assertEqual(
            latest.to_dict(orient="records"),
            [
                {
                    "Country Name": "Alpha",
                    "Country Code": "AAA",
                    "Population": 110.0,
                    "Latest Year": 2023,
                },
                {
                    "Country Name": "Beta",
                    "Country Code": "BBB",
                    "Population": 220.0,
                    "Latest Year": 2024,
                },
            ],
        )

    def test_population_loader_supports_long_format_and_filters_indicators(self):
        population_file = self.directory / "population_world_bank.csv"
        population_file.write_text(
            "Country,ISO3,Indicator Name,Indicator Code,Time,Value\n"
            "Exampleland,EXM,Population,SP.POP.TOTL,2022,1000\n"
            "Exampleland,EXM,Population growth,SP.POP.GROW,2022,2.1\n",
            encoding="utf-8",
        )

        data = load_world_bank_population_data(population_file)

        self.assertEqual(len(data), 1)
        self.assertEqual(data.iloc[0]["population"], 1000)
        self.assertEqual(data.iloc[0]["year"], 2022)

    def test_population_loader_rejects_non_numeric_values(self):
        population_file = self.directory / "population_world_bank.csv"
        population_file.write_text(
            "Country Name,Country Code,Year,Population Value\n"
            "Exampleland,EXM,2022,unknown\n",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "must contain numeric values"):
            load_world_bank_population_data(population_file)

    def test_population_integration_replaces_only_matching_countries(self):
        data_dir = self.directory / "data"
        population_file = (
            data_dir / "demographics" / "real_data" / "population_world_bank.csv"
        )
        population_file.parent.mkdir(parents=True)
        population_file.write_text(
            "Country Name,Country Code,Year,Population Value\n"
            "Brazil,BRA,2022,210000000\n"
            "Brazil,BRA,2023,211000000\n",
            encoding="utf-8",
        )

        illustrative = load_country_data(data_dir)
        integrated = load_country_data(
            data_dir, use_real_world_bank_population=True
        )

        self.assertEqual(
            illustrative.loc[illustrative["country"] == "Brazil", "population"]
            .iloc[0],
            212_000_000,
        )
        self.assertEqual(
            integrated.loc[integrated["country"] == "Brazil", "population"]
            .iloc[0],
            211_000_000,
        )
        self.assertEqual(
            integrated.loc[integrated["country"] == "Ghana", "population"]
            .iloc[0],
            34_000_000,
        )
        self.assertEqual(
            integrated.attrs["population_latest_years"], {"Brazil": 2023}
        )

    def test_missing_population_file_records_fallback_error(self):
        country_data = load_country_data(
            self.directory / "missing", use_real_world_bank_population=True
        )

        self.assertIn(
            "CSV not found", country_data.attrs["population_load_error"]
        )
        self.assertTrue(country_data.attrs["is_sample_data"])
        self.assertEqual(len(country_data), 5)

    def test_invalid_population_file_retains_existing_values(self):
        data_dir = self.directory / "data"
        population_file = (
            data_dir / "demographics" / "real_data" / "population_world_bank.csv"
        )
        population_file.parent.mkdir(parents=True)
        population_file.write_text("not a World Bank dataset\n", encoding="utf-8")

        country_data = load_country_data(
            data_dir, use_real_world_bank_population=True
        )

        brazil = country_data.loc[country_data["country"] == "Brazil"].iloc[0]
        self.assertIn(
            "Could not identify a CSV header",
            country_data.attrs["population_load_error"],
        )
        self.assertEqual(brazil["population"], 212_000_000)

    def test_health_expenditure_loader_selects_latest_values_and_excludes_aggregates(
        self,
    ):
        source_file = self.directory / "health_expenditure_world_bank.csv"
        source_file.write_text(
            "\n"
            "Data Source,World Development Indicators\n"
            "\n"
            "Country Name,Country Code,Indicator Name,Indicator Code,"
            "2022,2023,2024\n"
            '"Alpha","AAA","Current health expenditure (% of GDP)",'
            "SH.XPD.CHEX.GD.ZS,5.1,6.2,..\n"
            '"Beta","BBB","Current health expenditure (% of GDP)",'
            "SH.XPD.CHEX.GD.ZS,2.3,,4.2\n"
            '"World","WLD","Current health expenditure (% of GDP)",'
            "SH.XPD.CHEX.GD.ZS,10,11,12\n"
            '"Upper middle income","UMC","Current health expenditure (% of GDP)",'
            "SH.XPD.CHEX.GD.ZS,8,9,10\n"
            '"East Asia & Pacific","EAS","Current health expenditure (% of GDP)",'
            "SH.XPD.CHEX.GD.ZS,7,8,9\n",
            encoding="utf-8",
        )

        observations = load_world_bank_health_expenditure_data(source_file)
        latest = load_latest_world_bank_health_expenditure_data(source_file)

        self.assertEqual(
            tuple(observations.columns), WORLD_BANK_HEALTH_EXPENDITURE_COLUMNS
        )
        self.assertEqual(tuple(latest.columns), LATEST_HEALTH_EXPENDITURE_COLUMNS)
        self.assertEqual(
            latest.to_dict(orient="records"),
            [
                {
                    "Country Name": "Alpha",
                    "Country Code": "AAA",
                    "Health Expenditure": 6.2,
                    "Latest Year": 2023,
                },
                {
                    "Country Name": "Beta",
                    "Country Code": "BBB",
                    "Health Expenditure": 4.2,
                    "Latest Year": 2024,
                },
            ],
        )

    def test_health_expenditure_loader_supports_long_format_and_indicator_filter(
        self,
    ):
        source_file = self.directory / "health_expenditure_world_bank.csv"
        source_file.write_text(
            "Country,ISO3,Indicator Name,Indicator Code,Time,Value\n"
            "Exampleland,EXM,Health spending,"
            "SH.XPD.CHEX.GD.ZS,2022,5.4\n"
            "Exampleland,EXM,Out-of-pocket expenditure,"
            "SH.XPD.OOPC.CH.ZS,2022,2.1\n",
            encoding="utf-8",
        )

        data = load_world_bank_health_expenditure_data(source_file)

        self.assertEqual(len(data), 1)
        self.assertEqual(data.iloc[0]["health_expenditure"], 5.4)
        self.assertEqual(data.iloc[0]["year"], 2022)

    def test_health_expenditure_loader_rejects_negative_values(self):
        source_file = self.directory / "health_expenditure_world_bank.csv"
        source_file.write_text(
            "Country Name,Country Code,Year,Health Expenditure Value\n"
            "Exampleland,EXM,2022,-1.0\n",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "must not be negative"):
            load_world_bank_health_expenditure_data(source_file)

    def test_health_expenditure_integration_uses_world_bank_and_keeps_fallbacks(
        self,
    ):
        data_dir = self.directory / "data"
        source_file = (
            data_dir
            / "demographics"
            / "real_data"
            / "health_expenditure_world_bank.csv"
        )
        source_file.parent.mkdir(parents=True)
        source_file.write_text(
            "Country Name,Country Code,Year,Health Expenditure Value\n"
            "Brazil,BRA,2022,8.0\n"
            "Brazil,BRA,2023,9.0\n",
            encoding="utf-8",
        )

        illustrative = load_country_data(data_dir)
        integrated = load_country_data(
            data_dir, use_real_world_bank_health_expenditure=True
        )

        self.assertEqual(
            illustrative.loc[
                illustrative["country"] == "Brazil", "health_expenditure"
            ].iloc[0],
            9.5,
        )
        self.assertEqual(
            integrated.loc[
                integrated["country"] == "Brazil", "health_expenditure"
            ].iloc[0],
            9.0,
        )
        self.assertEqual(
            integrated.loc[
                integrated["country"] == "Ghana", "health_expenditure"
            ].iloc[0],
            4.5,
        )
        self.assertEqual(
            integrated.attrs["health_expenditure_latest_years"], {"Brazil": 2023}
        )

    def test_health_expenditure_missing_data_uses_illustrative_values(self):
        country_data = load_country_data(
            self.directory / "missing",
            use_real_world_bank_health_expenditure=True,
        )

        self.assertIn(
            "CSV not found", country_data.attrs["health_expenditure_load_error"]
        )
        brazil = country_data.loc[country_data["country"] == "Brazil"].iloc[0]
        self.assertEqual(brazil["health_expenditure"], 9.5)

    def test_legacy_country_data_gets_health_expenditure_fallback(self):
        data_dir = self.directory / "data"
        processed_dir = data_dir / "processed"
        processed_dir.mkdir(parents=True)
        (processed_dir / "country_indicators.csv").write_text(
            "country,population,life_expectancy,air_quality,water_access,"
            "malaria_prevalence,diabetes_prevalence\n"
            "Brazil,212000000,75.8,12.2,98.0,1.1,10.6\n",
            encoding="utf-8",
        )

        country_data = load_country_data(data_dir)

        self.assertFalse(country_data.attrs["is_sample_data"])
        self.assertEqual(country_data.iloc[0]["health_expenditure"], 9.5)
        self.assertEqual(country_data.iloc[0]["forest_cover"], 58.0)

    def test_water_access_loader_supports_wide_data_and_excludes_aggregates(self):
        source_file = self.directory / "water_access_world_bank.csv"
        source_file.write_text(
            "\n"
            "Data Source,World Development Indicators\n"
            "\n"
            "Country Name,Country Code,Indicator Name,Indicator Code,"
            "2022,2023,2024\n"
            '"Alpha","AAA","People using at least basic drinking water '
            'services (% of population)","SH.H2O.BASW.ZS",80,82,..\n'
            '"Beta","BBB","People using at least basic drinking water '
            'services (% of population)","SH.H2O.BASW.ZS",70,,\n'
            '"World","WLD","People using at least basic drinking water '
            'services (% of population)","SH.H2O.BASW.ZS",60,61,62\n'
            '"Upper middle income","UMC","People using at least basic drinking '
            'water services (% of population)","SH.H2O.BASW.ZS",60,61,62\n'
            '"East Asia & Pacific","EAS","People using at least basic drinking '
            'water services (% of population)","SH.H2O.BASW.ZS",60,61,62\n'
            '"Wrong indicator","WRI","Other indicator","XX.XX.XXX.XX",1,2,3\n'
            '"Code mismatch","CMX","People using at least basic drinking water '
            'services (% of population)","XX.XX.XXX.XX",99,99,99\n',
            encoding="utf-8",
        )

        observations = load_world_bank_water_access_data(source_file)
        latest = load_latest_world_bank_water_access_data(source_file)

        self.assertEqual(tuple(observations.columns), WORLD_BANK_WATER_ACCESS_COLUMNS)
        self.assertEqual(tuple(latest.columns), LATEST_WATER_ACCESS_COLUMNS)
        self.assertEqual(
            latest.to_dict(orient="records"),
            [
                {
                    "Country Name": "Alpha",
                    "Country Code": "AAA",
                    "Latest Available Year": 2023,
                    "Water Access Percentage": 82.0,
                },
                {
                    "Country Name": "Beta",
                    "Country Code": "BBB",
                    "Latest Available Year": 2022,
                    "Water Access Percentage": 70.0,
                },
            ],
        )

    def test_water_access_loader_supports_long_format_and_indicator_filter(self):
        source_file = self.directory / "water_access_world_bank.csv"
        source_file.write_text(
            "Country,ISO3,Indicator Name,Indicator Code,Time,Value\n"
            "Exampleland,EXM,Other indicator,XX.XX.XXX.XX,2021,40\n"
            "Exampleland,EXM,Basic drinking water services,"
            "SH.H2O.BASW.ZS,2022,94.5\n",
            encoding="utf-8",
        )

        data = load_world_bank_water_access_data(source_file)

        self.assertEqual(len(data), 1)
        self.assertEqual(data.iloc[0]["country_name"], "Exampleland")
        self.assertEqual(data.iloc[0]["country_code"], "EXM")
        self.assertEqual(data.iloc[0]["year"], 2022)
        self.assertEqual(data.iloc[0]["water_access"], 94.5)

    def test_water_access_loader_rejects_percentages_outside_range(self):
        source_file = self.directory / "water_access_world_bank.csv"
        source_file.write_text(
            "Country Name,Country Code,Year,Water Access Percentage\n"
            "Exampleland,EXM,2022,100.1\n",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "between 0 and 100"):
            load_world_bank_water_access_data(source_file)

    def test_water_access_integration_updates_index_input_and_keeps_fallbacks(self):
        data_dir = self.directory / "data"
        source_file = (
            data_dir / "environment" / "real_data" / "water_access_world_bank.csv"
        )
        source_file.parent.mkdir(parents=True)
        source_file.write_text(
            "Country Name,Country Code,Year,Water Access Percentage\n"
            "Brazil,BRA,2022,80\n"
            "Brazil,BRA,2024,90\n",
            encoding="utf-8",
        )

        illustrative = load_country_data(data_dir)
        integrated = load_country_data(
            data_dir, use_real_world_bank_water_access=True
        )
        brazil = integrated.loc[integrated["country"] == "Brazil"].iloc[0]
        ghana = integrated.loc[integrated["country"] == "Ghana"].iloc[0]

        self.assertEqual(brazil["water_access"], 90.0)
        self.assertEqual(ghana["water_access"], 85.0)
        self.assertEqual(
            integrated.attrs["water_access_latest_years"], {"Brazil": 2024}
        )
        self.assertEqual(
            integrated.attrs["water_access_real_countries"], ["Brazil"]
        )
        self.assertNotEqual(
            calculate_geohealth_index(brazil.to_dict()),
            calculate_geohealth_index(
                illustrative.loc[illustrative["country"] == "Brazil"].iloc[0].to_dict()
            ),
        )

    def test_missing_water_access_data_warns_and_keeps_illustrative_values(self):
        country_data = load_country_data(
            self.directory / "missing", use_real_world_bank_water_access=True
        )

        self.assertIn(
            "CSV not found", country_data.attrs["water_access_load_error"]
        )
        brazil = country_data.loc[country_data["country"] == "Brazil"].iloc[0]
        self.assertEqual(brazil["water_access"], 98.0)

    def test_forest_cover_loader_supports_wide_data_and_excludes_aggregates(self):
        source_file = self.directory / "forest_cover_world_bank.csv"
        source_file.write_text(
            "\n"
            "Data Source,World Development Indicators\n"
            "\n"
            "Country Name,Country Code,Indicator Name,Indicator Code,"
            "2022,2023,2024\n"
            '"Alpha","AAA","Forest area (% of land area)",'
            '"AG.LND.FRST.ZS",30,31,..\n'
            '"Beta","BBB","Forest area (% of land area)",'
            '"AG.LND.FRST.ZS",14.5,,\n'
            '"World","WLD","Forest area (% of land area)",'
            '"AG.LND.FRST.ZS",60,61,62\n'
            '"Upper middle income","UMC","Forest area (% of land area)",'
            '"AG.LND.FRST.ZS",60,61,62\n'
            '"East Asia & Pacific","EAS","Forest area (% of land area)",'
            '"AG.LND.FRST.ZS",60,61,62\n'
            '"Code mismatch","CMX","Forest area (% of land area)",'
            '"XX.XX.XXX.XX",99,99,99\n',
            encoding="utf-8",
        )

        observations = load_world_bank_forest_cover_data(source_file)
        latest = load_latest_world_bank_forest_cover_data(source_file)

        self.assertEqual(tuple(observations.columns), WORLD_BANK_FOREST_COVER_COLUMNS)
        self.assertEqual(tuple(latest.columns), LATEST_FOREST_COVER_COLUMNS)
        self.assertEqual(
            latest.to_dict(orient="records"),
            [
                {
                    "Country Name": "Alpha",
                    "Country Code": "AAA",
                    "Latest Available Year": 2023,
                    "Forest Cover Percentage": 31.0,
                },
                {
                    "Country Name": "Beta",
                    "Country Code": "BBB",
                    "Latest Available Year": 2022,
                    "Forest Cover Percentage": 14.5,
                },
            ],
        )

    def test_forest_cover_loader_supports_long_format_and_indicator_filter(self):
        source_file = self.directory / "forest_cover_world_bank.csv"
        source_file.write_text(
            "Country,ISO3,Indicator Name,Indicator Code,Time,Value\n"
            "Exampleland,EXM,Other indicator,XX.XX.XXX.XX,2021,40\n"
            "Exampleland,EXM,Forest area,AG.LND.FRST.ZS,2022,35.6\n",
            encoding="utf-8",
        )

        data = load_world_bank_forest_cover_data(source_file)

        self.assertEqual(len(data), 1)
        self.assertEqual(data.iloc[0]["country_name"], "Exampleland")
        self.assertEqual(data.iloc[0]["country_code"], "EXM")
        self.assertEqual(data.iloc[0]["year"], 2022)
        self.assertEqual(data.iloc[0]["forest_cover"], 35.6)

    def test_forest_cover_loader_rejects_percentages_outside_range(self):
        source_file = self.directory / "forest_cover_world_bank.csv"
        source_file.write_text(
            "Country Name,Country Code,Year,Forest Cover Percentage\n"
            "Exampleland,EXM,2022,100.1\n",
            encoding="utf-8",
        )

        with self.assertRaisesRegex(ValueError, "between 0 and 100"):
            load_world_bank_forest_cover_data(source_file)

    def test_forest_cover_integration_uses_latest_value_and_keeps_fallbacks(self):
        data_dir = self.directory / "data"
        source_file = (
            data_dir / "environment" / "real_data" / "forest_cover_world_bank.csv"
        )
        source_file.parent.mkdir(parents=True)
        source_file.write_text(
            "Country Name,Country Code,Year,Forest Cover Percentage\n"
            "Brazil,BRA,2022,55.0\n"
            "Brazil,BRA,2024,56.5\n",
            encoding="utf-8",
        )

        integrated = load_country_data(
            data_dir, use_real_world_bank_forest_cover=True
        )
        brazil = integrated.loc[integrated["country"] == "Brazil"].iloc[0]
        ghana = integrated.loc[integrated["country"] == "Ghana"].iloc[0]

        self.assertEqual(brazil["forest_cover"], 56.5)
        self.assertEqual(ghana["forest_cover"], 21.0)
        self.assertEqual(
            integrated.attrs["forest_cover_latest_years"], {"Brazil": 2024}
        )
        self.assertEqual(
            integrated.attrs["forest_cover_real_countries"], ["Brazil"]
        )

    def test_missing_forest_cover_data_uses_illustrative_values_and_warns(self):
        country_data = load_country_data(
            self.directory / "missing", use_real_world_bank_forest_cover=True
        )

        self.assertIn(
            "CSV not found", country_data.attrs["forest_cover_load_error"]
        )
        brazil = country_data.loc[country_data["country"] == "Brazil"].iloc[0]
        self.assertEqual(brazil["forest_cover"], 58.0)


if __name__ == "__main__":
    unittest.main()
