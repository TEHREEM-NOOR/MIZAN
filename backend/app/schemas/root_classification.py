"""M5-T04 root-classification schemas (MSA, all rules unverified).

A classification is derived from radical identity only. It does not
imply that any word built from the root exists.
"""

from typing import Literal

from pydantic import Field, model_validator

from app.schemas.base import StrictModel
from app.schemas.provenance import Provenance
from app.schemas.root_pattern import SCHEMA_VERSION, RootClass, ValidationIssue

RootProperty = Literal["assimilated", "hollow", "defective", "geminate", "hamzated"]


class ClassificationRule(StrictModel):
    rule_id: str = Field(pattern=r"^RC-\d{2}$")
    title: str = Field(min_length=1)
    description: str = Field(min_length=1)
    provenance: Provenance


class RootClassification(StrictModel):
    success: bool
    radicals: list[str]
    arity: int = Field(ge=3, le=4)
    root_class: RootClass
    properties: list[RootProperty] = Field(default_factory=list)
    weak_positions: list[int] = Field(default_factory=list)
    hamza_positions: list[int] = Field(default_factory=list)
    is_mixed: bool = False
    rules_applied: list[str] = Field(default_factory=list)
    issues: list[ValidationIssue] = Field(default_factory=list)
    notice: str
    all_rules_unverified: bool = True
    schema_version: str = SCHEMA_VERSION

    @model_validator(mode="after")
    def _check(self) -> "RootClassification":
        has_error = any(i.severity == "error" for i in self.issues)
        if has_error and (self.success or self.root_class != "unclassified"):
            raise ValueError("An error issue means failure and an unclassified root.")
        if not self.success and not has_error:
            raise ValueError("A failed classification needs at least one error issue.")
        if self.is_mixed and self.root_class != "unclassified":
            raise ValueError("A mixed root has the summary class 'unclassified'.")
        return self