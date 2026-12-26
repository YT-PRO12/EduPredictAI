"""Keyset pages must be deterministic, bounded, and student-scoped."""
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from backend import database
from backend.pagination import decode_assessment_cursor, encode_assessment_cursor


class AssessmentKeysetPaginationTests(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        patcher = patch.object(database, "DATABASE_PATH", Path(directory.name) / "history.db")
        patcher.start()
        self.addCleanup(patcher.stop)
        database.initialize_database()

    def insert(self, identifier, student, created_at):
        database.insert_assessment({
            "id": identifier,
            "student_id": student,
            "student_name": "Synthetic Student",
            "probability": 0.2,
            "risk": "LOW",
            "created_at": created_at,
        })

    def test_pages_cover_tied_timestamps_without_duplicates_or_cross_student_rows(self):
        for identifier, stamp in [
            ("a", "2026-12-26T10:00:00"),
            ("b", "2026-12-26T10:00:00"),
            ("c", "2026-12-26T10:00:00"),
            ("d", "2026-12-26T11:00:00"),
            ("e", "2026-12-26T12:00:00"),
        ]:
            self.insert(identifier, "student-a", stamp)
        self.insert("other-student-row", "student-b", "2026-12-26T09:00:00")

        collected = []
        after = None
        while True:
            page, has_more = database.get_student_assessments_page(
                "student-a", limit=2, after=after
            )
            collected.extend(row["id"] for row in page)
            if not has_more:
                break
            last = page[-1]
            after = (last["created_at"], last["id"])

        self.assertEqual(collected, ["a", "b", "c", "d", "e"])
        self.assertEqual(len(collected), len(set(collected)))

    def test_cursor_round_trip_is_bound_to_student(self):
        token = encode_assessment_cursor("student-a", "2026-12-26T10:00:00", "assessment-1")
        self.assertEqual(
            decode_assessment_cursor(token, "student-a"),
            ("2026-12-26T10:00:00", "assessment-1"),
        )
        with self.assertRaises(ValueError):
            decode_assessment_cursor(token, "student-b")
        with self.assertRaises(ValueError):
            decode_assessment_cursor("not-a-valid-cursor", "student-a")

    def test_page_size_and_cursor_shape_are_bounded(self):
        for limit in [True, 0, 101, 1.5, "10"]:
            with self.subTest(limit=limit):
                with self.assertRaises(ValueError):
                    database.get_student_assessments_page("student-a", limit=limit)
        with self.assertRaises(ValueError):
            database.get_student_assessments_page(
                "student-a", after=("2026-12-26T10:00:00", "")
            )


if __name__ == "__main__":
    unittest.main()
