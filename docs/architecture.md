# Architecture

Modular monolith, run as three Docker containers.

- `frontend/`: React, TypeScript, Vite. `services/` makes all API calls, `hooks/useApi` manages loading and errors, `features/` holds pages, `app/modules.ts` is the single source for the eleven modules.
- `backend/app/`: FastAPI. `api/v1` routes, `schemas` Pydantic models, `profiles` MSA and Quranic definitions, `engines` and `adapters` registries, `db` SQLAlchemy, `core` settings and errors.
- PostgreSQL: its own container and volume.

## Principles

- Knowledge, gold annotations and model predictions stay separate.
- Input text is never normalized. The policy is explicit in every response.
- A registry entry is not an implementation. Status values: planned, available, unavailable, disabled, error.
- The app must stay useful when the database or an external model is down.
- MSA and Quranic Arabic are separate profiles.

## Not yet built

Analysis engines, the model adapter interface, comparison and evaluation, gold data.