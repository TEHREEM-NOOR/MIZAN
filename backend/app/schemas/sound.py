"""Sound records (M3).

Three representations are kept in SEPARATE fields and never merged:
  graphemes:    Arabic letters or diacritics (orthography)
  ipa:          the phoneme, stored bare (no slashes), never Arabic script
  realizations: phonetic variants, each with its own profile and provenance

SoundSequence represents ordered sequences of sounds (for example
vowel + glide) without treating them as new phonemes. M4 consumes it.
"""

import re
from typing import Annotated, Literal

from pydantic import Field, field_validator, model_validator

from app.schemas.base import StrictModel
from app.schemas.phonology import ConsonantFeatures, VowelFeatures
from app.schemas.profile import ProfileId
from app.schemas.provenance import Provenance

SCHEMA_VERSION = "1"

# <profile>-<c|v>-<name>, for example "msa-c-t". Stable identifiers for M4.
SOUND_ID_PATTERN = re.compile(r"^[a-z][a-z0-9_]*-[cv]-[a-z0-9_]+$")
SEQUENCE_ID_PATTERN = re.compile(r"^[a-z][a-z0-9_]*-seq-[a-z0-9_]+$")

_DISPLAY_DELIMITERS = "/[]"


def _is_arabic_script(ch: str) -> bool:
    cp = ord(ch)
    return (
        0x0600 <= cp <= 0x06FF
        or 0x0750 <= cp <= 0x077F
        or 0x08A0 <= cp <= 0x08FF
        or 0xFB50 <= cp <= 0xFDFF
        or 0xFE70 <= cp <= 0xFEFF
    )


def _check_phonetic_text(value: str, label: str) -> str:
    if not value:
        raise ValueError(f"{label} must not be empty.")
    if any(ch.isspace() for ch in value):
        raise ValueError(f"{label} must not contain whitespace.")
    if any(ch in _DISPLAY_DELIMITERS for ch in value):
        raise ValueError(
            f"{label} must be stored without slashes or brackets; "
            "delimiters are added only for display."
        )
    if any(_is_arabic_script(ch) for ch in value):
        raise ValueError(f"{label} must not contain Arabic-script characters.")
    return value


def _check_graphemes(value: list[str]) -> list[str]:
    for g in value:
        if not g or not all(_is_arabic_script(ch) for ch in g):
            raise ValueError("Each grapheme must consist of Arabic-script characters.")
    if len(set(value)) != len(value):
        raise ValueError("Graphemes must not contain duplicates.")
    return value


class Realization(StrictModel):
    """A phonetic realization of a phoneme, with its own profile and evidence."""

    phonetic: str
    profile: ProfileId
    context_note: str | None = None
    provenance: Provenance

    @field_validator("phonetic")
    @classmethod
    def _check_phonetic(cls, value: str) -> str:
        return _check_phonetic_text(value, "phonetic")


class Consonant(StrictModel):
    sound_id: str
    kind: Literal["consonant"] = "consonant"
    profile: ProfileId
    ipa: str
    graphemes: list[str] = Field(default_factory=list)
    features: ConsonantFeatures
    realizations: list[Realization] = Field(default_factory=list)
    explanation: str | None = None
    provenance: Provenance
    schema_version: str = SCHEMA_VERSION

    @field_validator("ipa")
    @classmethod
    def _check_ipa(cls, value: str) -> str:
        return _check_phonetic_text(value, "ipa")

    @field_validator("graphemes")
    @classmethod
    def _check_graphemes_field(cls, value: list[str]) -> list[str]:
        return _check_graphemes(value)

    @model_validator(mode="after")
    def _check_sound_id(self) -> "Consonant":
        if not SOUND_ID_PATTERN.match(self.sound_id):
            raise ValueError("sound_id must look like '<profile>-<c|v>-<name>'.")
        if not self.sound_id.startswith(f"{self.profile}-c-"):
            raise ValueError("sound_id must start with '<profile>-c-' for a consonant.")
        return self


class Vowel(StrictModel):
    sound_id: str
    kind: Literal["vowel"] = "vowel"
    profile: ProfileId
    ipa: str
    graphemes: list[str] = Field(default_factory=list)
    features: VowelFeatures
    realizations: list[Realization] = Field(default_factory=list)
    explanation: str | None = None
    provenance: Provenance
    schema_version: str = SCHEMA_VERSION

    @field_validator("ipa")
    @classmethod
    def _check_ipa(cls, value: str) -> str:
        return _check_phonetic_text(value, "ipa")

    @field_validator("graphemes")
    @classmethod
    def _check_graphemes_field(cls, value: list[str]) -> list[str]:
        return _check_graphemes(value)

    @model_validator(mode="after")
    def _check_sound_id(self) -> "Vowel":
        if not SOUND_ID_PATTERN.match(self.sound_id):
            raise ValueError("sound_id must look like '<profile>-<c|v>-<name>'.")
        if not self.sound_id.startswith(f"{self.profile}-v-"):
            raise ValueError("sound_id must start with '<profile>-v-' for a vowel.")
        return self


Sound = Annotated[Consonant | Vowel, Field(discriminator="kind")]


class SoundSequence(StrictModel):
    """An ordered sequence of existing sounds (for example vowel + glide).

    A sequence is NOT a new phoneme. It stores no syllable analysis.
    """

    sequence_id: str
    profile: ProfileId
    sound_ids: list[str] = Field(min_length=2)
    explanation: str | None = None
    provenance: Provenance
    schema_version: str = SCHEMA_VERSION

    @field_validator("sound_ids")
    @classmethod
    def _check_sound_ids(cls, value: list[str]) -> list[str]:
        for sid in value:
            if not SOUND_ID_PATTERN.match(sid):
                raise ValueError(f"Invalid sound id in sequence: {sid!r}.")
        return value

    @model_validator(mode="after")
    def _check_sequence_id(self) -> "SoundSequence":
        if not SEQUENCE_ID_PATTERN.match(self.sequence_id):
            raise ValueError("sequence_id must look like '<profile>-seq-<name>'.")
        if not self.sequence_id.startswith(f"{self.profile}-seq-"):
            raise ValueError("sequence_id must start with '<profile>-seq-'.")
        return self