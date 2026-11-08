"""Syllable representation schemas (M4-T04). MSA only.

Components hold M3 sound ids; no sound data is copied. Pattern is derived
from nucleus length and coda size and must match. Weight is NOT stored here
(T06). Pattern/form rules come from Ryding (2005), Chapter 2, Sections 6.1-6.2.
"""

from typing import Literal

from pydantic import Field, model_validator

from app.phonology.queries import get_sound_by_id
from app.schemas.base import StrictModel
from app.schemas.phonotactics import PronunciationForm
from app.schemas.profile import ProfileId
from app.schemas.provenance import Provenance

SCHEMA_VERSION = "1"

SyllablePattern = Literal["CV", "CVV", "CVC", "CVVC", "CVCC"]
SyllablePosition = Literal["initial", "medial", "final", "only"]


class PatternDefinition(StrictModel):
    pattern: SyllablePattern
    forms: list[PronunciationForm] = Field(min_length=1)
    source_term: str
    description: str
    provenance: Provenance


def derive_pattern(long_nucleus: bool, coda_size: int) -> SyllablePattern | None:
    """Return the pattern for a nucleus length and coda size, or None if no
    pattern in the specification matches."""
    table: dict[tuple[bool, int], SyllablePattern] = {
        (False, 0): "CV",
        (True, 0): "CVV",
        (False, 1): "CVC",
        (True, 1): "CVVC",
        (False, 2): "CVCC",
    }
    return table.get((long_nucleus, coda_size))


class Syllable(StrictModel):
    index: int = Field(ge=0)
    position: SyllablePosition
    onset: list[str] = Field(min_length=1, max_length=1)
    nucleus: list[str] = Field(min_length=1, max_length=1)
    coda: list[str] = Field(default_factory=list, max_length=2)
    pattern: SyllablePattern
    profile: ProfileId = "msa"
    schema_version: str = SCHEMA_VERSION

    @model_validator(mode="after")
    def _check(self) -> "Syllable":
        if self.profile != "msa":
            raise ValueError("M4 supports only the 'msa' profile.")

        def sound(sid: str, role: str, kind: str):
            s = get_sound_by_id(sid)
            if s is None:
                raise ValueError(f"Unknown M3 sound id in {role}: {sid!r}.")
            if s.profile != "msa":
                raise ValueError(f"Sound {sid!r} in {role} is not an MSA sound.")
            if s.kind != kind:
                raise ValueError(f"{role} must contain a {kind}; {sid!r} is a {s.kind}.")
            return s

        sound(self.onset[0], "onset", "consonant")
        nucleus = sound(self.nucleus[0], "nucleus", "vowel")
        for sid in self.coda:
            sound(sid, "coda", "consonant")

        derived = derive_pattern(nucleus.features.length == "long", len(self.coda))
        if derived is None:
            raise ValueError(
                "No syllable pattern matches a long vowel with a two-consonant coda."
            )
        if derived != self.pattern:
            raise ValueError(
                f"pattern {self.pattern!r} does not match the components "
                f"(derived {derived!r})."
            )
        return self

    @property
    def sound_ids(self) -> list[str]:
        return [*self.onset, *self.nucleus, *self.coda]


class SyllabifiedWord(StrictModel):
    profile: ProfileId = "msa"
    form: PronunciationForm
    syllables: list[Syllable] = Field(min_length=1)
    schema_version: str = SCHEMA_VERSION

    @model_validator(mode="after")
    def _check(self) -> "SyllabifiedWord":
        from app.syllable.representation import PATTERNS  # avoid import cycle

        if self.profile != "msa":
            raise ValueError("M4 supports only the 'msa' profile.")
        n = len(self.syllables)
        for i, syl in enumerate(self.syllables):
            if syl.index != i:
                raise ValueError(f"Syllable at place {i} has index {syl.index}.")
            expected = (
                "only" if n == 1 else "initial" if i == 0
                else "final" if i == n - 1 else "medial"
            )
            if syl.position != expected:
                raise ValueError(
                    f"Syllable {i} has position {syl.position!r}; expected {expected!r}."
                )
            if self.form not in PATTERNS[syl.pattern].forms:
                raise ValueError(
                    f"Pattern {syl.pattern} is not listed for {self.form} form."
                )
        return self

    @property
    def sound_ids(self) -> list[str]:
        return [sid for s in self.syllables for sid in s.sound_ids]
