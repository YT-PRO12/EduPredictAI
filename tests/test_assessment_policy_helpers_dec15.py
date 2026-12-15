"""Small deterministic policy helpers used by assessment summaries."""
import unittest
from backend.assessments import get_status, get_monitoring_frequency

class AssessmentPolicyHelperTests(unittest.TestCase):
    def test_documented_risk_levels_map_to_status(self):
        self.assertEqual(get_status("HIGH"),"Needs attention")
        self.assertEqual(get_status("MEDIUM"),"Monitoring")
        self.assertEqual(get_status("LOW"),"Stable")
    def test_documented_risk_levels_map_to_review_frequency(self):
        self.assertEqual(get_monitoring_frequency("HIGH"),"Weekly")
        self.assertEqual(get_monitoring_frequency("MEDIUM"),"Every 2 weeks")
        self.assertEqual(get_monitoring_frequency("LOW"),"Monthly")
    def test_unknown_risk_level_falls_back_to_stable_monthly_policy(self):
        self.assertEqual(get_status("UNRECOGNIZED"),"Stable")
        self.assertEqual(get_monitoring_frequency("UNRECOGNIZED"),"Monthly")

if __name__ == "__main__": unittest.main()