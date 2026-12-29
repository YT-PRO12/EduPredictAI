"""Intervention persistence errors must not disclose infrastructure details."""
import unittest

from backend.intervention_responses import save_interventions_response


class InterventionErrorDisclosureTests(unittest.TestCase):
    def test_persistence_failure_returns_a_sanitized_error(self):
        internal_detail = "private persistence stack trace marker"

        def fail_persistence(_student_id, _interventions):
            raise RuntimeError(internal_detail)

        result = save_interventions_response(
            "synthetic-student",
            [{"id": 1, "status": "pending"}],
            fail_persistence,
        )

        self.assertEqual(result, {
            "error": "Could not save interventions.",
            "detail": "Internal persistence error.",
        })
        self.assertNotIn(internal_detail, str(result))
        self.assertNotIn("Traceback", str(result))

    def test_success_preserves_the_response_contract_and_persists_once(self):
        calls = []

        def persist(student_id, interventions):
            calls.append((student_id, interventions))

        payload = [{"id": 2, "status": "completed"}]
        result = save_interventions_response(
            "synthetic-student",
            payload,
            persist,
        )

        self.assertEqual(calls, [("synthetic-student", payload)])
        self.assertEqual(result, {
            "message": "Interventions saved successfully",
            "student_id": "synthetic-student",
        })


if __name__ == "__main__":
    unittest.main()
