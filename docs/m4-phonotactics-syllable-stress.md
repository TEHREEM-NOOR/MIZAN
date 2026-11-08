# M4: Phonotactics, Syllable and Stress Lab (MSA only)

Status: IMPLEMENTED, NOT SOURCE-VERIFIED. Every rule and every example is `unverified`.
Branch: feature/m4-phonotactics-syllable-stress. Application module 3, route /modules/syllable.

## Scope and source
- Modern Standard Arabic only. No dialect, Classical or Quranic rules, no variety profiles.
- Sole rule source: Karin C. Ryding (2005), A Reference Grammar of Modern Standard Arabic, Cambridge University Press, Chapter 2 "Phonology and Script". Syllable structure p. 35, stress begins p. 36 (owner-supplied). Other pages pending.
- The pasted source text is OCR-damaged. Rule wording stored in the code is OCR-derived and flagged for owner verification.
- M3 is unchanged. M4 reads M3 sounds by stable sound_id.

## Pipeline
input reader (Arabic / IPA / sound ids) -> phonotactics (T03) -> syllabification (T05, builds T04 structures) -> weight (T06) -> clusters (T06) -> stress (T07). A failure at any stage returns a result with `failed_stage` (input, phonotactics, syllabification) and issues. Stress is never assigned from incomplete results.

## Rules
| Group | IDs | Notes |
|---|---|---|
| Phonotactics | PT-01..PT-05 | PT-05 (helping vowel) recorded, not implemented. PT-04 is a warning ("usually prohibited") |
| Syllabification | SY-01..SY-06 | SY-05 and SY-06 are INFERENCES (consonant-run division, geminate split) |
| Weight | WT-01..WT-03 | light = CV; heavy = CVV, CVC; superheavy = CVVC, CVCC (pause form). No mora counts |
| Stress | ST-01..ST-06 | ST-05 is scope metadata only. ST-06 is an INFERENCE and can be disabled |

## Stress rules
ST-01 final syllable never stressed (two syllables: first). ST-02 strong penult (CVC/CVV) stressed. ST-03 weak penult: antepenult. ST-04 pause form: final CVVC/CVCC stressed. ST-06 (inference, switchable): a non-final superheavy penult is treated as strong; every result that depends on it carries a warning, a step, `decided_by_inference` and `inference_rules_used`.
No rule available (limit of coverage, not a claim of no stress): monosyllables, except pause-form CVVC/CVCC via ST-04; and a non-final superheavy penult when ST-06 is disabled.

## Not implemented (stated in every result)
Pause-form nisba (-iyy) stress; taa marbuuTa pause conversion; automatic helping vowels, elision, tanwin, hamzat al-wasl. The Arabic reader rejects such input explicitly and never infers vowels.

## API (prefix /api/v1/syllable)
- POST /analyze: body {input_kind: arabic|ipa|sound_ids, text | sound_ids, form: full|pause, use_inference}. Domain failures return 200 with success=false and failed_stage; malformed requests return 422 in the standard error shape.
- GET /rules: all rules with evidence type, locator, wording, inference reasoning, limitations, plus the pattern registry.

## Code map
backend/app/schemas: phonotactics, syllable, syllabification, weight_clusters, stress, syllable_api.
backend/app/syllable: phonotactics, representation, input_reader, syllabifier, weight, clusters, stress, analysis.
backend/app/api/v1/syllable.py. Frontend: services/syllable.ts, hooks/useSyllable.ts, features/syllable/.
Edits to existing files: api/v1/router.py and features/ModulePage.tsx (one registration each).

## Known limitations and deferred work
- All verification is `unverified` until the owner checks each passage in the book.
- Page numbers beyond 35/36, Arabic forms of Ryding's examples, and the maktabatun example are pending. No Ryding example is asserted as confirmed; tests use constructed shapes.
- Geminates are detected only as a repeated sound id (M3 has no geminate field).
- No consonant-pair restrictions exist: Ryding gives none.
- Words of four or more syllables are handled only by the stated antepenult rule.
- modules.ts status for module 3 stays `planned` because the guard tests block `available`; flip deliberately after verification.
