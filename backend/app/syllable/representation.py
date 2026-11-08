"""Syllable construction helpers and the MSA pattern registry (M4-T04).

These build and display syllable structures. They do NOT decide where
syllable boundaries fall; that is the syllabification engine (T05).
"""

from collections.abc import Sequence

from app.phonology.queries import get_sound_by_id
from app.schemas.phonotactics import PronunciationForm
from app.schemas.provenance import Provenance, SourceRef
from app.schemas.syllable import (
    PatternDefinition,
    SyllabifiedWord,
    Syllable,
    SyllablePosition,
    derive_pattern,
)


def _prov(locator: str) -> Provenance:
    return Provenance(
        evidence_status="source_supported",
        verification="unverified",
        sources=[
            SourceRef(
                title="A Reference Grammar of Modern Standard Arabic",
                author="Karin C. Ryding",
                year=2005,
                locator=locator,
            )
        ],
    )


_FULL = "Chapter 2, Section 6.1 (p. 35, owner-supplied)"
_PAUSE = "Chapter 2, Section 6.2 (page pending)"

PATTERNS: dict[str, PatternDefinition] = {
    p.pattern: p
    for p in (
        PatternDefinition(
            pattern="CV", forms=["full", "pause"], source_term="short / weak",
            description="Consonant plus short vowel.", provenance=_prov(_FULL)),
        PatternDefinition(
            pattern="CVV", forms=["full", "pause"], source_term="long / strong",
            description="Consonant plus long vowel.", provenance=_prov(_FULL)),
        PatternDefinition(
            pattern="CVC", forms=["full", "pause"], source_term="long / strong",
            description="Consonant, short vowel, consonant.", provenance=_prov(_FULL)),
        PatternDefinition(
            pattern="CVVC", forms=["pause"], source_term="super-strong",
            description="Consonant, long vowel, consonant; primarily word-final.",
            provenance=_prov(_PAUSE)),
        PatternDefinition(
            pattern="CVCC", forms=["pause"], source_term="super-strong",
            description="Consonant, short vowel, two consonants; primarily word-final.",
            provenance=_prov(_PAUSE)),
    )
}


def build_syllable(
    onset: str,
    nucleus: str,
    coda: Sequence[str] = (),
    index: int = 0,
    position: SyllablePosition = "only",
) -> Syllable:
    """Build one syllable from M3 sound ids; the pattern is derived."""
    v = get_sound_by_id(nucleus)
    if v is None or v.kind != "vowel":
        raise ValueError(f"Nucleus must be a known M3 vowel id; got {nucleus!r}.")
    pattern = derive_pattern(v.features.length == "long", len(coda))
    if pattern is None:
        raise ValueError(
            "No syllable pattern matches a long vowel with a two-consonant coda."
        )
    return Syllable(
        index=index, position=position, onset=[onset], nucleus=[nucleus],
        coda=list(coda), pattern=pattern,
    )


def build_word(
    parts: Sequence[tuple[str, str, Sequence[str]]],
    form: PronunciationForm = "full",
) -> SyllabifiedWord:
    """Build a word from (onset, nucleus, coda) triples; index and position are set."""
    n = len(parts)
    syllables = []
    for i, (onset, nucleus, coda) in enumerate(parts):
        position = (
            "only" if n == 1 else "initial" if i == 0
            else "final" if i == n - 1 else "medial"
        )
        syllables.append(build_syllable(onset, nucleus, coda, i, position))
    return SyllabifiedWord(form=form, syllables=syllables)


def syllable_ipa(syllable: Syllable) -> str:
    """M3 IPA of the syllable's sounds, concatenated (display only)."""
    return "".join(get_sound_by_id(sid).ipa for sid in syllable.sound_ids)


def word_ipa(word: SyllabifiedWord) -> str:
    """Syllables joined with '.' (display only)."""
    return ".".join(syllable_ipa(s) for s in word.syllables)


def word_warnings(word: SyllabifiedWord) -> list[str]:
    """Non-fatal observations (superheavy syllables are 'primarily' word-final)."""
    out = []
    for s in word.syllables:
        if s.pattern in ("CVVC", "CVCC") and s.position not in ("final", "only"):
            out.append(
                f"Syllable {s.index} ({s.pattern}) is not word-final; Ryding lists "
                "these patterns as occurring primarily word-finally."
            )
    return out
