# M5-T05: Measure Inventory (MSA, all content unverified)

Code: backend/app/root_pattern/measures.py and backend/app/schemas/root_pattern_inventory.py. Not wired into the API or the engine registry. Data only: no root-template combination (T06).
Sources: Al-Najem Ch. 5 Table 5.1 (OCR-flattened) and passing mentions; the owner-supplied Developer Source of Truth (secondary summary, no printed pages) for Forms I-X perfective active.

| Measure | Stem types encoded | Basis |
|---|---|---|
| I | perfective act/pass, imperfective act/pass, imperative | Ch. 5 Table 5.1; .md cross-check. Final vowels of act. stems = lexical |
| II, III | all five | Ch. 5 Table 5.1; .md |
| IV | perfective act/pass | Ch. 5 Table 5.1; imperfective cells NOT encoded (conflict, T02 Q2) |
| V | perfective act/pass, imperfective act, imperative | Ch. 5; imperfective passive NOT encoded (printed identical to active) |
| VI | perfective act | .md only |
| VII | perfective act | Ch. 5 pp. 71, 78 fn. 10; .md |
| VIII | perfective act | Ch. 5 pp. 81-82; .md |
| IX | perfective act | .md only |
| X | perfective act, imperfective act, imperative | .md; Ch. 5 p. 70 example staksir |
| QI | all five | Ch. 5 Table 5.1; .md |
| QII | perfective act/pass, imperfective act, imperative | Ch. 5; imperfective passive NOT encoded |

Not encoded: XI-XV (no supplied source), QIII and QIV (uncertain, rare). Each has a reason in UNSUPPORTED.
Rules followed: the imperative stem equals the imperfective active stem (S-14); VII-X are stored without the epenthetic initial vowel (stated by Ch. 5 for VII only; VIII-X by analogy, an interpretation); the chapter's aA and uw are encoded as aa and uu (interpretation); the .md abstract VIII template omits the vowel after t, but its regex and Ch. 5 include it.
Open questions: check Table 5.1 against the page image (IV, V, QII cells); a source for passive, imperfective and imperative stems of VI-IX; decide whether the epenthetic initial vowel belongs in templates or operations (T06).
Verification: every template is unverified until checked against the printed sources.