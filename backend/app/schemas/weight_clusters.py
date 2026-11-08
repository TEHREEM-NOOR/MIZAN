"""Syllable weight and cluster analysis schemas (M4-T06). MSA only."""

from typing import Literal

from pydantic import Field, model_validator

from app.schemas.base import StrictModel
from app.schemas.phonotactics import PhonotacticIssue, PronunciationForm
from app.schemas.profile import ProfileId
from app.schemas.provenance import EvidenceStatus, Provenance, VerificationStatus
from app.schemas.syllable import SyllablePattern, SyllablePosition

SCHEMA_VERSION = "1"

WeightClass = Literal["light", "heavy", "superheavy"]
ClusterPosition = Literal["initial", "medial", "final"]
ClusterStatus = Literal["permitted", "prohibited"]
ClusterRole = Literal["onset_cluster", "heterosyllabic", "coda_cluster"]


class WeightRule(StrictModel):
    rule_id: str = Field(pattern=r"^WT-\d{2}$")
    weight: WeightClass
    patterns: list[SyllablePattern] = Field(min_length=1)
    source_term: str
    description: str
    profile: ProfileId = "msa"
    provenance: Provenance
    schema_version: str = SCHEMA_VERSION


class SyllableWeight(StrictModel):
    index: int = Field(ge=0)
    position: SyllablePosition
    pattern: SyllablePattern
    weight: WeightClass
    rule_id: str
    source_term: str
    nucleus_length: Literal["short", "long"]
    coda_size: int = Field(ge=0, le=2)
    explanation: str
    evidence_status: EvidenceStatus
    verification: VerificationStatus = "unverified"


class WordWeight(StrictModel):
    profile: ProfileId = "msa"
    form: PronunciationForm
    syllables: list[SyllableWeight] = Field(min_length=1)
    weights: list[WeightClass]
    notes: list[str] = Field(default_factory=list)
    notice: str
    all_rules_unverified: bool = True
    schema_version: str = SCHEMA_VERSION


class ClusterItem(StrictModel):
    start: int = Field(ge=0)
    end: int = Field(ge=0)  # exclusive
    length: int = Field(ge=2)
    position: ClusterPosition
    role: ClusterRole
    sound_ids: list[str]
    ipa: str
    geminate: bool
    boundary_index: int | None = None  # sequence index where a syllable boundary falls
    status: ClusterStatus
    rule_ids: list[str] = Field(min_length=1)
    inference: bool
    evidence_status: EvidenceStatus
    verification: VerificationStatus = "unverified"
    explanation: str


class ClusterAnalysis(StrictModel):
    ok: bool
    profile: ProfileId = "msa"
    form: PronunciationForm
    sound_ids: list[str]
    clusters: list[ClusterItem] = Field(default_factory=list)
    cluster_count: int = 0
    prohibited_count: int = 0
    issues: list[PhonotacticIssue] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)
    notice: str
    all_rules_unverified: bool = True
    schema_version: str = SCHEMA_VERSION

    @model_validator(mode="after")
    def _check(self) -> "ClusterAnalysis":
        has_error = any(i.severity == "error" for i in self.issues)
        if self.ok == has_error:
            raise ValueError("'ok' must be False exactly when an error issue exists.")
        return self
