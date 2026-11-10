# M5: Consolidated MSA Verbal Pattern and Morphophonological Inventory

Status: delivered for owner review. Not committed. Every record has teacher verification PENDING and engine status NOT IMPLEMENTED.
Code: backend/app/schemas/root_pattern_reference.py and backend/app/root_pattern/reference/ (data in reference/data/*.json).
Nothing in the generation, recognition, classification or API code was changed. The T05 catalogue (measures.py) is untouched.

## 1. Purpose and scope
One structured, versioned reference inventory of the Arabic verbal patterns in the designated source, kept SEPARATE from engine logic: 44 pattern records, 8 root classes and a morphophonological rule dataset. Data and small data-checking tools only. No engine integration (deferred, section 12).

## 2. Source and provenance policy
- Designated source: Learn Arabic Online, Arabic Verb Paradigms, https://www.learnarabiconline.com/verbal-paradigms/ (section headings: "3-Lettered with no Extra", "3-Lettered with General Extra", "3-Lettered with Resembling Extra", "4-Lettered with no Extra", "4-Lettered with Extra", "Paradigm Specific Rules"). The tables are NOT on /arabic-morphology-introduction/, which only links to them.
- Pattern strings come from the owner-supplied extraction reference (MIZAN_M5_Verbal_Pattern_Inventory_Reference.md). It is not a byte-for-byte HTML archive. The live page could not be loaded during this work (bot-check page), so the rendered page has NOT been re-checked here. A visual check against the page is still owed.
- Verification against Learn Arabic Online is not teacher verification. Owner approval of MSA scope is not engine implementation.
- The existing Provenance model (evidence_status plus a single verification flag) is shared with M3 and M4 and was not changed.

## 3. Status model (five independent dimensions)
Each record carries ReferenceStatus: source, owner_scope, teacher, transcription, engine. None implies another.
- source: verified_against_LAO (owner decision). EXTENSION: owner_summary_unchecked, used only where the Learn Arabic Online text itself was not available (root classes, doubled-verb rule summaries). Pattern records may not use it.
- owner_scope: approved (owner decision for the 44 patterns and 8 root classes). EXTENSION: not_assessed for rule records the owner has not explicitly approved.
- teacher: pending (only value allowed).
- transcription: certain or uncertain. "certain" means no malformed or inconsistent string was called out in the extraction; it does not replace a visual check. "uncertain" requires written notes.
- engine: not_implemented (only value allowed).
The two extension values are schema additions beyond the owner's wording. Please confirm or reject them.

## 4. Inventory structure
Files in backend/app/root_pattern/reference/data/: patterns.json, root_classes.json, rules.json (UTF-8, ASCII escapes, schema_version 1, dataset_version 1.0.0).

Pattern record: pattern_id, group, arity, source_order, english_name, arabic_name (only where the source summary names it), engine_measure_id (link to the T05 catalogue, read-only), form_i_class, radical_letter_map, forms, absent_forms, templates, unavailable_templates, structure, rule_ids, links, source_ref, status, transcription_notes, notes, unresolved.

Decision 1 (original and normalized forms): every written form is a FormValue with source_form (exact source string, never overwritten), normalized_form and normalization_diff. The diff holds the policy id (MZN-NORM-1), chained steps, character-level edits and "unresolved" anomalies. A source cell is also kept whole (source_cell) with its qualifiers.
- Policy MZN-NORM-1 is mechanical and makes no linguistic judgement: it only removes an immediately repeated identical combining mark (rule N1).
- Anything else suspicious is reported in unresolved and NOT changed (for example two different short vowels on one letter).

Decision 2 (repeated placement vs gemination): a template element is exactly one of radical, pattern_consonant, vowel, wasl, person_prefix, citation_ending.
- radical carries radical_index, repeated_placement (the slot is placed again) and geminate (the slot is doubled). The two flags are mutually exclusive.
- pattern_consonant is a consonant of the pattern, not of the root. It may be geminate (Form XIII).
- First occurrences of radical slots must be C1..Cn in order; a repeat must be marked.
- Resembling patterns have root arity 3. Repeated placement occurs in R-01, R-02, R-18 (C3 again) and, outside that group, Form XII (C2 again). The quadriliteral twins Q-I, Q-II, Q-III have arity 4 with a real C4.
- wasl, person_prefix and citation_ending mark citation-form material (initial connective alif, imperfect person prefix, final ending mark). They are slots for M7; stripping them gives the stem comparable with the engine.

Stem names follow the engine (perfective_active, perfective_passive, imperfective_active, imperfective_passive, imperative). Source column labels are kept (command, perfect, imperfect, active_participle, passive_participle, gerunds). The source label "Gerunds" is kept as the field name; it is documented as MIZAN's verbal-noun column.
Templates are derived only for perfective_active, imperfective_active and imperative (the stems the source gives). Passive stems are "not_given_by_source". A blank source cell is recorded as blank_in_source. Nothing is inferred.

## 5. Pattern groups
| Group | Count | IDs | Root arity |
|---|---|---|---|
| basic_triliteral (Form I classes) | 6 | I-1 .. I-6 | 3 |
| general_additional_triliteral (Forms II-XV) | 14 | F-II .. F-XV | 3 |
| resembling_triliteral | 20 | R-01 .. R-20 | 3 |
| basic_quadriliteral | 1 | Q-I | 4 |
| additional_quadriliteral | 3 | Q-II .. Q-IV | 4 |
The six Form I records are six vowel classes of one form, not six derived forms. Resembling patterns are a separate family and are never counted as Forms II-XV. R-01/Q-I, R-02/Q-II and R-18/Q-III are linked but stay separate records (different section, heading and arity).

## 6. Root classes (root_classes.json)
Eight classes: sound, hamzated, assimilated, hollow, deficient, doubled, dispersed weak (lafeef mafruq), contiguous weak (lafeef maqrun). Classes are never exclusive. Each records its structural condition, the radical positions and the engine properties it maps to. The engine calls "deficient" defective and "doubled" geminate; the dataset keeps the source terms and records the mapping. The engine has no lafeef class: it is derived from two properties by inventory_classes_for() in reference/classes.py. Underlying root radicals are stored separately from surface words; the roots of the example words are MIZAN analysis, not source statements.

## 7. Rule dataset (rules.json)
32 rule records in seven declared families, each with an extraction status.
- 24 paradigm-specific records extracted from the extraction reference (section 8 prose): Form I class remarks (3), IV (3), II (2), III (2), V (3), VI (2), VII (1), VIII (6), X (1), IX/XI (1).
- 8 doubled/gemination records (seven numbered rules plus the jussive/imperative alternatives placeholder). Only the owner's one-line summaries exist; preconditions, operations, exceptions and examples are NOT extracted and not invented.
- Families hamza, assimilated, hollow, deficient and lafeef have extraction_status pending_source_extraction: their tutorial text was not supplied. No rules are invented for them.
Rule fields: rule_id, names, family, kind, description, preconditions, affected positions, underlying and resulting form, required environment, affected patterns and stem categories, related root classes, operations (controlled vocabulary), exceptions, ordering, examples, scope (M5/M6/M7/derived_nouns_reference), source_ref, status, unresolved.
Ordering: an operation sequence is numbered only where the source text states it (MR-II-02, MR-VIII-01; MR-DBL-02 states it in words). Otherwise ordering.basis is not_stated. No universal rule order is assumed.

## 8. Supported and unsupported information
Supported: source strings, normalized forms with diffs, perfective_active / imperfective_active / imperative templates, source participle and gerund strings, cross-links, root class structure, rule summaries from the extraction.
Not supported / not recorded: passive stems and passive participles for patterns where the source is blank; any rule text not supplied; any rule order the source does not state; generated surface forms (no claim is made that any generated form is correct).

## 9. M5 / M6 / M7 boundaries
M5: classification, pattern inventory, stem templates, stem-level alternations. M6: lexical vowel selection, lexical exceptions, stored stems (for example Form I class tendencies, Form VII initial-radical restriction). M7: person/number/gender, mood, jussive and imperative alternatives, clitics (for example ta deletion in imperfect prefixes, feminine plural simplification). Derived nouns: verbal-noun rules are tagged derived_nouns_reference and are not M5 generation rules.

## 10. Known source transcription issues (15 records are transcription=uncertain)
- Malformed strings preserved as source_form: Form IV perfect and Form II perfect (doubled fatha), Form IX command and Form XI command (doubled sukun plus a fatha and kasra both on the final lam), Form IX active participle (doubled shadda), QIV command (fatha and kasra both on one lam). The doubled marks are normalized; the fatha/kasra conflicts are NOT resolved. Templates are withheld for the three conflicting commands.
- R-13, R-14, R-19, R-20: final-alif-maqsura endings flagged for visual check. R-14 imperfect (no sukun on final ya) has two readings; its template is withheld.
- Form I (I-1..I-6): merged cells and intransitive/transitive sub-columns are flattened in the extraction; column alignment is unverified.
- R-01/Q-I, R-02/Q-II, R-18/Q-III: cross-section duplicates, preserved and linked, not resolved.
- Q-I: the source row shows a concrete example verb, not the abstract pattern. Its radical_letter_map records the example's letters.
- Rules MR-III-02, MR-V-03, MR-VI-01, MR-VI-02, MR-VIII-02/03/05/06 are flagged uncertain; their examples are quoted as the extraction gives them. MR-III-02 says "passive imperfect" but cites a perfect-shaped example.

## 11. Known implementation limitations
- The rendered source page has not been re-checked (see section 2).
- Imperfective templates include the person prefix and perfective/imperative templates include citation endings as marked M7 slots; stripping them is needed to compare with the engine.
- The engine catalogue (T05) is not updated. It still marks Forms XI-XV as archaic_poetic / not_established, which conflicts with the owner's approved scope.

## 12. Deferred engine changes (not done here)
1. Allow geminate on the engine's template_consonant element and render the shadda in combination._render (needed for the geminated waw of Form XIII; the engine schema cannot express it today).
2. Extend SurfaceOperation beyond initial_epenthesis, or consume the rule dataset.
3. Load LAO templates for IV imperfective, VI-X, XI-XV and QIII-QIV into the catalogue; reconcile the owner-scope conflict above and the T02 Q2 question for Form IV imperfect stems (the source says the pattern hamza drops in most conjugated positions).
4. Decide whether the engine consumes this dataset directly or through an adapter.

## 13. Findings on the investigated issues
1. Repeated radical placement: already supported by the T1 template schema (repeated_placement); no engine change needed to represent Form XII.
2. Repeated placement vs gemination: distinct in both schemas.
3/4. Existing inventory incomplete (missing templates for XI-XV, QIII-QIV, IV and others): the LAO templates now exist in the reference dataset; the catalogue is unchanged.
5. The engine SurfaceOperation can only express initial_epenthesis: rules are held in a separate dataset.
6. Imperative assumption: not reproduced in the supplied code; generate_measure reports TEMPLATE_NOT_ENCODED instead.
7. Provenance: separate five-dimension model added; Provenance unchanged.
8. Failed classification: the supplied code returns success False and apply_classification raises; not reproduced. New tests cover it.

## 14. Tests
New files in backend/tests/: test_root_pattern_reference_schema.py, _patterns.py, _rules.py, _classes.py. Existing tests were not edited. Run: docker compose exec mizan-backend pytest -q tests/test_root_pattern_reference_schema.py tests/test_root_pattern_reference_patterns.py tests/test_root_pattern_reference_rules.py tests/test_root_pattern_reference_classes.py
Then the full backend suite. The source-cell digest test (SOURCE_DIGEST) must be updated only after a deliberate, reviewed change to source text.