from typing import Annotated, Literal

from pydantic import Field

from app.schemas.base import StrictModel

ProfileId = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_]*$", max_length=32)]

ProfileStatus = Literal["planned", "in_development", "available"]
ResourceStatus = Literal["not_started", "planned", "available"]


class ProfileRef(StrictModel):
    """A reference to a linguistic profile (for example 'msa' or 'quranic')."""

    id: ProfileId
    name: str
    version: str | None = None


class ProfileResource(StrictModel):
    """One resource a profile needs (lexicon, gold data, ...) and its state."""

    name: str
    status: ResourceStatus
    note: str | None = None


class ProfileDefinition(StrictModel):
    id: ProfileId
    name: str
    arabic_name: str
    description: str
    version: str
    status: ProfileStatus
    default_normalization_policy: str = "none"
    resources: list[ProfileResource] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)

    def to_ref(self) -> ProfileRef:
        return ProfileRef(id=self.id, name=self.name, version=self.version)