import unittest

import pandas as pd

from utils.geohealth_index import calculate_geohealth_index
from utils.rankings import build_ranking_data


class CountryRankingsTests(unittest.TestCase):
    def setUp(self):
        self.country_data = pd.DataFrame(
            [
                {
                    "country": "Beta",
                    "population": 1_000,
                    "life_expectancy": 70,
                    "health_expenditure": 5.0,
                    "air_quality": 20,
                    "water_access": 70,
                    "forest_cover": 25,
                    "malaria_prevalence": 10,
                    "diabetes_prevalence": 8,
                },
                {
                    "country": "Alpha",
                    "population": 2_000,
                    "life_expectancy": 80,
                    "health_expenditure": 3.5,
                    "air_quality": 10,
                    "water_access": 90,
                    "forest_cover": 45,
                    "malaria_prevalence": 5,
                    "diabetes_prevalence": 4,
                },
                {
                    "country": "Gamma",
                    "population": 3_000,
                    "life_expectancy": 60,
                    "health_expenditure": 8.0,
                    "air_quality": 30,
                    "water_access": 50,
                    "forest_cover": 10,
                    "malaria_prevalence": 15,
                    "diabetes_prevalence": 12,
                },
            ]
        )

    def test_geohealth_index_ranks_highest_score_first(self):
        ranking = build_ranking_data(self.country_data, "geohealth_index")

        scores = [
            calculate_geohealth_index(country)
            for country in ranking.to_dict(orient="records")
        ]
        self.assertEqual(scores, sorted(scores, reverse=True))
        self.assertEqual(ranking["rank"].tolist(), [1, 2, 3])

    def test_burdens_and_air_quality_rank_lower_values_first(self):
        for indicator in (
            "air_quality",
            "malaria_prevalence",
            "diabetes_prevalence",
        ):
            with self.subTest(indicator=indicator):
                ranking = build_ranking_data(self.country_data, indicator)
                self.assertEqual(
                    ranking[indicator].tolist(),
                    sorted(self.country_data[indicator].tolist()),
                )

    def test_selected_numeric_indicators_rank_higher_values_first(self):
        for indicator in (
            "life_expectancy",
            "water_access",
            "population",
            "health_expenditure",
            "forest_cover",
        ):
            with self.subTest(indicator=indicator):
                ranking = build_ranking_data(self.country_data, indicator)
                self.assertEqual(
                    ranking[indicator].tolist(),
                    sorted(self.country_data[indicator].tolist(), reverse=True),
                )

    def test_equal_values_use_country_name_as_tie_breaker(self):
        country_data = self.country_data.copy()
        country_data["water_access"] = 80

        ranking = build_ranking_data(country_data, "water_access")

        self.assertEqual(ranking["country"].tolist(), ["Alpha", "Beta", "Gamma"])

    def test_unknown_indicator_is_rejected(self):
        with self.assertRaisesRegex(ValueError, "Unsupported ranking indicator"):
            build_ranking_data(self.country_data, "unknown_indicator")


if __name__ == "__main__":
    unittest.main()
