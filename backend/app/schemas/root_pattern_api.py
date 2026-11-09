"""API schemas for the M5 root-and-pattern module (MSA, all output unverified)."""

from typing import Literal

from pydantic import Field, field_validator

from app.schemas.base import StrictModel
from app.schemas.root_pattern import SCHEMA_VERSION, Root


class RootRequest(StrictModel):
    radicals: list[str] = Field(min_length=3, max_length=4)

    @field_validator("radicals")
    @classmethod
    def _valid_root(cls, value: list[str]) -> list[str]:
        try:
            Root(radicals=value)
        except Exception as exc:  # re-raised as a 422 by FastAPI
            raise ValueError(f"Invalid root: {exc}") from None
        return value


class GenerateRequest(RootRequest):
    measure_id: str = Field(min_length=1, max_length=8)
    lexical_vowel: Literal["a", "i", "u"] | None = None
    acknowledge_unverified: bool = False


class AnalyzeRequest(StrictModel):
    text: str = Field(min_length=1, max_length=64)
    acknowledge_unverified: bool = False


class SurfaceOperationSummary(StrictModel):
    operation: str
    stem_types: list[str]
    evidence_status: str
    description: str


class MeasureSummary(StrictModel):
    measure_id: str
    arity: int
    variety: str
    msa_status: str
    engine_enabled: bool
    generation_available: bool
    stem_types: list[str]
    notations: dict[str, str]
    surface_operations: list[SurfaceOperationSummary]
    unresolved: list[str]
    notes: list[str]
    evidence_status: str
    verification: str


class MeasuresResponse(StrictModel):
    measures: list[MeasureSummary]
    notice: str
    all_rules_unverified: bool = True
    schema_version: str = SCHEMA_VERSION
    