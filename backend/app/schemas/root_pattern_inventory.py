"""M5-T05 measure inventory schema (MSA, all content unverified)."""

from pydantic import Field

from app.schemas.base import StrictModel
from app.schemas.root_pattern import MeasureDefinition


class MeasureEntry(StrictModel):
    """A measure definition plus what is known to be missing or uncertain."""

    definition: MeasureDefinition
    # True when the underlying perfective stem starts with a consonant cluster,
    # so a surface form needs an epenthetic initial vowel (Ch. 5 states this for
    # measure VII only; VIII-X follow by analogy and are an interpretation).
    initial_epenthesis: bool = False
    unresolved: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)
    all_rules_unverified: bool = True