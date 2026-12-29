"""Sanitized response contracts for intervention persistence operations."""


def save_interventions_response(student_id, interventions, persist):
    """Persist interventions without exposing database or driver exceptions."""
    try:
        persist(student_id, interventions)
    except Exception:
        return {
            "error": "Could not save interventions.",
            "detail": "Internal persistence error.",
        }

    return {
        "message": "Interventions saved successfully",
        "student_id": student_id,
    }
