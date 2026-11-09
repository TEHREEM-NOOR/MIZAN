"""M5 root-and-pattern contracts (T03 PROPOSAL, not wired into the app).

MSA only. Every record that carries linguistic content must carry a
Provenance, and nothing here is source_checked.

Design stance (representation-neutral):
  - A StemTemplate is a flat, ordered list of elements (radical slots,
    vowel slots, affixes). It does NOT assert a tier model (CV/vocalism)
    or a moraic model. Either can be layered on later by an adapter.
  - Radicals are Arabic letters (canonical). Transliteration is display only.
  - Vowels are abstract quality labels, not Arabic diacritics. Mapping to
    diacritics belongs to the orthography layer.
  - No hamza or weak-letter normalization happens here.

Name note: M4 already uses "pattern" for syllable patterns, so M5 uses
"measure" and "template" and must not reuse M4 names.
"""

import re
from typing import Literal

from pydantic import Field, field_validator, model_validator

from app.schemas.arabic import is_arabic_letter
from app.schemas.base import StrictModel
from app.schemas.profile import ProfileId
from app.schemas.provenance import Provenance

SCHEMA_VERSION = "1"

# Triliteral I-XV and quadriliteral QI-QIV. A valid id is not a supported
# measure: support is decided by the measure inventory, not by this regex.
MEASURE_ID_PATTERN = re.compile(
    r"^(Q(I|II|III|IV)|(I|II|III|IV|V|VI|VII|VIII|IX|X|XI|XII|XIII|XIV|XV))$"
)

RootClass = Literal[
    "unclassified", "sound", "assimilated", "hollow",
    "defective", "geminate", "hamzated", "doubly_weak",
]
StemType = Literal[
    "perfective_active", "perfective_passive",
    "imperfective_active", "imperfective_passive", "imperative",
]
VowelQuality = Literal["a", "i", "u", "aa", "ii", "uu", "lexical"]
Severity = Literal["error", "warning"]


class Root(StrictModel):
    """An ordered list of radicals. Order and identity are explicit."""

    radicals: list[str]
    root_class: RootClass = "unclassified"  # classification logic is T04
    profile: ProfileId = "msa"

    @field_validator("radicals")
    @classmethod
    def _check_radicals(cls, value: list[str]) -> list[str]:
        if len(value) not in (3, 4):
            raise ValueError("A root must have 3 or 4 radicals.")
        for radical in value:
            if len(radical) != 1 or not is_arabic_letter(radical):
                raise ValueError("Each radical must be a single Arabic letter.")
        return value

    @property
    def arity(self) -> int:
        return len(self.radicals)

class TemplateElement(StrictModel):
    kind: Literal["radical", "vowel", "affix", "template_consonant"]
    radical_index: int | None = Field(default=None, ge=1, le=4)
    geminate: bool = False            # radical only: this slot is geminated
    repeated_placement: bool = False  # radical only: C(n) placed again; NOT gemination
    vowel: VowelQuality | None = None
    affix: str | None = None          # encoded as an affix (unverified encoding choice)
    consonant: str | None = None      # consonantal template material, no affix claim

    @model_validator(mode="after")
    def _check_kind(self) -> "TemplateElement":
        if self.kind == "radical":
            if self.radical_index is None or self.vowel or self.affix or self.consonant:
                raise ValueError("A radical element needs only radical_index.")
            if self.geminate and self.repeated_placement:
                raise ValueError(
                    "geminate and repeated_placement are distinct; one element cannot be both."
                )
            return self
        if self.radical_index is not None or self.geminate or self.repeated_placement:
            raise ValueError(
                "Only radical elements take radical_index, geminate or repeated_placement."
            )
        if self.kind == "vowel":
            if self.vowel is None or self.affix or self.consonant:
                raise ValueError("A vowel element needs only a vowel.")
        elif self.kind == "affix":
            if not self.affix or self.vowel or self.consonant:
                raise ValueError("An affix element needs only an affix.")
            if not all(is_arabic_letter(ch) for ch in self.affix):
                raise ValueError("An affix must consist of Arabic letters.")
        else:  # template_consonant
            if not self.consonant or self.vowel or self.affix:
                raise ValueError("A template_consonant element needs only a consonant.")
            if not all(is_arabic_letter(ch) for ch in self.consonant):
                raise ValueError("A template consonant must consist of Arabic letters.")
        return self


class StemTemplate(StrictModel):
    measure_id: str
    stem_type: StemType
    elements: list[TemplateElement] = Field(min_length=3)

    @field_validator("measure_id")
    @classmethod
    def _check_measure(cls, value: str) -> str:
        if not MEASURE_ID_PATTERN.match(value):
            raise ValueError(f"Invalid measure id: {value!r}.")
        return value

    @model_validator(mode="after")
    def _check_radicals(self) -> "StemTemplate":
        expected = list(range(1, (4 if self.measure_id.startswith("Q") else 3) + 1))
        seen: set[int] = set()
        first_order: list[int] = []
        indices: list[int] = []
        for element in self.elements:
            if element.kind != "radical":
                continue
            index = element.radical_index
            indices.append(index)
            if index in seen:
                if not element.repeated_placement:
                    first_order.append(-index)   # forces the error below
            else:
                if element.repeated_placement:
                    first_order.append(-index)
                seen.add(index)
                first_order.append(index)
        if first_order != expected:
            raise ValueError(
                f"Radical slots must be {expected} in order, each exactly once "
                f"unless marked repeated_placement; got {indices}."
            )
        return self


class MeasureDefinition(StrictModel):
    measure_id: str
    templates: dict[StemType, StemTemplate] = Field(default_factory=dict)
    provenance: Provenance
    profile: ProfileId = "msa"
    schema_version: str = SCHEMA_VERSION

    @field_validator("measure_id")
    @classmethod
    def _check_measure(cls, value: str) -> str:
        if not MEASURE_ID_PATTERN.match(value):
            raise ValueError(f"Invalid measure id: {value!r}.")
        return value

    @property
    def arity(self) -> int:
        return 4 if self.measure_id.startswith("Q") else 3

    @model_validator(mode="after")
    def _check_templates(self) -> "MeasureDefinition":
        for stem_type, template in self.templates.items():
            if template.measure_id != self.measure_id or template.stem_type != stem_type:
                raise ValueError("Template key does not match its measure or stem type.")
        return self


class RuleApplication(StrictModel):
    """One recorded step that changed the output (for explanation)."""

    step: int = Field(ge=1)
    rule_id: str = Field(min_length=1)
    description: str = Field(min_length=1)
    before: str
    after: str


class ValidationIssue(StrictModel):
    code: str = Field(min_length=1)
    message: str = Field(min_length=1)
    severity: Severity = "error"


class DerivedStem(StrictModel):
    """Underlying and surface forms are kept separate."""

    root: Root
    measure_id: str
    stem_type: StemType
    underlying: str = Field(min_length=1)
    surface: str = Field(min_length=1)
    operations: list[RuleApplication] = Field(default_factory=list)

    @model_validator(mode="after")
    def _check(self) -> "DerivedStem":
        if not MEASURE_ID_PATTERN.match(self.measure_id):
            raise ValueError(f"Invalid measure id: {self.measure_id!r}.")
        if (4 if self.measure_id.startswith("Q") else 3) != self.root.arity:
            raise ValueError("Root arity does not match the measure.")
        if not self.operations and self.surface != self.underlying:
            raise ValueError("Surface differs from underlying but no operation is recorded.")
        return self


class StemResult(StrictModel):
    """Structured success or failure, following the M4 convention."""

    success: bool
    stem: DerivedStem | None = None
    issues: list[ValidationIssue] = Field(default_factory=list)
    notice: str
    all_rules_unverified: bool = True
    schema_version: str = SCHEMA_VERSION

    @model_validator(mode="after")
    def _check(self) -> "StemResult":
        has_error = any(i.severity == "error" for i in self.issues)
        if self.success and (self.stem is None or has_error):
            raise ValueError("A successful result needs a stem and no error issues.")
        if not self.success and (self.stem is not None or not has_error):
            raise ValueError("A failed result needs no stem and at least one error issue.")
        return self