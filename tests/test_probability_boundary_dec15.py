"""Boundary tests for fractional and legacy percentage model scores."""
import math, unittest
from backend.probability import normalize_probability

class ProbabilityBoundaryTests(unittest.TestCase):
    def test_fractional_and_percent_inputs(self):
        cases=[("0.25",0.25),(" 45 ",0.45),(0,0.0),(1,1.0),(100,1.0),(250,1.0),(-5,0.0)]
        for value,expected in cases:
            with self.subTest(value=value): self.assertEqual(normalize_probability(value),expected)
    def test_boolean_and_unparseable_inputs_are_rejected(self):
        for value in (True,False,None,"","   ","risk",[],{}):
            with self.subTest(value=repr(value)), self.assertRaises(ValueError): normalize_probability(value)
    def test_all_nonfinite_representations_are_rejected(self):
        for value in (math.nan,math.inf,-math.inf,"nan","Infinity","-inf"):
            with self.subTest(value=value), self.assertRaises(ValueError): normalize_probability(value)

if __name__ == "__main__": unittest.main()