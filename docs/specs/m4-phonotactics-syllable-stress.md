# M4 Linguistic Specification: Phonotactics, Syllable and Stress

Status: DRAFT for owner review. All rules are UNVERIFIED. Nothing is marked source_checked.
Branch: feature/m4-phonotactics-syllable-stress

## 1. Sources

| Code | Source | Variety | Locator style | Status |
|---|---|---|---|---|
| RYD | A Reference Grammar of Modern Standard Arabic, chapter "Phonology and script" | MSA, read-aloud Eastern norm | section numbers | Author, year, publisher, chapter number: PENDING (title page). Pasted text is OCR-damaged |
| WAT | Janet C. E. Watson, The Phonology and Morphology of Arabic, Chapters 4 and 5 | Cairene, San'ani | section numbers | Year and publisher: PENDING |
| MP90 | McCarthy and Prince 1990 | MSA/Classical | n/a | Cited inside RYD only. NOT supplied. Not used as evidence |

Rules: cite by section number, never by OCR page number. Do not invent bibliographic data.

## 2. Variety strategy

- The sound inventory stays on profile `msa` (M3 is unchanged). Glide ids: msa-c-w, msa-c-y (ipa j).
- Every M4 rule carries `variety` (msa, cairene, sanani). MSA rules also carry `form` (full or pause).
- No rule is borrowed across varieties. If no rule exists for the requested variety, the engine returns "no rule available".
- Quranic/Tajwid is out of scope.

## 3. Required distinctions

| Distinction | Decision |
|---|---|
| Phoneme vs realization | M4 uses phoneme ids only. No allophones |
| Phonological vs phonetic syllabification | M4 is phonological. Repairs are reported, never silently inserted |
| Short vs long vowel | From VowelFeatures.length |
| Vowel+glide vs diphthong | Follows M3: vowel + consonant glide, glide in coda |
| Weight vs stress | Separate modules. Stress consumes weight classes |
| Generalization vs rule | Each rule has an evidence status |

## 4. Phonotactic rules

| ID | Rule | Variety | Source | Evidence |
|---|---|---|---|---|
| PT-01 | No word or syllable begins with a vowel; apparent vowel-initial words begin with hamza | msa | RYD 6 | source_supported |
| PT-02 | No word or syllable begins with a consonant cluster | msa | RYD 6 | source_supported |
| PT-03 | No consonant clusters within a syllable, except word-final in pause form | msa | RYD 6 | source_supported |
| PT-04 | Sequences aw, ay, iy, uw occur; iw and uy are "usually prohibited" (warning, not error) | msa | RYD 4.4 | source_supported |
| PT-05 | Initial clusters repaired by a helping vowel (hamzat al-wasl, loanwords). Recorded, NOT implemented | msa | RYD 3.3.3, 3.3.3.5 | source_supported |
| PT-06 | Three-consonant sequences trigger epenthesis (i in Cairene, a in San'ani) | cairene, sanani | WAT 4.4.1.1 | source_supported |
| PT-07 | Initial clusters from syncope, many violating the SSP | sanani | WAT 4.4.2.3 | source_supported. Dialect only |

Deliberately NOT encoded: prohibitions on specific consonant pairs. Neither source lists any.

## 5. Syllable structure

| ID | Rule | Variety | Source | Evidence |
|---|---|---|---|---|
| SY-01 | Onset is exactly one consonant, obligatory | all | RYD 6; WAT 4.2 | source_supported |
| SY-02 | Nucleus is a short or long vowel | all | RYD 6.1; WAT 4.2 | source_supported |
| SY-03 | Full form: CV, CVV, CVC | msa | RYD 6.1 | source_supported |
| SY-04 | Pause form adds CVVC and CVCC, mainly word-final | msa | RYD 6.2 | source_supported |
| SY-05 | CV, CVV, CVC; CVVC only word-final (few lexical exceptions); CVCC only utterance-final | cairene | WAT 4.2, 4.3 | source_supported |
| SY-06 | As Cairene, plus restricted CVCCC (final -ts) and optional word-internal CVVC | sanani | WAT 4.3, 4.4.1.3 | source_supported |
| SY-07 | Consonant sequences: last consonant before a vowel is the onset; earlier ones are coda | msa | INFERENCE from SY-01, PT-02, PT-03 | generalization |
| SY-08 | A geminate is split across coda and following onset | msa | INFERENCE. RYD 3.5 does not state syllabification | generalization |

## 6. Weight

| ID | Rule | Variety | Source |
|---|---|---|---|
| WT-01 | CV = light ("weak"); CVV, CVC = heavy ("strong"); CVVC, CVCC = superheavy ("super-strong") | msa | RYD 6.1, 6.2 |
| WT-02 | Moraic: short V 1 mora, long V 2, geminate 1, coda C 1 (Weight-by-Position). Max bimoraic | cairene, sanani | WAT 4.1, 4.2 |
| WT-03 | Word-final consonant is extrametrical, so word-final CVC counts as light for stress | cairene, sanani | WAT 4.2, 5.2.4 |

For msa only the weight class is stored. Mora counts are NOT asserted for MSA (RYD is silent).

## 7. Stress

### MSA (RYD 7)

| ID | Rule |
|---|---|
| ST-MSA-01 | Full form: never stress the final syllable. Two-syllable word: stress the first |
| ST-MSA-02 | Stress the penult if strong (CVC or CVV) |
| ST-MSA-03 | Otherwise stress the antepenult |
| ST-MSA-04 | Pause form: a final super-strong syllable (CVVC, CVCC) is stressed; otherwise 01-03 apply |
| ST-MSA-05 | Counted from the word end. Scope: MSA read aloud, Eastern norm. Egyptian and Sudanese differ |

### Documented gaps (never filled by invention)

1. Monosyllables: ST-MSA-01 cannot apply; RYD is silent. Engine returns "no rule available".
2. Words of 4+ syllables: RYD stops at the antepenult. WAT 5.1.2 footnote reports disagreement about Classical Arabic (second-hand).
3. Pause-form final CVV: not stressed in RYD; stressed in Cairene.
4. Pause-form nisba -iyy: RYD says technically final, but spoken MSA treats it as long i. Optional flagged rule only.
5. Taa marbuuta pause conversion (madrasatun to madrasa) changes syllable count. Needs an explicit `form` parameter and an input step M4 does not own.

### Cairene (WAT 5.1.1, 5.3)

1. Stress a final superheavy or CVV syllable.
2. Otherwise stress a penultimate heavy syllable.
3. Otherwise stress penult or antepenult, whichever is an even number of syllables from the nearest preceding heavy syllable or word start.
Documented exceptions: 3fs perfect + vowel-initial object suffix; CiCiCa/CuCuCa plurals (penult).

### San'ani (WAT 5.1.2, 5.4)

Specified only: rightmost non-final CVV/CVG; else final CVVC/CVCC; else rightmost non-final CVC up to antepenult; else leftmost CV; plus foot extrametricality, two-layer moraic grid, stress fluctuation.

### Divergence fixtures (MSA RYD vs Cairene WAT)

| Word type | MSA (RYD) | Cairene (WAT) |
|---|---|---|
| Four light syllables | antepenult | penult |
| Final CVV (pause) | not stressed | stressed |
| Final CVVC/CVCC | stressed only in pause form | stressed always |

Example to verify against the printed book: maktabatun should take stress on "ta" by RYD's rule. Boldface is lost in the OCR. If the book disagrees, record a source discrepancy.

## 8. Out of scope for M4

- Full grapheme-to-sound coverage. T05 accepts sound-id sequences plus a narrow vocalized-Arabic reader that rejects unsupported input.
- Automatic hamzat al-wasl elision, helping-vowel insertion, taa marbuuta/pause rewrites (recorded, flagged not implemented).
- Syncope, vowel shortening, closed-syllable shortening.
- Secondary stress and San'ani fluctuation (unless owner expands scope).

## 9. Open owner decisions (proposed defaults)

| # | Decision | Proposed default |
|---|---|---|
| D1 | Bibliographic details for RYD and WAT | Owner supplies from title pages |
| D2 | Verification status | All rules start unverified; flip to source_checked only after the owner checks the physical book |
| D3 | Variety implementation scope | Implement MSA (full and pause) and Cairene; specify but do not implement San'ani |
| D4 | Weight representation | Class only for MSA; class plus moras for Cairene/San'ani |
| D5 | Input scope | Sound-id/IPA sequences plus a narrow vocalized-Arabic reader |
| D6 | Test words | Only words the owner confirms against the book |
