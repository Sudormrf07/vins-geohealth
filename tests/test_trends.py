import unittest

import pandas as pd

from utils.trends import (
    build_illustrative_historical_data,
    build_trend_interpretation,
    calculate_trend_summary,
)


class TrendTests(unittest.TestCase):
    def setUp(self):
        self.country_data = pd.DataFrame(
            [
                {
                    "country": "Example",
                    "life_expectancy": 70.0,
                    "air_quality": 20.0,
                    "water_access": 80.0,
                    "malaria_prevalence": 5.0,
                    "diabetes_prevalence": 10.0,
                }
            ]
        )

    def test_illustrative_series_is_anchored_to_current_values(self):
        history = build_illustrative_historical_data(
            self.country_data, start_year=2000, end_year=2002
        )
        self.assertEqual(history["year"].tolist(), [2000, 2001, 2002])
        self.assertAlmostEqual(history.iloc[-1]["life_expectancy"], 70.0)
        self.assertAlmostEqual(history.iloc[-1]["air_quality"], 20.0)
        self.assertLess(history.iloc[0]["water_access"], history.iloc[-1]["water_access"])
        self.assertIn("geohealth_index", history)

    def test_summary_and_interpretation_report_percentage_change(self):
        history = build_illustrative_historical_data(
            self.country_data, start_year=2000, end_year=2002
        )
        summary = calculate_trend_summary(history, "Life Expectancy")
        self.assertAlmostEqual(summary["percent_change"], 12.9032258065)
        self.assertEqual(
            build_trend_interpretation("Life Expectancy", summary),
            "Life Expectancy increased by 12.9% during the selected period (2000–2002).",
        )

    def test_percentage_change_is_undefined_for_zero_start(self):
        series = pd.DataFrame({"year": [2000, 2001], "water_access": [0.0, 10.0]})
        summary = calculate_trend_summary(series, "Water Access")
        self.assertIsNone(summary["percent_change"])
        self.assertIn("percentage change is undefined", build_trend_interpretation("Water Access", summary))

    def test_rejects_reversed_year_range(self):
        with self.assertRaisesRegex(ValueError, "start_year"):
            build_illustrative_historical_data(
                self.country_data, start_year=2002, end_year=2000
            )


if __name__ == "__main__":
    unittest.main()
