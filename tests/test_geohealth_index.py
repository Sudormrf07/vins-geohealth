import unittest

from utils.geohealth_index import (
    calculate_geohealth_index,
    get_geohealth_rating,
)


class GeoHealthIndexTests(unittest.TestCase):
    def setUp(self):
        self.favorable_indicators = {
            "air_quality": 0,
            "water_access": 100,
            "life_expectancy": 85,
            "malaria_prevalence": 0,
            "diabetes_prevalence": 0,
        }

    def test_best_and_worst_anchor_values(self):
        self.assertEqual(calculate_geohealth_index(self.favorable_indicators), 100)
        indicators_with_spending = dict(
            self.favorable_indicators, health_expenditure=99
        )
        self.assertEqual(
            calculate_geohealth_index(indicators_with_spending), 100
        )
        indicators_with_forest_cover = dict(
            self.favorable_indicators, forest_cover=0
        )
        self.assertEqual(
            calculate_geohealth_index(indicators_with_forest_cover), 100
        )

        worst_indicators = {
            "air_quality": 50,
            "water_access": 0,
            "life_expectancy": 50,
            "malaria_prevalence": 20,
            "diabetes_prevalence": 20,
        }
        self.assertEqual(calculate_geohealth_index(worst_indicators), 0)

    def test_each_component_has_equal_weight_and_clips_at_anchors(self):
        indicators = dict(self.favorable_indicators, air_quality=25)
        self.assertEqual(calculate_geohealth_index(indicators), 90)

        indicators["air_quality"] = 100
        self.assertEqual(calculate_geohealth_index(indicators), 80)

    def test_rating_categories_include_lower_boundaries(self):
        self.assertEqual(get_geohealth_rating(100), "Excellent")
        self.assertEqual(get_geohealth_rating(80), "Excellent")
        self.assertEqual(get_geohealth_rating(60), "Good")
        self.assertEqual(get_geohealth_rating(40), "Moderate")
        self.assertEqual(get_geohealth_rating(20), "Poor")
        self.assertEqual(get_geohealth_rating(0), "Critical")

    def test_invalid_or_missing_indicator_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "air_quality"):
            calculate_geohealth_index({"water_access": 50})

        indicators = dict(self.favorable_indicators, water_access=101)
        with self.assertRaisesRegex(ValueError, "water_access"):
            calculate_geohealth_index(indicators)

    def test_invalid_score_is_rejected(self):
        for score in (-1, 101, float("nan")):
            with self.subTest(score=score), self.assertRaises(ValueError):
                get_geohealth_rating(score)


if __name__ == "__main__":
    unittest.main()
