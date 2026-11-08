"""Minimal Linguistic Knowledge Base records (M3, seed of Module 1).

A concept is stored once and referenced by id. It is never copied into
the phonetics module.
"""

import re

from pydantic import Field, field_validator, model_validator

from app.schemas.base import StrictModel
from app.schemas.profile import ProfileId
from app.schemas.provenance import Provenance
from app.schemas.sound import SCHEMA_VERSION, SOUND_ID_PATTERN, _is_arabic_script

CONCEPT_ID_PATTERN = re.compile(r"^kb-[a-z][a-z0-9_]*$")


class Concept(StrictModel):
    concept_id: str
    term: str = Field(min_length=1)
    arabic_term: str | None = None
    definition: str = Field(min_length=1)
    explanation: str | None = None
    example_sound_ids: list[str] = Field(default_factory=list)
    related: list[str] = Field(default_factory=list)
    profile: ProfileId = "msa"
    limitations: str | None = None
    provenance: Provenance
    schema_version: str = SCHEMA_VERSION

    @field_validator("arabic_term")
    @classmethod
    def _check_arabic_term(cls, value: str | None) -> str | None:
        if value is None:
            return value
        if not value.strip() or not all(_is_arabic_script(ch) or ch == " " for ch in value):
            raise ValueError("arabic_term must consist of Arabic-script characters.")
        return value

    @field_validator("example_sound_ids")
    @classmethod
    def _check_examples(cls, value: list[str]) -> list[str]:
        for sid in value:
            if not SOUND_ID_PATTERN.match(sid):
                raise ValueError(f"Invalid sound id: {sid!r}.")
        return value

    @field_validator("related")
    @classmethod
    def _check_related(cls, value: list[str]) -> list[str]:
        for cid in value:
            if not CONCEPT_ID_PATTERN.match(cid):
                raise ValueError(f"Invalid concept id: {cid!r}.")
        return value

    @model_validator(mode="after")
    def _check_id(self) -> "Concept":
        if not CONCEPT_ID_PATTERN.match(self.concept_id):
            raise ValueError("concept_id must look like 'kb-<name>'.")
        if self.concept_id in self.related:
            raise ValueError("A concept must not be related to itself.")
        return self


class ConceptListResponse(StrictModel):
    count: int
    notice: str
    concepts: list[Concept]