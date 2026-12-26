# Student assessment history pagination

The existing `GET /students/{student_id}/assessments` response remains unchanged
for compatibility. New clients can use
`GET /students/{student_id}/assessments/page?limit=50` and follow the returned
`pagination.next_cursor` value:

```json
{
  "items": [],
  "pagination": {
    "limit": 50,
    "has_more": true,
    "next_cursor": "eyJzdHVkZW50X2lk..."
  }
}
```

The page endpoint uses keyset pagination ordered by `created_at ASC, id ASC`.
The composite order is deterministic when multiple assessments share a
timestamp, and the database's `(student_id, created_at, id)` index supports the
student-scoped lookup. Pages fetch one extra row to determine `has_more` without
running a separate count query. The limit is bounded from 1 to 100.

Cursors are opaque navigation tokens, not signed authorization credentials.
They contain the student scope and last-seen sort key, are validated before
querying, and must never be treated as an access-control boundary. Authentication
and authorization remain separate application responsibilities.

Verify the behavior with:

```bash
python -m unittest discover -s tests -p 'test_assessment_keyset_pagination.py' -v
```
