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
