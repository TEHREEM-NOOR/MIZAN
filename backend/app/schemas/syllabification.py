"""Syllabification result and reader schemas (M4-T05). MSA only."""

from typing import Literal

from pydantic import Field, model_validator

from app.schemas.base import StrictModel
from app.schemas.phonotactics import PhonotacticIssue, PronunciationForm
from app.schemas.profile import ProfileId
from app.schemas.provenance import Provenance, VerificationStatus
from app.schemas.syllable import SyllabifiedWord

SCHEMA_VERSION = "1"

InputKind = Literal["sound_ids", "ipa", "arabic"]


class SyllabificationRule(StrictModel):
    rule_id: str = Field(pattern=r"^SY-\d{2}$")
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    inference: bool
    provenance: Provenance
    profile: ProfileId = "msa"
    schema_version: str = SCHEMA_VERSION


class SyllabificationStep(StrictModel):
    rule_id: str
    message: str = Field(min_length=1)
    start: int | None = Field(default=None, ge=0)
    end: int | None = Field(default=None, ge=0)  # exclusive
    inference: bool = False
    verification: VerificationStatus = "unverified"


class ReaderToken(StrictModel):
    sound_id: str
    start: int = Field(ge=0)  # code point offsets into the original input
    end: int = Field(ge=0)


class ReadResult(StrictModel):
    ok: bool
    kind: InputKind
    input_text: str
    sound_ids: list[str] = Field(default_factory=list)
    tokens: list[ReaderToken] = Field(default_factory=list)
    issues: list[PhonotacticIssue] = Field(default_factory=list)

    @model_validator(mode="after")
    def _check(self) -> "ReadResult":
        has_error = any(i.severity == "error" for i in self.issues)
        if self.ok == has_error:
            raise ValueError("'ok' must be False exactly when an error issue exists.")
        return self


class SyllabificationResult(StrictModel):
    success: bool
    input_kind: InputKind
    input_text: str | None = None
    profile: ProfileId = "msa"
    form: PronunciationForm
    sound_ids: list[str] = Field(default_factory=list)
    tokens: list[ReaderToken] = Field(default_factory=list)
    word: SyllabifiedWord | None = None
    ipa: str | None = None
    patterns: list[str] = Field(default_factory=list)
    steps: list[SyllabificationStep] = Field(default_factory=list)
    issues: list[PhonotacticIssue] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    applied_rules: list[str] = Field(default_factory=list)
    inference_rules_used: list[str] = Field(default_factory=list)
    alternatives: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)
    notice: str
    all_rules_unverified: bool = True
    schema_version: str = SCHEMA_VERSION

    @model_validator(mode="after")
    def _check(self) -> "SyllabificationResult":
        has_error = any(i.severity == "error" for i in self.issues)
        if self.success != (self.word is not None):
            raise ValueError("'success' must be True exactly when a word is present.")
        if self.success and has_error:
            raise ValueError("A successful result cannot contain error issues.")
        if not self.success and not has_error:
            raise ValueError("A failed result must contain an error issue.")
        return self
