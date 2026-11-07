# M2: Arabic Text Processing and Orthographic Foundation

Status: Tasks 1-7 complete and tested; Task 8 (lab page) written, pending verification;
Tasks 9-10 (frontend tests, final regression) pending.

## Principle
Text processing is not morphological analysis. M2 inspects, classifies, tokenizes and
(optionally) normalizes written Arabic. It identifies no roots, patterns, lemmas or clitics.
The original input is never modified; the default normalization policy is `none`.

## Architecture
`ArabicTextProcessor` (backend/app/text_processing/processor.py) runs:
validate -> inspect_characters -> classify_orthography -> tokenize -> apply_normalization.
Characters, orthography and tokens are computed from the ORIGINAL text, so offsets always
refer to what the user typed. Normalization is a separate output.

## Unicode inspection
Per code point: position, code point, Unicode name, category, combining class, coarse type,
flags. Marks are checked before letters because U+0670 is named "ARABIC LETTER SUPERSCRIPT
ALEF" but is a combining mark (Mn). The 8 core diacritics (U+064B..U+0652) are an explicit list.
Limitation: classification is per code point and says nothing about linguistic function.

## Orthographic classification
Explicit tables, never whole Unicode blocks. Categories: base letters, alif forms, hamza
forms, alif maksura, ta marbuta, tatweel, short vowels, sukun, shadda, tanwin, other Arabic
marks, Arabic punctuation, digits, Quranic annotation / pause / recitation / small-letter
signs. Source: Unicode Arabic block chart. The Quranic functional grouping is a MIZAN decision,
not an official Unicode category, and needs review against Quranic orthography references.

## Tokenization policy
- Whitespace separates tokens and is never a token.
- A run of letters, marks, tatweel and non-annotation Quranic marks is one word token;
  ZWJ/ZWNJ/LRM/RLM after a word character stay inside it.
- A digit run is one number token. Every punctuation character is its own token.
- Quranic annotation signs (U+06DE, U+06DD, U+06E9) are always their own tokens.
- A run with no letters is an `isolated_mark`. Mixed-script letters form `mixed_script_word`.
- Original text is exactly reconstructable from tokens and gaps.
No clitic, article or conjunction splitting.

## Normalization policies
| Policy | Operation | MSA | Quranic |
|---|---|---|---|
| none | no change (default) | yes | yes |
| unicode_nfc | canonical composition and mark reordering | yes | yes (warns if changed) |
| unicode_nfd | canonical decomposition | yes | yes (warns if changed) |
| remove_diacritics | removes U+064B..U+0652 only | yes (warns) | rejected |
| remove_tatweel | removes U+0640 | yes | rejected |
| normalize_alif | U+0623/0625/0622/0671 -> U+0627 | yes (warns) | rejected |
| normalize_hamza | U+0624/0626 -> U+0621 | yes (warns) | rejected |
Unicode normalization is not diacritic removal; alif normalization is not hamza normalization.
Not implemented: alif maksura -> ya, ta marbuta -> ha, removal of Quranic marks.
Result fields: original_text, normalized_text, policy, profile, changed, lengths, warnings.

## Profiles
`msa` and `quranic` use the same shared processing. Neither has profile-specific linguistic
resources. MSA text containing Quranic marks gets a warning. Quranic allows only none, NFC, NFD.

## API
POST /api/v1/text/process  body: {text, profile ("msa"|"quranic"), normalization_policy}
GET  /api/v1/text/policies  documented list of policies and profile suitability
Errors use the existing format: 422 {"error": {"code": "validation_error", ...}} for empty text,
no Arabic letter, control characters, text over 1000 characters, unknown profile or policy, or a
policy the profile rejects. Response: original_text, normalized_text, characters, orthography,
orthography_summary, tokens, normalization, warnings, metadata
(morphological_analysis_performed is always false).

## Frontend
Route /labs/text-processing. Policy dropdown comes from the API. Panels: summary, normalization
comparison, tokens, orthography, characters. Shows loading, errors and warnings.

## Tests
Backend: docker compose exec mizan-backend pytest -q   (187 passed at Task 6)
Frontend: docker compose exec mizan-frontend npm test

## Known limitations
- M1 validator treats U+0670 as an Arabic letter; a lone Quranic sign is rejected.
- Offsets are Unicode code points, not grapheme clusters.
- Quranic sign grouping awaits expert review.
- No morphology, root/pattern, lemma, POS, clitic, verse data, CAMeL Tools or LLM features.

## Progress log
- M2.1-M2.6 backend complete (187 backend tests passing).
- Task 7 frontend service and hook complete.
- Task 8 lab page written; verification pending.