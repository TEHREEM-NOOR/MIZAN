"""Phonology feature schemas (M3).

Consonants and vowels have SEPARATE feature schemas because their
articulatory descriptions need different properties.
"""

from typing import Literal

from app.schemas.base import StrictModel

Place = Literal[
    "bilabial",
    "labiodental",
    "dental",
    "alveolar",
    "postalveolar",
    "palatal",
    "velar",
    "labiovelar",
    "uvular",
    "pharyngeal",
    "glottal",
]

Manner = Literal[
    "stop",
    "fricative",
    "affricate",
    "nasal",
    "trill",
    "lateral",
    "approximant",
]

Voicing = Literal["voiceless", "voiced"]

VowelQuality = Literal["a", "i", "u"]
VowelLength = Literal["short", "long"]
VowelHeight = Literal["high", "low"]
VowelBackness = Literal["front", "central", "back"]


class ConsonantFeatures(StrictModel):
    place: Place
    manner: Manner
    voicing: Voicing
    # Documented MODELING CHOICE, not an uncontested phonetic analysis.
    pharyngealized: bool = False


class VowelFeatures(StrictModel):
    """Phonological quality and length, plus approximate articulatory dimensions.

    length is a PHONOLOGICAL category (short vs long). It is not a phonetic
    duration, and no duration values are stored.
    height and backness are approximate modeling choices.
    """

    quality: VowelQuality
    length: VowelLength
    height: VowelHeight
    backness: VowelBackness