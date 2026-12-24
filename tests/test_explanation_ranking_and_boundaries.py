import unittest

from backend.explanation_format import format_feature_contributions


class ExplanationRankingAndBoundaryContracts(unittest.TestCase):
    def test_results_are_ranked_by_absolute_contribution_and_limited(self):
        names = [f"feature_{index}" for index in range(10)]
        values = [0.1, -0.9, 0.2, -0.8, 0.3, -0.7, 0.4, -0.6, 0.5, -0.5]
        result = format_feature_contributions(names, values, limit=8)

        self.assertEqual(len(result), 8)
        self.assertEqual(result[0]["feature"], "feature_1")
        self.assertEqual(result[1]["feature"], "feature_3")
        self.assertEqual(result[-1]["feature"], "feature_8")

    def test_equal_magnitudes_keep_the_original_feature_order(self):
        result = format_feature_contributions(["first", "second"], [0.5, -0.5])
        self.assertEqual([item["feature"] for item in result], ["first", "second"])

    def test_mismatched_lengths_and_non_finite_values_are_rejected(self):
        for names, values in [
            (["attendance"], []),
            (["attendance"], [float("nan")]),
            (["attendance"], [float("inf")]),
        ]:
            with self.subTest(names=names, values=values):
                with self.assertRaises(ValueError):
                    format_feature_contributions(names, values)

    def test_limit_must_be_a_non_negative_integer(self):
        for limit in (-1, True, 1.5):
            with self.subTest(limit=limit):
                with self.assertRaises(ValueError):
                    format_feature_contributions(["attendance"], [0.2], limit=limit)


if __name__ == "__main__":
    unittest.main()