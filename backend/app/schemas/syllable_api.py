"""API schemas for the M4 lab (M4-T08). MSA only."""

from typing import Annotated, Literal

from pydantic import Field, model_validator

from app.schemas.base import StrictModel
from app.schemas.phonotactics import PhonotacticValidation, PronunciationForm
from app.schemas.profile import ProfileId
from app.schemas.provenance import VerificationStatus
from app.schemas.stress import FailedStage, StressResult
from app.schemas.syllabification import InputKind, ReaderToken, SyllabificationResult
from app.schemas.syllable import PatternDefinition, SyllablePattern, SyllablePosition
from app.schemas.weight_clusters import ClusterAnalysis, WeightClass, WordWeight

SCHEMA_VERSION = "1"
MAX_TEXT = 128
MAX_IDS = 64


class AnalyzeRequest(StrictModel):
    input_kind: InputKind
    text: str | None = Field(default=None, max_length=MAX_TEXT)
    sound_ids: list[Annotated[str, Field(max_length=64)]] | None = Field(
        default=None, max_length=MAX_IDS)
    form: PronunciationForm = "full"
    use_inference: bool = True

    @model_validator(mode="after")
    def _check(self) -> "AnalyzeRequest":
        if self.input_kind == "sound_ids":
            if not self.sound_ids:
                raise ValueError("sound_ids is required and must not be empty "
                                 "for input_kind 'sound_ids'.")
            if self.text is not None:
                raise ValueError("text must not be given for input_kind 'sound_ids'.")
        else:
            if self.text is None:
                raise ValueError(f"text is required for input_kind '{self.input_kind}'.")
            if self.sound_ids is not None:
                raise ValueError("sound_ids must only be given for input_kind 'sound_ids'.")
        return self


class SyllableView(StrictModel):
    index: int
    position: SyllablePosition
    pattern: SyllablePattern
    weight: WeightClass
    stressed: bool
    ipa: str
    onset: list[str]
    nucleus: list[str]
    coda: list[str]
    onset_ipa: str
    nucleus_ipa: str
    coda_ipa: str


class AnalysisResponse(StrictModel):
    success: bool
    input_kind: InputKind
    input_text: str | None = None
    form: PronunciationForm
    use_inference: bool
    profile: ProfileId = "msa"
    failed_stage: FailedStage | None = None
    sound_ids: list[str] = Field(default_factory=list)
    tokens: list[ReaderToken] = Field(default_factory=list)
    phonotactics: PhonotacticValidation | None = None
    syllabification: SyllabificationResult
    weight: WordWeight | None = None
    clusters: ClusterAnalysis | None = None
    stress: StressResult
    ipa: str | None = None
    syllables: list[SyllableView] = Field(default_factory=list)
    notice: str
    all_rules_unverified: bool = True
    schema_version: str = SCHEMA_VERSION


class RuleSummary(StrictModel):
    group: Literal["phonotactics", "syllabification", "weight", "stress"]
    rule_id: str
    title: str
    description: str
    evidence_type: Literal["source_supported", "inference"]
    implemented: bool = True
    verification: VerificationStatus
    locator: str | None = None
    context: str | None = None
    action: str | None = None
    source_wording: str | None = None
    inference_reasoning: str | None = None
    can_disable: bool = False
    limitations: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)


class RulesResponse(StrictModel):
    profile: ProfileId = "msa"
    rules: list[RuleSummary]
    patterns: list[PatternDefinition]
    default_use_inference: bool
    notice: str
    all_rules_unverified: bool = True
