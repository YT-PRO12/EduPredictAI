import unittest

from backend.probability import normalize_probability


class ProbabilityClampingContracts(unittest.TestCase):
    def test_negative_values_clamp_to_zero(self):
        self.assertEqual(normalize_probability(-0.25), 0.0)
        self.assertEqual(normalize_probability("-20"), 0.0)

    def test_percent_values_above_one_clamp_to_one(self):
        self.assertEqual(normalize_probability(125), 1.0)
        self.assertEqual(normalize_probability("250"), 1.0)


if __name__ == "__main__":
    unittest.main()