# M5-T02: Linguistic Research and Specification (DRAFT)

Branch: feature/m5-root-pattern-morphology. Status: draft, not reviewed. EVERYTHING here is unverified; nothing is source_checked.

## 0. Source policy
- Only source of rules: Al-Najem, "Inheritance-based Approach to Arabic Verbal Root-and-Pattern Morphology", Ch. 5 in Soudi, van den Bosch and Neumann (eds.), Arabic Computational Morphology, Springer, 2007, pp. 67-88. Page numbers come from OCR page markers; verify against the printed edition.
- Not evidence: the Binyanim HTML (Wiktionary and Quranic Corpus based, mixed varieties). The Developer Source of Truth .md is a secondary summary of Ryding with no printed pages; it is used for T04 root classes and as a cross-check only.
- Watson is excluded by the owner (dialect-focused; MSA only).
- Notation: chapter transliteration in ASCII: ' = ayn, ^A = hamza-alif, ~ = gemination, A = long a, H = h-dot. Arabic-script renderings are not given by the chapter and are not added.
- Variety: the chapter says only "Standard Arabic" (p. 69). Treating it as the MSA profile is an owner decision (Q1).
- Labels: S = stated by the chapter; I = my interpretation; E = engineering proposal.

## 1. What Chapter 5 directly states
Roots and measures
- S-01 (p. 68): verbs are formed from roots of three or four radicals.
- S-02 (p. 68): 15 triliteral and 4 quadriliteral measures.
- S-03 (p. 68): a measure is a consonant-vowel sequence that may include stem-derivational affixes.
- S-04 (pp. 68-69): each measure is normally associated with perfective (active, passive), imperfective (active, passive) and imperative stems; up to four stems per measure.
- S-05 (p. 68): intransitive or stative measures do not normally take passive inflection.
- S-06 (p. 69): not every measure applies to every root (example: *^Aaksar, Measure IV of ksr, is unacceptable in Standard Arabic).
- S-07 (p. 69): some roots undergo radical rejection, vowel rejection and radical transformation. No worked treatment is given.
- S-08 (p. 69): Measure I is the basic triliteral measure and QI the basic quadriliteral measure; the others are derived.

Table 5.1 (OCR-flattened; columns reconstructed; check against the page image)
| Measure | Act. perf. | Pass. perf. | Act. imperf./imper. | Pass. imperf. |
|---|---|---|---|---|
| I fa'al | C1aC2aC3 | C1uC2iC3 | C1C2iC3 | C1C2aC3 |
| II fa'~al | C1aC2~aC3 | C1uC2~iC3 | C1aC2~iC3 | C1aC2~aC3 |
| III faA'al | C1aAC2aC3 | C1uwC2iC3 | C1aAC2iC3 | C1aAC2aC3 |
| IV ^Afa'al | ^AaC1C2aC3 | ^AuC1C2iC3 | ^AaC1C2iC3 | ^AaC1C2aC3 |
| V tafa'~al | taC1aC2~aC3 | tuC1uC2~iC3 | taC1aC2~aC3 | taC1aC2~aC3 |
| QI fa'lal | C1aC2C3aC4 | C1uC2C3iC4 | C1aC2C3iC4 | C1aC2C3aC4 |
| QII tafa'lal | taC1aC2C3aC4 | tuC1uC2C3iC4 | taC1aC2C3aC4 | taC1aC2C3aC4 |
Flags: the V and QII passive-imperfective cells equal the active ones as OCR'd. Measures VI, IX, XI-XV and QIII, QIV are absent; VII, VIII and X appear only in passing (nkasar, ftaSal, staksir).

Measure I vowel variation (pp. 70-71, footnotes 3 and 4)
- S-09: perfective active final vowel varies by root (Hasun, 'alim). S-10: imperfective active vowel varies by root (ktub, ftaH). Interpretation I: these are lexical, root-selected vowels.

Generalizations (p. 70)
- S-11 to S-13: perfective = stem + suffix; imperfective = prefix + stem + suffix; imperative = stem + suffix.
- S-14: the imperative stem equals the imperfective active stem; the surface form takes an epenthetic prefix (p. 69, fn. 2).
- S-15: imperfective prefix consonants n, ^A, y, t; vowel a (active) and u (passive).
- S-16 (pp. 70, 77): with imperfective active stems of II, III, IV and QI the prefix vowel is u; the chapter states the condition as stems of exactly two heavy syllables.

Dependencies between measures (pp. 70-71, 77-82)
- S-17: derived triliteral stems are built from Measure I by changing the portion before the final C2VC3 syllable. S-18: the same for quadriliterals from QI (final C3VC4).
- S-19: the changes are gemination, vowel deletion and affix insertion (II geminates C2; VII prefixes n- with epenthetic ^Ai-; VIII infixes t after C1).
- S-20: the ta-prefixed measures (V, VI, QII) change the imperfective active final vowel from i to a.
- S-21: affixes named in the chapter's Affix node: t, n, st, ^A, w (the role of w is not explained).

Representation (pp. 75-83)
- S-22: multilinear (tier) view after McCarthy: root tier, CV-pattern tier, vocalism tier.
- S-23: DATR with default inheritance, multiple inheritance and default inference. Fig. 5.1 (hierarchy, p. 83) is NOT in the supplied text.
- S-24: stems are split into a left part and a right part (final CVC syllable); derived measures inherit the right part from Measure I.
- S-25: vocalism defaults: perfective active a; perfective passive u (non-default i); imperfective active a (non-default i); imperfective passive a.
- S-26 (p. 87): DATR was used for generation only, not recognition. The chapter supports generation, not analysis.
- S-27 (p. 86): lexical (root) nodes hold the radicals and select the measures each root occurs with.

Inflection and syncretism (pp. 69, 71-74, 83-86): paradigms and syncretisms are affixal inflection. Under the owner's decision this belongs to M7; recorded only as a boundary reference.

## 2. Coverage against M5 scope
- Covered: stem templates for I-V, QI, QII (Table 5.1, unverified); derivation from Measure I.
- Passing mention only: VII, VIII, X.
- Not covered: VI, IX, XI-XV, QIII, QIV; weak, hollow, defective, geminate and hamzated roots; nominal morphology; analysis.

## 3. Interpretations (not stated by the chapter)
- I-1: the counts 36 and 78 (p. 76) look consistent. Per voice and aspect the paradigm tables have 18 cells (3 persons x 3 numbers x 2 genders, first person not gendered). Imperfective active plus passive = 36. Perfective 18 + 18, imperfective 36, imperative 6 gives 78 per measure.
- I-2: it is unclear whether the gemination of C2 in Measure II belongs to the left or right stem part.
- I-3: S-16 depends on syllable weight (M4 has weight analysis, but M5 must not import M4 rules without a decision).

## 4. Open questions
- Q1 Is "Standard Arabic" in Ch. 5 acceptable as the MSA source? (owner decision)
- Q2 Check Table 5.1 against the PDF (V and QII passive imperfective; IV imperfective).
- Q3 Fig. 5.1 is missing: which measures inherit from which?
- Q4 Meaning of the affix w.
- Q5 How are Measure I vowel classes stored per root?
- Q6 Which supplied source covers weak-root behavior beyond classification?
- Q7 Which supplied source covers VI, IX and the imperfective, imperative and passive stems of II-X?
- Q8 Chapter 8 (Daya, Roth and Wintner) has not been supplied.

## 5. Verification status
Every item is unverified. Engineering tests cannot verify it. An item becomes source_checked only after the owner checks it against the printed pages.