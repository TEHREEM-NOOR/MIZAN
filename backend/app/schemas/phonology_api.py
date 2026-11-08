"""Response schemas for the phonology API (M3)."""

from typing import Literal

from pydantic import Field

from app.phonology.feature_definitions import FeatureValueDefinition
from app.schemas.base import StrictModel
from app.schemas.sound import Sound

SoundKind = Literal["consonant", "vowel"]
ProfileFilter = Literal["msa", "quranic"]


class SoundListResponse(StrictModel):
    count: int
    unverified_count: int
    notice: str
    warnings: list[str] = Field(default_factory=list)
    sounds: list[Sound]


class FeatureOut(StrictModel):
    feature: str
    kind: Literal["categorical", "boolean"]
    values: list[FeatureValueDefinition]


class FeaturesResponse(StrictModel):
    features: list[FeatureOut]


class FeatureValueRef(StrictModel):
    sound_id: str
    value: str
    description: str | None = None


class FeatureComparison(StrictModel):
    feature: str
    values: list[FeatureValueRef]


class ComparisonResponse(StrictModel):
    sound_ids: list[str]
    kinds: list[SoundKind]
    comparable: bool
    shared: list[FeatureComparison] = Field(default_factory=list)
    differing: list[FeatureComparison] = Field(default_factory=list)
    differing_count: int
    unverified_count: int
    notice: str
    notes: list[str] = Field(default_factory=list)