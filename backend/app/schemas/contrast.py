"""Phonological contrast records (M3.5).

A feature difference alone is never called a phonemic contrast. A record may
use kind 'claimed_phonemic_contrast' only with status 'verified_minimal_pair',
and that status needs examples that were checked against a source.
"""

import re
from typing import Literal

from pydantic import Field, field_validator, model_validator

from app.schemas.base import StrictModel
from app.schemas.profile import ProfileId
from app.schemas.provenance import Provenance
from app.schemas.sound import (
    SCHEMA_VERSION,
    SOUND_ID_PATTERN,
    _check_phonetic_text,
    _is_arabic_script,
)

CONTRAST_ID_PATTERN = re.compile(r"^[a-z][a-z0-9_]*-contrast-[a-z0-9_]+$")

ContrastStatus = Literal["verified_minimal_pair", "unverified_example", "no_example"]
ContrastKind = Literal["feature_difference_only", "claimed_phonemic_contrast"]


def _check_arabic_word(value: str, label: str) -> str:
    if not value or not all(_is_arabic_script(ch) for ch in value):
        raise ValueError(f"{label} must consist of Arabic-script characters only.")
    return value


class ContrastExample(StrictModel):
    """A pair of words: word_a contains sound A, word_b contains sound B."""

    word_a: str
    ipa_a: str
    gloss_a: str = Field(min_length=1)
    word_b: str
    ipa_b: str
    gloss_b: str = Field(min_length=1)
    provenance: Provenance

    @field_validator("word_a")
    @classmethod
    def _word_a(cls, value: str) -> str:
        return _check_arabic_word(value, "word_a")

    @field_validator("word_b")
    @classmethod
    def _word_b(cls, value: str) -> str:
        return _check_arabic_word(value, "word_b")

    @field_validator("ipa_a")
    @classmethod
    def _ipa_a(cls, value: str) -> str:
        return _check_phonetic_text(value, "ipa_a")

    @field_validator("ipa_b")
    @classmethod
    def _ipa_b(cls, value: str) -> str:
        return _check_phonetic_text(value, "ipa_b")


class ContrastRecord(StrictModel):
    contrast_id: str
    profile: ProfileId
    sound_a_id: str
    sound_b_id: str
    kind: ContrastKind
    status: ContrastStatus
    examples: list[ContrastExample] = Field(default_factory=list)
    explanation: str | None = None
    provenance: Provenance
    schema_version: str = SCHEMA_VERSION

    @field_validator("sound_a_id", "sound_b_id")
    @classmethod
    def _check_sound_id(cls, value: str) -> str:
        if not SOUND_ID_PATTERN.match(value):
            raise ValueError("Must be a valid sound id.")
        return value

    @model_validator(mode="after")
    def _check_rules(self) -> "ContrastRecord":
        if not CONTRAST_ID_PATTERN.match(self.contrast_id):
            raise ValueError("contrast_id must look like '<profile>-contrast-<name>'.")
        if not self.contrast_id.startswith(f"{self.profile}-contrast-"):
            raise ValueError("contrast_id must start with '<profile>-contrast-'.")
        if self.sound_a_id == self.sound_b_id:
            raise ValueError("A contrast needs two different sounds.")
        if self.status == "no_example":
            if self.examples:
                raise ValueError("Status 'no_example' must not have examples.")
        elif not self.examples:
            raise ValueError(f"Status '{self.status}' needs at least one example.")
        if self.status == "verified_minimal_pair":
            if any(e.provenance.verification != "source_checked" for e in self.examples):
                raise ValueError("A verified minimal pair needs source-checked examples.")
            if self.kind != "claimed_phonemic_contrast":
                raise ValueError("A verified minimal pair must be a claimed phonemic contrast.")
        elif self.kind == "claimed_phonemic_contrast":
            raise ValueError(
                "'claimed_phonemic_contrast' requires status 'verified_minimal_pair'."
            )
        return self


class ContrastView(StrictModel):
    contrast: ContrastRecord
    comparable: bool
    differing_features: list[str] = Field(default_factory=list)
    shared_features: list[str] = Field(default_factory=list)


class ContrastStatusDefinition(StrictModel):
    status: ContrastStatus
    label: str
    description: str


class ContrastListResponse(StrictModel):
    count: int
    notice: str
    statuses: list[ContrastStatusDefinition] = Field(default_factory=list)
    contrasts: list[ContrastView]