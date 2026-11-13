# Progress log

This file records milestone history, task status, implementation evidence, verification limitations and owner decisions. Software implementation, software testing, linguistic source verification and teacher/owner verification are separate dimensions and must not be conflated.

## Milestone 1

- [x] Task 1: Project and environment setup
- [x] Task 2: Backend foundation
- [x] Task 3: Frontend foundation
- [x] Task 4: Shared linguistic representation
- [x] Task 5: Linguistic profiles
- [x] Task 6: Model registry
- [x] Task 7: Database foundation
- [x] Task 8A: Backend hardening and test database
- [x] Task 8B: Frontend registry panels
- [x] Task 8C: Frontend tests and documentation

## Milestone 2: Arabic Text Processing and Orthographic Foundation

Branch: `feature/m2-arabic-text-processing` (merged to `main`, tag `v0.2.0`). Details: `docs/m2-text-processing.md`.

- [x] Task 1: Unicode and Arabic character inspection
- [x] Task 2: Orthographic classification
- [x] Task 3: Tokenization
- [x] Task 4: Explicit normalization policies
- [x] Task 5: Schemas and ArabicTextProcessor pipeline
- [x] Task 6: API (`POST /text/process`, `GET /text/policies`)
- [x] Task 7: Frontend service and hook
- [x] Task 8: Lab page and navigation (route `/labs/text-processing`)
- [x] Task 9: Frontend tests
- [x] Task 10: Documentation and regression (187 backend tests, 37 frontend tests, lint and build clean)

### After Milestone 2

- [ ] Quranic sign grouping reviewed against an orthography reference
- [~] Phonetics and phonology (M3): implemented, source verification pending (see `docs/m3-phonetics-phonology.md`)
- [ ] Deployment guide (research current hosting options first)
- [ ] Root-and-pattern engine design

## Milestone 3: Phonetics and Phonology

Branch: `feature/m3-phonetics-phonology`.

Status: implemented; NOT verified against sources. Details: `docs/m3-phonetics-phonology.md`.

- [x] Provenance and verification schema
- [x] Consonant feature types and definitions
- [x] Sound schemas (Consonant, Vowel, SoundSequence)
- [x] Provisional consonant inventory (28, unverified)
- [x] Provisional vowel inventory (6 plus 2 vowel-glide sequences, unverified)
- [x] Phonology API (sounds, features, compare)
- [x] Allophone records (no documented rules)
- [x] Contrast records (candidate examples, unverified)
- [x] Knowledge Base concepts (11, unverified)
- [x] Frontend lab at `/modules/phonology`
- [ ] Source verification of all records (blocks linguistic completion)
- [ ] Merge to main and tag

## Milestone 4: Phonotactics, Syllable and Stress

Branch: `feature/m4-phonotactics-syllable-stress`.

Baseline at branch start (`main` `e9c423e`): 471 backend tests, 105 frontend tests, build and lint clean.

- [x] M4-T01 Repository and M3 architecture audit (baseline: 471 backend, 105 frontend tests; build and lint clean)
- [ ] M4-T02 Linguistic research and specification
- [ ] M4-T03 Phonotactic knowledge model
- [ ] M4-T04 Syllable representation
- [ ] M4-T05 Syllabification engine
- [ ] M4-T06 Syllable weight and consonant clusters
- [ ] M4-T07 Stress engine
- [ ] M4-T08 Backend and frontend integration
- [x] M4-T09 Testing, documentation, release verification (implementation recorded; all rules unverified; owner verification pending)

The M4 task list above is the historical tracker record. Later repository inspection confirms implementation exists under `backend/app/syllable` and the frontend lab under `frontend/src/features/syllable`. Do not interpret the old unchecked intermediate task boxes as proof that the implemented subsystem does not exist. Reconcile individual legacy task records only when their exact deliverables and evidence have been reviewed. Linguistic verification remains pending.

## Milestone 5: Root-and-Pattern Morphology

Branch: `feature/m5-root-pattern-morphology`.

Base: `main` `655b1c5` (`v0.4.0-rc1`). Baseline: 727 backend tests, 123 frontend tests; build and lint clean.

Scope: MSA only. Sources: Soudi et al., Chapters 5 and 8, and Ryding (2005). All rules unverified until checked.

Historical task records:
- [x] M5-T01 Repository and dependency audit (report delivered; awaiting review at the time)
- [~] M5-T02 Linguistic research and specification (draft from Chapter 5 only; unverified; later correction confirms the spec is in the repository, commit `a3bcd78`)
- [~] M5-T03 Data model and shared contracts (contracts and 26 tests Docker-verified; unreviewed; linguistic content unverified)
- [~] M5-T04 Root representation and classification (classification rules and 31 tests Docker-verified; unreviewed; rules unverified)
- [~] M5-T05 Pattern representation (12 measures, 37 templates, 42 tests Docker-verified; templates unverified)
- [ ] M5-T06 Root-pattern combination engine
- [ ] M5-T07 Derived-form analysis and generation
- [ ] M5-T08 Backend and frontend integration
- [ ] M5-T09 Testing, documentation, release verification

Task scheme was subsequently revised by the owner to five tasks. Legacy T01â€“T05 map to M5-T1; legacy T06 to M5-T2; T07 to M5-T3; T08 to M5-T4; and T09 to M5-T5.

Correction: the M5-T02 specification is in the repository (commit `a3bcd78`); the earlier â€œnot yet in repoâ€ statement was stale.

Revised task record:
- [x] M5-T1 Foundations: `repeated_placement` and `template_consonant` element kinds, explicit classification failure (`RootClassificationError`), and Measure X imperative epenthesis. Tested (119 targeted tests). Linguistically unverified.
- [x] M5-T2 Combination engine (`backend/app/root_pattern/combination.py`). Sound roots only. Tested (21 tests). Linguistically unverified.
- [x] M5-T3 Generation and recognition (`derivation.py`, `recognition.py`). Vocalized single words only. Tested. Linguistically unverified.
- [~] M5-T4 API and frontend. Backend API tested (891 backend tests in the full suite). Frontend service, hook, page, CSS, tests and routing written; the tracker recorded that frontend compilation, lint and runtime verification were not yet completed at that point.
- [x] M5-T5 Verification, regression, documentation and release readiness (merged to `main` in commit `02bc6ec`; linguistic verification remains pending).

Owner decision 2026-11-09: â€œMSAâ€ means Modern Standard Arabic, the only profile in M5. The source's â€œStandard Arabicâ€ is treated as MSA by owner decision, not as independently verified source terminology.

### M5 inventory consolidation

<!-- m5-inventory-consolidation -->
- [x] M5 inventory consolidation (Learn Arabic Online): 44 pattern records, 8 root classes, 32 rule records as separate reference data under `backend/app/root_pattern/reference/`. Merged in `45c52a6`. Teacher verification pending.
- Specification: `docs/specs/m5-inventory-consolidation.md`.

## Milestone 6: Lexical/Stem-Based Morphology Lab

Branch: `feature/m6-lexical-stem-morphology`.

Scope: Modern Standard Arabic (MSA) only. Sources: Soudi et al. (2007), Chapter 6 (Cavalli-Sforza & Soudi) and Chapter 7 (Dichy & Farghaly). Specification and implementation report: `docs/specs/m6-lexical-stem-morphology.md`.

Evidence labels used below:
- **[verified 2026-11-10]**: run in the project's Docker environment during M6-T05 and the output reviewed.
- **[owner-reported]**: manual confirmation by the project owner, without automated test evidence in the cited record.

Linguistic verification: M6 content is source-checked against Soudi et al. (2007) at most. Teacher verification is pending for every task. â€œSource-supportedâ€ and â€œsource-checkedâ€ are not equivalent to teacher-verified.

### M6-T01 Research, Requirements and Architecture

- [x] **M6-T01 Research, Requirements and Architecture.** Status: complete, approved by owner with supervisory corrections.
- Deliverables: research report (10 questions), requirements (FR/LR/NFR), proposed data model, M5/M6/M7 boundaries, source register and unresolved linguistic questions.
- Files: `docs/specs/m6-lexical-stem-morphology.md` (sections 1â€“9).
- Test evidence: not applicable (documentation only).
- Limitations: proposal schemas and module layout in sections 3â€“4 differ from the implementation; see section 17 of the specification.
- Linguistic verification: source-checked; teacher verification pending.

### M6-T02 Lexical Database and Data Model

- [x] **M6-T02 Lexical Database and Data Model.** Status: complete.
- Deliverables: `LexicalEntry`, `StoredStem` (`stored_stem` / `attested_variant` / `computed_variant`), `CompoundInfo`, `WordSpecifiers`, `LexicalRelation`, `WFGRuleRecord`, `StemPackage`; 16 reference entries and 5 WFG rules.
- Files: `backend/app/schemas/lexicon.py`, `backend/app/lexicon/reference/data.py`, `backend/tests/test_lexicon_schemas.py`.
- Test evidence: 29 schema tests per the T02 record; part of the 52 lexicon-named tests that passed [verified 2026-11-10].
- Limitations: 16-entry seed dataset only; no database persistence (in-memory repository).
- Linguistic verification: source-checked; teacher verification pending.

### M6-T03 Stem-Based Morphology Engine

- [x] **M6-T03 Stem-Based Morphology Engine.** Status: complete.
- Deliverables: `LexicalRepository`, hollow-verb stem selection (4 classes, syncretism, Rule of Referral), Form I imperfective stem from a stored vowel, WFG evaluator (5 rules), `StemEngine`, engine schemas.
- Files: `backend/app/lexicon/` (`engine.py`, `selection.py`, `hollow.py`, `apophony.py`, `wfg.py`, `lookup.py`, `errors.py`), `backend/app/schemas/lexicon_engine.py`, `backend/tests/test_lexicon_engine.py`.
- Test evidence: 23 engine tests per the T03 record; `pytest -k lexicon` = 52 passed (29 schema + 23 engine) [verified 2026-11-10].
- Limitations: sound and hollow Form I scope only; no full paradigm generation; no doubly weak, geminate or hamzated handling beyond stored stems.
- Linguistic verification: source-checked; teacher verification pending.

### M6-T04 Backend API and Frontend Lab

- [x] **M6-T04 Backend API and Frontend Lab.** Status: complete.
- Deliverables: four endpoints under `/api/v1/lexicon` (entries, entries/{entry_id}, stems/resolve, wfg/rules); Lexicon Lab (entry listing, entry detail, stem resolver, WFG rules panel, provenance view, Arabic text component); module registered as `lexicon` (`in-development`).
- Files: `backend/app/api/v1/lexicon.py`, `backend/app/api/v1/router.py`, `frontend/src/features/lexicon/*`, `frontend/src/services/lexicon.ts`, `frontend/src/hooks/useLexicon.ts`, `frontend/src/features/ModulePage.tsx`, `frontend/src/app/modules.ts`.
- Test evidence: API check via TestClient inside the backend container [verified 2026-11-10]: list 200/16 entries; get 200; unknown 404; bad POS 422; resolve 200; unknown entry 400; extra field 422; bad role 422; empty body 422; WFG 200/5 rules; four routes registered.
- Frontend: 24 test files, 156 tests passed [verified 2026-11-10]. Lab behaviour confirmed manually [owner-reported].
- Limitations: see section 14 of the specification (all resolve errors return 400; no browser automation tests).
- Linguistic verification: not applicable to the UI; it displays source-checked data.

### M6-T05 Final Verification, Documentation Finalization and Release Readiness

- [x] **M6-T05 Final Verification, Documentation Finalization and Release Readiness.** Status: complete.
- Deliverables: progress tracker reconciliation; specification sections 12â€“17 (API contracts, frontend lab, verification record, limitations, M5/M6/M7/M9 boundaries, M7 handover and corrections).
- Files: `docs/progress.md`, `docs/specs/m6-lexical-stem-morphology.md`.
- Test evidence [verified 2026-11-10]: backend 1,092 passed, 1 warning (Starlette/AnyIO deprecation), 30.64 s; frontend 24 files / 156 tests passed; `tsc -b` exit 0; `npm run lint` exit 0; `npm run build` succeeded (exit 0).
- Linguistic verification: teacher verification pending.

**M6 status:** complete. All release-readiness checks passed on 2026-11-10 (backend regression, frontend tests, TypeScript, lint and production build). Teacher verification debt remains open. No code was changed in M6-T05; only the two documentation files were modified and nothing was committed.

**Next authorized task at the end of M6:** none; owner approval was required before beginning M7.

## Milestone 7: Inflectional Morphology Engine

**Overall status:** Phase 1 research/specification and architecture audit in progress. M7 implementation has not started.

M7 is an internal module in the existing MIZAN modular monolith. It is not a separate repository, microservice or additional Docker service.

### M7 Task 1 â€” Dataset inventory and source verification

- [x] **Task 1: Dataset inventory/source verification.** Completed and owner-approved.

External data repository:

`MIZAN_data_reserach`

Recorded resource directories:
- `arabic-stopwords/stop_words`
- `arramooz/aramoz__data`
- `camel-morph/cameL_morph`
- `qutrub`
- `audit-reports`
- `research-notes/downloaded-docs`

Recorded findings:
- CAMeL Morph: 22 CSV files; 20 data/specification files; 137,146 total records (not unique words). Includes noun/verb lexica, morphology, order and patterns. CC BY 4.0 data / MIT code was reported; exact local release verification remains distinct.
- Arramooz: SQLite noun table 30,213 rows and verb table 10,637 rows, plus XML/docs. Upstream release 0.3/GPL was reported; exact local release verification remains distinct. Local notes record incomplete data.
- Qutrub: verb lists/classification/conjugation resources, approximately 17,522 records. No local license/readme was found in the initial inventory. Useful for comparison, not automatically authoritative.
- Arabic Stopwords: README release 0.9; GPL v2; 24,841 all-forms rows and 596 classified rows. Specialized particle resource, not a general lexicon.

External datasets are evidence for controlled ingestion and comparison, not default runtime dependencies or automatic linguistic authorities.

### M7 Task 2 â€” Linguistic and technical specification

- [x] T2.1 Foundational requirements and terminology â€” approved.
- [x] T2.2 Verbal inflection model â€” approved.
- [x] T2.3 Nominal inflection model â€” approved.
- [x] T2.4 Morphophonology and irregular forms â€” approved.
- [x] T2.5 Clitics, affix ordering and orthography â€” approved.
- [x] T2.6 M6 integration and provenance â€” approved.
- [x] T2.7 Unified architecture and interfaces â€” approved.
- [x] T2.8 Validation matrix, testing and acceptance criteria â€” approved.

The consolidated document, **â€œM7 â€” Phase 1 Â· Task 2: Consolidated Technical and Linguistic Specification,â€** has been delivered and its eight component subtasks approved. The consolidated document itself still requires final baseline approval after the architecture audit. Do not mark the consolidated baseline finally approved until the owner explicitly approves it.

Key approved design decisions:
- Standard MSA verbal paradigm: 13 person-number-gender slots; second-person dual shared across genders.
- Imperative: five second-person forms. Future marking (`Ø³Ù€` / `Ø³ÙˆÙ`) belongs to the particle/clitic layer.
- Perfective, imperfective and imperative; indicative, subjunctive and jussive moods for imperfective.
- Weak, geminate, hamzated, doubly weak and quadriliteral classifications are compositional and may interact.
- Passive realization is limited by lexical eligibility. Imperative is pedagogically derived from the second-person jussive imperfective where appropriate; no first-person imperative or passive imperative in initial scope.
- Nominal features include gender, number, case, definiteness, state and declension. Case is supplied by the caller; gender comes from lexical data. Definiteness and construct state are distinct.
- Declension includes triptote, diptote, dual, sound masculine/feminine plurals, broken plurals and special classes including manqÅ«á¹£, maqá¹£Å«r, mamdÅ«d, five nouns and indeclinables.
- Broken plural alternatives must come from M6; do not invent them. Number strategy and declension are independent.
- Preserve original, vocalized, unvocalized, normalized-comparison and phonological representations separately.
- Preserve hamza, tÄÊ¾ marbÅ«á¹­a, hÄÊ¾, alif maqá¹£Å«ra and yÄÊ¾ distinctions. Do not conflate MSA and Quranic Arabic.
- Internal segmentation is reversible; external segmentation adapters may support CAMeL D1/D2/D3, ATB and Buckwalter. D3 is not the source of truth.
- M6 remains lexical authority. M7 consumes M6 through an adapter and preserves full `EngineStemResult`. M7 must not duplicate the lexicon or access M6 storage internals.
- M7 preserves existing M9 morphological feature names and values; M6 person values (`1`, `2`, `3`) require explicit mapping to canonical names (`first`, `second`, `third`) at the adapter boundary.
- Backend is authoritative for linguistic realization; frontend collects and displays results.
- Initial profile is MSA. Classical/Quranic policies are future profile-specific work; dialects are out of initial scope.

### M7 Task 3 â€” Architecture and repository audit

- [x] Task 3.1â€“3.4: Repository and architecture evidence reviewed in the M7 audit workstream; no implementation changes were made during these audit activities.
- [~] Task 3.5: Final architecture documentation reconciliation â€” owner authorized on 2026-11-13; documentation artifacts prepared for owner review.

#### Task 3.5 â€” Confirmed architecture decisions and audit evidence

**Application architecture**
- M7 is an internal module in the existing modular monolith.
- Existing deployment remains three Docker containers: frontend, backend and PostgreSQL.
- No M7 microservice, separate M7 database or fourth Docker container is planned.

**Master Unified Linguistic Database â€” owner decision, 2026-11-13**
- Owner selected **Option A**: the Master Unified Linguistic Database is a separate development workstream during development, but will ultimately be integrated into MIZAN.
- It is not intended to remain a separate application.
- Integration is to use stable data-access/repository contracts and controlled adapters.
- Do not prematurely bind M7 to an unfinished unified database schema.
- DA03 remains a proposal/architecture specification, not proof of a completed unified database implementation.

**M6/M7/M9 boundaries**
- Dependency direction: `M6 Lexicon â†’ M7 Inflection Engine â†’ M9 Analyzer/Generator`.
- M6 owns lexical entries and stored stems; M7 owns inflectional realization.
- M7 uses an internal Python interface/adapter, not HTTP, to consume M6.
- Preserve the complete `EngineStemResult`.
- M6 must never depend on M7.
- M7 must not duplicate lexical data or directly query M6 storage internals.
- Preserve M9 feature schemas and API compatibility.

**Registry reconciliation â€” deferred**
- In-memory engine and adapter/model registries exist alongside SQLAlchemy registry-related models.
- The `/engines` API uses the in-memory engine registry.
- Earlier inspection found entries still marked `planned` for some implemented module capabilities, including M5/M6.
- Do not alter registry statuses in Task 3.5. Reconciliation requires a separate evidence-based task and an explicit source-of-truth decision.

**Docker/Alembic environment verification [verified 2026-11-13]**
- The host PowerShell `python` command resolved to MSYS2 Python 3.14.3. `alembic` was not installed in that host interpreter.
- The project uses Docker for the backend environment; therefore the host interpreter result does not establish the container's dependency state.
- Inside Docker, `docker compose exec mizan-backend alembic heads` returned `8c5424d5fdbb (head)`.
- Inside Docker, `docker compose exec mizan-backend alembic current` returned `8c5424d5fdbb (head)`.
- This confirms the database's current Alembic revision matched the sole reported migration head at the time of inspection.
- This does not establish that the proposed Master Unified Linguistic Database schema has been implemented.

**Documentation reconciliation scope**
- Authorized files: `docs/architecture.md` and `docs/progress.md`.
- Explicit exclusions: Python/frontend implementation, database schema, Alembic migrations, Docker configuration, registry status changes and DA03 edits.
- No commit or push is authorized by Task 3.5.
- Task 3.5 must not automatically authorize M7 implementation.

### Deferred work after the architecture audit

- Final owner approval of the consolidated M7 Task 2 specification baseline.
- Any remaining M7 architecture decisions identified during final review.
- M7 implementation planning and subsequent one-task-at-a-time authorization.
- Engine and adapter/model registry reconciliation.
- Master Unified Linguistic Database implementation and controlled integration.
- M6 lexical persistence integration.
- M7 persistence decisions and implementation, once the database architecture is approved.
- M7/M9 integration.
- Outstanding linguistic/source/teacher verification across M3â€“M6 and the M2 Quranic sign-grouping review.

## Verification and status conventions

- `[x]` means the recorded task deliverable is complete according to its stated evidence; it does not automatically mean linguistic or teacher verification is complete.
- `[~]` means partially complete, implemented with limitations, or awaiting a specified review/verification step. The adjacent text must explain which.
- `[ ]` means not complete or still pending.
- A test count is historical evidence tied to the date/environment stated; do not present it as a newly executed test.
- A current Alembic revision matching the head establishes migration-history alignment at the time checked, not completeness of the proposed unified database.
- A registry entry does not establish that an engine or adapter is implemented.
### M7 Implementation — Phase 4.1: Domain Foundation

**Status: Completed and test-verified — 2026-11-13**

- [x] Canonical inflectional feature vocabulary.
- [x] Verbal and nominal feature models.
- [x] Inflection request, context and policy contracts.
- [x] Domain-specific feature validation.
- [x] M6 stem handover contract preserving EngineStemResult.
- [x] M6 numeric person mapping to canonical M7 person values.
- [x] Arabic original, vocalized, unvocalized and comparison representation contracts.
- [x] Dedicated M7 schema tests.

**Changed implementation files**
- `backend/app/schemas/inflection.py`
- `backend/tests/test_inflection_schemas.py`

**Verification evidence**
- M7 schema tests: 10 passed.
- Full backend regression suite: 1,102 passed.
- One existing Starlette deprecation warning; no test failures.
- Tests executed inside Docker container `mizan-backend` on 2026-11-13.

**Limitations**
- Real M6-to-M7 engine execution is not yet verified.
- Verbal realization, nominal realization, morphophonology and clitic processing remain future implementation phases.
- No database migration or frontend implementation was introduced.

**Next authorized implementation phase**
- Phase 4.2 — Verbal Inflection Engine.
- The historical audit's deferred-work entries are superseded where this implementation record establishes subsequent approval or completion.


### M7 Implementation — Phase 4.2: Verbal Inflection Engine

**Status: Completed and regression-tested — 2026-11-13**

- [x] Task 1.1: Inflection Domain Foundation.
- [x] Task 1.2: Verbal Paradigm and Slot Model.
- [x] Task 1.3: Perfective Realization.
- [x] Task 1.4: Imperfective Realization.
- [x] Task 1.5: Imperative Realization.
- [x] Task 1.6: Verbal Voice and Grammatical Validation.
- [x] Task 1.7: Verbal Paradigm Regression and Acceptance.

**Verification evidence**
- Validation tests: 22 passed.
- Perfective, imperfective and imperative realization tests: 127 passed.
- Schema tests: 10 passed.
- Full backend regression: 1,272 passed, 1 existing deprecation warning.
- Executed inside Docker container `mizan-backend`.
- No test failures.

**Implementation files**
- `backend/app/inflection/verbal.py`
- `backend/app/inflection/validation.py`
- `backend/app/schemas/inflection.py`

**Test files**
- `backend/tests/test_perfective_realization.py`
- `backend/tests/test_imperfective_realization.py`
- `backend/tests/test_imperative_realization.py`
- `backend/tests/test_inflection_validation.py`
- `backend/tests/test_inflection_schemas.py`

**Scope limitations**
- Passive lexical eligibility is validated, but passive morphological realization is not implemented.
- Nominal realization remains future work.
- Full M6-to-M7 engine orchestration and M7-to-M9 integration remain future work.
- Weak-final and geminate realization limitations remain documented.
- No database migration or frontend implementation was introduced.

**Next phase:** Nominal Inflection Engine planning and implementation authorization.
