"""String and boundary representations follow the probability API contract."""
import math
import unittest

from backend.probability import normalize_probability


class ProbabilityStringBoundaryTests(unittest.TestCase):
    def test_whitespace_and_percent_style_strings_are_supported(self):
        self.assertEqual(normalize_probability(" 0.375 "), 0.375)
        self.assertEqual(normalize_probability("75"), 0.75)
        self.assertEqual(normalize_probability("100"), 1.0)

    def test_values_beyond_percent_range_are_clamped_after_scaling(self):
        self.assertEqual(normalize_probability(150), 1.0)
        self.assertEqual(normalize_probability(-5), 0.0)
        self.assertEqual(normalize_probability(0), 0.0)

    def test_boolean_and_nonfinite_values_never_become_probabilities(self):
        for value in (True, False, math.nan, math.inf, -math.inf, "nan", "inf"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                normalize_probability(value)

if __name__ == "__main__":
    unittest.main()