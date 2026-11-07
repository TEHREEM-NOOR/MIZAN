from typing import Annotated, Literal

from pydantic import Field

from app.schemas.base import StrictModel

ModelId = Annotated[str, Field(pattern=r"^[a-z][a-z0-9_.-]*$", max_length=64)]

ModelKind = Literal["native_rule_based", "camel_tools", "transformer", "llm", "other"]


class ModelMetadata(StrictModel):
    """Identifies which model or engine produced a result."""

    id: ModelId
    name: str
    kind: ModelKind
    version: str | None = None