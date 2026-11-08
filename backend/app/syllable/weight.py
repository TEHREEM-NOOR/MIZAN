"""MSA syllable weight (M4-T06).

Weight is computed from syllable STRUCTURE (nucleus length and coda size),
never from spelling length. Classes follow Ryding (2005), Chapter 2,
Sections 6.1-6.2 ("weak", "strong", "super-strong"); light/heavy/superheavy
are MIZAN labels for those terms. No mora counts. All rules unverified.
"""

from app.phonology.queries import get_sound_by_id
from app.schemas.provenance import Provenance, SourceRef
from app.schemas.syllable import SyllabifiedWord, Syllable
from app.schemas.syllabification import SyllabificationResult
from app.schemas.weight_clusters import SyllableWeight, WeightRule, WordWeight

NOTICE = (
    "Weight classes follow Ryding (2005), Chapter 2, Sections 6.1-6.2, and are "
    "unverified. Light, heavy and superheavy are MIZAN labels for Ryding's "
    "weak, strong and super-strong."
)


def _prov(locator: str) -> Provenance:
    return Provenance(
        evidence_status="source_supported",
        verification="unverified",
        sources=[SourceRef(
            title="A Reference Grammar of Modern Standard Arabic",
            author="Karin C. Ryding", year=2005, locator=locator)],
    )


RULES: tuple[WeightRule, ...] = (
    WeightRule(
        rule_id="WT-01", weight="light", patterns=["CV"],
        source_term="short / weak",
        description="A syllable of a consonant plus a short vowel is light.",
        provenance=_prov("Chapter 2, Section 6.1 (p. 35, owner-supplied)")),
    WeightRule(
        rule_id="WT-02", weight="heavy", patterns=["CVV", "CVC"],
        source_term="long / strong",
        description="A consonant plus a long vowel, or a consonant, short vowel "
                    "and consonant, is heavy.",
        provenance=_prov("Chapter 2, Section 6.1 (p. 35, owner-supplied)")),
    WeightRule(
        rule_id="WT-03", weight="superheavy", patterns=["CVVC", "CVCC"],
        source_term="super-strong",
        description="A long vowel plus a consonant, or a short vowel plus two "
                    "consonants, is superheavy (pause form, primarily word-final).",
        provenance=_prov("Chapter 2, Section 6.2 (page pending)")),
)
_BY_PATTERN = {p: r for r in RULES for p in r.patterns}


def list_rules() -> list[WeightRule]:
    return list(RULES)


def rule_for_pattern(pattern: str) -> WeightRule | None:
    return _BY_PATTERN.get(pattern)


def _describe(long_nucleus: bool, coda: int) -> str:
    vowel = "a long vowel" if long_nucleus else "a short vowel"
    codas = {0: "no coda", 1: "one coda consonant", 2: "two coda consonants"}[coda]
    return f"{vowel} and {codas}"


def weigh_syllable(syllable: Syllable) -> SyllableWeight:
    nucleus = get_sound_by_id(syllable.nucleus[0])
    long_nucleus = nucleus.features.length == "long"
    coda = len(syllable.coda)
    rule = _BY_PATTERN[syllable.pattern]
    return SyllableWeight(
        index=syllable.index,
        position=syllable.position,
        pattern=syllable.pattern,
        weight=rule.weight,
        rule_id=rule.rule_id,
        source_term=rule.source_term,
        nucleus_length="long" if long_nucleus else "short",
        coda_size=coda,
        explanation=(
            f"{syllable.pattern}: one onset consonant, {_describe(long_nucleus, coda)}. "
            f"Ryding calls this '{rule.source_term}'; classified as {rule.weight} "
            f"({rule.rule_id})."
        ),
        evidence_status=rule.provenance.evidence_status,
        verification=rule.provenance.verification,
    )


def weigh_word(word: SyllabifiedWord) -> WordWeight:
    items = [weigh_syllable(s) for s in word.syllables]
    return WordWeight(
        form=word.form,
        syllables=items,
        weights=[i.weight for i in items],
        notes=["Weight is stored separately from the syllable; no mora counts are used."],
        notice=NOTICE,
        all_rules_unverified=all(
            r.provenance.verification == "unverified" for r in RULES),
    )


def weigh_syllabification(result: SyllabificationResult) -> WordWeight:
    if result.word is None:
        raise ValueError("Cannot weigh a failed syllabification (no word).")
    return weigh_word(result.word)
