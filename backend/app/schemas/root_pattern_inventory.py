
"""M5-T05 measure inventory schema.

Catalogue metadata distinguishes linguistic variety, MSA evidence status,
and engine eligibility. Linguistic templates and operations remain
unverified until source-checked.
"""

from typing import Literal

from pydantic import Field, model_validator

from app.schemas.base import StrictModel
from app.schemas.provenance import Provenance
from app.schemas.root_pattern import MeasureDefinition, StemType


MeasureVariety = Literal["msa", "archaic_poetic"]

MSAStatus = Literal[
    "provisional",
    "rare_attested",
    "not_established",
]


class SurfaceOperation(StrictModel):
    """A documented or provisional operation applied to specified stem types."""

    operation: Literal["initial_epenthesis"]
    stem_types: list[StemType] = Field(min_length=1)
    description: str = Field(min_length=1)
    provenance: Provenance

    @model_validator(mode="after")
    def _check_stem_types(self) -> "SurfaceOperation":
        if len(self.stem_types) != len(set(self.stem_types)):
            raise ValueError("Surface operation stem types must be unique.")
        return self


class MeasureEntry(StrictModel):
    """One measure in the linguistic catalogue and its engine status."""

    definition: MeasureDefinition
    variety: MeasureVariety = "msa"
    msa_status: MSAStatus = "provisional"
    engine_enabled: bool = False

    surface_operations: list[SurfaceOperation] = Field(default_factory=list)
    unresolved: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)
    all_rules_unverified: bool = True

    @model_validator(mode="after")
    def _check_consistency(self) -> "MeasureEntry":
        available_types = set(self.definition.templates)

        for operation in self.surface_operations:
            missing = set(operation.stem_types) - available_types
            if missing:
                raise ValueError(
                    "Surface operation references unavailable stem types: "
                    + ", ".join(sorted(missing))
                )

        if self.engine_enabled and self.all_rules_unverified:
            raise ValueError(
                "An entry with unverified rules cannot be enabled in the engine."
            )

        if self.msa_status == "not_established" and self.engine_enabled:
            raise ValueError(
                "A measure not established for MSA cannot be engine-enabled."
            )

        if (
            self.variety == "archaic_poetic"
            and self.msa_status != "not_established"
        ):
            raise ValueError(
                "Archaic or poetic entries must be marked as not established for MSA."
            )

        return self
