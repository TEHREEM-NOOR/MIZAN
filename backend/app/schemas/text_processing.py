"""Request and response schemas for Arabic text processing (M2.5).

These are the stable external representations. Internal dataclasses are
converted into these models and never exposed directly.
"""

from typing import Literal

from pydantic import field_validator, model_validator

from app.schemas.arabic import validate_arabic_text
from app.schemas.base import StrictModel
from app.text_processing.normalization.policies import DEFAULT_POLICY, check_allowed

ProfileId = Literal["msa", "quranic"]


class TextProcessRequest(StrictModel):
    text: str
    profile: ProfileId = "msa"
    normalization_policy: str = DEFAULT_POLICY.value

    @field_validator("text")
    @classmethod
    def _validate_text(cls, value: str) -> str:
        # Returns the text UNCHANGED or raises ValueError.
        return validate_arabic_text(value)

    @model_validator(mode="after")
    def _validate_policy(self) -> "TextProcessRequest":
        # Raises for unknown policies and for policies the profile rejects.
        check_allowed(self.normalization_policy, self.profile)
        return self


class CharacterInfoOut(StrictModel):
    position: int
    character: str
    code_point: str
    unicode_name: str | None
    unicode_category: str
    combining_class: int
    character_type: str
    is_arabic_letter: bool
    is_combining_mark: bool
    is_arabic_script: bool
    diacritic_name: str | None


class OrthographyOut(StrictModel):
    position: int
    character: str
    category: str
    family: str
    is_letter: bool
    is_ordinary_diacritic: bool
    is_quranic_specific: bool
    is_arabic_punctuation: bool


class TokenOut(StrictModel):
    index: int
    text: str
    start: int
    end: int
    token_type: str


class NormalizationOut(StrictModel):
    policy: str
    profile: str
    original_text: str
    normalized_text: str
    changed: bool
    length_before: int
    length_after: int
    warnings: list[str]


class ProcessingMetadata(StrictModel):
    processor_version: str
    profile: str
    profile_note: str
    offsets_unit: str
    character_count: int
    token_count: int
    normalization_applied: bool
    morphological_analysis_performed: bool


class TextProcessResponse(StrictModel):
    original_text: str
    profile: ProfileId
    normalization_policy: str
    normalized_text: str
    characters: list[CharacterInfoOut]
    orthography: list[OrthographyOut]
    orthography_summary: dict[str, int]
    tokens: list[TokenOut]
    normalization: NormalizationOut
    warnings: list[str]
    metadata: ProcessingMetadata



class PolicyOut(StrictModel):
    policy: str
    kind: str
    description: str
    changes: str
    preserves: str
    reason: str
    limitations: str
    suitable_for_msa: bool
    suitable_for_quranic: bool


class PoliciesResponse(StrictModel):
    default_policy: str
    policies: list[PolicyOut]