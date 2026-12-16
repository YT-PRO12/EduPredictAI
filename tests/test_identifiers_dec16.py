"""Assessment identifiers must be opaque, stable strings with UUID entropy."""
import re
import unittest
from backend.identifiers import new_assessment_id


class AssessmentIdentifierTests(unittest.TestCase):
    def test_identifier_matches_documented_prefix_and_hex_format(self):
        identifier = new_assessment_id()
        self.assertRegex(identifier, r"^ASSESS-[0-9a-f]{32}$")

    def test_independent_calls_do_not_reuse_identifiers(self):
        identifiers = {new_assessment_id() for _ in range(1000)}
        self.assertEqual(len(identifiers), 1000)

    def test_identifier_is_not_derived_from_user_supplied_data(self):
        self.assertNotRegex(new_assessment_id(), r"student|name|email")

if __name__ == "__main__":
    unittest.main()