"""Probability parsing supports ordinary finite numeric exponent notation."""
import unittest

from backend.probability import normalize_probability


class ProbabilityExponentEdgeTests(unittest.TestCase):
    def test_exponent_strings_follow_the_percent_convention(self):
        self.assertEqual(normalize_probability("2.5e1"), 0.25)
        self.assertEqual(normalize_probability("7.5e-1"), 0.75)
        self.assertEqual(normalize_probability("1e2"), 1.0)

    def test_signed_zero_and_whitespace_are_normalized(self):
        self.assertEqual(normalize_probability(" -0.0 "), 0.0)
        self.assertEqual(normalize_probability(" 0 "), 0.0)

if __name__ == "__main__":
    unittest.main()