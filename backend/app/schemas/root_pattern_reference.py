"""M5 consolidated verbal-pattern reference inventory: schemas (MSA, LAO-sourced).

This module describes REFERENCE DATA only. It does not touch the generation,
recognition or classification engine and does not replace the T05 measure
catalogue (app.root_pattern.measures). It records what the designated source
(Learn Arabic Online, /verbal-paradigms/) says, in a form that keeps every
distinction the owner decided on:

Decision 1  Every form keeps source_form, normalized_form and an explicit
            normalization_diff. The source string is never overwritten.
Decision 2  Resembling patterns have root arity 3. A radical slot may be
            placed again (repeated_placement). That is NOT gemination
            (geminate) and NOT an additional pattern consonant
            (pattern_consonant). Three separate concepts, three separate
            fields. First occurrences of radical slots stay in order.
Decision 3  Provenance and implementation status are five independent
            dimensions (ReferenceStatus). None implies another.

Dependency boundary: this module imports only app.schemas.base.
"""

import unicodedata
from typing import Literal

from pydantic import Field, field_validator, model_validator

from app.schemas.base import StrictModel

REFERENCE_SCHEMA_VERSION = "1"

# --------------------------------------------------------------------------
# Status model (Decision 3): five independent dimensions.
# --------------------------------------------------------------------------

# 'verified_against_LAO' is the owner's value. 'owner_summary_unchecked' is a
# schema extension used ONLY where the Learn Arabic Online text itself was not
# available to this work (owner-supplied summaries). Pattern records may not
# use it (see PatternRecord).
SourceStatus = Literal["verified_against_LAO", "owner_summary_unchecked"]
# 'approved' is the owner's value for the pattern catalogue. 'not_assessed' is
# used for records the owner has not explicitly approved (rules, classes).
OwnerScopeStatus = Literal["approved", "not_assessed"]
TeacherStatus = Literal["pending"]
TranscriptionStatus = Literal["certain", "uncertain"]
EngineStatus = Literal["not_implemented"]


class ReferenceStatus(StrictModel):
    """Independent status dimensions. Never collapse into one flag.

    - Verification against Learn Arabic Online is not teacher verification.
    - Owner approval of MSA scope is not engine implementation.
    - Transcription certainty is separate from all of the above.
    """

    source: SourceStatus
    owner_scope: OwnerScopeStatus
    teacher: TeacherStatus = "pending"
    transcription: TranscriptionStatus
    engine: EngineStatus = "not_implemented"


# --------------------------------------------------------------------------
# Arabic text helpers (self-contained; no other app modules).
# --------------------------------------------------------------------------

MARK_FATHA, MARK_DAMMA, MARK_KASRA = "\u064e", "\u064f", "\u0650"
MARK_SHADDA, MARK_SUKUN = "\u0651", "\u0652"
COMBINING_MARKS = frozenset(chr(c) for c in range(0x064B, 0x0653))
SHORT_VOWEL_MARKS = frozenset({MARK_FATHA, MARK_DAMMA, MARK_KASRA})


def _is_arabic_letter(ch: str) -> bool:
    if len(ch) != 1 or ch in COMBINING_MARKS:
        return False
    return "\u0621" <= ch <= "\u064a" or ch == "\u0671"


# --------------------------------------------------------------------------
# Decision 1: source_form / normalized_form / normalization_diff.
# --------------------------------------------------------------------------

class NormalizationStep(StrictModel):
    rule_id: str = Field(min_length=1)
    before: str
    after: str

    @model_validator(mode="after")
    def _changes_something(self) -> "NormalizationStep":
        if self.before == self.after:
            raise ValueError("A normalization step must change the string.")
        return self


class CharOp(StrictModel):
    """One character-level difference between source and normalized form."""

    op: Literal["delete", "insert", "replace"]
    source_start: int = Field(ge=0)
    source_end: int = Field(ge=0)
    source_text: str
    normalized_text: str

    @model_validator(mode="after")
    def _check(self) -> "CharOp":
        if self.source_end < self.source_start:
            raise ValueError("source_end precedes source_start.")
        if len(self.source_text) != self.source_end - self.source_start:
            raise ValueError("source_text does not match the stated span.")
        if self.op == "delete" and self.normalized_text:
            raise ValueError("A delete has no normalized_text.")
        if self.op == "insert" and self.source_text:
            raise ValueError("An insert has no source_text.")
        if self.op == "replace" and not (self.source_text and self.normalized_text):
            raise ValueError("A replace needs both source_text and normalized_text.")
        return self


class NormalizationDiff(StrictModel):
    """Explicit record of every difference between source and normalized form.

    steps:      ordered rule applications, chained from the source form.
    char_ops:   the same difference as character edits on the source form.
    unresolved: anomalies that were DETECTED but deliberately NOT changed
                (no linguistic judgement is made by normalization).
    """

    policy_id: str = Field(min_length=1)
    steps: list[NormalizationStep] = Field(default_factory=list)
    char_ops: list[CharOp] = Field(default_factory=list)
    unresolved: list[str] = Field(default_factory=list)


def apply_char_ops(source: str, ops: list[CharOp]) -> str:
    """Replay character edits on a source string; raises on any mismatch."""
    out: list[str] = []
    pos = 0
    for op in sorted(ops, key=lambda o: (o.source_start, o.source_end)):
        if op.source_start < pos:
            raise ValueError("Character edits overlap.")
        if op.source_end > len(source):
            raise ValueError("Character edit runs past the end of the source form.")
        if source[op.source_start:op.source_end] != op.source_text:
            raise ValueError("Character edit does not match the source form.")
        out.append(source[pos:op.source_start])
        out.append(op.normalized_text)
        pos = op.source_end
    out.append(source[pos:])
    return "".join(out)


class FormValue(StrictModel):
    """One written form. The source string is preserved byte for byte."""

    source_form: str = Field(min_length=1)
    normalized_form: str = Field(min_length=1)
    normalization_diff: NormalizationDiff
    qualifier: str | None = None  # source parenthetical, e.g. 'intransitive'

    @model_validator(mode="after")
    def _check_diff(self) -> "FormValue":
        diff = self.normalization_diff
        current = self.source_form
        for step in diff.steps:
            if step.before != current:
                raise ValueError("Normalization steps are not chained from source_form.")
            current = step.after
        if current != self.normalized_form:
            raise ValueError("Normalization steps do not end at normalized_form.")
        if apply_char_ops(self.source_form, diff.char_ops) != self.normalized_form:
            raise ValueError("char_ops do not reproduce normalized_form from source_form.")
        if self.source_form == self.normalized_form and (diff.steps or diff.char_ops):
            raise ValueError("Identical forms must have an empty diff.")
        if self.source_form != self.normalized_form and not (diff.steps and diff.char_ops):
            raise ValueError("Differing forms need an explicit diff (steps and char_ops).")
        return self

    @property
    def is_changed(self) -> bool:
        return self.source_form != self.normalized_form


class FormCell(StrictModel):
    """One source table cell: its exact text and the forms parsed out of it."""

    source_cell: str = Field(min_length=1)
    values: list[FormValue] = Field(min_length=1)


# --------------------------------------------------------------------------
# Templates (Decision 2): separate radical, repetition, gemination, consonants.
# --------------------------------------------------------------------------

FormColumn = Literal[
    "command", "perfect", "imperfect",
    "active_participle", "passive_participle", "gerunds",
]
FORM_COLUMNS: tuple[str, ...] = (
    "command", "perfect", "imperfect",
    "active_participle", "passive_participle", "gerunds",
)

StemName = Literal[
    "perfective_active", "perfective_passive",
    "imperfective_active", "imperfective_passive", "imperative",
]
STEM_NAMES: tuple[str, ...] = (
    "perfective_active", "perfective_passive",
    "imperfective_active", "imperfective_passive", "imperative",
)
STEM_SOURCE_COLUMN: dict[str, str] = {
    "perfective_active": "perfect",
    "imperfective_active": "imperfect",
    "imperative": "command",
}

BlankReason = Literal["blank_in_source"]
TemplateUnavailableReason = Literal[
    "blank_in_source",                 # the source cell for this stem is blank
    "not_given_by_source",             # the source has no column for this stem
    "unresolved_diacritic_conflict",   # source string has an unresolvable anomaly
    "ambiguous_parse",                 # the string has more than one reading
]

Quality = Literal["a", "i", "u", "aa", "ii", "uu"]
LONG_QUALITIES = frozenset({"aa", "ii", "uu"})
LONG_VOWEL_LETTERS = {"aa": ("\u0627", "\u0649"), "ii": ("\u064a",), "uu": ("\u0648",)}
EndingMark = Literal["fatha", "kasra", "damma", "sukun"]


class TemplateElement(StrictModel):
    """One ordered element of a stem template.

    radical            a root slot (radical_index). repeated_placement places the
                       slot AGAIN; geminate doubles it. They are different and
                       cannot both be set.
    pattern_consonant  a consonant that belongs to the pattern, not the root
                       (e.g. ta, nun, waw, ya'). It may itself be geminate.
    vowel              a pattern vowel; long vowels carry their written letter.
    wasl               initial connective alif plus its vowel (elided in context).
    person_prefix      citation-form person prefix of the imperfect (M7 slot).
    citation_ending    citation-form ending mark (M7 slot).
    """

    kind: Literal[
        "radical", "pattern_consonant", "vowel",
        "wasl", "person_prefix", "citation_ending",
    ]
    radical_index: int | None = Field(default=None, ge=1, le=4)
    repeated_placement: bool = False
    geminate: bool = False
    letter: str | None = None
    vowel: Quality | None = None
    ending: EndingMark | None = None

    @model_validator(mode="after")
    def _check_kind(self) -> "TemplateElement":
        k = self.kind
        if k == "radical":
            if self.radical_index is None:
                raise ValueError("A radical element needs radical_index.")
            if self.letter or self.vowel or self.ending:
                raise ValueError("A radical element takes only radical_index, "
                                 "geminate and repeated_placement.")
            if self.geminate and self.repeated_placement:
                raise ValueError("geminate and repeated_placement are distinct; "
                                 "one element cannot be both.")
            return self
        if self.radical_index is not None or self.repeated_placement:
            raise ValueError("Only radical elements take radical_index or repeated_placement.")
        if k != "pattern_consonant" and self.geminate:
            raise ValueError("Only radical and pattern_consonant elements can be geminate.")
        if k == "pattern_consonant":
            if not self.letter or not _is_arabic_letter(self.letter):
                raise ValueError("A pattern_consonant needs one Arabic letter.")
            if self.vowel or self.ending:
                raise ValueError("A pattern_consonant takes only a letter and geminate.")
        elif k == "vowel":
            if self.vowel is None or self.ending:
                raise ValueError("A vowel element needs a vowel quality.")
            if self.vowel in LONG_QUALITIES:
                if self.letter not in LONG_VOWEL_LETTERS[self.vowel]:
                    raise ValueError("A long vowel needs its written letter.")
            elif self.letter:
                raise ValueError("A short vowel has no letter.")
        elif k == "wasl":
            if self.letter != "\u0627" or self.vowel not in ("i", "u") or self.ending:
                raise ValueError("A wasl element is alif with vowel i or u.")
        elif k == "person_prefix":
            if self.letter != "\u064a" or self.vowel not in ("a", "u") or self.ending:
                raise ValueError("A person_prefix element is ya' with vowel a or u.")
        else:  # citation_ending
            if self.ending is None or self.letter or self.vowel:
                raise ValueError("A citation_ending element needs only an ending.")
        return self


class StemTemplate(StrictModel):
    """Ordered elements of one stem, derived from a normalized source form."""

    elements: list[TemplateElement] = Field(min_length=3)
    basis: Literal["normalized_form"] = "normalized_form"

    def radical_slots(self) -> list[int]:
        return [e.radical_index for e in self.elements
                if e.kind == "radical" and not e.repeated_placement]

    def check_radicals(self, arity: int) -> None:
        """First occurrences in order 1..arity; repeats only after a first."""
        seen: set[int] = set()
        first: list[int] = []
        for e in self.elements:
            if e.kind != "radical":
                continue
            i = e.radical_index
            if i in seen:
                if not e.repeated_placement:
                    raise ValueError(f"Radical C{i} appears again without repeated_placement.")
            else:
                if e.repeated_placement:
                    raise ValueError(f"First occurrence of C{i} is marked repeated_placement.")
                seen.add(i)
                first.append(i)
        if first != list(range(1, arity + 1)):
            raise ValueError(
                f"Radical first occurrences must be {list(range(1, arity + 1))} in order; got {first}.")


class PatternStructure(StrictModel):
    """Positions summarized from the perfective_active template (kept consistent)."""

    radical_slots: list[int]
    repeated_radical_slots: list[int]
    geminated_radical_slots: list[int]
    pattern_consonants: list[str]
    geminated_pattern_consonants: list[str]


def structure_of(template: StemTemplate) -> PatternStructure:
    return PatternStructure(
        radical_slots=template.radical_slots(),
        repeated_radical_slots=[e.radical_index for e in template.elements
                                if e.kind == "radical" and e.repeated_placement],
        geminated_radical_slots=[e.radical_index for e in template.elements
                                 if e.kind == "radical" and e.geminate],
        pattern_consonants=[e.letter for e in template.elements
                            if e.kind == "pattern_consonant"],
        geminated_pattern_consonants=[e.letter for e in template.elements
                                      if e.kind == "pattern_consonant" and e.geminate],
    )


# --------------------------------------------------------------------------
# Pattern records.
# --------------------------------------------------------------------------

PatternGroup = Literal[
    "basic_triliteral",
    "general_additional_triliteral",
    "resembling_triliteral",
    "basic_quadriliteral",
    "additional_quadriliteral",
]
GROUP_ARITY: dict[str, int] = {
    "basic_triliteral": 3,
    "general_additional_triliteral": 3,
    "resembling_triliteral": 3,
    "basic_quadriliteral": 4,
    "additional_quadriliteral": 4,
}
LinkRelation = Literal["same_listed_pattern_family"]
FormIVowel = Literal["a", "i", "u"]


class SourceLocator(StrictModel):
    url: str = Field(min_length=1)
    section_heading: str = Field(min_length=1)
    table_locator: str = Field(min_length=1)
    extraction_reference: str = Field(min_length=1)


class PatternLink(StrictModel):
    """Cross-link between separate records. Links never merge records."""

    pattern_id: str
    relation: LinkRelation
    note: str = Field(min_length=1)


class FormIClass(StrictModel):
    perfect_vowel: FormIVowel
    imperfect_vowel: FormIVowel


class PatternRecord(StrictModel):
    pattern_id: str = Field(pattern=r"^(I-[1-6]|F-[IVX]+|R-\d{2}|Q-(I|II|III|IV))$")
    group: PatternGroup
    arity: int = Field(ge=3, le=4)
    source_order: int = Field(ge=1)
    english_name: str = Field(min_length=1)
    arabic_name: str | None = None
    engine_measure_id: str | None = None
    form_i_class: FormIClass | None = None
    radical_letter_map: list[str] = Field(min_length=3, max_length=4)
    abstract_pattern: FormValue | None = None
    abstract_pattern_basis: str | None = None
    forms: dict[FormColumn, FormCell]
    absent_forms: dict[FormColumn, BlankReason] = Field(default_factory=dict)
    templates: dict[StemName, StemTemplate] = Field(default_factory=dict)
    unavailable_templates: dict[StemName, TemplateUnavailableReason] = Field(default_factory=dict)
    structure: PatternStructure | None = None
    rule_ids: list[str] = Field(default_factory=list)
    links: list[PatternLink] = Field(default_factory=list)
    source_ref: SourceLocator
    status: ReferenceStatus
    transcription_notes: list[str] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)
    unresolved: list[str] = Field(default_factory=list)

    @field_validator("radical_letter_map")
    @classmethod
    def _letters(cls, value: list[str]) -> list[str]:
        if not all(_is_arabic_letter(ch) for ch in value):
            raise ValueError("radical_letter_map must hold single Arabic letters.")
        return value

    @model_validator(mode="after")
    def _check(self) -> "PatternRecord":
        if GROUP_ARITY[self.group] != self.arity:
            raise ValueError(f"Group {self.group} has root arity {GROUP_ARITY[self.group]}.")
        if len(self.radical_letter_map) != self.arity:
            raise ValueError("radical_letter_map length must equal the root arity.")
        # Group membership is fixed by the id prefix.
        prefix = {"I": "basic_triliteral", "F": "general_additional_triliteral",
                  "R": "resembling_triliteral"}
        head = self.pattern_id.split("-")[0]
        expected = prefix.get(head)
        if head == "Q":
            expected = "basic_quadriliteral" if self.pattern_id == "Q-I" else "additional_quadriliteral"
        if self.group != expected:
            raise ValueError(f"{self.pattern_id} belongs to group {expected}, not {self.group}.")
        if (self.group == "basic_triliteral") != (self.form_i_class is not None):
            raise ValueError("form_i_class is required for, and only for, basic_triliteral records.")

        # Each source column is present or explicitly absent, never both or neither.
        for col in FORM_COLUMNS:
            if (col in self.forms) == (col in self.absent_forms):
                raise ValueError(f"Column {col!r} must be exactly one of forms or absent_forms.")

        # Each stem is a template or has an explicit reason, never both or neither.
        for stem in STEM_NAMES:
            if (stem in self.templates) == (stem in self.unavailable_templates):
                raise ValueError(f"Stem {stem!r} must be exactly one of templates or "
                                 "unavailable_templates.")
        for stem, template in self.templates.items():
            template.check_radicals(self.arity)
        if self.group == "resembling_triliteral" and self.arity != 3:
            raise ValueError("Resembling patterns have root arity 3.")

        perfect = self.templates.get("perfective_active")
        if perfect is None:
            if self.structure is not None:
                raise ValueError("structure requires a perfective_active template.")
        elif self.structure != structure_of(perfect):
            raise ValueError("structure does not match the perfective_active template.")

        # Independent status: pattern records are owner-approved and LAO-sourced.
        if self.status.source != "verified_against_LAO" or self.status.owner_scope != "approved":
            raise ValueError("Pattern records carry source=verified_against_LAO and "
                             "owner_scope=approved.")
        anomalous = any(
            v.is_changed or v.normalization_diff.unresolved
            for cell in self.forms.values() for v in cell.values)
        if anomalous and self.status.transcription != "uncertain":
            raise ValueError("A record with a normalized or unresolved form must be "
                             "transcription=uncertain.")
        if self.status.transcription == "uncertain" and not self.transcription_notes:
            raise ValueError("transcription=uncertain requires transcription_notes.")
        return self


class GroupInfo(StrictModel):
    group: PatternGroup
    source_heading: str
    arity: int
    count: int = Field(ge=1)
    description: str


class TerminologyMapping(StrictModel):
    source_label: str
    mizan_field: str
    note: str


class DatasetProvenance(StrictModel):
    source_title: str
    source_url: str
    extraction_reference: str
    extraction_note: str
    retrieval_date: str | None = None
    status_basis: str
    certain_means: str


class PatternInventory(StrictModel):
    schema_version: str
    dataset_id: str
    dataset_version: str
    provenance: DatasetProvenance
    groups: list[GroupInfo]
    terminology: dict[str, TerminologyMapping]
    patterns: list[PatternRecord]

    @model_validator(mode="after")
    def _check(self) -> "PatternInventory":
        ids = [p.pattern_id for p in self.patterns]
        if len(ids) != len(set(ids)):
            raise ValueError("Pattern ids must be unique.")
        by_id = {p.pattern_id: p for p in self.patterns}
        for info in self.groups:
            members = [p for p in self.patterns if p.group == info.group]
            if len(members) != info.count:
                raise ValueError(f"Group {info.group} declares {info.count} records, "
                                 f"has {len(members)}.")
            if any(p.arity != info.arity for p in members):
                raise ValueError(f"Group {info.group} arity mismatch.")
        if {g.group for g in self.groups} != {p.group for p in self.patterns}:
            raise ValueError("Every group must be declared and non-empty.")
        orders = [p.source_order for p in self.patterns]
        if len(orders) != len(set(orders)):
            raise ValueError("source_order must be unique.")
        for p in self.patterns:
            for link in p.links:
                other = by_id.get(link.pattern_id)
                if other is None or other.pattern_id == p.pattern_id:
                    raise ValueError(f"{p.pattern_id} links to an unknown or own record.")
                if not any(back.pattern_id == p.pattern_id for back in other.links):
                    raise ValueError(f"Link {p.pattern_id} -> {other.pattern_id} is not symmetric.")
        return self


# --------------------------------------------------------------------------
# Root classification inventory.
# --------------------------------------------------------------------------

EngineProperty = Literal["assimilated", "hollow", "defective", "geminate", "hamzated"]


class RootClassExample(StrictModel):
    word: FormValue
    root: list[str] = Field(min_length=3, max_length=4)
    note: str = Field(min_length=1)


class RootClassRecord(StrictModel):
    class_id: str = Field(pattern=r"^RCL-[A-Z_]+$")
    arabic_name: str = Field(min_length=1)
    english_name: str = Field(min_length=1)
    structural_condition: str = Field(min_length=1)
    positions: list[int] = Field(default_factory=list)  # radical positions involved
    engine_properties: list[EngineProperty] = Field(default_factory=list)
    engine_support: Literal["direct", "derived_from_properties", "no_properties_required"]
    exclusive: Literal[False] = False
    examples: list[RootClassExample] = Field(default_factory=list)
    notes: list[str] = Field(default_factory=list)
    source_ref: SourceLocator
    status: ReferenceStatus


class RootClassInventory(StrictModel):
    schema_version: str
    dataset_id: str
    dataset_version: str
    classes: list[RootClassRecord]

    @model_validator(mode="after")
    def _check(self) -> "RootClassInventory":
        ids = [c.class_id for c in self.classes]
        if len(ids) != len(set(ids)):
            raise ValueError("Root class ids must be unique.")
        return self


# --------------------------------------------------------------------------
# Morphophonological rule inventory.
# --------------------------------------------------------------------------

RuleFamily = Literal[
    "hamza", "assimilated", "hollow", "deficient",
    "doubled_geminate", "lafeef", "paradigm_specific",
]
RuleKind = Literal["alternation", "lexical_tendency", "restriction", "classification_note"]
RuleScope = Literal["M5", "M6", "M7", "derived_nouns_reference"]
ExtractionStatus = Literal[
    "extracted_from_supplied_reference",
    "summary_only",
    "pending_source_extraction",
]
OperationName = Literal[
    "vowel_transfer", "weak_radical_deletion", "weak_to_ta", "assimilation",
    "gemination", "compensatory_ta_formation", "ta_deletion",
    "hamza_deletion", "alif_to_waw", "joining_hamza", "ta_to_emphatic_ta",
    "merger", "undo_gemination", "optional_simplification", "optional_yaa_conversion",
]
OperationTarget = Literal[
    "C1", "C2", "C3", "C4", "pattern_consonant", "pattern_vowel",
    "pattern_hamza", "verbal_noun", "stem_prefix", "stem",
]
OrderingBasis = Literal["stated_in_source_text", "not_stated"]


class RuleOperation(StrictModel):
    """order is set only when the source text states a sequence; otherwise None."""

    order: int | None = Field(default=None, ge=1)
    operation: OperationName
    target: OperationTarget


class RuleOrdering(StrictModel):
    basis: OrderingBasis
    depends_on: list[str] = Field(default_factory=list)
    note: str | None = None


class RuleException(StrictModel):
    text: str = Field(min_length=1)
    source_text: str | None = None  # exact source string, if one is cited


class RuleExample(StrictModel):
    source_text: str = Field(min_length=1)  # exactly as it appears in the extraction
    underlying: FormValue | None = None
    result: FormValue | None = None
    note: str | None = None
    transcription: TranscriptionStatus


class RuleRecord(StrictModel):
    rule_id: str = Field(pattern=r"^MR-[A-Z0-9]+-\d{2}$")
    arabic_name: str | None = None
    english_name: str = Field(min_length=1)
    family: RuleFamily
    kind: RuleKind
    description: str = Field(min_length=1)
    preconditions: list[str] = Field(default_factory=list)
    affected_positions: list[Literal["C1", "C2", "C3", "C4"]] = Field(default_factory=list)
    underlying_form: FormValue | None = None
    resulting_form: FormValue | None = None
    required_environment: list[str] = Field(default_factory=list)
    affected_pattern_ids: list[str] = Field(default_factory=list)
    affected_stem_categories: list[StemName] = Field(default_factory=list)
    related_root_classes: list[str] = Field(default_factory=list)
    operations: list[RuleOperation] = Field(default_factory=list)
    exceptions: list[RuleException] = Field(default_factory=list)
    ordering: RuleOrdering
    examples: list[RuleExample] = Field(default_factory=list)
    scope: list[RuleScope] = Field(min_length=1)
    scope_note: str = Field(min_length=1)
    source_ref: SourceLocator
    status: ReferenceStatus
    unresolved: list[str] = Field(default_factory=list)

    @model_validator(mode="after")
    def _check(self) -> "RuleRecord":
        orders = [o.order for o in self.operations]
        if self.ordering.basis == "stated_in_source_text":
            if self.operations and (None in orders or orders != sorted(orders)
                                    or len(orders) != len(set(orders))):
                raise ValueError("Stated ordering needs unique ascending operation orders.")
        elif any(o is not None for o in orders):
            raise ValueError("Operation orders may be set only when the source states a sequence.")
        if self.status.transcription == "uncertain" and not self.unresolved:
            raise ValueError("transcription=uncertain requires unresolved notes.")
        return self


class FamilyInfo(StrictModel):
    family: RuleFamily
    arabic_name: str | None = None
    english_name: str
    extraction_status: ExtractionStatus
    note: str = Field(min_length=1)


class RuleInventory(StrictModel):
    schema_version: str
    dataset_id: str
    dataset_version: str
    families: list[FamilyInfo]
    rules: list[RuleRecord]

    @model_validator(mode="after")
    def _check(self) -> "RuleInventory":
        ids = [r.rule_id for r in self.rules]
        if len(ids) != len(set(ids)):
            raise ValueError("Rule ids must be unique.")
        known = set(ids)
        declared = {f.family for f in self.families}
        if len(declared) != len(self.families):
            raise ValueError("Rule families must be declared once each.")
        for rule in self.rules:
            if rule.family not in declared:
                raise ValueError(f"{rule.rule_id} uses undeclared family {rule.family}.")
            for dep in rule.ordering.depends_on:
                if dep not in known or dep == rule.rule_id:
                    raise ValueError(f"{rule.rule_id} depends on unknown or own rule {dep!r}.")
        return self


def nfc_stable(text: str) -> bool:
    """True if Unicode NFC would leave the string unchanged (diagnostic only)."""
    return unicodedata.normalize("NFC", text) == text