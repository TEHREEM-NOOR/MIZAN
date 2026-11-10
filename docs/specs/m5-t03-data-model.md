# M5-T03: Data Model and Shared Contracts (PROPOSAL)

Status: implemented in backend/app/schemas/root_pattern.py, engineering-verified by 26 Docker tests, NOT reviewed. All linguistic content is unverified.
Inputs: M5-T02 draft (Ch. 5 only) and the T01 audit. Watson is excluded by the owner (dialect-focused, MSA only), so no Al-Najem versus Watson comparison will be made; the model stays neutral.

## Contracts
- Root: ordered radicals (Arabic letters), 3 or 4, plus root_class. Basis: S-01; owner decision (radicals canonical, no biliterals).
- RootClass: unclassified, sound, assimilated, hollow, defective, geminate, hamzated, doubly_weak. Classification logic is in T04.
- MeasureId (format only), StemType (S-04), TemplateElement, StemTemplate, MeasureDefinition, RuleApplication, ValidationIssue, DerivedStem, StemResult (E = engineering proposals).
- Reuses StrictModel, Provenance and ProfileId. Names avoid M4 collisions (no Pattern, PatternDefinition, AnalysisResponse).

## Design choices
- Flat ordered templates, not tiers: Table 5.1 can be expressed without asserting Ch. 5's tier theory, and an adapter can add tiers or moras later.
- The Measure I final vowel is "lexical" (S-09, S-10).
- Vowels are abstract labels (a, i, u, aa, ii, uu). The mapping of the chapter's aA and uw to aa and uu is my interpretation.
- No hamza or weak-letter normalization in these types.

## M5 / M6 boundary
- M5 owns: measures, templates, root-pattern stem formation, root classes, the operation trace.
- M6 owns (not designed here): lexical entries, stored stems, stem operations.
- Shared and neutral: M2 text processing, Provenance, ProfileId, Arabic-letter validation, the existing CandidateAnalysis.
- Rules: M5 schemas import only arabic, base, profile and provenance (enforced by a test); M6 and M5 never import each other; schemas/morphology.py is not edited; Root stays M5-owned until M6 decides.

## Not decided here
Tier versus moraic representation; the left/right stem split; weak-root alternations; measures beyond Table 5.1; the API shape (T08).

## Risks
Table 5.1 is OCR-flattened, so templates built from it inherit its uncertainty. A flat template may be too weak if a prosodic model is chosen later.

## Open questions
1. Keep flat templates? 2. Keep Root M5-owned? 3. Accept the aA to aa and uw to uu mapping? 4. Allow XI-XV and QIII-QIV in the id format check?