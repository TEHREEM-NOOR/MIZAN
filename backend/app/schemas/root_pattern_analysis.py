"""M5-T3 generation and recognition result schemas (MSA, all output unverified)."""

from pydantic import Field, model_validator

from app.schemas.base import StrictModel
from app.schemas.root_pattern import (
    SCHEMA_VERSION, Root, StemResult, StemType, ValidationIssue,
)


class GenerationEntry(StrictModel):
    stem_type: StemType
    features: dict[str, str]
    result: StemResult


class GenerationReport(StrictModel):
    root: Root
    measure_id: str
    entries: list[GenerationEntry]
    notice: str
    all_rules_unverified: bool = True
    schema_version: str = SCHEMA_VERSION


class GenerationSummary(StrictModel):
    root: Root
    reports: list[GenerationReport]
    skipped: list[ValidationIssue] = Field(default_factory=list)
    notice: str
    all_rules_unverified: bool = True
    schema_version: str = SCHEMA_VERSION


class AnalysisCandidate(StrictModel):
    root: Root
    measure_id: str
    stem_type: StemType
    lexical_vowel: str | None = None
    surface: str = Field(min_length=1)
    features: dict[str, str]
    explanation: str = Field(min_length=1)


class RejectedCandidate(StrictModel):
    measure_id: str
    stem_type: StemType
    code: str = Field(min_length=1)
    message: str = Field(min_length=1)


class AnalysisResult(StrictModel):
    """Recognition result. Success means at least one verified candidate."""

    success: bool
    input: str
    candidates: list[AnalysisCandidate] = Field(default_factory=list)
    rejected: list[RejectedCandidate] = Field(default_factory=list)
    ambiguous: bool = False
    issues: list[ValidationIssue] = Field(default_factory=list)
    notice: str
    all_rules_unverified: bool = True
    schema_version: str = SCHEMA_VERSION

    @model_validator(mode="after")
    def _check(self) -> "AnalysisResult":
        has_error = any(i.severity == "error" for i in self.issues)
        if self.success != bool(self.candidates):
            raise ValueError("success must be True exactly when there are candidates.")
        if self.success and has_error:
            raise ValueError("A successful analysis has no error issues.")
        if not self.success and not has_error:
            raise ValueError("A failed analysis needs at least one error issue.")
        if self.ambiguous != (len(self.candidates) > 1):
            raise ValueError("ambiguous must be True exactly when there are 2+ candidates.")
        return self