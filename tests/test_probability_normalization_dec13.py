"""Finite-number and percent-convention tests for risk probabilities."""
import math
import unittest

from backend.probability import normalize_probability


class ProbabilityNormalizationTests(unittest.TestCase):
    def test_fraction_and_percent_conventions(self):
        self.assertEqual(normalize_probability(0.42), 0.42)
        self.assertEqual(normalize_probability(42), 0.42)
        self.assertEqual(normalize_probability(1), 1.0)
        self.assertEqual(normalize_probability(100), 1.0)

    def test_out_of_range_finite_values_are_clamped(self):
        self.assertEqual(normalize_probability(-10), 0.0)
        self.assertEqual(normalize_probability(150), 1.0)

    def test_boolean_empty_and_non_finite_values_are_rejected(self):
        for value in (True, False, None, "", "not-a-number", math.nan, math.inf, -math.inf):
            with self.subTest(value=repr(value)):
                with self.assertRaises(ValueError):
                    normalize_probability(value)


if __name__ == "__main__":
    unittest.main()
