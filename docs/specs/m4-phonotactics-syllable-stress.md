# M4 Specification: MSA Phonotactics, Syllabification and Stress

Status: REVISED DRAFT (owner decisions applied). All rules UNVERIFIED. Nothing is source_checked.
Branch: feature/m4-phonotactics-syllable-stress
Scope: Modern Standard Arabic ONLY.

## 1. Owner decisions (binding)

1. Sole linguistic source: Karin C. Ryding (2005), A Reference Grammar of Modern Standard Arabic, Cambridge University Press, Chapter 2: Phonology and Script. (Owner-supplied details; owner to verify against the title page. No other bibliographic data recorded.)
2. Not used as M4 rule sources: Watson, Fischer, Jones. No additional sources without owner approval.
3. evidence_status may be source_supported when a passage is identified. Every rule starts verification=unverified. source_checked only after the owner confirms the passage in the book. A citation alone is not verification.
4. MSA only: no other dialects, no Classical Arabic, no Quranic rules. No variety profiles. No dialect mora models.
5. Weight classes: light, heavy, superheavy, each with a structural explanation and source evidence.
6. Input: M3 sound-id sequences; IPA sequences following M3 conventions; a narrow reader for fully vocalized Arabic. Unsupported or ambiguous input is rejected explicitly. Missing vowels or pronunciations are never inferred. Arabic Unicode, diacritics and RTL are preserved.
7. Examples and tests: only examples explicitly given in Chapter 2 and not OCR-damaged. Nothing invented.
8. M3 sound inventory and architecture are preserved unchanged.

## 2. Source and locators

| Item | Value |
|---|---|
| Source | Ryding 2005, Chapter 2 "Phonology and Script" |
| Syllable structure | Section 6, p. 35 (owner-supplied) |
| Word stress | Section 7, p. 36 (owner-supplied) |
| Other sections | Locators by section number; PAGE PENDING until checked in the book |
| Quality | Pasted text is OCR-damaged: charts garbled, Arabic script lost, boldface lost |
| Secondary citation | Ryding cites McCarthy and Prince (1990) in a footnote. Not supplied, not used |

## 3. Audit summary (from M4-T01)

- Baseline: 471 backend tests, 105 frontend tests, build and lint clean (main e9c423e, tag v0.3.0-rc1).
- M3 data is plain Python tuples indexed by sound_id; M4 imports get_sound_by_id directly.
- M3 holds no gemination, sonority, syllable or stress data. Provenance schema (evidence_status, verification, SourceRef with locator) is reused unchanged.
- Glides: msa-c-w, msa-c-y. Vowels: msa-v-a_short, i_short, u_short, a_long, i_long, u_long. Hamza: msa-c-hamza. Sequences msa-seq-aj and msa-seq-aw exist.
- Module already registered as id "syllable", number 3, accent --lapis.

## 4. Required distinctions

| Distinction | Decision |
|---|---|
| Phoneme vs realization | Phoneme ids only. No allophones |
| Phonological vs phonetic | Phonological only. Repairs are reported, never silently applied |
| Short vs long vowel | From M3 VowelFeatures.length |
| Vowel+glide vs diphthong | Follows M3: vowel plus consonant glide (Ryding 4.4 lists aw, ay, iy, uw) |
| Weight vs stress | Separate modules; stress consumes weight classes |
| Full vs pause form | Explicit parameter, supported where Chapter 2 supports it |
| Source rule vs inference | Every inference is marked generalization, never source_supported |

## 5. Phonotactic rules

| ID | Rule | Section | Evidence |
|---|---|---|---|
| PT-01 | No word or syllable begins with a vowel; apparent vowel-initial words begin with hamza | 6 | source_supported |
| PT-02 | No word or syllable begins with a consonant cluster | 6 | source_supported |
| PT-03 | No consonant clusters within a syllable, except word-final in pause form | 6 | source_supported |
| PT-04 | aw, ay, iy, uw occur; iw and uy are "usually prohibited" (emit a warning, not an error) | 4.4 | source_supported |
| PT-05 | Initial clusters get a helping vowel (hamzat al-wasl, borrowed words). Recorded only; automatic repair NOT implemented | 3.3.3, 3.3.3.5 | source_supported |

Not encoded: any prohibition on specific consonant pairs. Chapter 2 gives none, so none is invented.

## 6. Syllable structure

| ID | Rule | Section | Evidence |
|---|---|---|---|
| SY-01 | Onset: exactly one consonant, obligatory (a vowel-initial syllable is impossible) | 6 | source_supported |
| SY-02 | Nucleus: a short or long vowel | 6.1 | source_supported |
| SY-03 | Full form patterns: CV, CVV, CVC | 6.1 | source_supported |
| SY-04 | Pause form adds CVVC and CVCC, primarily word-final | 6.2 | source_supported |
| SY-05 | Consonant sequence division: last consonant before a vowel is the onset; earlier consonants are coda | derived from 6 | generalization (inference) |
| SY-06 | Geminate is split across coda and following onset | 3.5 | generalization (inference; Chapter 2 does not state syllabification of geminates) |

SY-05 and SY-06 need owner approval before being treated as anything stronger than inference.

## 7. Syllable weight

| ID | Rule | Section | Evidence |
|---|---|---|---|
| WT-01 | CV: "short"/"weak" = light | 6.1 | source_supported |
| WT-02 | CVV and CVC: "long"/"strong" = heavy | 6.1 | source_supported |
| WT-03 | CVVC and CVCC: "super-strong" = superheavy | 6.2 | source_supported |

The terms light, heavy and superheavy are MIZAN labels mapped to Ryding's weak, strong and super-strong. No mora counts are stored.

## 8. Stress

| ID | Rule | Section | Evidence |
|---|---|---|---|
| ST-01 | Full form: stress is never on the final syllable. A two-syllable word is stressed on its first syllable | 7.1.1 | source_supported |
| ST-02 | Stress the penult if strong (CVC or CVV) | 7.1.2 | source_supported |
| ST-03 | If the penult is weak (CV), stress the antepenult | 7.1.3 | source_supported |
| ST-04 | Pause form: a final super-strong syllable (CVCC, CVVC) takes stress; otherwise ST-01 to ST-03 | 7.2 | source_supported |
| ST-05 | Stress is counted from the word end. Scope stated by Ryding: MSA read aloud, Eastern norm | 7 | source_supported (scope note) |

### Documented gaps (engine returns "no rule available"; nothing invented)

1. Monosyllables: ST-01 cannot apply; Chapter 2 is silent.
2. Words of 4+ syllables where the antepenult is not reachable by the stated rules: Chapter 2 states stress falls on the second or third syllable from the end, and no further rule.
3. Pause-form nisba -iyy: Ryding says technically final stress, but spoken MSA treats it as long i. Optional, flagged, default off.
4. Taa marbuuTa pause conversion (for example madrasatun to madrasa) changes syllable count and stress (7.2.2.2). Requires an explicit form parameter and an input step not owned by M4; not automatic.
5. maktabatun: rule-derived stress is the antepenult. PROVISIONAL until the owner confirms the printed example.

## 9. Input handling

- Accepted: M3 sound-id sequences; IPA sequences per M3 conventions; fully vocalized Arabic through a narrow reader.
- Reader requirements: every consonant has an explicit vowel, sukuun or shadda; long vowels are identified by explicit letters only. Anything else (missing diacritics, ambiguous alif/waaw/yaa roles, tanwiin, taa marbuuTa, hamzat al-wasl) is rejected with an explicit reason code. Never inferred.
- Preserve Unicode exactly; never normalize or strip diacritics.

## 10. Out of scope

Other varieties, dialects, Classical and Quranic rules; moraic or foot models; secondary stress; syncope and vowel shortening; automatic repairs (helping vowels, elision, pause rewriting).

## 11. Examples

See docs/specs/m4-ryding-examples.md. Examples are candidates until the owner confirms each against the book.

## 12. Remaining owner actions

1. Verify bibliographic details on the title page (publisher city, edition if shown).
2. Confirm page numbers for each section used.
3. Confirm each example (Arabic form, boldface stress) against the printed book.
4. Approve or reject SY-05 and SY-06 as inferences.
