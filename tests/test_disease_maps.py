import unittest

import pandas as pd

from pages.disease_maps import (
    _prepare_disease_data,
    build_disease_map,
)


class DiseaseMapTests(unittest.TestCase):
    def test_preparation_drops_missing_codes_and_burdens(self):
        source = pd.DataFrame(
            [
                {
                    "disease": "Malaria",
                    "country": "Example",
                    "iso_alpha": "abc",
                    "burden": 12,
                    "unit": "index",
                },
                {
                    "disease": "Malaria",
                    "country": "No code",
                    "iso_alpha": None,
                    "burden": 20,
                    "unit": "index",
                },
                {
                    "disease": "Malaria",
                    "country": "No value",
                    "iso_alpha": "XYZ",
                    "burden": None,
                    "unit": "index",
                },
            ]
        )

        prepared = _prepare_disease_data(source)

        self.assertEqual(prepared["country"].tolist(), ["Example"])
        self.assertEqual(prepared["iso_alpha"].tolist(), ["ABC"])

    def test_map_contains_country_hover_data_and_iso_locations(self):
        source = pd.DataFrame(
            [
                {
                    "disease": "Malaria",
                    "country": "Example",
                    "iso_alpha": "abc",
                    "burden": 12,
                    "unit": "index",
                }
            ]
        )

        figure = build_disease_map(source, "Malaria")

        self.assertEqual(list(figure.data[0].locations), ["ABC"])
        self.assertIn("%{customdata[0]}", figure.data[0].hovertemplate)
        self.assertIn("%{z:,.1f}", figure.data[0].hovertemplate)

    def test_rejects_unsupported_disease(self):
        with self.assertRaisesRegex(ValueError, "Unsupported disease selection"):
            build_disease_map(pd.DataFrame(), "Measles")


if __name__ == "__main__":
    unittest.main()
