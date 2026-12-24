import unittest

from backend.explanation_format import format_feature_contributions


class ExplanationDirectionContracts(unittest.TestCase):
    def test_positive_negative_and_zero_values_have_distinct_directions(self):
        result = format_feature_contributions(
            ["num__attendance", "cat__course", "num__late_submissions"],
            [0.4, -0.2, 0.0],
        )
        by_feature = {item["feature"]: item for item in result}

        self.assertEqual(by_feature["attendance"]["direction"], "increases_risk")
        self.assertEqual(by_feature["course"]["direction"], "decreases_risk")
        self.assertEqual(by_feature["late_submissions"]["direction"], "neutral")
        self.assertEqual(by_feature["late_submissions"]["contribution"], 0.0)

    def test_display_prefixes_are_removed_without_changing_contribution(self):
        result = format_feature_contributions(["cat__program"], [-0.12555])
        self.assertEqual(result, [{
            "feature": "program",
            "contribution": -0.1255,
            "direction": "decreases_risk",
        }])


if __name__ == "__main__":
    unittest.main()