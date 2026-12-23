import unittest

from backend.probability import normalize_probability


class ProbabilityBooleanInputContracts(unittest.TestCase):
    def test_boolean_values_are_not_accepted_as_numeric_probabilities(self):
        for value in (True, False):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    normalize_probability(value)


if __name__ == "__main__":
    unittest.main()