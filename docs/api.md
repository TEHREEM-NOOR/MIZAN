# API (version 1, prefix /api/v1)

| Method | Path | Purpose |
|---|---|---|
| GET | /health | Status plus database: `healthy` and `ok`, or `degraded` and `unavailable` |
| GET | /profiles | List profiles |
| GET | /profiles/{id} | One profile, 404 if unknown |
| GET | /models | List models |
| GET | /engines | List engines |
| GET | /engines/{id}/capabilities | Capabilities, 404 if unknown |

Planned, not implemented: POST /analyses, /comparisons, /generations.

All errors use one shape:

```json
{"error": {"code": "http_error", "message": "...", "details": null}}
```

Codes: `http_error`, `validation_error` (with details), `internal_error` (no internals exposed). Interactive docs: http://localhost:8010/docs