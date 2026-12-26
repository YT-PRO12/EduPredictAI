"""Opaque keyset cursors for deterministic per-student assessment history."""
import base64
import binascii
import json


def encode_assessment_cursor(student_id, created_at, assessment_id):
    if not all(isinstance(value, str) and value for value in (student_id, created_at, assessment_id)):
        raise ValueError("cursor fields must be non-empty strings")
    payload = {
        "student_id": student_id,
        "created_at": created_at,
        "id": assessment_id,
    }
    encoded = base64.urlsafe_b64encode(
        json.dumps(payload, separators=(",", ":")).encode("utf-8")
    ).decode("ascii")
    return encoded.rstrip("=")


def decode_assessment_cursor(cursor, student_id):
    """Decode a cursor and ensure it belongs to the requested student."""
    if cursor is None:
        return None
    if not isinstance(cursor, str) or not cursor or len(cursor) > 2048:
        raise ValueError("invalid cursor")

    try:
        padded = cursor + "=" * (-len(cursor) % 4)
        raw = base64.b64decode(padded, altchars=b"-_", validate=True)
        payload = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeError, binascii.Error, json.JSONDecodeError) as error:
        raise ValueError("invalid cursor") from error

    if (
        not isinstance(payload, dict)
        or payload.get("student_id") != student_id
        or not isinstance(payload.get("created_at"), str)
        or not payload["created_at"]
        or not isinstance(payload.get("id"), str)
        or not payload["id"]
    ):
        raise ValueError("cursor does not match the requested student history")

    return payload["created_at"], payload["id"]
