"""Seed concepts for the phonetics module (M3).

STATUS: general linguistic definitions written during development.
No source has been checked, so every record is 'unverified'.
Arabic terms are included only where well known and need checking.
"""

from app.schemas.knowledge import Concept
from app.schemas.provenance import Provenance

NOTICE = (
    "Provisional definitions written during development. No source has been "
    "checked yet. Verify before treating them as established."
)

_NOTE = "General definition written during development; no source checked."


def _prov() -> Provenance:
    return Provenance(
        evidence_status="generalization", verification="unverified", notes=_NOTE
    )


def _c(name, term, definition, *, arabic=None, explanation=None,
       examples=(), related=(), limitations=None) -> Concept:
    return Concept(
        concept_id=f"kb-{name}",
        term=term,
        arabic_term=arabic,
        definition=definition,
        explanation=explanation,
        example_sound_ids=list(examples),
        related=[f"kb-{r}" for r in related],
        limitations=limitations,
        provenance=_prov(),
    )


CONCEPTS: tuple[Concept, ...] = (
    _c("phonetics", "Phonetics",
       "The study of speech sounds: how they are produced, transmitted and perceived.",
       arabic="\u0639\u0644\u0645 \u0627\u0644\u0623\u0635\u0648\u0627\u062a",
       related=("phonology", "articulation")),
    _c("phonology", "Phonology",
       "The study of how sounds are organized into systems and patterns in a language.",
       related=("phonetics", "phoneme", "phonological_contrast")),
    _c("articulation", "Articulation",
       "The way the speech organs shape the airflow to produce a sound.",
       related=("place_of_articulation", "manner_of_articulation", "voicing")),
    _c("place_of_articulation", "Place of articulation",
       "Where in the vocal tract the main constriction for a consonant is made.",
       arabic="\u0627\u0644\u0645\u062e\u0631\u062c",
       examples=("msa-c-b", "msa-c-k", "msa-c-q", "msa-c-hha", "msa-c-h"),
       related=("manner_of_articulation", "articulation"),
       limitations="Descriptions differ for some sounds (for example dental or alveolar, velar or uvular)."),
    _c("manner_of_articulation", "Manner of articulation",
       "How the airflow is obstructed or shaped, for example by a stop, a fricative or a nasal.",
       examples=("msa-c-t", "msa-c-s", "msa-c-m"),
       related=("place_of_articulation", "articulation")),
    _c("voicing", "Voicing",
       "Whether the vocal folds vibrate during a sound.",
       arabic="\u0627\u0644\u062c\u0647\u0631 \u0648\u0627\u0644\u0647\u0645\u0633",
       examples=("msa-c-s", "msa-c-z"),
       related=("articulation",),
       limitations="Voicing is not really applicable to a glottal stop; MIZAN stores a modeling choice."),
    _c("vowel_quality", "Vowel quality",
       "The timbre of a vowel, determined mainly by tongue position and lip rounding.",
       examples=("msa-v-a_short", "msa-v-i_short", "msa-v-u_short"),
       related=("vowel_quantity",),
       limitations="MIZAN models height and backness only approximately; lip rounding is not modeled."),
    _c("vowel_quantity", "Vowel quantity",
       "The distinction between short and long vowels in a language.",
       examples=("msa-v-a_short", "msa-v-a_long"),
       related=("vowel_quality",),
       limitations="Phonological length is a category, not a phonetic duration; no duration values are stored."),
    _c("phoneme", "Phoneme",
       "An abstract unit of sound that can distinguish words in a language.",
       examples=("msa-c-t", "msa-c-k"),
       related=("allophone", "phonological_contrast", "phonology")),
    _c("allophone", "Allophone",
       "A phonetic variant of a phoneme, usually predictable from its context.",
       related=("phoneme",),
       limitations="A dialectal variant is not automatically an allophone. No source-checked rule is stored yet."),
    _c("phonological_contrast", "Phonological contrast",
       "A difference between sounds that distinguishes words in a language.",
       examples=("msa-c-k", "msa-c-q"),
       related=("phoneme", "phonology"),
       limitations="A feature difference is not automatically a phonemic contrast; minimal pairs need a source."),
)


def search_concepts(q: str | None = None) -> list[Concept]:
    if q is None:
        return list(CONCEPTS)
    needle = q.strip().casefold()
    return [
        c for c in CONCEPTS
        if c.concept_id == needle or c.term.casefold() == needle
    ]


def get_concept(concept_id: str) -> Concept | None:
    return next((c for c in CONCEPTS if c.concept_id == concept_id), None)