from typing import Literal

from pydantic import Field, field_validator, model_validator

from app.schemas.arabic import is_arabic_letter, validate_arabic_text
from app.schemas.base import StrictModel
from app.schemas.model import ModelId, ModelMetadata
from app.schemas.profile import ProfileId, ProfileRef


class AnalysisRequest(StrictModel):
    text: str
    profile: ProfileId = "msa"
    models: list[ModelId] | None = None  # None means "use the default model"

    @field_validator("text")
    @classmethod
    def _check_text(cls, value: str) -> str:
        return validate_arabic_text(value)


class MorphologicalFeatures(StrictModel):
    gender: Literal["masculine", "feminine"] | None = None
    number: Literal["singular", "dual", "plural"] | None = None
    person: Literal["first", "second", "third"] | None = None
    case: Literal["nominative", "accusative", "genitive"] | None = None
    mood: Literal["indicative", "subjunctive", "jussive"] | None = None
    voice: Literal["active", "passive"] | None = None
    aspect: Literal["perfective", "imperfective", "imperative"] | None = None
    # Model-specific features that do not fit the fields above.
    other: dict[str, str] = Field(default_factory=dict)


class Segmentation(StrictModel):
    """Surface pieces of the written word. Not a morphological interpretation."""

    prefixes: list[str] = Field(default_factory=list)
    stem: str | None = None
    suffixes: list[str] = Field(default_factory=list)


class CandidateAnalysis(StrictModel):
    segmentation: Segmentation | None = None
    lemma: str | None = None
    root: list[str] | None = None  # radicals, for example ["ك", "ت", "ب"]
    pattern: str | None = None  # free text until a Pattern entity exists
    part_of_speech: str | None = None  # tagset differs between models
    features: MorphologicalFeatures = Field(default_factory=MorphologicalFeatures)
    confidence: float | None = Field(default=None, ge=0.0, le=1.0)
    explanation: str | None = None

    @field_validator("root")
    @classmethod
    def _check_root(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return value
        if not 2 <= len(value) <= 5:
            raise ValueError("A root must have between 2 and 5 radicals.")
        for radical in value:
            if len(radical) != 1 or not is_arabic_letter(radical):
                raise ValueError("Each radical must be a single Arabic letter.")
        return value


class AnalysisResponse(StrictModel):
    input: str
    normalized_input: str
    normalization_policy: str = "none"
    profile: ProfileRef
    produced_by: ModelMetadata
    analyses: list[CandidateAnalysis] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _check_normalization(self) -> "AnalysisResponse":
        if self.normalization_policy == "none" and self.normalized_input != self.input:
            raise ValueError(
                "With normalization policy 'none', normalized_input must equal input."
            )
        return self