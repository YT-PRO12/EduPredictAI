"""Opaque keyset cursors for deterministic per-student assessment history."""
import base64
import binascii
from datetime import datetime
import json


def _validate_timestamp(value):
    if not isinstance(value, str) or not value or "T" not in value:
        raise ValueError("cursor timestamp must be an ISO-8601 datetime")
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError as error:
        raise ValueError("cursor timestamp must be an ISO-8601 datetime") from error


def encode_assessment_cursor(student_id, created_at, assessment_id):
    if not all(isinstance(value, str) and value for value in (student_id, created_at, assessment_id)):
        raise ValueError("cursor fields must be non-empty strings")
    _validate_timestamp(created_at)
    payload = {
        "student_id": student_id,
        "created_at": created_at,
        "id": assessment_id,
    }
    encoded = base64.urlsafe_b64encode(
        json.dumps(payload, separators=(",", ":")).encode("utf-8")
    ).decode("ascii").rstrip("=")
    if len(encoded) > 2048:
        raise ValueError("encoded cursor exceeds the supported maximum length")
    return encoded


def decode_assessment_cursor(cursor, student_id):
    """Decode a cursor and ensure it belongs to the requested student."""
    if cursor is None:
        return None
    if not isinstance(cursor, str) or not cursor or len(cursor) > 2048:
        raise ValueError("invalid cursor")

    try:
        padded = cursor + "=" * (-len(cursor) % 4)
        raw = base64.b64decode(padded, altchars=b"-_", validate=True)
        if base64.urlsafe_b64encode(raw).decode("ascii").rstrip("=") != cursor:
            raise ValueError("non-canonical cursor encoding")
        payload = json.loads(raw.decode("utf-8"))
    except (ValueError, UnicodeError, binascii.Error, json.JSONDecodeError) as error:
        raise ValueError("invalid cursor") from error

    if (
        not isinstance(payload, dict)
        or set(payload) != {"student_id", "created_at", "id"}
        or payload.get("student_id") != student_id
        or not isinstance(payload.get("id"), str)
        or not payload["id"]
    ):
        raise ValueError("cursor does not match the requested student history")

    try:
        _validate_timestamp(payload.get("created_at"))
    except ValueError as error:
        raise ValueError("invalid cursor") from error

    return payload["created_at"], payload["id"]
