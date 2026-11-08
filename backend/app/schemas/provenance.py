"""Provenance for linguistic records (M3 Task 1).

Two separate questions are recorded:
  evidence_status: what KIND of claim is this?
  verification:    has it been checked against a source?

Rules enforced in code:
  - 'source_supported' needs at least one SourceRef.
  - 'source_checked' needs at least one source with a locator
    (page, section or similar), so a check is traceable.
Sources are never invented. A SourceRef exists only when real
bibliographic details are supplied.
"""

from typing import Literal

from pydantic import Field, model_validator

from app.schemas.base import StrictModel

EvidenceStatus = Literal[
    "source_supported",
    "generalization",
    "profile_specific",
    "hypothesis",
    "engineering_assumption",
]

VerificationStatus = Literal["unverified", "source_checked"]


class SourceRef(StrictModel):
    title: str = Field(min_length=1)
    author: str | None = None
    year: int | None = Field(default=None, ge=1000, le=2100)
    locator: str | None = None  # page, section, table
    identifier: str | None = None  # ISBN, DOI or URL


class Provenance(StrictModel):
    evidence_status: EvidenceStatus
    verification: VerificationStatus = "unverified"
    sources: list[SourceRef] = Field(default_factory=list)
    notes: str | None = None

    @model_validator(mode="after")
    def _check_consistency(self) -> "Provenance":
        if self.evidence_status == "source_supported" and not self.sources:
            raise ValueError("'source_supported' requires at least one source.")
        if self.verification == "source_checked":
            if not any(s.locator for s in self.sources):
                raise ValueError(
                    "'source_checked' requires at least one source with a locator."
                )
        return self