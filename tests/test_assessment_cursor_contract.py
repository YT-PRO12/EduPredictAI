"""Assessment cursor decoding rejects malformed and ambiguous sort keys."""
import base64
import json
import unittest

from backend.pagination import decode_assessment_cursor, encode_assessment_cursor


def token(payload):
    raw = json.dumps(payload, separators=(",", ":")).encode("utf-8")
    return base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=")


class AssessmentCursorContractTests(unittest.TestCase):
    def test_encode_rejects_non_datetime_sort_keys(self):
        for value in ("", "not-a-date", "2026-12-30", "2026-99-99T10:00:00"):
            with self.subTest(value=value), self.assertRaises(ValueError):
                encode_assessment_cursor("student-a", value, "assessment-1")

    def test_encoder_never_emits_a_cursor_that_the_decoder_will_reject_for_size(self):
        stamp = "2026-12-30T10:00:00"
        token = encode_assessment_cursor("s" * 1400, stamp, "assessment-1")
        self.assertLessEqual(len(token), 2048)
        self.assertEqual(
            decode_assessment_cursor(token, "s" * 1400),
            (stamp, "assessment-1"),
        )

    def test_encoder_rejects_payloads_larger_than_the_decoder_limit(self):
        with self.assertRaisesRegex(ValueError, "supported maximum length"):
            encode_assessment_cursor(
                "s" * 1600,
                "2026-12-30T10:00:00",
                "assessment-1",
            )

    def test_decode_rejects_malformed_timestamps_and_extra_fields(self):
        base = {"student_id": "student-a", "created_at": "2026-12-30T10:00:00", "id": "assessment-1"}
        malformed = [
            {**base, "created_at": "yesterday"},
            {**base, "created_at": "2026-99-99T10:00:00"},
            {**base, "unexpected": "ignored"},
            {"student_id": "student-a", "created_at": base["created_at"]},
            ["student-a", base["created_at"], "assessment-1"],
        ]
        for payload in malformed:
            with self.subTest(payload=payload), self.assertRaises(ValueError):
                decode_assessment_cursor(token(payload), "student-a")

    def test_decode_accepts_offset_aware_and_naive_iso_datetimes(self):
        for stamp in ("2026-12-30T10:00:00", "2026-12-30T10:00:00+05:30", "2026-12-30T04:30:00Z"):
            with self.subTest(stamp=stamp):
                encoded = encode_assessment_cursor("student-a", stamp, "assessment-1")
                self.assertEqual(decode_assessment_cursor(encoded, "student-a"), (stamp, "assessment-1"))

    def test_decode_rejects_noncanonical_base64_and_wrong_student(self):
        encoded = encode_assessment_cursor("student-a", "2026-12-30T10:00:00", "assessment-1")
        with self.assertRaises(ValueError):
            decode_assessment_cursor(encoded + "=", "student-a")
        with self.assertRaises(ValueError):
            decode_assessment_cursor(encoded, "student-b")


if __name__ == "__main__":
    unittest.main()
