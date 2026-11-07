"""Sound records (M3 Task 3).

Three representations are kept in SEPARATE fields and never merged:
  graphemes:    Arabic letters (orthography)
  ipa:          the phoneme, stored bare (no slashes), never Arabic script
  realizations: phonetic variants, each with its own profile and provenance

Only Consonant exists so far. Vowel (and a Sound union) come in a later task.
"""

import re
from typing import Literal

from pydantic import Field, field_validator, model_validator

from app.schemas.base import StrictModel
from app.schemas.phonology import ConsonantFeatures
from app.schemas.profile import ProfileId
from app.schemas.provenance import Provenance

SCHEMA_VERSION = "1"

# <profile>-<c|v>-<name>, for example "msa-c-t". Stable identifiers for M4.
SOUND_ID_PATTERN = re.compile(r"^[a-z][a-z0-9_]*-[cv]-[a-z0-9_]+$")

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
    def _check_graphemes(cls, value: list[str]) -> list[str]:
        for g in value:
            if not g or not all(_is_arabic_script(ch) for ch in g):
                raise ValueError("Each grapheme must consist of Arabic-script characters.")
        if len(set(value)) != len(value):
            raise ValueError("Graphemes must not contain duplicates.")
        return value

    @model_validator(mode="after")
    def _check_sound_id(self) -> "Consonant":
        if not SOUND_ID_PATTERN.match(self.sound_id):
            raise ValueError("sound_id must look like '<profile>-<c|v>-<name>'.")
        if not self.sound_id.startswith(f"{self.profile}-c-"):
            raise ValueError("sound_id must start with '<profile>-c-' for a consonant.")
        return self