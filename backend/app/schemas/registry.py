from typing import Literal

from pydantic import Field

from app.schemas.base import StrictModel
from app.schemas.model import ModelId, ModelKind
from app.schemas.profile import ProfileId

RegistryStatus = Literal["planned", "available", "unavailable", "disabled", "error"]

CapabilityName = Literal[
    "analysis",
    "generation",
    "segmentation",
    "root_extraction",
    "pattern_matching",
    "feature_prediction",
    "explanation",
]


class Capability(StrictModel):
    name: CapabilityName
    status: RegistryStatus
    note: str | None = None


class ModelEntry(StrictModel):
    """A selectable analyzer (native, CAMeL Tools, transformer, LLM)."""

    id: ModelId
    name: str
    kind: ModelKind
    description: str
    status: RegistryStatus
    status_reason: str | None = None
    version: str | None = None
    external: bool
    profiles: list[ProfileId] = Field(default_factory=list)
    capabilities: list[Capability] = Field(default_factory=list)


class EngineEntry(StrictModel):
    """A piece of MIZAN's own native machinery."""

    id: ModelId
    name: str
    description: str
    status: RegistryStatus
    status_reason: str | None = None
    capabilities: list[Capability] = Field(default_factory=list)