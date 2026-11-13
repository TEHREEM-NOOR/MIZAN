# Architecture

MIZAN (ميزان) is an academic Arabic linguistics and computational morphology workbench implemented as a **modular monolith** and deployed through three Docker containers.

## Application and deployment architecture

The application consists of:

- **`frontend/`** — React, TypeScript and Vite. `services/` makes API calls, `hooks/useApi` manages loading and errors, `hooks/useTextProcessing` runs text processing on a button click, `features/` contains pages and labs, and `app/modules.ts` is the single source for the eleven application modules.
- **`backend/app/`** — FastAPI application. `api/v1` contains HTTP routes; `schemas` contains Pydantic contracts; `profiles` defines linguistic profiles; `engines` and `adapters` contain computational registries; `db` contains SQLAlchemy database infrastructure; `core` contains settings and error handling; and linguistic subsystems are organized in their respective packages.
- **PostgreSQL** — Database server in its own Docker container with a persistent volume.

The existing Docker Compose deployment uses three containers: frontend, backend and PostgreSQL. M7 is intended to be an internal backend module; it does not require a fourth container or a separate microservice.

## Architectural principles

- Knowledge, gold annotations and model predictions remain separate.
- Input text is never normalized unless a policy is explicitly requested. The default policy is `none`, and the policy is explicit in every response.
- A registry entry is not proof of an implementation. Registry statuses include `planned`, `available`, `unavailable`, `disabled` and `error`.
- The application should remain useful when the database or an external model is unavailable.
- Modern Standard Arabic (MSA) and Quranic Arabic are separate profiles. Quranic text, orthography, diacritics and annotation provenance must be preserved.
- Text processing is not morphological analysis.
- Linguistic evidence, implementation status, source verification and teacher/owner verification are distinct dimensions. Imported data or passing software tests do not by themselves establish linguistic verification.
- Arabic text must retain Unicode integrity, correct directionality, shaping and diacritics. English LTR and Arabic RTL regions must remain independently handled.

## Backend organization

- `backend/app/api/v1/` — versioned HTTP API routers.
- `backend/app/schemas/` — shared and module-specific Pydantic data contracts.
- `backend/app/profiles/` — linguistic profile definitions, including MSA and Quranic Arabic.
- `backend/app/engines/` — computational engine registry and related engine discovery contracts.
- `backend/app/adapters/` — model/adapter registry and integration boundary.
- `backend/app/db/` — SQLAlchemy database models and persistence infrastructure.
- `backend/app/core/` — application settings, error handling and shared infrastructure.
- Module packages such as `text_processing/`, `phonology/`, `syllable/`, `root_pattern/` and `lexicon/` contain domain-specific functionality.

The exact implementation status of a module is described below and in `docs/progress.md`; the presence of a package, schema or registry record alone is not treated as proof that every planned capability is implemented.

## Linguistic modules and implementation state

The eleven MIZAN modules are application modules. Their numbering is not a development-milestone numbering system in every historical document; consult the relevant milestone specification when interpreting legacy references.

### M1 — Linguistic Knowledge Base and Glossary

The project contains foundational knowledge and shared linguistic representation infrastructure. Consult the current knowledge package and progress records for the implemented scope. Do not infer that every planned knowledge-base capability is complete.

### M2 — Arabic Text Processing and Orthographic Foundation

**Implementation and release status: completed.**

The `ArabicTextProcessor` pipeline validates input, inspects characters, classifies orthography, tokenizes and applies an explicitly selected normalization policy. Its modules include `unicode_inspector`, `character_classifier`, `arabic_characters`, `orthography`, `tokenizer`, `normalization/` and `processor`.

Analysis is computed from the original input; normalization is a separate output. The subsystem is stateless, uses the Python standard library and does not require the database. The M2 API includes `POST /text/process` and `GET /text/policies`. The milestone was merged to `main` and tagged `v0.2.0`. See `docs/m2-text-processing.md`.

A Quranic sign-grouping review remains recorded as follow-up work; this does not negate the completed M2 implementation.

### M3 — Phonetics and Phonology

**Implementation status: implemented; source verification remains pending.**

`backend/app/phonology` contains sound data, queries and comparison functionality. `backend/app/knowledge` contains concepts, and schemas are located in `backend/app/schemas`. The frontend lab is `frontend/src/features/phonology`.

The recorded consonant and vowel inventories, allophone records, contrast examples and concepts include provisional or unverified linguistic content. Implementation and software tests must not be represented as source verification or teacher verification. See `docs/m3-phonetics-phonology.md`.

### M4 — Phonotactics, Syllable and Stress

**Implementation status: implementation exists; task-record and linguistic-verification reconciliation remains necessary.**

`backend/app/syllable` contains MSA phonotactics, syllabification, syllable weight, consonant clusters and stress functionality. It reads M3 sound records by identifier rather than copying them. The frontend lab is `frontend/src/features/syllable`. The recorded theoretical basis includes Ryding (2005), Chapter 2. See `docs/m4-phonotactics-syllable-stress.md`.

The progress tracker contains both completed implementation evidence and older pending task entries. Those records must be interpreted together; linguistic rule verification remains distinct from software implementation.

### M5 — Root-and-Pattern Morphology

**Implementation status: implemented; linguistic verification remains pending.**

`backend/app/root_pattern` contains the MSA root-and-pattern engine, including root classification, measure inventory, combination, derivation and recognition. Schemas use the `schemas/root_pattern*.py` family, and the frontend is under `frontend/src/features/root-pattern`. See `docs/m5-root-pattern-morphology.md` and `docs/specs/m5-inventory-consolidation.md`.

The recorded implementation scope includes root representation/classification, pattern representation, combination and generation/recognition work. The inventory consolidation records 44 pattern records, 8 root classes and 32 rule records as separate reference data. The implementation is not equivalent to teacher-verified linguistic content. M5 is MSA-scoped; the owner's decision recorded in the progress tracker treats “Standard Arabic” in the relevant source context as MSA, not as a claim that the source terminology was independently verified.

### M6 — Lexical/Stem-Based Morphology

**Implementation status: completed; teacher verification remains pending.**

M6 is the lexical authority for lexical entries and stored stems. Its backend package is `backend/app/lexicon/`, with schemas in `backend/app/schemas/lexicon.py` and `backend/app/schemas/lexicon_engine.py`. The module includes `LexicalRepository`, stem selection, hollow-verb handling, apophony support, WFG evaluation and `StemEngine`.

The M6 API is registered under `/api/v1/lexicon` and includes entry listing/retrieval, stem resolution and WFG-rule retrieval. The frontend Lexicon Lab is implemented under `frontend/src/features/lexicon/`, with its service and hook integrations.

The current `LexicalRepository` is in-memory; M6 lexical persistence in the unified PostgreSQL database is not yet implemented. The seed dataset is limited, and the M6 specification records further linguistic and implementation limitations. M6's release-readiness regression checks passed on 2026-11-10 according to the evidence recorded in `docs/progress.md`. Source-checking against the cited reference and teacher verification are separate; teacher verification remains pending. See `docs/specs/m6-lexical-stem-morphology.md`.

### M7 — Inflectional Morphology Engine

**Implementation status: not started. Specification and architecture work are in progress.**

M7 is planned as an internal backend module in the existing MIZAN modular monolith. Its approved specification work covers:

- Verbal inflection: aspect, voice, person, number, gender, mood and imperative constraints.
- Nominal inflection: gender, number, case, definiteness, state, declension and special nominal classes.
- Morphophonology and irregular forms, including weak, geminate, hamzated and other interacting classes.
- Clitic compatibility, ordering, affix realization and orthographic behavior.
- Structured generation/inflection results, segmentation, explanations and provenance.
- M6 integration through a stable internal Python interface/adapter.

These are planned responsibilities, not claims of completed M7 functionality. M7 must preserve M6 lexical authority and must not duplicate lexical entries or stored stems.

### M8 — Computational Model Lab

Future work for computational model comparison, integration and evaluation. Existing registry or placeholder records must not be interpreted as completed model adapters.

### M9 — Arabic Word Analyzer and Generator

An existing application module and schema/API area. M9's morphological feature contract includes features such as gender, number, person, case, mood, voice and aspect. M7 integration is future work. M7 planning must preserve existing M9 field names, enum values and API compatibility rather than independently redefining them.

### M10 — Syntax and Parse Tree Lab

Future integration with morphological outputs and syntactic analysis.

### M11 — Quranic Arabic Explorer

Future Quranic text exploration and NLP functionality. Quranic Arabic must not be treated as interchangeable with MSA. Original orthography, diacritics, source text and annotation provenance must be preserved.

## M6, M7 and M9 dependency boundaries

The intended dependency direction is:

`M6 Lexicon → M7 Inflection Engine → M9 Analyzer/Generator`

- **M6 owns** lexical entries, stored stems, lexical relations and its word-formation/lexical rules.
- **M7 owns** inflectional realization, inflectional feature handling, paradigms/rules and morphophonological/orthographic realization within its scope.
- **M9 consumes** compatible lexical and inflectional analyses/results.

M7 will consume M6 through an internal Python interface or adapter. It must preserve the complete M6 `EngineStemResult`, not reduce the handover to a bare stem string. M7 must not call M6 over HTTP for internal module integration, query M6 storage internals directly, or maintain a duplicate lexicon. M6 must not import or depend on M7. Person-value differences between M6 and downstream canonical feature schemas must be handled explicitly in the adapter. Existing M9 schemas and API contracts must be preserved.

## PostgreSQL and the Master Unified Linguistic Database

PostgreSQL is already part of the three-container MIZAN deployment, and foundational database infrastructure and Alembic migrations exist. The database was verified inside the Docker backend environment on 2026-11-13: Alembic's current revision and latest migration head were both `8c5424d5fdbb`.

This verifies migration-history alignment at that time. It does **not** establish that the Master Unified Linguistic Database has been implemented.

The owner-approved integration decision is **Option A**: the Master Unified Linguistic Database is a separate development workstream during its design/development, but it will ultimately be integrated into MIZAN. It is not intended to remain a separate application or permanent microservice.

DA03 (`docs/specs/da03-postgresql-database-architecture.md`) is the database architecture and schema proposal. Proposed entities and module-specific persistence structures in DA03 must not be described as live tables unless confirmed by repository migrations and database inspection.

The intended integration approach is controlled and adapter-based:

1. Keep linguistic engine logic independent of the storage implementation.
2. Define stable domain/repository contracts.
3. Allow the current M6 in-memory repository to remain the current implementation until an approved persistence integration task.
4. Integrate the unified database through adapters after the shared schema and migration plan are approved.
5. Preserve stable domain/API identifiers and existing frontend/API contracts.
6. Do not create a duplicate M7 database or duplicate M6 lexical records.

No database schema or migration changes are authorized by the M7 documentation reconciliation task.

## Registries and deferred reconciliation

The repository has in-memory engine and adapter/model registries as well as SQLAlchemy registry-related models. The `/engines` API currently uses the in-memory engine registry. Earlier repository inspection found registry entries marked `planned` for capabilities whose module implementations have since progressed, including M5 and M6.

This is a known reconciliation issue, not permission to change statuses without a dedicated audit. The following work remains deferred:

- Reconcile in-memory engine registry statuses against actual module capabilities.
- Reconcile the in-memory adapter/model registry with database registry models and the intended source of truth.
- Define a controlled transition from current registry structures to any approved persistent registry.
- Add or integrate M6 lexical persistence through the Master Unified Linguistic Database workstream.
- Design and implement M7.
- Integrate M7 results with M9.
- Complete outstanding linguistic/source/teacher verification for M3–M6 and the recorded M2 follow-up review.

## Related documentation

- `docs/progress.md` — milestone and task history, evidence and verification status.
- `docs/m2-text-processing.md`
- `docs/m3-phonetics-phonology.md`
- `docs/m4-phonotactics-syllable-stress.md`
- `docs/m5-root-pattern-morphology.md`
- `docs/specs/m5-inventory-consolidation.md`
- `docs/specs/m6-lexical-stem-morphology.md`
- `docs/specs/da03-postgresql-database-architecture.md`

This document describes the architecture and confirmed project state available during the M7 Phase 1 Task 3.5 documentation reconciliation. Proposed capabilities remain explicitly identified as future work.
