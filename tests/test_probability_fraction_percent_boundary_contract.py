import unittest

from backend.probability import normalize_probability


class ProbabilityFractionPercentBoundaryContracts(unittest.TestCase):
    def test_one_is_interpreted_as_a_full_fraction_not_one_percent(self):
        self.assertEqual(normalize_probability(1), 1.0)
        self.assertEqual(normalize_probability("1"), 1.0)

    def test_values_greater_than_one_follow_the_percent_convention(self):
        self.assertEqual(normalize_probability(75), 0.75)
        self.assertEqual(normalize_probability("75"), 0.75)


if __name__ == "__main__":
    unittest.main()