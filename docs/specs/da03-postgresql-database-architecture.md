# MIZAN DA03 — PostgreSQL Database Architecture & Schema Design

**Document ID:** DA03  
**Status:** Draft for owner review — not approved for implementation  
**Project:** MIZAN (ميزان) — Arabic Linguistics & Computational Morphology Workbench  
**Target database:** PostgreSQL 16  
**Repository destination:** `docs/specs/da03-postgresql-database-architecture.md`  
**Depends on:** Approved DA02 — Unified Linguistic Data Architecture  
**Scope:** Database architecture and schema design only

---

## Document control

| Item | Value |
|---|---|
| Document | MIZAN DA03 — PostgreSQL Database Architecture & Schema Design |
| Phase | Database design |
| Status | Draft; owner review required |
| Source architecture | DA02 refined architecture |
| Database target | PostgreSQL 16, based on Docker Compose evidence |
| ORM/migration stack | SQLAlchemy 2.0.36 and Alembic 1.14.0, based on `backend/requirements.txt` |
| Driver | Psycopg 3.2.3, based on `backend/requirements.txt` |
| Implementation authorized? | No |
| Migration authorized? | No |
| Approval state | Pending owner review |

### Status vocabulary used in this document

- **Existing — confirmed:** directly supported by inspected repository evidence.
- **Existing — migration-defined:** defined in the inspected Alembic migration; the live database was not independently introspected.
- **Existing — code/runtime:** represented in Python schemas, code, registries or in-memory repositories; not thereby a database table.
- **Proposed:** a design recommendation for a future database schema.
- **Unverified:** evidence is incomplete or the live runtime state was not checked.
- **Owner decision:** requires explicit project-owner approval before implementation.

This document intentionally distinguishes code-level structures from persistent database objects.

---

# 1. Executive summary

MIZAN has an existing PostgreSQL-oriented application foundation, but its linguistic data architecture is not yet represented by a unified relational schema. The inspected repository evidence shows three SQLAlchemy ORM entities and one initial Alembic migration defining three tables:

1. `linguistic_profiles`
2. `models`
3. `engine_capabilities`

The inspected application also contains extensive Pydantic/domain structures and Python reference data for Arabic text processing, phonology, syllables, root-and-pattern morphology and lexical/stem-based morphology. Those structures must not be described as persisted database tables unless a corresponding ORM model, migration or live database object is verified.

DA03 recommends a **single PostgreSQL database with a shared linguistic core and module-owned relational extensions**. The shared core should own reusable identity, language/profile/variety, script/orthography, source/evidence/provenance, review/verification and dataset/schema versioning concepts. Each linguistic module should own its specialized domain records. Cross-module relationships should use stable foreign keys and explicit ownership rather than copying the same linguistic entity into multiple modules.

The design must preserve several critical boundaries:

- A linguistic identifier is not the same thing as a database primary key.
- A source citation, evidence assessment, source verification, teacher review, transcription certainty and engine implementation state are distinct facts.
- A profile may support multiple varieties while retaining an explicitly designated primary variety.
- Quranic Arabic must not be forced into an ordinary dialect or MSA variety model.
- Original Quranic textual records must be preserved separately from normalized, tokenized or otherwise derived representations.
- Root-pattern templates, stored lexical stems and inflectional paradigms have separate ownership.
- Computational outputs should not automatically become permanent records; persistence should be purposeful and versioned.
- Existing API contracts and in-memory reference behavior must not be broken by a future database migration.

**Recommendation:** approve the relational architecture and unresolved decisions first; implement only after owner approval and a separate implementation plan.

# 2. Evidence basis and repository findings

## 2.1 Evidence inspected

DA03 was prepared from the following repository outputs supplied during the inspection sequence:

- Approved DA02 refined architecture document and its section headings.
- `docs/progress.md`.
- `backend/requirements.txt`.
- `backend/app/core/config.py` field declarations.
- `backend/app/db/base.py`, `backend/app/db/models.py` and `backend/app/db/session.py` inventory.
- `backend/migrations/env.py`.
- Initial migration `8c5424d5fdbb_initial_foundational_tables.py`.
- Pydantic/domain schemas including profile, provenance, sound, knowledge, syllable, root-pattern and lexical structures.
- M5 root-pattern reference and inventory structures.
- M6 lexicon engine, reference data and in-memory repository.
- Backend API route inventory and route declarations.
- Frontend service, hook and feature-file inventory.
- `docker-compose.yml` service configuration.

The evidence is a repository inspection snapshot. It is not a live database audit, a full source-code review of every route, or a fresh execution of all tests.

## 2.2 Confirmed database stack

| Component | Repository evidence | DA03 interpretation |
|---|---|---|
| Database | Docker Compose specifies `postgres:16-alpine` | PostgreSQL 16 is the design target |
| ORM | `sqlalchemy==2.0.36` | SQLAlchemy 2.x compatible design |
| Migrations | `alembic==1.14.0` | Alembic migration plan required |
| Driver | `psycopg[binary]==3.2.3` | Psycopg 3 connection stack |
| API | `fastapi==0.115.6` | Existing API compatibility matters |
| Validation | `pydantic==2.10.4` | Pydantic schemas remain API/domain contracts, not automatic ORM definitions |

The default database URL field in application configuration is not reproduced here. Credentials and environment-specific connection values must remain outside architecture documentation.

## 2.3 Existing persistence boundary

The inspected ORM inventory contains three mapped entities:

| Existing ORM entity | Existing table | Confirmed fields from inspection | Notes |
|---|---|---|---|
| `LinguisticProfile` | `linguistic_profiles` | `id`, `name`, `arabic_name`, `description`, `version`, `status`, `default_normalization_policy` | Current profile persistence foundation |
| `ModelRecord` | `models` | `id`, `name`, `kind`, `description`, `status`, `status_reason`, `version`, `external` | Computational model registry persistence |
| `EngineCapability` | `engine_capabilities` | `id`, `model_id`, `name`, `status`, `note` | FK to `models.id`; unique `(model_id, name)` |

The initial migration uses generic SQLAlchemy types corresponding to strings, text, booleans and integers. It creates `engine_capabilities.model_id` as a foreign key to `models.id` with `ON DELETE CASCADE`.

**Important qualification:** the migration and ORM files establish what the repository defines. They do not prove that every environment's live database is at that revision or contains no manually created objects. A later read-only database inventory is required before any migration is designed or applied.

## 2.4 Existing nonpersistent/domain structures

| Area | Evidence | Current persistence conclusion |
|---|---|---|
| Profiles | Python profile definitions and in-memory registry; ORM `linguistic_profiles` also exists | Profile metadata has a persistence foundation; variety scope and richer profile relations are not confirmed persistent |
| M1 knowledge | Pydantic `Concept` and response schema | No corresponding ORM table identified |
| M2 text processing in repository milestone scheme | Text-processing API and frontend service; M2 marked implemented in progress tracker | Persistent text/corpus tables not established by inspected ORM inventory |
| M3 phonology in repository milestone scheme | `Consonant`, `Vowel`, `SoundSequence`, allophone/contrast and concept structures | Domain schemas/reference inventory; no corresponding ORM tables identified |
| M4 syllable in repository milestone scheme | `Syllable`, `SyllabifiedWord`, patterns and analysis structures | Domain schemas/engine structures; no corresponding ORM tables identified |
| M5 root-pattern | Root/template/measure/rule/derived-stem contracts and reference inventories | Domain/reference structures; no corresponding ORM tables identified |
| M6 lexicon | Lexical schemas, reference entries, engine contracts and `LexicalRepository` | Explicitly in-memory dictionary repository; no database persistence |
| M7–M11 | DA02 conceptual architecture | Proposed design scope; implementation/persistence not established by inspected evidence |

## 2.5 M6 storage evidence

The inspected `backend/app/lexicon/lookup.py` defines `LexicalRepository`, stores entries in a Python dictionary (`self._entries`) and loads `INITIAL_LEXICAL_ENTRIES` from `backend/app/lexicon/reference/data.py`.

Therefore:

- M6 lexical entries are not currently proven to be PostgreSQL rows.
- The 16-entry seed dataset recorded in `docs/progress.md` is reference data.
- `LexicalEntry`, `StoredStem`, `CompoundInfo`, `LexicalRelation`, `WFGRuleRecord` and `StemPackage` are schema/domain concepts, not proof of ORM tables.
- A future migration must define a deliberate seed-data import and reconciliation strategy; it must not silently assume all in-memory values are authoritative production records.

## 2.6 API and frontend evidence

Inspected backend route files include:

`allophones.py`, `contrasts.py`, `engines.py`, `health.py`, `knowledge.py`, `lexicon.py`, `models.py`, `phonology.py`, `profiles.py`, `root_pattern.py`, `router.py`, `syllable.py` and `text_processing.py`.

Examples of inspected route contracts include:

- `GET /profiles` and `GET /profiles/{profile_id}`
- `GET /phonology/sounds`, `GET /phonology/features` and `GET /phonology/compare`
- `GET /lexicon/entries`, `GET /lexicon/entries/{entry_id}`, `POST /lexicon/stems/resolve` and `GET /lexicon/wfg/rules`
- `GET /root-pattern/measures`, `POST /root-pattern/classify`, `POST /root-pattern/generate` and `POST /root-pattern/analyze`
- Syllable and text-processing routes are also present in the route inventory.

Frontend service files were identified for profiles, lexicon, phonology and syllable-related functionality. DA03 must preserve these contracts unless a separately reviewed API change is approved.

No Quranic API route appeared in the inspected route-file inventory. This does not prove that no Quranic-related code exists elsewhere; it means Quranic API persistence/integration is not established by the evidence collected.

# 3. Design goals and principles

## 3.1 Goals

1. Establish one coherent PostgreSQL persistence architecture.
2. Keep shared linguistic entities canonical and reusable.
3. Preserve module-specific ownership and specialized domain semantics.
4. Support Arabic language, variety, profile, script and orthography distinctions.
5. Store provenance and review history without collapsing independent states.
6. Preserve original Arabic/Quranic textual evidence.
7. Support reproducible datasets, schemas, model versions and analysis runs.
8. Maintain referential integrity and useful query performance.
9. Permit incremental module migration without a destructive rewrite.
10. Preserve current API and frontend behavior during database adoption.

## 3.2 Non-goals

DA03 does not authorize:

- Creating or changing SQLAlchemy models.
- Creating or applying Alembic migrations.
- Creating, altering or deleting PostgreSQL tables.
- Replacing current Python registries or reference data.
- Rewriting API endpoints or frontend services.
- Implementing linguistic rules or changing linguistic analyses.
- Importing copyrighted, licensed or Quranic corpus data.
- Marking linguistic content as teacher-verified.
- Completing DA04/DA05 or other future milestones.

## 3.3 Core design principles

- **Single ownership:** one module owns each specialized entity.
- **Canonical reference:** shared entities are referenced by foreign key, not copied.
- **Explicit lifecycle:** proposed, source-checked, reviewed and engine-enabled are separate dimensions.
- **Immutable evidence:** preserve original source records and append corrections/derived representations.
- **Stable identifiers:** database row identity and linguistic identity remain separate.
- **Versioned reproducibility:** preserve the versions used to produce important computational outputs.
- **Conservative persistence:** persist durable knowledge and explicitly requested/reproducible results; avoid storing every transient computation by default.
- **Compatibility first:** migrate incrementally while preserving existing API contracts.
- **No silent assumptions:** unresolved decisions remain visible and block implementation where necessary.

# 4. Module identity and numbering reconciliation

## 4.1 Numbering mismatch

DA02's conceptual module list and the repository's milestone labels are not perfectly aligned. The inspected repository progress tracker identifies:

| Repository milestone label | Repository scope |
|---|---|
| M2 | Arabic text processing and orthographic foundation |
| M3 | Phonetics and phonology |
| M4 | Phonotactics, syllable and stress |
| M5 | Root-and-pattern morphology |
| M6 | Lexical/stem-based morphology |

DA02's conceptual module catalogue begins with a knowledge base as M1, phonetics/phonology as M2, phonotactics/syllable/stress as M3, morphology foundations as M4, root-pattern as M5 and lexical/stem morphology as M6.

This discrepancy must not be hidden by database naming.

## 4.2 Recommended rule

Use stable, descriptive module slugs as the authoritative ownership namespace in database documentation and code. Numeric labels may be displayed as project labels but must not be the only basis for ownership.

Recommended slugs:

| Canonical module slug | Responsibility |
|---|---|
| `knowledge` | Linguistic concepts and glossary |
| `text_processing` | Arabic text, orthographic processing and tokenization |
| `phonology` | Sounds, features, realizations, allophones and contrasts |
| `syllable` | Phonotactics, syllables, syllable weight and stress |
| `morphology_foundations` | Shared morphological foundations, if/when approved |
| `root_pattern` | Roots, radicals, templates, measures and root-pattern rules |
| `lexicon` | Lexical entries, stored stems, compounds and lexical relations |
| `inflection` | Inflectional features, paradigms, rules and forms |
| `computational_models` | Models, versions, capabilities and evaluations |
| `analyzer` | Word analysis/generation jobs and results |
| `syntax` | Sentences, parse trees and grammatical relations |
| `quranic` | Quranic documents, surahs, ayahs, tokens and annotations |

**Owner decision required:** approve the canonical module slug list and reconcile DA02's conceptual module numbering with the implementation milestone numbering before schema implementation.

# 5. Proposed database architecture

## 5.1 Architecture overview

Use one PostgreSQL database with logically separated ownership areas. Initial implementation may use one PostgreSQL schema (for example, `public`) with table-name prefixes or module-specific PostgreSQL schemas. Do not introduce multiple databases solely to mirror module boundaries.

Recommended logical layers:

1. **Shared core:** language, variety, profile, script, orthography, identifiers and reusable references.
2. **Evidence and governance:** sources, evidence, provenance, verification, review and audit history.
3. **Dataset/versioning:** datasets, dataset versions, schema versions and import batches.
4. **Module-owned domain data:** specialized linguistic records owned by their module.
5. **Computational execution:** model versions, analysis/generation runs and evaluation records where persistence is justified.

## 5.2 Logical architecture diagram

```mermaid
flowchart TB
    APP["MIZAN API and application services"]
    DB[("PostgreSQL 16")]

    subgraph CORE["Shared linguistic core"]
      LANG["Language / Variety"]
      PROF["Profile / ProfileVarietyScope"]
      SCRIPT["Script / OrthographicSystem"]
      IDENT["Stable linguistic identifiers"]
    end

    subgraph GOV["Evidence and governance"]
      SRC["Source / SourceReference"]
      EVID["Evidence / EvidenceSourceLink"]
      PROV["Provenance"]
      VERIFY["VerificationRecord"]
      REVIEW["ReviewRecord"]
    end

    subgraph DOM["Module-owned domain data"]
      TXT["Text processing"]
      PHON["Phonology"]
      SYL["Syllable and stress"]
      ROOT["Root-pattern"]
      LEX["Lexicon"]
      INF["Inflection"]
      QUR["Quranic"]
      SYN["Syntax"]
    end

    subgraph EXEC["Versioned computational records"]
      MODEL["Model and ModelVersion"]
      RUN["Analysis / Generation / Evaluation runs"]
    end

    APP --> DB
    CORE --> DB
    GOV --> DB
    DOM --> DB
    EXEC --> DB

    DOM --> CORE
    DOM --> GOV
    RUN --> MODEL
    RUN --> DOM
```

This is a logical ownership diagram, not a physical schema or migration script.

# 6. Shared linguistic core — proposed relational schema

The following are proposed entities. They are not claimed to exist as tables today.

## 6.1 Language

**Proposed table:** `languages`

| Column | Suggested type | Required | Purpose |
|---|---|---:|---|
| `id` | UUID or existing project-compatible key | Yes | Database primary key |
| `language_code` | VARCHAR(35) | Yes | Stable language code, preferably BCP 47-compatible where applicable |
| `name` | VARCHAR(128) | Yes | English/display name |
| `native_name` | VARCHAR(128) | No | Native-language name |
| `description` | TEXT | No | Scope/notes |
| `created_at` | TIMESTAMPTZ | Yes | Creation time |
| `updated_at` | TIMESTAMPTZ | Yes | Last update |

Constraints:
- Primary key on `id`.
- Unique normalized `language_code`.
- Do not encode dialect or profile in the language code when those are separate entities.

## 6.2 Language varieties

**Proposed table:** `language_varieties`

| Column | Suggested type | Required | Purpose |
|---|---|---:|---|
| `id` | UUID | Yes | PK |
| `language_id` | UUID | Yes | FK to `languages` |
| `variety_code` | VARCHAR(64) | Yes | Stable variety identifier |
| `name` | VARCHAR(128) | Yes | Variety name |
| `native_name` | VARCHAR(128) | No | Native name |
| `variety_type` | VARCHAR(32) | Yes | Controlled type, e.g. standard, dialect, historical, register, recitational/traditional scope |
| `parent_variety_id` | UUID | No | Optional self-reference |
| `description` | TEXT | No | Scope and limitations |

Constraints:
- Unique `(language_id, variety_code)`.
- `parent_variety_id` references `language_varieties.id`.
- Prevent self-parenting and cycles at service/validation level.
- Avoid using variety type as a substitute for a Quranic textual tradition or recitation system; those may require separate entities.

## 6.3 Linguistic profiles

**Existing table:** `linguistic_profiles`  
**Proposed extension:** retain the existing table and add a deliberate profile-to-variety association after compatibility review.

Existing inspected columns:

`id`, `name`, `arabic_name`, `description`, `version`, `status`, `default_normalization_policy`.

Recommended future additions or related tables:

- `language_id` FK to `languages`.
- `profile_code` or stable identifier, if current `id` cannot serve this role.
- `profile_variety_scopes` association table.
- Optional profile-level script/orthography defaults through explicit foreign keys.
- Version history rather than overwriting the meaning of a profile version.

Do not add these columns until the existing profile IDs, API schema and migration compatibility are reviewed.

## 6.4 Profile-to-variety scope

**Proposed table:** `profile_variety_scopes`

| Column | Type | Purpose |
|---|---|---|
| `profile_id` | Existing profile key type | FK to `linguistic_profiles.id` |
| `variety_id` | UUID | FK to `language_varieties.id` |
| `scope_role` | VARCHAR(24) | `primary` or `supported` |
| `notes` | TEXT | Scope qualification |

Constraints:
- Composite PK `(profile_id, variety_id)`.
- One primary variety per profile, enforced with a partial unique index or an equivalent constraint.
- A profile may support multiple varieties.
- A profile must not be forced to exactly one variety.
- The primary variety must also be present as a scope row.
- Service-level validation should ensure that the profile's language and the variety's language are compatible.

**Important:** DA02's multi-variety profile scope is preserved. The existing profile registry's MSA and Quranic definitions do not by themselves prove these relations are already persisted.

## 6.5 Script and orthographic systems

**Proposed tables:**

- `scripts`
- `orthographic_systems`

Suggested `scripts` columns:
- `id` UUID PK
- `script_code` VARCHAR(64) unique
- `name` VARCHAR(128)
- `unicode_script_name` VARCHAR(128), nullable
- `description` TEXT, nullable

Suggested `orthographic_systems` columns:
- `id` UUID PK
- `language_id` FK
- `variety_id` FK nullable
- `script_id` FK
- `system_code` VARCHAR(64)
- `name` VARCHAR(128)
- `description` TEXT
- `status` VARCHAR(32)

Constraints:
- Unique `(language_id, system_code)`.
- Orthographic system must reference a compatible script.
- Do not conflate Arabic script, an orthographic convention, a normalization policy and a phonetic transcription system.

## 6.6 Stable linguistic identifiers

**Proposed table:** `stable_identifiers`, if identifiers need to be registered across multiple entity types.

Suggested columns:
- `id` UUID PK.
- `namespace` VARCHAR(64).
- `identifier` VARCHAR(160).
- `entity_type` VARCHAR(64).
- `created_at` TIMESTAMPTZ.

Unique `(namespace, identifier)`.

Alternative: use stable domain IDs directly on each module table and maintain a common convention without a central registry. The choice depends on whether global identifier lookup and cross-module interchange are required.

**Rule:** a database PK identifies a row. A stable linguistic identifier identifies a concept/record across exports, versions or systems. They are not interchangeable.

## 6.7 Sources and source references

**Proposed tables:**

- `sources`
- `source_references`

`sources` suggested fields:
- `id` UUID PK.
- `source_type` VARCHAR(32).
- `title` TEXT.
- `authors` JSONB or normalized author table if author-level queries are needed.
- `publisher` TEXT nullable.
- `publication_year` SMALLINT nullable.
- `identifier_type` VARCHAR(32) nullable.
- `identifier_value` VARCHAR(256) nullable.
- `url` TEXT nullable.
- `license_id` UUID nullable, pending license architecture.
- `created_at` TIMESTAMPTZ.

`source_references` suggested fields:
- `id` UUID PK.
- `source_id` FK.
- `locator` TEXT (page, chapter, section, verse, table, URL fragment or other locator).
- `quoted_or_paraphrased_scope` TEXT nullable.
- `accessed_at` TIMESTAMPTZ nullable.
- `notes` TEXT nullable.

A source is the bibliographic/source object; a source reference is a specific location within it. Do not duplicate a source row for every page or passage.

## 6.8 Evidence and source links

**Proposed tables:**

- `evidence`
- `evidence_source_links`

`evidence` suggested fields:
- `id` UUID PK.
- `evidence_type` VARCHAR(40).
- `claim` TEXT.
- `assessment_status` VARCHAR(40).
- `scope_notes` TEXT nullable.
- `created_at` TIMESTAMPTZ.

`evidence_source_links` suggested fields:
- `evidence_id` FK.
- `source_reference_id` FK.
- `relationship` VARCHAR(32), e.g. supports, contradicts, qualifies, contextualizes.
- `notes` TEXT nullable.

Composite PK `(evidence_id, source_reference_id, relationship)` or a surrogate key if multiple link events must be separately versioned.

Evidence must not be reduced to a citation string on a domain record.

## 6.9 Provenance

**Proposed table:** `provenance_records` (or `provenance` if naming conventions approve).

Suggested fields:
- `id` UUID PK.
- `evidence_id` FK nullable.
- `origin_type` VARCHAR(40).
- `origin_description` TEXT nullable.
- `created_by` VARCHAR(128) or FK to a future user table.
- `created_at` TIMESTAMPTZ.
- `notes` TEXT nullable.

A domain record may reference a provenance record, but module-owned entities remain module-owned. Avoid a universal polymorphic foreign key with no database-enforced referential integrity. Where a provenance relation is needed for many entity types, use explicit link tables or a carefully reviewed typed association strategy.

## 6.10 Verification and review history

**Proposed tables:**

- `verification_records`
- `review_records`

`verification_records` suggested fields:
- `id` UUID PK.
- `target_type` VARCHAR(64), only if no typed association is selected.
- `target_id` UUID/string matching target strategy.
- `verification_kind` VARCHAR(40), e.g. source_check, transcription_check, technical_validation.
- `status` VARCHAR(32).
- `reviewer_id` nullable.
- `source_reference_id` FK nullable.
- `notes` TEXT nullable.
- `recorded_at` TIMESTAMPTZ.

`review_records` suggested fields:
- `id` UUID PK.
- `target_type` and target reference according to approved association strategy.
- `review_type` VARCHAR(40), e.g. teacher_review, owner_approval, linguistic_review.
- `decision` VARCHAR(32).
- `reviewer_id` nullable.
- `notes` TEXT nullable.
- `recorded_at` TIMESTAMPTZ.

**Important design decision:** the generic target pair (`target_type`, `target_id`) is convenient but cannot enforce an ordinary FK to multiple unrelated module tables. Prefer typed association tables for high-value entities, or a shared record registry only where DA02's ownership rules explicitly permit it. Do not implement a generic polymorphic FK without acknowledging the integrity trade-off.

## 6.11 Dataset and versioning

**Proposed tables:**

- `datasets`
- `dataset_versions`
- `schema_versions`

Suggested `datasets` fields:
- `id` UUID PK.
- `dataset_code` VARCHAR(100) unique.
- `name` VARCHAR(200).
- `owner_module` VARCHAR(64).
- `description` TEXT nullable.
- `license_id` UUID nullable.
- `created_at` TIMESTAMPTZ.

Suggested `dataset_versions` fields:
- `id` UUID PK.
- `dataset_id` FK.
- `version_label` VARCHAR(64).
- `status` VARCHAR(32).
- `source_reference_id` FK nullable.
- `created_at` TIMESTAMPTZ.
- `released_at` TIMESTAMPTZ nullable.
- `content_checksum` VARCHAR(128) nullable.
- `notes` TEXT nullable.

Suggested `schema_versions` fields:
- `id` UUID PK.
- `schema_code` VARCHAR(100).
- `version_label` VARCHAR(64).
- `owner_module` VARCHAR(64).
- `definition_checksum` VARCHAR(128) nullable.
- `created_at` TIMESTAMPTZ.

Unique `(dataset_id, version_label)` and `(schema_code, version_label)`.

Do not confuse dataset version, database migration revision, Pydantic schema version, profile version and engine/model version.

# 7. Module-specific persistence proposals

The tables below are proposals, not claims about current database objects. Names are illustrative and must be aligned with the final naming convention before implementation.

## 7.1 M1 — Linguistic Knowledge Base and Glossary

**Current evidence:** Pydantic `Concept` and response structures exist in `backend/app/schemas/knowledge.py`. No ORM table was identified.

**Proposed tables:**

- `knowledge_concepts`
- `knowledge_concept_relations`
- `knowledge_concept_sound_links` (only if sound examples need relational querying)
- `knowledge_concept_versions` (if concept history must be retained independently)

Key fields for `knowledge_concepts`:
- `id` UUID PK.
- `concept_code` VARCHAR(100) unique.
- `term` TEXT.
- `arabic_term` TEXT nullable.
- `definition` TEXT.
- `explanation` TEXT nullable.
- `profile_id` FK nullable.
- `schema_version_id` FK nullable.
- `provenance_id` FK nullable.

`knowledge_concept_relations`:
- `source_concept_id` FK.
- `target_concept_id` FK.
- `relation_type` VARCHAR(40).
- `notes` TEXT nullable.
- Composite uniqueness to prevent duplicate relation records.

Sound examples should reference M3 phonology sound IDs through explicit FKs once the canonical phonology table is approved. Do not copy sound descriptions into the knowledge table.

## 7.2 M2 — Arabic Text Processing and Orthographic Foundation (repository milestone identity)

**Current evidence:** the progress tracker marks text processing implementation tasks complete and identifies routes `POST /text/process` and `GET /text/policies`. The inspected ORM inventory does not establish text/corpus tables.

**Proposed tables, only if durable text storage is required:**

- `text_documents`
- `text_document_versions`
- `text_segments` or `text_tokens`
- `text_processing_runs`
- `normalization_policies`
- `normalization_operations`
- `text_representation_links`

Design rules:
- Preserve `original_text` unchanged.
- Store normalized/processed text as a separate representation.
- Store normalization policy/version and operation history.
- Do not assume every submitted text must be retained; define retention and privacy rules first.
- Tokenization output should reference a source document/version and preserve token order.
- Orthographic classifications should reference the relevant script/orthographic system and schema version.
- Use JSONB only for variable operation details that are not queried as core relational attributes.

Potential `text_documents` fields:
- `id` UUID PK.
- `document_code` VARCHAR(120) nullable/unique where applicable.
- `language_id` FK.
- `profile_id` FK nullable.
- `source_reference_id` FK nullable.
- `original_text` TEXT.
- `created_at` TIMESTAMPTZ.
- `retention_class` VARCHAR(32).

Potential `text_document_versions` fields:
- `id` UUID PK.
- `document_id` FK.
- `representation_type` VARCHAR(32): original, normalized, tokenized, derived.
- `text_content` TEXT.
- `normalization_policy_id` FK nullable.
- `processor_version` VARCHAR(64) nullable.
- `content_checksum` VARCHAR(128).
- `created_at` TIMESTAMPTZ.

Do not overwrite original text during normalization.

## 7.3 M3 — Phonetics and Phonology (repository milestone identity)

**Current evidence:** Pydantic `Consonant`, `Vowel`, `SoundSequence`, `Realization`, and related feature/contrast/allophone structures exist. Sound records are represented in Python/reference structures. No phonology ORM tables were identified.

**Proposed tables:**

- `phonological_sounds`
- `phonological_features`
- `sound_feature_assignments`
- `sound_graphemes`
- `sound_realizations`
- `sound_sequences`
- `sound_sequence_members`
- `allophones`
- `allophone_rules` (only when rule records are specified)
- `phonological_contrasts`
- `phonological_contrast_members`

Key design:
- A sound row represents one canonical phonological sound record within an approved profile/variety scope.
- Consonant/vowel distinction should be represented by a constrained `sound_kind` or subtype strategy.
- IPA is stored as Unicode text, separate from Arabic graphemes.
- Grapheme mappings are many-to-many and ordered where order matters.
- Realizations are distinct from underlying phonological sound identity.
- Sound sequences reference ordered sound records; they do not create duplicate phoneme records.
- Features should be normalized if they have reusable definitions and cross-sound queries.
- Candidate contrasts and allophones retain independent provenance and verification status.

Potential `phonological_sounds` fields:
- `id` UUID PK.
- `sound_code` VARCHAR(100) unique.
- `profile_id` FK.
- `variety_id` FK nullable.
- `sound_kind` VARCHAR(16), constrained to approved values.
- `ipa` TEXT.
- `explanation` TEXT nullable.
- `schema_version_id` FK nullable.
- `provenance_id` FK nullable.

Potential feature assignment:
- `sound_id` FK.
- `feature_id` FK.
- `feature_value` TEXT/JSONB only if the feature model requires typed values.
- Unique `(sound_id, feature_id)` unless multiple values are linguistically meaningful.

## 7.4 M4 — Phonotactics, Syllable and Stress (repository milestone identity)

**Current evidence:** Pydantic syllable and syllabified-word structures exist. The inspected schema uses sound IDs, an MSA profile restriction, ordered syllable indices and derived patterns. No corresponding ORM tables were identified.

**Proposed tables:**

- `phonotactic_rules`
- `syllable_pattern_definitions`
- `syllabified_words`
- `syllables`
- `syllable_sound_members`
- `consonant_cluster_records` (if cluster analysis needs persistence)
- `stress_rules`
- `stress_analyses`

Design rules:
- Syllables reference M3 sound records, not copied sound text.
- Onset, nucleus and coda roles should be explicit.
- Sound order must be represented explicitly.
- Pattern labels such as `CV`, `CVV`, `CVC`, `CVVC`, `CVCC` should be controlled definitions, not unconstrained strings.
- A syllabified word must reference its source/pronunciation form and profile.
- Stress decisions should preserve rule IDs, reasoning and verification state.
- MSA-only constraints in current schemas must not be silently generalized to other profiles.

Potential `syllabified_words` fields:
- `id` UUID PK.
- `source_form` TEXT.
- `profile_id` FK.
- `pronunciation_form_id` FK nullable, pending a canonical pronunciation representation.
- `analysis_version` VARCHAR(64).
- `provenance_id` FK nullable.

Potential `syllables` fields:
- `id` UUID PK.
- `syllabified_word_id` FK.
- `syllable_index` SMALLINT.
- `position` VARCHAR(16).
- `pattern_id` FK.
- `weight` VARCHAR(16) nullable.
- `is_stressed` BOOLEAN nullable.
- `stress_reason` TEXT nullable.

Potential `syllable_sound_members` fields:
- `syllable_id` FK.
- `sound_id` FK to phonology.
- `slot` VARCHAR(16): onset, nucleus, coda.
- `sequence_index` SMALLINT.
- Composite uniqueness on `(syllable_id, sequence_index)`.

The current schema's exact-one-onset and exact-one-nucleus assumptions should be reviewed linguistically before database constraints are finalized.

## 7.5 M4 conceptual morphology foundations (DA02 numbering)

DA02 includes a conceptual “Morphological Foundations Lab” separate from root-pattern and lexical morphology. The inspected repository milestone history does not clearly establish a separate implemented module matching this conceptual slot.

**Proposal:** do not create a speculative set of tables solely to fill the numbering gap. First decide whether shared morphological foundations are:
- a real independent module with its own records, or
- shared reference entities owned by root-pattern, lexicon and inflection modules.

Any shared entity must have one canonical owner.

## 7.6 M5 — Root-and-Pattern Morphology (repository milestone identity)

**Current evidence:** root, template, measure, rule application and derived-stem schemas/reference data exist. The inspected M5 material distinguishes root-pattern reference data from generation/recognition engine behavior. No ORM tables were identified.

**Proposed tables:**

- `morphological_roots`
- `root_radicals`
- `root_classifications`
- `stem_templates`
- `stem_template_elements`
- `measure_definitions`
- `measure_template_links`
- `morphological_rules`
- `rule_applications` (persist only when durable/reproducible results are needed)
- `derived_stems` (only if durable derived records are approved)

Design rules:
- Root identity and radical sequence are separate concepts.
- Preserve radical order.
- Root class is a classification record with evidence/history, not an irreversible property.
- A template contains ordered typed elements; radical slots, vowels, affixes and template consonants remain distinct.
- Repeated radical placement is not the same thing as gemination.
- Measure definitions are distinct from their templates.
- Reference inventory status and engine-enabled status remain independent.
- Source form, normalized form and normalization diff remain distinct.
- Do not merge M5 roots/templates with M6 lexical entries/stored stems.

Potential `morphological_roots` fields:
- `id` UUID PK.
- `root_code` VARCHAR(100) unique.
- `profile_id` FK.
- `root_length` SMALLINT.
- `root_class_code` VARCHAR(40) nullable.
- `display_form` TEXT.
- `provenance_id` FK nullable.

Potential `root_radicals` fields:
- `root_id` FK.
- `radical_index` SMALLINT.
- `grapheme` TEXT.
- `phonological_sound_id` FK nullable.
- PK `(root_id, radical_index)`.

Potential `stem_templates` fields:
- `id` UUID PK.
- `template_code` VARCHAR(100) unique.
- `measure_id` FK.
- `stem_type` VARCHAR(32).
- `profile_id` FK.
- `provenance_id` FK nullable.

Potential `stem_template_elements` fields:
- `id` UUID PK.
- `template_id` FK.
- `element_index` SMALLINT.
- `element_kind` VARCHAR(32).
- `radical_index` SMALLINT nullable.
- `vowel_quality` VARCHAR(32) nullable.
- `affix_form` TEXT nullable.
- `template_consonant` TEXT nullable.
- `geminate` BOOLEAN.
- `repeated_placement` BOOLEAN.

Use CHECK constraints for valid element-kind payload combinations, supplemented by service validation for more complex template rules.

## 7.7 M6 — Lexical/Stem-Based Morphology (repository milestone identity)

**Current evidence:** M6 Pydantic schemas include lexical entries, stored stems, compounds, word specifiers, lexical relations, WFG rules and stem packages. `LexicalRepository` currently stores entries in a Python dictionary and loads seed/reference data from Python.

**Proposed tables:**

- `lexical_entries`
- `lexical_stems`
- `lexical_entry_specifiers`
- `lexical_compounds`
- `lexical_relations`
- `wfg_rules`
- `lexical_entry_wfg_rule_links` (if rules are assigned to entries)
- `lexical_entry_versions` (if historical snapshots are required)

Potential `lexical_entries` fields:
- `id` UUID PK.
- `entry_code` VARCHAR(120) unique.
- `profile_id` FK.
- `entry_type` VARCHAR(32).
- `part_of_speech` VARCHAR(32).
- `lemma_form` TEXT.
- `unvocalized_form` TEXT nullable.
- `root_id` FK to M5 nullable.
- `measure_id` FK to M5 nullable.
- `definition` TEXT nullable.
- `provenance_id` FK nullable.
- `schema_version_id` FK nullable.
- `status` VARCHAR(32).

Potential `lexical_stems` fields:
- `id` UUID PK.
- `lexical_entry_id` FK.
- `stem_code` VARCHAR(120) unique.
- `form` TEXT.
- `unvocalized_form` TEXT nullable.
- `stem_role` VARCHAR(48).
- `stem_status` VARCHAR(32): stored_stem, attested_variant, computed_variant.
- `morphophonemic_class` VARCHAR(48) nullable.
- `preference_rank` SMALLINT nullable.
- `provenance_id` FK nullable.

Potential `lexical_compounds` fields:
- `id` UUID PK.
- `lexical_entry_id` FK unique if one compound descriptor per entry is confirmed.
- `base_stem_id` FK nullable.
- `frozen_extension_type` VARCHAR(40).
- `frozen_morpheme` TEXT.
- `free_stem_available` BOOLEAN.
- `lexical_notes` TEXT nullable.

Potential `lexical_relations` fields:
- `id` UUID PK.
- `source_entry_id` FK.
- `target_entry_id` FK.
- `relation_type` VARCHAR(40).
- `notes` TEXT nullable.
- Prevent duplicate directional relations unless relation semantics require duplicates.

WFG rules should be separate rule records with independent provenance, applicability, implementation status and version. Do not embed all WFG rule definitions in each lexical entry.

### M5/M6 boundary

| Concept | Owner | Other module's permitted relationship |
|---|---|---|
| Root | M5 | M6 lexical entry may reference root |
| Radical sequence | M5 | Referenced through root |
| Root class | M5 | M6 may display derived information, not redefine it |
| Measure/template | M5 | M6 may reference measure/template where justified |
| Lexical entry | M6 | M5 engine may receive it as input only through a contract |
| Stored stem | M6 | M7 may select/use it |
| WFG lexical operation rule | M6, subject to approved semantics | Engine uses rule reference |
| Inflectional paradigm | M7 | May reference M6 lexical entry/stem |

## 7.8 M7 — Inflectional Morphology Engine

**Current evidence:** DA02 conceptual scope only; no M7 ORM implementation was established in the inspected repository evidence.

**Proposed tables:**

- `inflectional_feature_definitions`
- `inflectional_feature_values`
- `inflectional_paradigms`
- `paradigm_slots`
- `inflectional_rules`
- `paradigm_forms`
- `inflectional_rule_applications`

Design rules:
- Grammatical features are reusable definitions and values, not copied strings in every form.
- Paradigm slots represent combinations of features.
- Generated forms should reference lexical entries/stems and the rule/model version that produced them.
- Attested forms and generated forms must be distinguishable.
- Do not let M7 own or duplicate M6 lexical stems.
- Persist generated forms only when they are approved as reusable outputs, attested evidence, evaluation material or user-saved results.

## 7.9 M8 — Computational Model Lab

**Current evidence:** `models` and `engine_capabilities` are existing migration-defined/ORM-backed tables. Their current fields are listed in Section 2.3.

**Proposed extensions:**

- `model_versions`
- `model_evaluations`
- `evaluation_datasets`
- `evaluation_runs`
- `evaluation_metrics`
- `engine_versions` (only if engine version is distinct from model version)

Do not overload `models.version` as the only version history if multiple releases must be preserved.

Potential `model_versions` fields:
- `id` UUID PK.
- `model_id` FK to existing `models.id`.
- `version_label` VARCHAR(64).
- `artifact_reference` TEXT nullable.
- `configuration` JSONB nullable.
- `created_at` TIMESTAMPTZ.
- `status` VARCHAR(32).
- Unique `(model_id, version_label)`.

Evaluation runs should record model version, dataset version, evaluation configuration, metrics and execution time. Avoid persisting secrets or raw credentials in configuration JSON.

## 7.10 M9 — Arabic Word Analyzer and Generator

**Current evidence:** DA02 conceptual scope; no corresponding persistent ORM tables identified.

**Proposed tables, if run history is required:**

- `analysis_runs`
- `analysis_candidates`
- `analysis_segments`
- `generation_runs`
- `generation_candidates`
- `computational_operation_records`

Design rules:
- A run records input, profile, engine/model version, schema version, timestamp and execution status.
- Candidate alternatives are child records with explicit ranking/score semantics.
- Segmentation is ordered and references canonical linguistic entities when possible.
- Do not persist every transient API request by default.
- Define user privacy, retention, deletion and reproducibility requirements before storing user-submitted text.
- Keep generated/analysed output distinct from attested lexical or textual records.

## 7.11 M10 — Syntax and Parse Tree Lab

**Current evidence:** DA02 conceptual scope; no syntax persistence was established by inspected repository evidence.

**Proposed tables:**

- `syntactic_sentences`
- `syntactic_sentence_tokens`
- `parse_trees`
- `parse_tree_nodes`
- `grammatical_relations`
- `parse_annotations`

Design rules:
- Sentence/token identity should reference the source text/tokenization version.
- Parse trees need ordered nodes and explicit parent-child relationships.
- Grammatical relations should be controlled, versioned definitions.
- Preserve alternative parses and model/rule provenance when applicable.
- Avoid a single unstructured JSON tree if relational querying, validation and cross-module links are required. JSONB may still store supplementary engine payloads.

## 7.12 M11 — Quranic Arabic Explorer

**Current evidence:** the Quranic profile exists as an in-memory profile definition. The profile inventory says no verse text source has been chosen, licensing is unchecked, token-level annotations have not started, and no Quranic data/rules or analyzer are implemented. No Quranic API route appeared in the inspected API route inventory.

**Proposed tables, only after source, license and textual scope approval:**

- `quranic_documents`
- `quranic_textual_traditions`
- `quranic_surahs`
- `quranic_ayahs`
- `quranic_ayah_text_versions`
- `quranic_tokens`
- `quranic_token_forms`
- `quranic_variants`
- `quranic_annotations`
- `quranic_annotation_versions`
- `quranic_recitation_profiles` or a more precise approved tradition/recitation model

Design rules:
1. Original source text is authoritative and must be preserved.
2. Original text must not be overwritten by normalized or derived text.
3. Textual tradition/source edition must be explicit.
4. Orthographic forms, diacritics and signs must be preserved as supplied by the approved source.
5. Tokenization is a derived layer linked to an exact source text version.
6. Variants must preserve their source and scope; do not flatten them into one canonical spelling.
7. Recitation metadata and textual orthography must not be conflated.
8. Annotations must have their own provenance and review history.
9. No corpus ingestion is authorized by DA03.
10. Do not treat Quranic Arabic as an ordinary dialect or simply as another MSA variety.

Potential `quranic_documents` fields:
- `id` UUID PK.
- `document_code` VARCHAR(100) unique.
- `source_id` FK.
- `source_reference_id` FK nullable.
- `textual_tradition_id` FK.
- `license_id` FK nullable.
- `source_description` TEXT.
- `ingested_at` TIMESTAMPTZ nullable.
- `content_checksum` VARCHAR(128).
- `status` VARCHAR(32).

Potential `quranic_ayah_text_versions` fields:
- `id` UUID PK.
- `ayah_id` FK.
- `document_id` FK.
- `text_version_label` VARCHAR(64).
- `original_text` TEXT.
- `orthographic_system_id` FK nullable.
- `content_checksum` VARCHAR(128).
- `created_at` TIMESTAMPTZ.
- Unique `(ayah_id, document_id, text_version_label)`.

Do not finalize chapter/verse key conventions, numbering systems, recitation/variant structures or text source until the owner approves the source tradition and licensing.

# 8. Entity catalogue and ownership matrix

The following table summarizes the proposed ownership boundary.

| Entity family | Owner | Shared dependencies | Persistence status |
|---|---|---|---|
| Language | Shared core | None | Proposed |
| Language variety | Shared core | Language | Proposed |
| Linguistic profile | Shared core | Language, variety scope | Existing profile table; extension proposed |
| Profile-variety scope | Shared core | Profile, variety | Proposed |
| Script | Shared core | None | Proposed |
| Orthographic system | Shared core | Language, variety, script | Proposed |
| Stable identifier | Shared core / identifier policy | Entity namespace | Proposed |
| Source/source reference | Governance core | License, dataset | Proposed |
| Evidence/evidence-source link | Governance core | Source reference | Proposed |
| Provenance | Governance core | Evidence | Proposed |
| Verification/review records | Governance core | Typed target relation | Proposed |
| Dataset/dataset version | Shared infrastructure | Source/license | Proposed |
| Schema version | Shared infrastructure | Module ownership | Proposed |
| Knowledge concept | M1 knowledge | Profile, provenance | Proposed |
| Text document/representation | Text processing | Language/profile/source/orthography | Proposed |
| Phonological sound | Phonology | Profile/variety/provenance | Proposed |
| Sound feature | Phonology | Sound | Proposed |
| Sound realization | Phonology | Sound/profile/provenance | Proposed |
| Syllable/pattern | Syllable | Phonology sound IDs/profile | Proposed |
| Root/radical | Root-pattern | Profile/phonology/provenance | Proposed |
| Template/measure | Root-pattern | Root-pattern rules | Proposed |
| Lexical entry | Lexicon | Profile/root/measure/provenance | Proposed |
| Stored stem | Lexicon | Lexical entry | Proposed |
| Inflection paradigm | Inflection | Lexicon/features/rules | Proposed |
| Model/model capability | Computational models | Existing model tables | Existing foundation |
| Model version/evaluation | Computational models | Dataset version | Proposed |
| Analysis/generation run | Analyzer | Profile/model/lexicon/inflection | Proposed |
| Sentence/parse tree | Syntax | Text/tokenization/model | Proposed |
| Quranic ayah/token/annotation | Quranic | Approved source/tradition/orthography | Proposed; source approval pending |

# 9. Keys, identifiers and data types

## 9.1 Primary-key strategy

The existing tables use:
- `linguistic_profiles.id`: `String(32)`.
- `models.id`: `String(64)`.
- `engine_capabilities.id`: integer.
- `engine_capabilities.model_id`: `String(64)`.

Do not change existing primary-key types in place without a separate compatibility analysis.

For new tables, UUID primary keys are recommended where they support stable cross-module references, imports and distributed data exchange. This is a recommendation, not an instruction to convert existing string IDs to UUIDs.

Alternative: continue with human-readable string primary keys if the project has a stable, collision-resistant ID convention and IDs are not likely to change.

## 9.2 Linguistic identifiers

Examples from existing domain schemas include profile-prefixed sound IDs and concept/root/measure identifiers. Preserve these as domain identifiers where appropriate.

Rules:
- Stable linguistic IDs should be unique within a declared namespace.
- Do not use mutable display labels as IDs.
- Do not derive a DB PK by concatenating Arabic text.
- Store both a database PK and a stable domain code when both are useful.
- Never silently change a stable ID because a display name or spelling changes.

## 9.3 PostgreSQL type recommendations

| Data | Recommended PostgreSQL type | Notes |
|---|---|---|
| Internal row key | UUID | For new entities unless an approved convention differs |
| Existing legacy IDs | Preserve current VARCHAR/INTEGER type | Migrate only with explicit compatibility plan |
| Arabic/Unicode text | TEXT or VARCHAR(n) | PostgreSQL UTF-8; avoid unnecessary length limits |
| IPA | TEXT | Unicode; validate normalization/allowed syntax in domain layer |
| Boolean state | BOOLEAN | Avoid strings for true/false |
| Counts/order/radical index | SMALLINT or INTEGER | Choose based on bounded range |
| Timestamps | TIMESTAMPTZ | Store timezone-aware instants |
| Dates without time | DATE | Only for true calendar dates |
| Checksums | VARCHAR(128) or BYTEA | Choose algorithm/encoding policy |
| Controlled codes | VARCHAR(n) plus CHECK or lookup table | Lookup table if values need metadata/versioning |
| Flexible engine payload | JSONB | Supplementary payload, not substitute for core relations |
| Exact original text | TEXT | Preserve source bytes/code points at application policy level |

Use PostgreSQL `NUMERIC` for exact decimal values where needed; do not use floating-point for exact lexical or linguistic measurements if exact decimal semantics are required.

## 9.4 Arabic Unicode handling

- Database encoding must be UTF-8.
- Preserve original Arabic text exactly as received from the approved source.
- Do not apply normalization as a database trigger.
- Store normalized text as a separate representation.
- Make normalization policy and version explicit.
- Treat Arabic presentation forms, combining marks, hamza forms, tatweel, Quranic signs and diacritics according to explicit module policies.
- Do not infer linguistic equivalence solely from string equality after normalization.
- Keep IPA separate from Arabic grapheme strings.

# 10. Relationships and cardinality

## 10.1 Shared-core relationship summary

| Relationship | Cardinality | Rule |
|---|---|---|
| Language → varieties | 1:N | A variety belongs to one language |
| Language → profiles | 1:N | Profile language association |
| Profile ↔ varieties | M:N | Through `profile_variety_scopes` |
| Script → orthographic systems | 1:N | An orthographic system references a script |
| Source → source references | 1:N | A source can have many locators |
| Evidence ↔ source references | M:N | Through evidence-source links |
| Dataset → dataset versions | 1:N | Version rows are append-oriented |
| Model → model versions | 1:N | Preserve release history |

## 10.2 Module relationship summary

| Parent | Child | Relationship |
|---|---|---|
| Phonological sound | Sound realization | 1:N |
| Phonological sound | Sound feature assignments | 1:N |
| Sound sequence | Sequence members | 1:N ordered |
| Syllabified word | Syllables | 1:N ordered |
| Syllable | Sound members | 1:N ordered |
| Root | Root radicals | 1:N ordered |
| Measure | Templates | 1:N |
| Template | Template elements | 1:N ordered |
| Lexical entry | Stored stems | 1:N |
| Lexical entry | Lexical relations | 1:N as source and target |
| Paradigm | Paradigm slots | 1:N |
| Analysis run | Candidates | 1:N |
| Parse tree | Nodes | 1:N |
| Quranic surah | Ayahs | 1:N |
| Ayah | Text versions | 1:N |
| Ayah | Tokens | 1:N ordered |

## 10.3 Mermaid shared-core ER proposal

```mermaid
erDiagram
    LANGUAGES ||--o{ LANGUAGE_VARIETIES : has
    LANGUAGES ||--o{ LINGUISTIC_PROFILES : scopes
    LINGUISTIC_PROFILES ||--o{ PROFILE_VARIETY_SCOPES : supports
    LANGUAGE_VARIETIES ||--o{ PROFILE_VARIETY_SCOPES : included_in
    SCRIPTS ||--o{ ORTHOGRAPHIC_SYSTEMS : used_by
    SOURCES ||--o{ SOURCE_REFERENCES : contains
    EVIDENCE ||--o{ EVIDENCE_SOURCE_LINKS : supported_by
    SOURCE_REFERENCES ||--o{ EVIDENCE_SOURCE_LINKS : cited_by
    DATASETS ||--o{ DATASET_VERSIONS : versioned_as
```

## 10.4 Mermaid root-pattern and lexicon ownership proposal

```mermaid
erDiagram
    MORPHOLOGICAL_ROOTS ||--|{ ROOT_RADICALS : contains
    MEASURE_DEFINITIONS ||--o{ STEM_TEMPLATES : defines
    STEM_TEMPLATES ||--|{ STEM_TEMPLATE_ELEMENTS : contains
    MORPHOLOGICAL_ROOTS ||--o{ LEXICAL_ENTRIES : associated_with
    LEXICAL_ENTRIES ||--o{ LEXICAL_STEMS : has
    LEXICAL_ENTRIES ||--o{ LEXICAL_RELATIONS : participates
    LEXICAL_ENTRIES ||--o{ INFLECTIONAL_PARADIGMS : inflected_by
```

The last relationship is a conceptual M6-to-M7 handover; it does not grant M7 ownership of lexical entries or stems.

## 10.5 Mermaid Quranic preservation proposal

```mermaid
erDiagram
    SOURCES ||--o{ QURANIC_DOCUMENTS : identifies
    QURANIC_TEXTUAL_TRADITIONS ||--o{ QURANIC_DOCUMENTS : scopes
    QURANIC_DOCUMENTS ||--o{ QURANIC_SURAHS : contains
    QURANIC_SURAHS ||--o{ QURANIC_AYAHS : contains
    QURANIC_AYAHS ||--o{ QURANIC_AYAH_TEXT_VERSIONS : preserves
    QURANIC_AYAHS ||--o{ QURANIC_TOKENS : tokenized_as
    QURANIC_TOKENS ||--o{ QURANIC_ANNOTATIONS : annotated_by
```

## 10.6 Mermaid provenance lifecycle proposal

```mermaid
flowchart TD
    A["Domain record created"] --> B["Provenance linked"]
    B --> C["Evidence assessed"]
    C --> D["Source verification event"]
    D --> E["Teacher / linguistic review event"]
    E --> F["Owner decision event"]
    F --> G["Engine implementation state"]

    C -. "may be independent" .-> H["Evidence may remain provisional"]
    D -. "does not imply" .-> E
    E -. "does not imply" .-> F
    F -. "does not imply" .-> G
```

## 10.7 Mermaid module handover proposal

```mermaid
flowchart LR
    M5["M5 Root-pattern\nowns roots/templates/measures"]
    M6["M6 Lexicon\nowns entries/stored stems"]
    M7["M7 Inflection\nowns paradigms/forms"]

    M5 -->|"root/measure references"| M6
    M6 -->|"entry/stem references"| M7
    M7 -->|"generated inflection result"| M9["M9 Analyzer/Generator"]
```

# 11. Constraints, indexes and referential integrity

## 11.1 General constraints

Every proposed table should have:
- A primary key.
- Explicit foreign keys for owned relationships.
- `NOT NULL` only where the domain requires the value.
- Unique constraints for stable codes and natural uniqueness.
- CHECK constraints for simple controlled domains and numeric bounds.
- Application/domain validation for complex linguistic rules.
- Timestamps where history/audit requirements justify them.

## 11.2 Referential integrity

Recommended defaults:
- `ON DELETE RESTRICT` for canonical linguistic entities, sources, profiles, roots, lexical entries and Quranic source records.
- `ON DELETE CASCADE` only for dependent child rows that have no independent meaning, such as ordered template elements or syllable members, and only after explicit review.
- `ON DELETE SET NULL` only for optional references where losing the link is acceptable and recorded.
- Prefer archival/status changes over physical deletion for evidence-bearing records.
- Avoid cascading deletion from a source or profile into historical analysis results without a reviewed retention policy.

The existing `engine_capabilities.model_id` cascade behavior is already defined in the initial migration. DA03 does not propose changing it without compatibility review.

## 11.3 Index strategy

Create indexes based on actual query patterns, not speculation.

Likely indexes:
- Unique indexes on stable codes and namespace/identifier pairs.
- B-tree indexes on frequently filtered FKs: `profile_id`, `variety_id`, `root_id`, `lexical_entry_id`, `dataset_id`, `model_id`.
- Composite indexes for common ordered lookups, e.g. `(syllabified_word_id, syllable_index)`, `(root_id, radical_index)`, `(ayah_id, token_index)`.
- Indexes on status only when selectivity and query patterns justify them.
- GIN indexes on JSONB only for fields with demonstrated JSON containment queries.
- Full-text search indexes only after search behavior and Arabic text-search configuration are defined.
- Avoid indexing every text field or every FK automatically without workload evidence.

## 11.4 Arabic text search

PostgreSQL full-text search should not be treated as a complete Arabic morphological search solution. Search requirements should distinguish:
- Exact original-form lookup.
- Exact normalized-form lookup.
- Prefix/suffix or token search.
- Lexical lemma/stem lookup.
- Morphological analysis search.
- Full-text/document search.

Potential trigram or specialized indexes should be evaluated against real MIZAN query workloads. Search normalization must never overwrite source text.

# 12. Provenance, review, verification and versioning policy

## 12.1 Independent state dimensions

DA03 preserves the M5 reference design precedent: source status, owner scope, teacher review, transcription certainty and engine implementation are independent dimensions.

Do not create a single generic `verified` boolean.

Examples of independent questions:

| Dimension | Question | Example values |
|---|---|---|
| Evidence status | What kind of support exists? | source-supported, generalization, profile-specific, hypothesis, engineering assumption |
| Source verification | Has the source/locator been checked? | unverified, source-checked |
| Teacher review | Has a qualified teacher reviewed it? | pending, accepted, rejected, needs revision |
| Owner approval | Has the project owner approved the record/specification? | pending, approved, rejected |
| Transcription certainty | How certain is the transcription? | uncertain, probable, confirmed |
| Engine implementation | Is the rule implemented? | not implemented, implemented, tested |
| Runtime enablement | Is it enabled in an engine? | disabled, enabled |
| Release state | Is it ready for a release? | draft, provisional, released, deprecated |

Actual controlled values must be aligned with existing schema literals and approved domain semantics before implementation.

## 12.2 Event history

Verification and review should be append-oriented event records. Do not overwrite a prior review decision without retaining its history.

Each event should identify:
- Target record.
- Event type.
- Decision/status.
- Actor/reviewer (or explicit system actor).
- Timestamp.
- Supporting source reference where applicable.
- Notes/rationale.
- Relevant schema/dataset version.

## 12.3 Versioning layers

Keep these separate:
- Database migration revision.
- Pydantic/API schema version.
- Dataset version.
- Linguistic profile version.
- Rule/template/inventory version.
- Engine version.
- Computational model version.
- Analysis/generation run version/configuration.

A database migration does not mean the linguistic content itself has changed. A profile version does not automatically imply a new dataset version.

# 13. Quranic preservation and source governance

This section is a hard architectural constraint.

1. No Quranic corpus data is to be imported as part of DA03.
2. Source selection and licensing must be approved first.
3. The selected textual tradition and source edition must be recorded.
4. Original text is preserved exactly as supplied by the approved source.
5. Normalized text is stored separately and linked to the original.
6. Tokenization, annotation and analysis are derived layers with version/provenance.
7. Orthographic signs, diacritics and variants must not be discarded by generic normalization.
8. Recitation information must not be confused with orthographic representation.
9. Each annotation should be traceable to its source and review history.
10. A change to a derived representation must not mutate the authoritative original record.

A future Quranic ingestion plan must include license terms, attribution, allowed redistribution, version/checksum, textual tradition, numbering conventions, normalization policy, source provenance and owner approval.

# 14. Compatibility with existing application contracts

## 14.1 Existing API compatibility

Before implementation, capture representative responses and tests for:
- Profiles list/detail.
- Models and engine capabilities.
- Text processing and normalization policies.
- Phonology sounds/features/compare/allophones/contrasts.
- Knowledge concepts.
- Syllable analysis/rules.
- Root-pattern measures/classification/generation/analysis.
- Lexicon entries, entry details, WFG rules and stem resolution.

The future database layer should initially implement repository adapters behind existing service/API contracts. Avoid forcing frontend changes as a side effect of persistence work.

## 14.2 Existing IDs and serialized values

- Preserve current profile IDs such as `msa` and `quranic` unless a separately approved ID migration is performed.
- Preserve current sound/concept/root/measure/lexical domain identifiers where they are externally referenced.
- Keep response field names and enum values stable during the first persistence migration.
- Map database IDs to stable API/domain IDs explicitly.
- Do not expose UUID changes to frontend consumers without a compatibility requirement and versioned API plan.

## 14.3 In-memory registry transition

Profiles, M5 inventories, M6 reference entries and other Python registries may remain read-only seed/reference sources during an initial transition.

Recommended transition:
1. Define the authoritative source for each record family.
2. Build an import/reconciliation report.
3. Detect duplicates and ID conflicts.
4. Compare normalized content and provenance.
5. Import only owner-approved records.
6. Verify row counts/checksums and API parity.
7. Switch repository adapters only after regression tests pass.
8. Retain a rollback path to the previous read-only source.

Do not dual-write to Python dictionaries and PostgreSQL indefinitely without an explicit consistency design.

# 15. Migration roadmap and rollback plan

This is a planning sequence only. It is not an Alembic implementation or migration script.

## Phase 0 — Pre-migration verification

- Inspect actual current Git branch and working tree.
- Confirm current migration head and live database Alembic version.
- Read-only inspect PostgreSQL `information_schema` and table definitions.
- Confirm database encoding and server version.
- Back up the database and verify restore procedure.
- Capture API response fixtures and baseline tests.
- Resolve module numbering and table naming decisions.
- Confirm no untracked/user-owned files will be touched.

**Gate:** no schema migration until live database state is known.

## Phase 1 — Shared core foundations

Potential order:
1. Language and variety.
2. Script and orthographic system.
3. Profile-variety scope.
4. Source and source references.
5. Evidence and evidence-source links.
6. Provenance and typed verification/review links.
7. Dataset and version metadata.

Compatibility requirements:
- Preserve existing `linguistic_profiles` IDs and API behavior.
- Backfill only data whose source and meaning are known.
- Do not create invented variety rows to satisfy a constraint.
- Keep Quranic scope separate and pending source approval.

## Phase 2 — Computational registry compatibility

Potential order:
1. Retain existing `models`.
2. Retain existing `engine_capabilities`.
3. Add model versions if approved.
4. Add evaluation datasets/runs only when requirements are specified.

Do not redesign existing model tables merely for stylistic consistency.

## Phase 3 — Module persistence in controlled slices

Recommended order based on dependencies and current maturity:
1. Knowledge concepts (if persistent knowledge management is required).
2. Text-processing document/representation persistence (only if durable text storage is required).
3. Phonology inventory and features.
4. Syllable/phonotactic records.
5. Root-pattern reference records.
6. Lexical entries/stems and WFG rule records.
7. Inflection.
8. Analyzer/generator run persistence.
9. Syntax.
10. Quranic persistence only after source/license approval.

This is a suggested dependency sequence, not a declaration that every module is ready for implementation.

## Phase 4 — Data migration and reconciliation

For each module:
- Export the current Python reference inventory.
- Record source and provenance.
- Validate IDs and required fields.
- Detect duplicates and collisions.
- Produce a dry-run import report.
- Obtain owner/teacher approval as applicable.
- Import transactionally.
- Compare counts, checksums and selected records.
- Run API regression tests.
- Preserve the original reference export as a rollback artifact.

## Phase 5 — Cutover

- Introduce repository adapter against PostgreSQL.
- Keep existing API response schemas stable.
- Run read-only comparison between old and new repositories.
- Switch read path behind a controlled feature/configuration flag if supported.
- Monitor errors and performance.
- Retire the old in-memory source only after explicit approval.

## Rollback

For every migration:
- Keep a tested database backup.
- Keep an export of pre-migration reference data.
- Record Alembic revision before and after.
- Define whether downgrade is lossless.
- Do not downgrade if new user-authored data would be destroyed; use a forward corrective migration where safer.
- Roll back application repository selection separately from schema migration where possible.
- Validate API parity after rollback.

# 16. Risks and mitigations

| Risk | Consequence | Mitigation |
|---|---|---|
| Treating Pydantic schemas as existing tables | False current-state claims and unsafe migration assumptions | Maintain explicit existing/proposed labels |
| Module numbering mismatch | Wrong ownership or confusing table names | Approve canonical module slugs and mapping |
| Changing existing IDs | Broken API/frontend references | Preserve current IDs; use compatibility mappings |
| One generic polymorphic provenance FK | Referential integrity cannot be enforced | Prefer typed associations or explicitly accept/document trade-off |
| Single `verified` flag | Loss of review/evidence distinctions | Separate event types and state dimensions |
| Over-normalizing Arabic text | Destruction of original orthography | Preserve original and store derived forms separately |
| Quranic source/license not approved | Legal and textual integrity risk | Block ingestion until approval |
| Duplicating roots in lexicon | Conflicting root ownership | M5 owns roots; M6 references them |
| Duplicating lexical stems in inflection | Inconsistent lexical data | M6 owns stems; M7 references them |
| Persisting all transient runs | Database growth and privacy risk | Define retention and explicit persistence criteria |
| JSONB replacing relational design | Weak constraints and difficult queries | Keep core entities relational; use JSONB for supplemental payloads |
| Large one-shot migration | Difficult rollback and debugging | Incremental migration phases |
| Live DB differs from migration history | Migration failure or data loss | Read-only live inventory before implementation |

# 17. Unresolved owner decisions

The following must be decided before implementation. DA03 does not silently choose on the owner's behalf.

| ID | Decision | Recommended direction | Blocking? |
|---|---|---|---|
| D03-01 | Canonical module identity/numbering | Use descriptive module slugs; approve mapping to DA02 and milestone labels | Yes |
| D03-02 | New-table PK convention | UUID for new entities; preserve legacy IDs | Yes |
| D03-03 | Physical PostgreSQL organization | Start with one database and one schema unless operational needs justify more | No, but before implementation |
| D03-04 | Profile variety scope | Many-to-many with one primary variety per profile | Yes |
| D03-05 | Provenance target strategy | Prefer typed association tables for FK integrity | Yes |
| D03-06 | Review actor identity | Decide whether user/teacher accounts are in current scope or represented by external actor identifiers | Yes for review persistence |
| D03-07 | Dataset licensing model | Add license registry only after license requirements are defined | Yes before external dataset ingestion |
| D03-08 | Text retention | Decide whether user-submitted text is persisted and for how long | Yes before text storage |
| D03-09 | M5/M6 seed-data authority | Define which records are reference-only, approved, or importable | Yes before seed migration |
| D03-10 | M7–M10 persistence requirements | Decide which outputs must be durable versus transient | Before those modules |
| D03-11 | Quranic source/tradition/license | Select and approve source and textual scope | Yes before Quranic ingestion |
| D03-12 | Search architecture | Define exact, normalized, morphological and full-text search requirements | Before search indexing |
| D03-13 | Profile version history | Decide immutable version rows versus current-row update strategy | Before profile extension |

# 18. DA03 acceptance checklist

DA03 can be accepted as a design document when the owner confirms that:

- [ ] Existing database objects are distinguished from Pydantic schemas and in-memory data.
- [ ] The current three-table persistence foundation is accurately represented.
- [ ] PostgreSQL 16 is recorded as the target based on Docker Compose evidence.
- [ ] Shared-core entities and their ownership are clear.
- [ ] Profile-to-variety scope supports multiple varieties and a primary variety.
- [ ] Script and orthographic system are separate concepts.
- [ ] Stable linguistic identifiers are distinct from database primary keys.
- [ ] Source, source reference, evidence, provenance, verification and review remain distinct.
- [ ] Review and verification history is append-oriented.
- [ ] M5 owns roots/templates/measures and M6 owns lexical entries/stems.
- [ ] M7 references M6 entities rather than duplicating them.
- [ ] Quranic original text and derived representations are separate.
- [ ] Quranic ingestion is blocked pending source/license/tradition approval.
- [ ] Existing API/frontend compatibility is addressed.
- [ ] Constraints, indexes and referential actions are specified at design level.
- [ ] Migration and rollback sequencing is described.
- [ ] Unresolved owner decisions are visible.
- [ ] No implementation or migration is authorized by this document.

# 19. Final recommendation and implementation boundary

Adopt a **single PostgreSQL database with a shared linguistic core, explicit module ownership, typed cross-module references, and independent provenance/review histories**.

Retain the existing three-table foundation and evolve it incrementally. Do not treat all current Python schemas as persistent entities. Build module persistence only after each module's data ownership, source authority, status semantics and API compatibility are reviewed.

The first implementation task after DA03 approval should be a separate, read-only live database and migration-state verification. Only after that verification should a detailed implementation specification and Alembic migration plan be authorized.

**DA03 is complete as a proposed design document only when reviewed and accepted by the project owner. It is not approved for implementation by its creation.**

---

## Appendix A — Current versus proposed persistence summary

| Area | Current evidence | Proposed persistence |
|---|---|---|
| Profiles | Existing `linguistic_profiles` table and Python registry | Extend with language/variety scope and version strategy |
| Models | Existing `models` table | Preserve; optionally add version/evaluation tables |
| Engine capabilities | Existing `engine_capabilities` table | Preserve existing FK/unique behavior |
| Knowledge concepts | Pydantic schema | `knowledge_concepts` and relation tables |
| Text processing | API and processor; no ORM table identified | Optional document/version/token persistence |
| Phonology | Pydantic/reference structures | Sound, feature, realization and relation tables |
| Syllable | Pydantic/domain structures | Syllabified word, syllable, member and rule tables |
| Root-pattern | Pydantic/reference inventories | Root, radical, measure, template and rule tables |
| Lexicon | In-memory repository and Python seed data | Lexical entry, stem, compound and relation tables |
| Inflection | Conceptual DA02 scope | Feature, paradigm, slot, rule and form tables |
| Computational models | Existing model/capability tables | Model version and evaluation tables |
| Analyzer/generator | Conceptual DA02 scope | Optional versioned run/candidate tables |
| Syntax | Conceptual DA02 scope | Sentence, parse tree, node and relation tables |
| Quranic | In-memory profile only; no source chosen | Proposed textual tables, blocked pending source/license approval |

## Appendix B — Evidence limitations

The following were not established by the supplied inspection outputs and must be verified before implementation:

1. Actual live PostgreSQL table inventory, constraints, indexes and row counts.
2. Actual live Alembic revision in every environment.
3. PostgreSQL server encoding and runtime version (Docker image tag indicates the intended image, not proof of the running server).
4. Full source-code behavior of every API route and frontend service.
5. Exact complete M5/M6 domain-schema definitions beyond the supplied excerpts.
6. Full M2/M3 file inventory and all current reference-data inventories.
7. Whether any additional database objects exist outside the inspected Alembic/ORM inventory.
8. Whether deployment environments differ from local Docker Compose.
9. User/account/role architecture for review and approval events.
10. Licensing requirements for all external linguistic datasets.

These are verification tasks, not assumptions to be filled with invented data.

---

**End of DA03 draft.**
