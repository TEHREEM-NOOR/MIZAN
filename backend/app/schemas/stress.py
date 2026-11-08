"""Stress schemas (M4-T07). MSA only."""

from typing import Literal

from pydantic import Field, model_validator

from app.schemas.base import StrictModel
from app.schemas.phonotactics import PhonotacticIssue, PronunciationForm
from app.schemas.profile import ProfileId
from app.schemas.provenance import Provenance, VerificationStatus
from app.schemas.syllabification import InputKind
from app.schemas.syllable import SyllabifiedWord, SyllablePattern, SyllablePosition
from app.schemas.weight_clusters import WeightClass

SCHEMA_VERSION = "1"

StressStatus = Literal["assigned", "no_rule_available", "failed"]


class StressRule(StrictModel):
    rule_id: str = Field(pattern=r"^ST-\d{2}$")
    kind: Literal["assignment", "scope"]
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    inference: bool
    profile: ProfileId = "msa"
    provenance: Provenance
    schema_version: str = SCHEMA_VERSION


class StressSyllable(StrictModel):
    index: int = Field(ge=0)
    position: SyllablePosition
    pattern: SyllablePattern
    weight: WeightClass
    stressed: bool
    reason: str = Field(min_length=1)


class StressStep(StrictModel):
    rule_id: str
    message: str = Field(min_length=1)
    inference: bool = False
    verification: VerificationStatus = "unverified"


class StressResult(StrictModel):
    status: StressStatus
    input_kind: InputKind
    input_text: str | None = None
    profile: ProfileId = "msa"
    form: PronunciationForm
    sound_ids: list[str] = Field(default_factory=list)
    word: SyllabifiedWord | None = None
    ipa: str | None = None
    marked_ipa: str | None = None
    stressed_index: int | None = Field(default=None, ge=0)
    rule_id: str | None = None
    syllables: list[StressSyllable] = Field(default_factory=list)
    steps: list[StressStep] = Field(default_factory=list)
    issues: list[PhonotacticIssue] = Field(default_factory=list)
    warnings: list[str] = Field(default_factory=list)
    inference_rules_used: list[str] = Field(default_factory=list)
    not_implemented: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)
    notice: str
    all_rules_unverified: bool = True
    schema_version: str = SCHEMA_VERSION

    @model_validator(mode="after")
    def _check(self) -> "StressResult":
        has_error = any(i.severity == "error" for i in self.issues)
        if self.status == "failed":
            if self.word is not None or not has_error:
                raise ValueError("A failed result has no word and needs an error issue.")
            return self
        if self.word is None or has_error:
            raise ValueError("A non-failed result needs a word and no error issues.")
        if self.status == "assigned":
            if self.stressed_index is None or self.rule_id is None:
                raise ValueError("An assigned result needs stressed_index and rule_id.")
            marked = [s.index for s in self.syllables if s.stressed]
            if marked != [self.stressed_index]:
                raise ValueError("Exactly the stressed_index syllable must be stressed.")
        else:
            if self.stressed_index is not None or self.rule_id is not None:
                raise ValueError("no_rule_available results carry no stress.")
            if any(s.stressed for s in self.syllables):
                raise ValueError("no_rule_available results must not mark a syllable.")
        return self
