"""Phonology schemas (M3). Task 2 adds the consonant feature types.

Value lists are explicit on purpose. 'dental' and 'alveolar' are both
kept because sources disagree about /t/, /d/ and similar sounds; the data
decides which one a sound uses, with provenance.
"""

from typing import Literal

from pydantic import Field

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


class ConsonantFeatures(StrictModel):
    place: Place
    manner: Manner
    voicing: Voicing
    # Documented MODELING CHOICE, not an uncontested phonetic analysis.
    pharyngealized: bool = False