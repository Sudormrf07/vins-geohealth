import unittest

import pandas as pd

from utils.correlations import (
    build_correlation_interpretation,
    calculate_pearson_correlation,
    format_indicator_label,
    get_numeric_indicators,
)


class CorrelationTests(unittest.TestCase):
    def setUp(self):
        self.country_data = pd.DataFrame(
            {
                "country": ["A", "B", "C", "D"],
                "health_spending": [1.0, 2.0, 3.0, 4.0],
                "life_expectancy": [10.0, 20.0, 30.0, 40.0],
                "disease_burden": [40.0, 30.0, 20.0, 10.0],
            }
        )

    def test_numeric_indicators_exclude_country_identifier(self):
        self.assertEqual(
            get_numeric_indicators(self.country_data),
            ["health_spending", "life_expectancy", "disease_burden"],
        )

    def test_health_expenditure_is_a_labeled_numeric_indicator(self):
        data = self.country_data.assign(health_expenditure=[3.0, 4.0, 5.0, 6.0])

        self.assertIn("health_expenditure", get_numeric_indicators(data))
        self.assertEqual(
            format_indicator_label("health_expenditure"),
            "Health Expenditure (% of GDP)",
        )

    def test_water_access_is_a_labeled_numeric_indicator(self):
        data = self.country_data.assign(water_access=[70.0, 75.0, 80.0, 85.0])

        self.assertIn("water_access", get_numeric_indicators(data))
        self.assertEqual(
            format_indicator_label("water_access"),
            "Water Access (%)",
        )

    def test_forest_cover_is_a_labeled_numeric_indicator(self):
        data = self.country_data.assign(forest_cover=[20.0, 25.0, 30.0, 35.0])

        self.assertIn("forest_cover", get_numeric_indicators(data))
        self.assertEqual(
            format_indicator_label("forest_cover"),
            "Forest Cover (% of land area)",
        )

    def test_calculates_positive_correlation_and_interpretation(self):
        result = calculate_pearson_correlation(
            self.country_data, "health_spending", "life_expectancy"
        )

        self.assertAlmostEqual(result.coefficient, 1.0)
        self.assertEqual(result.strength, "Very Strong")
        self.assertEqual(result.relationship, "Positive")
        self.assertEqual(result.observations, 4)
        self.assertIn(
            "Countries with higher health spending tend to have higher "
            "life expectancy",
            build_correlation_interpretation(
                "health_spending", "life_expectancy", result, True
            ),
        )

    def test_missing_pairs_are_excluded(self):
        data = self.country_data.copy()
        data.loc[1, "health_spending"] = float("nan")
        data.loc[2, "life_expectancy"] = float("nan")

        result = calculate_pearson_correlation(
            data, "health_spending", "life_expectancy"
        )

        self.assertEqual(result.observations, 2)
        self.assertEqual(result.omitted_rows, 2)
        self.assertEqual(result.paired_data["country"].tolist(), ["A", "D"])

    def test_nullable_numeric_missing_values_are_excluded(self):
        data = pd.DataFrame(
            {
                "country": ["A", "B", "C"],
                "first": pd.Series([1.0, pd.NA, 3.0], dtype="Float64"),
                "second": pd.Series([2.0, 4.0, 6.0], dtype="Float64"),
            }
        )

        result = calculate_pearson_correlation(data, "first", "second")

        self.assertEqual(result.observations, 2)
        self.assertEqual(result.omitted_rows, 1)

    def test_insufficient_complete_data_is_reported(self):
        data = self.country_data.iloc[:1]
        with self.assertRaisesRegex(ValueError, "At least two countries"):
            calculate_pearson_correlation(
                data, "health_spending", "life_expectancy"
            )

    def test_invalid_and_repeated_selections_are_rejected(self):
        with self.assertRaisesRegex(ValueError, "not available"):
            calculate_pearson_correlation(
                self.country_data, "unknown", "life_expectancy"
            )
        with self.assertRaisesRegex(ValueError, "different indicators"):
            calculate_pearson_correlation(
                self.country_data, "life_expectancy", "life_expectancy"
            )

    def test_constant_indicator_has_undefined_correlation(self):
        data = self.country_data.copy()
        data["constant"] = 1.0
        with self.assertRaisesRegex(ValueError, "no variation"):
            calculate_pearson_correlation(data, "health_spending", "constant")


if __name__ == "__main__":
    unittest.main()
