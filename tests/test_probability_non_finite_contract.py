import unittest

from backend.probability import normalize_probability


class ProbabilityNonFiniteContracts(unittest.TestCase):
    def test_nan_and_infinity_are_rejected(self):
        for value in (float("nan"), float("inf"), float("-inf"), "nan", "inf", "-inf"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    normalize_probability(value)


if __name__ == "__main__":
    unittest.main()