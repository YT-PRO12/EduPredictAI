import sqlite3
from contextlib import closing
from pathlib import Path
from datetime import datetime


BASE_DIR = Path(__file__).resolve().parent.parent

DATABASE_DIR = BASE_DIR / "database"
DATABASE_DIR.mkdir(exist_ok=True)

DATABASE_PATH = DATABASE_DIR / "edupredict.db"


def get_connection():
    connection = sqlite3.connect(
        DATABASE_PATH
    )

    connection.row_factory = sqlite3.Row

    return connection


def initialize_database():
    with closing(get_connection()) as connection, connection:
        cursor = connection.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS assessments (
                id TEXT PRIMARY KEY,
                student_id TEXT NOT NULL,
                student_name TEXT NOT NULL,
                course TEXT,
                year TEXT,
                probability REAL NOT NULL,
                risk TEXT NOT NULL,
                status TEXT,
                monitoring TEXT,
                risk_factors TEXT,
                interventions TEXT,
                student_data TEXT,
                created_at TEXT NOT NULL
            )
            """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_assessments_student_created "
            "ON assessments(student_id, created_at, id)"
        )



def insert_assessment(data):
    with closing(get_connection()) as connection, connection:
        cursor = connection.cursor()

        cursor.execute(
            """
            INSERT INTO assessments (
                id,
                student_id,
                student_name,
                course,
                year,
                probability,
                risk,
                status,
                monitoring,
                risk_factors,
                interventions,
                student_data,
                created_at
            )
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                data["id"],
                data["student_id"],
                data["student_name"],
                data.get("course"),
                data.get("year"),
                data["probability"],
                data["risk"],
                data.get("status"),
                data.get("monitoring"),
                data.get("risk_factors", "[]"),
                data.get("interventions", "[]"),
                data.get("student_data", "{}"),
                data["created_at"],
            ),
        )



def get_all_assessments():
    with closing(get_connection()) as connection:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT *
            FROM assessments
            ORDER BY created_at DESC, id DESC
            """
        )

        rows = cursor.fetchall()


        return [dict(row) for row in rows]


def get_student_assessments(student_id):
    with closing(get_connection()) as connection:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT *
            FROM assessments
            WHERE student_id = ?
            ORDER BY created_at ASC, id ASC
            """,
            (student_id,),
        )

        rows = cursor.fetchall()


        return [dict(row) for row in rows]


def initialize_interventions_table():
    with closing(get_connection()) as connection, connection:
        cursor = connection.cursor()

        cursor.execute(
            """
            CREATE TABLE IF NOT EXISTS interventions (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                student_id TEXT NOT NULL,
                intervention_id INTEGER NOT NULL,
                week INTEGER,
                title TEXT,
                description TEXT,
                status TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """
        )
        cursor.execute(
            "CREATE INDEX IF NOT EXISTS idx_interventions_student_week "
            "ON interventions(student_id, week, id)"
        )



def save_student_interventions(
    student_id,
    interventions,
):
    # The connection context commits or rolls back; closing also releases locks.
    with closing(get_connection()) as connection, connection:
        cursor = connection.cursor()

        cursor.execute(
            """
            DELETE FROM interventions
            WHERE student_id = ?
            """,
            (student_id,),
        )

        for item in interventions:
            cursor.execute(
                """
                INSERT INTO interventions (
                    student_id,
                    intervention_id,
                    week,
                    title,
                    description,
                    status,
                    updated_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (
                    student_id,
                    int(item["id"]),
                    item.get("week"),
                    item.get("title"),
                    item.get("description"),
                    item.get(
                        "status",
                        "pending",
                    ),
                    datetime.now().isoformat(),
                ),
            )


def get_student_interventions(
    student_id,
):
    with closing(get_connection()) as connection:
        cursor = connection.cursor()

        cursor.execute(
            """
            SELECT
                intervention_id AS id,
                week,
                title,
                description,
                status,
                updated_at
            FROM interventions
            WHERE student_id = ?
            ORDER BY week ASC, interventions.id ASC
            """,
            (student_id,),
        )

        rows = cursor.fetchall()


        return [dict(row) for row in rows]



def get_student_assessments_page(student_id, *, limit=50, after=None):
    """Return one stable keyset page of student history and whether more exists."""
    if isinstance(limit, bool) or not isinstance(limit, int) or not 1 <= limit <= 100:
        raise ValueError("limit must be an integer in [1, 100]")
    if after is not None and (
        not isinstance(after, tuple)
        or len(after) != 2
        or any(not isinstance(value, str) or not value for value in after)
    ):
        raise ValueError("after must contain a timestamp and assessment ID")

    with closing(get_connection()) as connection:
        cursor = connection.cursor()
        if after is None:
            cursor.execute(
                """
                SELECT * FROM assessments
                WHERE student_id = ?
                ORDER BY created_at ASC, id ASC
                LIMIT ?
                """,
                (student_id, limit + 1),
            )
        else:
            cursor.execute(
                """
                SELECT * FROM assessments
                WHERE student_id = ? AND (created_at, id) > (?, ?)
                ORDER BY created_at ASC, id ASC
                LIMIT ?
                """,
                (student_id, after[0], after[1], limit + 1),
            )

        rows = cursor.fetchall()
        has_more = len(rows) > limit
        return [dict(row) for row in rows[:limit]], has_more
