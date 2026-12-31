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

Cursors are limited to 2,048 characters. The encoder enforces the same
limit as the decoder, so it never returns a token that cannot be consumed by
the next page request. Oversized identifier payloads fail early with a stable
validation error.

Cursors are opaque navigation tokens, not signed authorization credentials.
They contain exactly the student scope and last-seen sort key. The decoder checks
canonical URL-safe Base64, the expected payload fields, student scope, and an
ISO-8601 datetime before issuing the keyset query. This prevents malformed sort
keys from silently shifting page boundaries; it does not provide tamper-proofing.
Cursors must never be treated as an access-control boundary. Authentication and
authorization remain separate application responsibilities.

Verify the behavior with:

```bash
python -m unittest discover -s tests -p 'test_assessment_keyset_pagination.py' -v
python -m unittest discover -s tests -p 'test_assessment_cursor_contract.py' -v
```
