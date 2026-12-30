import unittest

from backend.explanation_format import (
    format_feature_contributions,
    normalize_risk_factors,
)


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


    def test_api_normalizer_derives_direction_from_finite_displayed_values(self):
        factors = [
            {"feature": " attendance ", "contribution": 0.123456},
            {"feature": "debt", "contribution": "-0.2", "direction": "increases_risk"},
            {"feature": "flat", "contribution": 0, "direction": "decreases_risk"},
            {"feature": "below-display-precision", "contribution": 0.00001},
        ]

        result = normalize_risk_factors(factors)

        self.assertEqual(result, [
            {"feature": "attendance", "contribution": 0.1235, "direction": "increases_risk"},
            {"feature": "debt", "contribution": -0.2, "direction": "decreases_risk"},
            {"feature": "flat", "contribution": 0.0, "direction": "neutral"},
            {"feature": "below-display-precision", "contribution": 0.0, "direction": "neutral"},
        ])

    def test_api_normalizer_omits_malformed_and_non_finite_records(self):
        factors = [
            None,
            "not a feature record",
            {"feature": "missing contribution"},
            {"feature": "", "contribution": 0.5},
            {"feature": 12, "contribution": 0.5},
            {"feature": "boolean", "contribution": True},
            {"feature": "nan", "contribution": float("nan")},
            {"feature": "positive infinity", "contribution": float("inf")},
            {"feature": "negative infinity", "contribution": float("-inf")},
            {"feature": "not numeric", "contribution": object()},
            {"feature": "x" * 201, "contribution": 0.5},
        ]

        self.assertEqual(normalize_risk_factors(factors), [])
        self.assertEqual(normalize_risk_factors(None), [])
        self.assertEqual(normalize_risk_factors("not-a-list"), [])

    def test_api_normalizer_does_not_mutate_model_output(self):
        factors = [{"feature": "attendance", "contribution": 0.5, "direction": "wrong"}]
        before = [dict(factor) for factor in factors]

        normalize_risk_factors(factors)

        self.assertEqual(factors, before)


if __name__ == "__main__":
    unittest.main()