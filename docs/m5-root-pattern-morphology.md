# M5: Root-and-Pattern Engine (MSA only)

Status: IMPLEMENTED, NOT SOURCE-VERIFIED. Every template, rule and output is unverified.

## What exists
- Root classification (10 rules), 19-measure catalogue (12 with 37 templates; 7 catalogue-only).
- Combination engine: sound roots only, explicit rejection of everything else.
- Generation for all encoded stem types; recognition of fully vocalized single words (round-trip verified by regeneration).
- API under /api/v1/root-pattern and a frontend page at /modules/roots.

## Limits (deliberate)
- Weak, hamzated, geminate and mixed roots are rejected, not transformed.
- Measures IV, V, VI-X, QII have incomplete cells; XI-XV and QIII-QIV are catalogue-only.
- Measure I needs a root-selected vowel; lexical-u imperative is rejected (initial vowel not encoded).
- Epenthesis uses alif plus kasra: an engineering assumption.
- Recognition: no inflection, clitics, unvocalized text or sukun.
- engine_enabled is False everywhere; use requires acknowledge_unverified.

## Open verification debt (owner)
1. Ryding page locators cited for XI-XV and QIII-QIV must be checked in the book.
2. Classification rules RC-01 to RC-06 are marked source_supported but rest on a secondary summary; consider downgrading until checked.
3. Table 5.1 (OCR-flattened) and Figure 5.1 (missing) remain unresolved.
4. Measure X imperative epenthesis is a generalization.
5. "Standard Arabic" = MSA is an owner decision, not a verified claim.
Software tests establish behavior, not linguistic truth.
<!-- m5-inventory-consolidation -->
## Consolidated pattern inventory (Learn Arabic Online)
Added after the engine work: a separate reference dataset of 44 pattern records (6 Form I classes, Forms II-XV, 20 resembling patterns, QI-QIV), 8 root classes and 32 morphophonological rule records. Reference data only: the engine, API and the 19-measure catalogue are unchanged and not wired to it.
- Every form keeps source_form, normalized_form and an explicit diff; repeated radical placement is separate from gemination; status has five independent dimensions (source, owner_scope, teacher, transcription, engine).
- All records: teacher pending, engine not_implemented. 15 pattern records are transcription uncertain.
- Details, limits and deferred engine changes: docs/specs/m5-inventory-consolidation.md.
