"""Allophone and phonetic-variant records (M3.4).

A record links a phoneme (a sound_id) to a phonetic variant. Nothing is
invented: each status carries rules enforced in code.
"""

import re
from typing import Literal

from pydantic import Field, field_validator, model_validator

from app.schemas.base import StrictModel
from app.schemas.profile import ProfileId
from app.schemas.provenance import Provenance
from app.schemas.sound import SCHEMA_VERSION, SOUND_ID_PATTERN, _check_phonetic_text

ALLOPHONE_ID_PATTERN = re.compile(r"^[a-z][a-z0-9_]*-allo-[a-z0-9_]+$")

AllophoneStatus = Literal[
    "documented_rule", "profile_specific", "hypothesis", "unimplemented"
]
RelationKind = Literal["allophone", "dialectal_variant", "unspecified"]

_EVIDENCE_FOR_STATUS = {
    "documented_rule": "source_supported",
    "profile_specific": "profile_specific",
    "hypothesis": "hypothesis",
    "unimplemented": "engineering_assumption",
}


class AllophoneRecord(StrictModel):
    allophone_id: str
    phoneme_id: str
    phonetic: str | None = None
    kind: RelationKind
    status: AllophoneStatus
    profile: ProfileId
    condition: str | None = None
    explanation: str | None = None
    provenance: Provenance
    schema_version: str = SCHEMA_VERSION

    @field_validator("phoneme_id")
    @classmethod
    def _check_phoneme_id(cls, value: str) -> str:
        if not SOUND_ID_PATTERN.match(value):
            raise ValueError("phoneme_id must be a valid sound id.")
        return value

    @field_validator("phonetic")
    @classmethod
    def _check_phonetic(cls, value: str | None) -> str | None:
        if value is None:
            return value
        return _check_phonetic_text(value, "phonetic")

    @model_validator(mode="after")
    def _check_rules(self) -> "AllophoneRecord":
        if not ALLOPHONE_ID_PATTERN.match(self.allophone_id):
            raise ValueError("allophone_id must look like '<profile>-allo-<name>'.")
        if not self.allophone_id.startswith(f"{self.profile}-allo-"):
            raise ValueError("allophone_id must start with '<profile>-allo-'.")
        expected = _EVIDENCE_FOR_STATUS[self.status]
        if self.provenance.evidence_status != expected:
            raise ValueError(
                f"Status '{self.status}' requires evidence_status '{expected}'."
            )
        if self.status == "unimplemented":
            if self.phonetic is not None:
                raise ValueError("An unimplemented record must not model a phonetic value.")
        elif self.phonetic is None:
            raise ValueError("A phonetic value is required unless the status is 'unimplemented'.")
        if self.status == "documented_rule" and not self.condition:
            raise ValueError("A documented rule needs a condition.")
        return self


class StatusDefinition(StrictModel):
    status: AllophoneStatus
    label: str
    description: str


class AllophoneListResponse(StrictModel):
    count: int
    notice: str
    statuses: list[StatusDefinition] = Field(default_factory=list)
    allophones: list[AllophoneRecord]