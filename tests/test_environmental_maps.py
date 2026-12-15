import unittest

import pandas as pd

from pages.environmental_maps import (
    _prepare_environment_data,
    build_environment_map,
    load_environment_data,
)


class EnvironmentalMapTests(unittest.TestCase):
    def test_preparation_drops_missing_codes_and_values(self):
        source = pd.DataFrame(
            [
                {
                    "indicator": "Air Quality",
                    "country": "Example",
                    "iso_alpha": "abc",
                    "value": 12,
                    "unit": "index",
                },
                {
                    "indicator": "Air Quality",
                    "country": "No code",
                    "iso_alpha": None,
                    "value": 20,
                    "unit": "index",
                },
                {
                    "indicator": "Air Quality",
                    "country": "No value",
                    "iso_alpha": "XYZ",
                    "value": None,
                    "unit": "index",
                },
                {
                    "indicator": "Air Quality",
                    "country": "Invalid value",
                    "iso_alpha": "ABC",
                    "value": float("inf"),
                    "unit": "index",
                },
            ]
        )

        prepared = _prepare_environment_data(source)

        self.assertEqual(prepared["country"].tolist(), ["Example"])
        self.assertEqual(prepared["iso_alpha"].tolist(), ["ABC"])

    def test_map_contains_country_hover_data_and_iso_locations(self):
        source = pd.DataFrame(
            [
                {
                    "indicator": "Air Quality",
                    "country": "Example",
                    "iso_alpha": "abc",
                    "value": 12,
                    "unit": "µg/m³",
                }
            ]
        )

        figure = build_environment_map(source, "Air Quality")

        self.assertEqual(list(figure.data[0].locations), ["ABC"])
        self.assertIn("%{customdata[0]}", figure.data[0].hovertemplate)
        self.assertIn("%{z:,.1f}", figure.data[0].hovertemplate)
        self.assertEqual(figure.layout.coloraxis.colorbar.title.text,
                         "Air Quality (µg/m³)")

    def test_rejects_unsupported_indicator(self):
        with self.assertRaisesRegex(
            ValueError, "Unsupported environmental indicator selection"
        ):
            build_environment_map(pd.DataFrame(), "Noise Pollution")

    def test_loads_reusable_environment_dataset(self):
        data = load_environment_data()

        self.assertEqual(
            set(data["indicator"].unique()),
            {
                "Air Quality",
                "Water Access",
                "CO₂ Emissions",
                "Forest Cover",
                "Sanitation Access",
            },
        )
        self.assertFalse(data.empty)


if __name__ == "__main__":
    unittest.main()
