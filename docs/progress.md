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

## Milestone 6: Lexical/Stem-Based Morphology Lab

Scope: Modern Standard Arabic (MSA). Sources: Soudi et al. (2007) Ch. 6 (Cavalli-Sforza & Soudi) and Ch. 7 (Dichy & Farghaly).
Research and architecture only for T01; no engine, DB migrations, or frontend implementation.

- [x] M6-T01 Linguistic research, requirements and architecture (specification delivered in docs/specs/m6-lexical-stem-morphology.md; reviewed and approved by owner with supervisory corrections).
- [x] M6-T02 Data model, schemas, and provenance foundation (schemas implemented in backend/app/schemas/lexicon.py; initial verified MSA reference dataset of 16 entries and 5 WFG rules in backend/app/lexicon/reference/data.py; 29 unit tests in backend/tests/test_lexicon_schemas.py; all supervisor corrections incorporated).
- [x] M6-T03 Stem-level morphophonology and Word-Formatives Grammar engine (implemented in backend/app/lexicon/ with lookup, hollow 4-class syncretism, Form I apophony, WFG rule evaluator, and StemEngine; 23 targeted engine tests in backend/tests/test_lexicon_engine.py; 52 M6 tests passing; full backend suite 1,092 tests passing inside Docker).
- [ ] M6-T04 Backend API, query service, and M7 export interface
- [ ] M6-T05 Frontend Lexical Lab, regression testing, and release verification

Next authorized task: none (waiting for owner and ChatGPT supervisory review of M6-T03).
