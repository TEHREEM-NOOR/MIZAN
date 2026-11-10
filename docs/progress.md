# Progress log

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

Branch: feature/m2-arabic-text-processing (merged to main, tag v0.2.0). Details: docs/m2-text-processing.md

- [x] Task 1: Unicode and Arabic character inspection
- [x] Task 2: Orthographic classification
- [x] Task 3: Tokenization
- [x] Task 4: Explicit normalization policies
- [x] Task 5: Schemas and ArabicTextProcessor pipeline
- [x] Task 6: API (POST /text/process, GET /text/policies)
- [x] Task 7: Frontend service and hook
- [x] Task 8: Lab page and navigation (route /labs/text-processing)
- [x] Task 9: Frontend tests
- [x] Task 10: Documentation and regression (187 backend tests, 37 frontend tests, lint and build clean)

## After Milestone 2

- [ ] Quranic sign grouping reviewed against an orthography reference
- [~] Phonetics and phonology (M3): implemented, source verification pending (see docs/m3-phonetics-phonology.md)
- [ ] Deployment guide (research current hosting options first)
- [ ] Root-and-pattern engine design

## Milestone 3: Phonetics and Phonology (branch feature/m3-phonetics-phonology)

Status: implemented, NOT verified against sources. Details: docs/m3-phonetics-phonology.md

- [x] Provenance and verification schema
- [x] Consonant feature types and definitions
- [x] Sound schemas (Consonant, Vowel, SoundSequence)
- [x] Provisional consonant inventory (28, unverified)
- [x] Provisional vowel inventory (6 plus 2 vowel-glide sequences, unverified)
- [x] Phonology API (sounds, features, compare)
- [x] Allophone records (no documented rules)
- [x] Contrast records (candidate examples, unverified)
- [x] Knowledge Base concepts (11, unverified)
- [x] Frontend lab at /modules/phonology
- [ ] Source verification of all records (blocks completion)
- [ ] Merge to main and tag

## Milestone 4: Phonotactics, Syllable and Stress (branch feature/m4-phonotactics-syllable-stress)

Baseline at branch start (main e9c423e): 471 backend tests, 105 frontend tests, build and lint clean.

- [x] M4-T01 Repository and M3 architecture audit (baseline: 471 backend, 105 frontend tests; build and lint clean)
- [ ] M4-T02 Linguistic research and specification
- [ ] M4-T03 Phonotactic knowledge model
- [ ] M4-T04 Syllable representation
- [ ] M4-T05 Syllabification engine
- [ ] M4-T06 Syllable weight and consonant clusters
- [ ] M4-T07 Stress engine
- [ ] M4-T08 Backend and frontend integration
- [x] M4-T09 Testing, documentation, release verification (implemented, all rules unverified; owner verification pending)


## Milestone 5: Root-and-Pattern Morphology (branch feature/m5-root-pattern-morphology)

Base: main 655b1c5 (v0.4.0-rc1). Baseline: 727 backend, 123 frontend tests; build and lint clean.
Scope: MSA only. Verbs first (Forms I-X). Sources: Soudi Ch. 5 and 8, Ryding 2005. All rules unverified until checked.

- [x] M5-T01 Repository and dependency audit (report delivered; awaiting review)
- [~] M5-T02 Linguistic research and specification (draft from Ch. 5 only; unverified; not yet in repo)
- [~] M5-T03 Data model and shared contracts (contracts and 26 tests Docker-verified; unreviewed; all linguistic content unverified)
- [~] M5-T04 Root representation and classification (classification rules and 31 tests Docker-verified; unreviewed; all rules unverified)
- [~] M5-T05 Pattern representation (12 measures, 37 templates, 42 tests Docker-verified; unreviewed; all templates unverified)
- [ ] M5-T06 Root-pattern combination engine
- [ ] M5-T07 Derived-form analysis and generation
- [ ] M5-T08 Backend and frontend integration
- [ ] M5-T09 Testing, documentation, release verification

Next authorized task: none (waiting for owner review of T01).

Task scheme revised by owner: five tasks. Legacy T01-T05 = M5-T1; legacy T06 = M5-T2; T07 = M5-T3; T08 = M5-T4; T09 = M5-T5.
Correction: the M5-T02 spec is in the repo (commit a3bcd78); the earlier "not yet in repo" line is stale.
- [x] M5-T1 Foundations: repeated_placement and template_consonant element kinds, explicit classification failure (RootClassificationError), Measure X imperative epenthesis. Tested (119 targeted tests). Linguistically unverified.
- [x] M5-T2 Combination engine (backend/app/root_pattern/combination.py). Sound roots only. Tested (21 tests). Unverified.
- [x] M5-T3 Generation and recognition (derivation.py, recognition.py). Vocalized single words only. Tested. Unverified.
- [~] M5-T4 API and frontend. Backend API tested (891 backend tests in the full suite). Frontend service, hook, page, CSS, tests and routing written; NOT yet compiled, linted or run.
- [x] M5-T5 Verification, regression, documentation, release readiness (merged to main in commit 02bc6ec; linguistic verification remains pending).
Owner decision 2026-11-09: "MSA" = Modern Standard Arabic, the only profile in M5; the source's "Standard Arabic" is treated as MSA by decision, not verified.

<!-- m5-inventory-consolidation -->
- [x] M5 inventory consolidation (Learn Arabic Online): 44 pattern records, 8 root classes, 32 rule records as separate reference data (backend/app/root_pattern/reference/). Merged in 45c52a6. Teacher verification pending. Spec: docs/specs/m5-inventory-consolidation.md.

## Milestone 6: Lexical/Stem-Based Morphology Lab (branch feature/m6-lexical-stem-morphology)

Scope: Modern Standard Arabic (MSA) only. Sources: Soudi et al. (2007) Ch. 6 (Cavalli-Sforza & Soudi) and Ch. 7 (Dichy & Farghaly). Spec and implementation reports: docs/specs/m6-lexical-stem-morphology.md.

Evidence labels used below:
- [verified 2026-11-10]: run in the project's Docker environment during M6-T05 and the output reviewed.
- [owner-reported]: manual confirmation by the project owner (no automated test).

Linguistic verification: all M6 content is source-checked against Soudi et al. (2007) at most. Teacher verification is PENDING for every task. "Source-supported" and "source-checked" are not equivalent to teacher-verified.

- [x] **M6-T01 Research, Requirements and Architecture.** Status: complete, approved by owner with supervisory corrections.
  - Deliverables: research report (10 questions), requirements (FR/LR/NFR), proposed data model, M5/M6/M7 boundaries, source register, unresolved linguistic questions.
  - Files: docs/specs/m6-lexical-stem-morphology.md (sections 1-9).
  - Test evidence: not applicable (documentation only).
  - Limitations: proposal schemas and module layout in sections 3-4 differ from the implementation; see section 17 of the spec.
  - Linguistic verification: source-checked; teacher verification pending.
- [x] **M6-T02 Lexical Database and Data Model.** Status: complete.
  - Deliverables: LexicalEntry, StoredStem (stored_stem / attested_variant / computed_variant), CompoundInfo, WordSpecifiers, LexicalRelation, WFGRuleRecord, StemPackage; 16 reference entries and 5 WFG rules.
  - Files: backend/app/schemas/lexicon.py, backend/app/lexicon/reference/data.py, backend/tests/test_lexicon_schemas.py.
  - Test evidence: 29 schema tests per the T02 record; part of the 52 lexicon-named tests that passed [verified 2026-11-10].
  - Limitations: 16-entry seed dataset only; no database persistence (in-memory repository).
  - Linguistic verification: source-checked; teacher verification pending.
- [x] **M6-T03 Stem-Based Morphology Engine.** Status: complete.
  - Deliverables: LexicalRepository, hollow-verb stem selection (4 classes, syncretism, Rule of Referral), Form I imperfective stem from a stored vowel, WFG evaluator (5 rules), StemEngine, engine schemas.
  - Files: backend/app/lexicon/ (engine.py, selection.py, hollow.py, apophony.py, wfg.py, lookup.py, errors.py), backend/app/schemas/lexicon_engine.py, backend/tests/test_lexicon_engine.py.
  - Test evidence: 23 engine tests per the T03 record; `pytest -k lexicon` = 52 passed (29 schema + 23 engine) [verified 2026-11-10].
  - Limitations: sound and hollow Form I scope only; no full paradigm generation; no doubly weak, geminate or hamzated handling beyond stored stems.
  - Linguistic verification: source-checked; teacher verification pending.
- [x] **M6-T04 Backend API and Frontend Lab.** Status: complete.
  - Deliverables: 4 endpoints under /api/v1/lexicon (entries, entries/{entry_id}, stems/resolve, wfg/rules); Lexicon Lab (entry listing, entry detail, stem resolver, WFG rules panel, provenance view, Arabic text component); module registered as `lexicon` ("in-development").
  - Files: backend/app/api/v1/lexicon.py, backend/app/api/v1/router.py, frontend/src/features/lexicon/*, frontend/src/services/lexicon.ts, frontend/src/hooks/useLexicon.ts, frontend/src/features/ModulePage.tsx, frontend/src/app/modules.ts.
  - Test evidence: API check via TestClient inside the backend container (list 200/16 entries; get 200; unknown 404; bad POS 422; resolve 200; unknown entry 400; extra field 422; bad role 422; empty body 422; WFG 200/5 rules; 4 routes registered) [verified 2026-11-10]. Frontend: 24 test files, 156 tests passed [verified 2026-11-10]. Lab behaviour confirmed manually [owner-reported].
  - Limitations: see section 14 of the spec (all resolve errors return 400; no browser automation tests).
  - Linguistic verification: not applicable to the UI; it displays source-checked data.
- [x] **M6-T05 Final Verification, Documentation Finalization and Release Readiness.** Status: complete.
  - Deliverables: progress tracker reconciliation; spec sections 12-17 (API contracts, frontend lab, verification record, limitations, M5/M6/M7/M9 boundaries, M7 handover, corrections).
  - Files: docs/progress.md, docs/specs/m6-lexical-stem-morphology.md.
  - Test evidence [verified 2026-11-10]: backend 1,092 passed, 1 warning (starlette/anyio deprecation), 30.64 s; frontend 24 files / 156 tests passed; `tsc -b` exit 0; `npm run lint` exit 0; `npm run build` succeeded (exit 0).
  - Linguistic verification: teacher verification pending.

M6 status: complete. All release-readiness checks passed on 2026-11-10 (backend regression, frontend tests, TypeScript, lint, production build). Teacher verification debt remains open. No code was changed in M6-T05; only the two documentation files were modified and nothing was committed.

Next authorized task: none (waiting for owner approval to begin M7). M7 is not started.
