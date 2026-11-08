# M3: Phonetics and Phonology

Branch: feature/m3-phonetics-phonology (from main at b949cc6, tag v0.2.0).
Status: IMPLEMENTED, NOT SOURCE-VERIFIED. Every linguistic record is unverified.

## Scope
Inventories of MSA consonants and vowels, articulatory features, computed
sound comparison, allophone and contrast records, minimal Knowledge Base
concepts, an API and a lab page. Out of scope: syllables, stress,
phonotactics (M4), morphology, orthography-to-sound conversion, Quranic data.

## Design decisions
- Python data modules, no database migration. M1 and M2 code unchanged.
- Separate fields for graphemes, IPA phoneme (bare, no slashes, no Arabic
  script) and phonetic realizations.
- Separate consonant and vowel feature schemas.
- Every record carries provenance: evidence status and verification status.
  Records start unverified. source_supported needs a source;
  source_checked needs a source with a locator.
- Comparison is computed from features, never stored.
- The consonant count is derived by code, not hard-coded.
- Diphthongs are not vowel phonemes. /aj/ and /aw/ are SoundSequence
  records (vowel plus glide) for M4.
- Loan phonemes and Quranic data are excluded. Profiles allow later extension.
- pharyngealized is a documented modeling choice, not a universal analysis.
- /t/ is provisionally alveolar; sources vary.
- Search is exact whole-string matching on id, IPA and graphemes
  (realizations only on request).
- A feature difference is never labelled a phonemic contrast.
  claimed_phonemic_contrast requires verified_minimal_pair, which requires
  source-checked examples.

## API (all read-only, prefix /api/v1)
- GET /phonology/sounds, /phonology/sounds/{id}
- GET /phonology/features?kind=consonant|vowel
- GET /phonology/compare?ids=a&ids=b (2 to 4 sounds)
- GET /phonology/allophones
- GET /phonology/contrasts
- GET /knowledge/concepts, /knowledge/concepts/{id}

## Source verification debt (must be resolved before M3 is complete)
Consonant list and count; dental vs alveolar for /t d/ and emphatics;
realizations of jeem, qaf and dad; manner of the pharyngeal voiced sound;
velar vs uvular for kha and ghayn; emphasis as a feature; labiovelar /w/;
three-quality, two-length vowel analysis; vowel height and backness;
long-vowel graphemes; vowel-plus-glide analysis; the four dialectal
variants; the emphatic vowel-coloring topic; all five contrast example
pairs (words, glosses, IPA); the choice of contrasts; all feature
definitions; all Knowledge Base definitions and Arabic terms.

## Known limitations
No documented allophonic rules. No phonetic duration values. Lip rounding
is not modeled. Contrast example words are candidates. Allophone and
contrast data are read-only with no filter controls in the UI.

## Interfaces for M4
Stable ids (msa-c-t, msa-v-a_long), schema_version on every record,
explicit vowel length, SoundSequence for vowel plus glide. No syllable,
sonority or stress fields.

## Testing
Run inside Docker: docker compose exec mizan-backend pytest -q and
docker compose exec mizan-frontend npm test. Last verified counts are in
the completion report below and must be refreshed after each change.

## Completion report
Last verified: 442 backend tests, 96 frontend tests (before the knowledge
base and typo fix). Update these numbers after your latest run.
