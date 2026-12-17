"""Risk labels map to stable operator-facing action text."""
import unittest

from backend.assessments import get_monitoring_frequency, get_status


class AssessmentRiskLabelTests(unittest.TestCase):
    def test_high_medium_and_low_statuses_are_explicit(self):
        self.assertEqual(get_status("HIGH"), "Needs attention")
        self.assertEqual(get_status("MEDIUM"), "Monitoring")
        self.assertEqual(get_status("LOW"), "Stable")

    def test_monitoring_frequency_matches_each_risk_tier(self):
        self.assertEqual(get_monitoring_frequency("HIGH"), "Weekly")
        self.assertEqual(get_monitoring_frequency("MEDIUM"), "Every 2 weeks")
        self.assertEqual(get_monitoring_frequency("LOW"), "Monthly")

    def test_unknown_risk_label_falls_back_to_stable_copy(self):
        self.assertEqual(get_status("UNKNOWN"), "Stable")
        self.assertEqual(get_monitoring_frequency("UNKNOWN"), "Monthly")

if __name__ == "__main__":
    unittest.main()