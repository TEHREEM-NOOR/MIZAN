from pydantic import BaseModel, ConfigDict


class StrictModel(BaseModel):
    """Base for all MIZAN schemas: unknown fields are errors, not ignored."""

    model_config = ConfigDict(extra="forbid")