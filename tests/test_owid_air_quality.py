import tempfile
import unittest
from pathlib import Path

import pandas as pd

from utils.correlations import calculate_pearson_correlation
from utils.data_loader import (
    LATEST_OWID_AIR_QUALITY_COLUMNS,
    OWID_AIR_QUALITY_COLUMNS,
    load_country_data,
    load_latest_owid_air_quality_data,
    load_owid_air_quality_data,
)
from utils.rankings import build_ranking_data


class OwIdAirQualityTests(unittest.TestCase):
    def setUp(self):
        self.temporary_directory = tempfile.TemporaryDirectory()
        self.directory = Path(self.temporary_directory.name)
        self.csv_file = self.directory / "air_quality_owid.csv"

    def tearDown(self):
        self.temporary_directory.cleanup()

    def _write_csv(self, content: str) -> None:
        self.csv_file.write_text(content, encoding="utf-8")

    def test_loader_skips_invalid_rows_deduplicates_and_keeps_missing_codes(self):
        self._write_csv(
            'Entity,Code,Year,"PM2.5 air pollution, mean annual exposure '
            '(micrograms per cubic meter)"\n'
            "Alpha,AAA,2021,4.0\n"
            "Alpha,,2021,4.0\n"
            "Alpha,AAA,2022,..\n"
            "Beta,,2021,7.0\n"
            "Beta,,2022,6.0\n"
            "World,WLD,2023,2.0\n"
            "Europe,OWID_EUR,2023,9.0\n"
            "Invalid,INV,2023,-1.0\n"
            "Invalid,INV,2024,not-a-number\n"
            ",,2024,3.0\n",
        )

        observations = load_owid_air_quality_data(self.csv_file)
        latest = load_latest_owid_air_quality_data(self.csv_file)

        self.assertEqual(tuple(observations.columns), OWID_AIR_QUALITY_COLUMNS)
        self.assertEqual(len(observations), 5)
        self.assertEqual(observations.loc[0, "country_name"], "Alpha")
        self.assertEqual(observations.loc[0, "country_code"], "AAA")
        self.assertEqual(
            tuple(latest.columns), LATEST_OWID_AIR_QUALITY_COLUMNS
        )
        self.assertEqual(
            latest[
                ["Country Name", "Latest Available Year", "PM2.5 Value"]
            ].to_dict(orient="records"),
            [
                {
                    "Country Name": "Alpha",
                    "Latest Available Year": 2021,
                    "PM2.5 Value": 4.0,
                },
                {
                    "Country Name": "Beta",
                    "Latest Available Year": 2022,
                    "PM2.5 Value": 6.0,
                },
            ],
        )
        self.assertEqual(latest.loc[0, "Country Code"], "AAA")
        self.assertTrue(pd.isna(latest.loc[1, "Country Code"]))

    def test_loader_accepts_a_missing_country_code_column(self):
        self._write_csv(
            "Entity,Year,PM2.5 Value\n"
            "Exampleland,2023,5.5\n"
        )

        observations = load_owid_air_quality_data(self.csv_file)

        self.assertTrue(pd.isna(observations.loc[0, "country_code"]))
        self.assertEqual(observations.loc[0, "pm25_value"], 5.5)

    def test_conflicting_duplicates_are_rejected(self):
        self._write_csv(
            "Entity,Code,Year,PM2.5 Value\n"
            "Exampleland,EXM,2023,5.5\n"
            "Exampleland,EXM,2023,6.5\n"
        )

        with self.assertRaisesRegex(ValueError, "conflicting duplicate"):
            load_owid_air_quality_data(self.csv_file)

    def test_missing_source_retains_illustrative_values_with_error(self):
        country_data = load_country_data(
            self.directory / "missing", use_real_owid_air_quality=True
        )

        self.assertIn("CSV not found", country_data.attrs["air_quality_load_error"])
        brazil = country_data.loc[country_data["country"] == "Brazil"].iloc[0]
        self.assertEqual(brazil["air_quality"], 12.2)

    def test_latest_values_feed_rankings_and_correlations(self):
        source_directory = self.directory / "environment" / "real_data"
        source_directory.mkdir(parents=True)
        self.csv_file = source_directory / "air_quality_owid.csv"
        self._write_csv(
            "Entity,Code,Year,PM2.5 Value\n"
            "Brazil,BRA,2022,5.0\n"
            "Brazil,BRA,2023,4.0\n"
            "Ghana,GHA,2023,8.0\n"
            "India,IND,2023,12.0\n"
        )

        country_data = load_country_data(
            self.directory, use_real_owid_air_quality=True
        )
        brazil = country_data.loc[country_data["country"] == "Brazil"].iloc[0]
        self.assertEqual(brazil["air_quality"], 4.0)
        self.assertEqual(
            country_data.attrs["air_quality_latest_years"]["Brazil"], 2023
        )

        ranking = build_ranking_data(
            country_data.loc[country_data["country"].isin(["Brazil", "India"])],
            "air_quality",
        )
        self.assertEqual(ranking["country"].tolist(), ["Brazil", "India"])

        result = calculate_pearson_correlation(
            country_data, "air_quality", "life_expectancy"
        )
        actual_air_quality = result.paired_data.set_index("country")["air_quality"]
        self.assertEqual(actual_air_quality["Brazil"], 4.0)
        self.assertEqual(actual_air_quality["Ghana"], 8.0)
        self.assertEqual(actual_air_quality["India"], 12.0)


if __name__ == "__main__":
    unittest.main()
