from typing import Annotated

from pydantic import Field

from app.schemas.base import StrictModel

ProfileId = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_]*$", max_length=32)]


class ProfileRef(StrictModel):
    """A reference to a linguistic profile (for example 'msa' or 'quranic')."""

    id: ProfileId
    name: str
    version: str | None = None