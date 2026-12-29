# Intervention persistence error contract

The `POST /students/{student_id}/interventions` endpoint preserves its
existing success response. Persistence failures return a stable, sanitized
error message and a generic detail field; database driver messages, connection
metadata, and stack traces are not part of the public API contract.

The route delegates this response behavior to
`backend/intervention_responses.py`, which is tested without loading the ML
model or opening a database connection:

```bash
python -m unittest discover -s tests -p 'test_intervention_error_disclosure.py' -v
```
