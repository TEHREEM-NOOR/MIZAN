# Architecture

Modular monolith, run as three Docker containers.

- `frontend/`: React, TypeScript, Vite. `services/` makes all API calls, `hooks/useApi` manages loading and errors (`hooks/useTextProcessing` runs on a button click), `features/` holds pages, `app/modules.ts` is the single source for the eleven modules.
- `backend/app/`: FastAPI. `api/v1` routes, `schemas` Pydantic models, `profiles` MSA and Quranic definitions, `engines` and `adapters` registries, `db` SQLAlchemy, `core` settings and errors, `text_processing` the Arabic text processing subsystem (M2).
- PostgreSQL: its own container and volume.

## Principles

- Knowledge, gold annotations and model predictions stay separate.
- Input text is never normalized unless a policy is explicitly requested. The default is `none` and the policy is explicit in every response.
- A registry entry is not an implementation. Status values: planned, available, unavailable, disabled, error.
- The app must stay useful when the database or an external model is down.
- MSA and Quranic Arabic are separate profiles.
- Text processing is not morphological analysis.

## Text processing subsystem (M2)

`ArabicTextProcessor` runs: validate, inspect characters, classify orthography, tokenize, apply normalization. Modules: `unicode_inspector`, `character_classifier`, `arabic_characters`, `orthography`, `tokenizer`, `normalization/` (policies and normalizer), `processor`. Analysis is computed from the original text; normalization is a separate output. It is stateless, uses only the Python standard library, and needs no database. See docs/m2-text-processing.md.

## Not yet built

Morphological analysis engines (roots, patterns, lemmas, clitics), the model adapter interface, comparison and evaluation, gold data, Quranic verse data.
## M3 phonology layer
backend/app/phonology holds sound data, queries and comparison; backend/app/knowledge holds concepts; schemas live in backend/app/schemas. Frontend lab: frontend/src/features/phonology.

## M4 syllable layer
backend/app/syllable holds MSA phonotactics, syllabification, weight, clusters and stress (Ryding 2005 Ch. 2). It reads M3 sounds by id and never copies them. Frontend lab: frontend/src/features/syllable. See docs/m4-phonotactics-syllable-stress.md.



backend/app/root_pattern holds the MSA root-and-pattern engine: classification, measure inventory, combination, derivation and recognition. Schemas: schemas/root_pattern*.py. Frontend: frontend/src/features/root-pattern. See docs/m5-root-pattern-morphology.md.
