"""Definitions of feature values (M3).

Each definition is a generalization, marked unverified until a source is
attached. Contested values say so in their description.
Consonant and vowel features are separate.
"""

from typing import get_args

from app.schemas.base import StrictModel
from app.schemas.phonology import (
    Manner,
    Place,
    Voicing,
    VowelBackness,
    VowelHeight,
    VowelLength,
    VowelQuality,
)
from app.schemas.provenance import Provenance

FEATURES = ("place", "manner", "voicing", "pharyngealized")
VOWEL_FEATURES = ("quality", "length", "height", "backness")


class FeatureValueDefinition(StrictModel):
    feature: str
    value: str
    description: str
    provenance: Provenance


def _p(note: str | None = None) -> Provenance:
    return Provenance(
        evidence_status="generalization", verification="unverified", notes=note
    )


def _d(feature: str, value: str, description: str, note: str | None = None):
    return FeatureValueDefinition(
        feature=feature, value=value, description=description, provenance=_p(note)
    )


_VOWEL_NOTE = "Approximate modeling choice; needs a source."

_DEFS = [
    # Place
    _d("place", "bilabial", "Obstruction made with both lips."),
    _d("place", "labiodental", "Lower lip against the upper teeth."),
    _d("place", "dental", "Tongue tip at or between the teeth.",
       "Some authors classify /t/ and /d/ as dental, others as alveolar."),
    _d("place", "alveolar", "Tongue tip or blade at the ridge behind the upper teeth.",
       "See the note on 'dental'."),
    _d("place", "postalveolar", "Tongue blade just behind the alveolar ridge."),
    _d("place", "palatal", "Tongue body raised toward the hard palate."),
    _d("place", "velar", "Back of the tongue against the soft palate."),
    _d("place", "labiovelar", "Simultaneous lip rounding and raising of the back of the tongue toward the soft palate.",
       "Some analyses treat the Arabic glide /w/ as labial-velar, others as bilabial or velar."),
    _d("place", "uvular", "Back of the tongue near the uvula, further back than velar."),
    _d("place", "pharyngeal", "Tongue root narrowing the pharynx."),
    _d("place", "glottal", "Made at the vocal folds themselves."),
    # Manner
    _d("manner", "stop", "Complete closure, then release."),
    _d("manner", "fricative", "Narrow gap producing turbulent airflow."),
    _d("manner", "affricate", "A stop followed by a fricative release, analysed as one sound.",
       "Whether the MSA reference sound for jeem is an affricate is an analysis choice."),
    _d("manner", "nasal", "Closure in the mouth, air passes through the nose."),
    _d("manner", "trill", "Repeated rapid contact of the tongue tip."),
    _d("manner", "lateral", "Air flows along the sides of the tongue."),
    _d("manner", "approximant", "Articulators approach without turbulence (glides and similar).",
       "The manner of the pharyngeal voiced sound is described as fricative or approximant by different authors."),
    # Voicing
    _d("voicing", "voiceless", "Vocal folds do not vibrate."),
    _d("voicing", "voiced", "Vocal folds vibrate."),
    # Vowel quality
    _d("quality", "a", "The low vowel quality.", _VOWEL_NOTE),
    _d("quality", "i", "The high front vowel quality.", _VOWEL_NOTE),
    _d("quality", "u", "The high back vowel quality.", _VOWEL_NOTE),
    # Vowel length (phonological, not a duration)
    _d("length", "short", "Phonologically short vowel.",
       "Length is a phonological category, not a phonetic duration."),
    _d("length", "long", "Phonologically long vowel.",
       "Length is a phonological category, not a phonetic duration."),
    # Vowel height and backness
    _d("height", "high", "Tongue raised toward the roof of the mouth.", _VOWEL_NOTE),
    _d("height", "low", "Tongue lowered in the mouth.", _VOWEL_NOTE),
    _d("backness", "front", "Tongue body toward the front of the mouth.", _VOWEL_NOTE),
    _d("backness", "central", "Tongue body in a central position.",
       "Whether the low vowel is central or front varies by description."),
    _d("backness", "back", "Tongue body toward the back of the mouth.", _VOWEL_NOTE),
]

DEFINITIONS: dict[tuple[str, str], FeatureValueDefinition] = {
    (d.feature, d.value): d for d in _DEFS
}

# The boolean feature is documented separately because it is a modeling choice.
PHARYNGEALIZED = FeatureValueDefinition(
    feature="pharyngealized",
    value="true",
    description=(
        "Secondary retraction of the tongue root toward the pharynx, used here "
        "to mark the emphatic consonants."
    ),
    provenance=Provenance(
        evidence_status="engineering_assumption",
        verification="unverified",
        notes=(
            "Modeling choice: some analyses treat emphasis as a feature of the "
            "whole sound, others as a secondary articulation. Not presented as "
            "an uncontested universal analysis."
        ),
    ),
)


def allowed_values(feature: str) -> tuple[str, ...]:
    return {
        "place": get_args(Place),
        "manner": get_args(Manner),
        "voicing": get_args(Voicing),
        "quality": get_args(VowelQuality),
        "length": get_args(VowelLength),
        "height": get_args(VowelHeight),
        "backness": get_args(VowelBackness),
    }[feature]


def get_definition(feature: str, value: str) -> FeatureValueDefinition | None:
    return DEFINITIONS.get((feature, value))