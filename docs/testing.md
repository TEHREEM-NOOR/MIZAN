# Testing

Backend (pytest, inside the container, against `mizan_test`):

```powershell
docker compose exec mizan-backend pytest -v
```

Frontend (Vitest, type check, lint):

```powershell
docker compose exec mizan-frontend npm run test
docker compose exec mizan-frontend npm run build
docker compose exec mizan-frontend npm run lint
```

Last full run (end of M2): 187 backend tests passed, 37 frontend tests passed, lint and build clean.

M2 test files (backend): test_unicode_inspector, test_orthography, test_tokenizer, test_normalization, test_text_processor, test_text_processing_api. Frontend: TextProcessingPage.test.tsx, useTextProcessing.test.ts.

Arabic test literals in M2 backend tests use `\u` escapes, so tests check real code points, not how a terminal displays them.

Manual end-to-end checks:

1. Open http://localhost:5180. The backend card shows healthy and the database ok.
2. The dashboard lists 2 profiles, 4 models and 6 engines, all planned.
3. `docker compose stop mizan-db`, then refresh: degraded, while profiles and models still load.
4. `docker compose stop mizan-backend`, then refresh: error messages with Retry.
5. Open http://localhost:5180/labs/text-processing. Click Sentence, then Process: 4 tokens, no warnings. Choose Quranic Arabic: only 3 policies. In MSA choose remove_diacritics: the result loses its vowel marks, with a warning, and the original stays visible. Clear the box and press Process: a validation error is shown.

Guard tests fail if anything is marked implemented or available. Update them deliberately when real functionality ships.
## M3 tests
Backend tests: test_provenance, test_phonology_*, test_sound_schema, test_consonant_inventory, test_vowel_*, test_allophone_*, test_contrast_*, test_knowledge_*. Run all tests inside Docker.

## M4 tests
Backend: test_phonotactics, test_syllable_representation, test_syllabification, test_weight_clusters, test_stress, test_stress_refinement, test_syllable_api. Frontend: services/syllable.test.ts, hooks/useSyllable.test.ts, features/syllable/SyllablePage.test.tsx.
Engine tests use constructed sound-id shapes. Linguistic validation tests with Ryding examples are NOT written yet: they need the owner to confirm each example first.
Reusable audit: powershell -ExecutionPolicy Bypass -File scripts\audit.ps1 -Milestone M4
