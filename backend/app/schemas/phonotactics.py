"""Phonotactic rule and validation schemas (M4-T03). MSA only.

Rules come from Ryding (2005), Chapter 2. Every rule starts 'unverified'.
Validation works on M3 sound-id sequences and never syllabifies.
"""

from typing import Literal

from pydantic import Field, model_validator

from app.schemas.base import StrictModel
from app.schemas.profile import ProfileId
from app.schemas.provenance import Provenance, VerificationStatus

SCHEMA_VERSION = "1"

PronunciationForm = Literal["full", "pause"]
Severity = Literal["error", "warning", "info"]
RuleScope = Literal["word_initial", "word_medial", "word_final", "sequence"]


class PhonotacticRule(StrictModel):
    rule_id: str = Field(pattern=r"^PT-\d{2}$")
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    scope: RuleScope
    severity: Severity
    forms: list[PronunciationForm] = Field(min_length=1)
    implemented: bool
    profile: ProfileId = "msa"
    provenance: Provenance
    schema_version: str = SCHEMA_VERSION

    @model_validator(mode="after")
    def _check(self) -> "PhonotacticRule":
        if self.profile != "msa":
            raise ValueError("M4 supports only the 'msa' profile.")
        if len(set(self.forms)) != len(self.forms):
            raise ValueError("forms must not contain duplicates.")
        return self


class PhonotacticIssue(StrictModel):
    code: str = Field(min_length=1)  # rule id (PT-xx) or INPUT-* code
    severity: Severity
    message: str = Field(min_length=1)
    start: int | None = Field(default=None, ge=0)
    end: int | None = Field(default=None, ge=0)  # exclusive
    sound_ids: list[str] = Field(default_factory=list)
    verification: VerificationStatus = "unverified"


class PhonotacticValidation(StrictModel):
    valid: bool
    profile: ProfileId = "msa"
    form: PronunciationForm
    sound_ids: list[str]
    issues: list[PhonotacticIssue] = Field(default_factory=list)
    checked_rules: list[str] = Field(default_factory=list)
    not_implemented_rules: list[str] = Field(default_factory=list)
    all_rules_unverified: bool = True
    notice: str
    schema_version: str = SCHEMA_VERSION

    @model_validator(mode="after")
    def _check_valid(self) -> "PhonotacticValidation":
        has_error = any(i.severity == "error" for i in self.issues)
        if self.valid == has_error:
            raise ValueError("'valid' must be False exactly when an error issue exists.")
        return self
