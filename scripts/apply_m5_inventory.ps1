# apply_m5_inventory.ps1
# Creates the M5 consolidated inventory files in the MIZAN repo. ASCII only.
# Run from the repo root (the folder that contains backend\ and docs\):
#   powershell -ExecutionPolicy Bypass -File .\apply_m5_inventory.ps1
# It does NOT commit, push, merge or tag, and it does not edit any existing
# source or test file. It only creates new files and appends one marked block
# to two existing docs. Re-running is safe: existing files are never overwritten.
$ErrorActionPreference = 'Stop'
$root = (Get-Location).Path
if (-not (Test-Path (Join-Path $root 'backend\app\root_pattern\measures.py'))) {
    throw "Run this from the MIZAN repo root (backend\app\root_pattern\measures.py not found here)."
}
$utf8 = New-Object System.Text.UTF8Encoding($false)
$created = New-Object System.Collections.ArrayList
$skipped = New-Object System.Collections.ArrayList

function Resolve-Target([string]$rel) {
    $p = Join-Path $root ($rel -replace '/', '\')
    $dir = Split-Path $p -Parent
    if (-not (Test-Path $dir)) { New-Item -ItemType Directory -Path $dir -Force | Out-Null }
    return $p
}
function Write-NewText([string]$rel, [string]$text) {
    $p = Resolve-Target $rel
    if (Test-Path $p) { [void]$skipped.Add($rel); return }
    [System.IO.File]::WriteAllText($p, ($text -replace "`r`n", "`n"), $utf8)
    [void]$created.Add($rel)
}
function Write-NewGzip([string]$rel, [string]$b64) {
    $p = Resolve-Target $rel
    if (Test-Path $p) { [void]$skipped.Add($rel); return }
    $bytes = [Convert]::FromBase64String(($b64 -replace '\s', ''))
    $ms = New-Object System.IO.MemoryStream(, $bytes)
    $gz = New-Object System.IO.Compression.GZipStream($ms, [System.IO.Compression.CompressionMode]::Decompress)
    $out = New-Object System.IO.MemoryStream
    $gz.CopyTo($out); $gz.Dispose()
    [System.IO.File]::WriteAllBytes($p, $out.ToArray())
    [void]$created.Add($rel)
}
function Add-Block([string]$rel, [string]$text, [string]$marker) {
    $p = Join-Path $root ($rel -replace '/', '\')
    if (-not (Test-Path $p)) { throw "Expected existing file not found: $rel" }
    $current = [System.IO.File]::ReadAllText($p, $utf8)
    if ($current.Contains($marker)) { [void]$skipped.Add("$rel (already has block)"); return }
    $nl = if ($current.Contains("`r`n")) { "`r`n" } else { "`n" }
    $add = ($text -replace "`r`n", "`n") -replace "`n", $nl
    [System.IO.File]::AppendAllText($p, $add + $nl, $utf8)
    [void]$created.Add("$rel (block appended)")
}

# ---- backend/app/schemas/root_pattern_reference.py
Write-NewText 'backend/app/schemas/root_pattern_reference.py' @'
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
'@

# ---- backend/app/root_pattern/reference/__init__.py
Write-NewText 'backend/app/root_pattern/reference/__init__.py' @'
"""M5 consolidated verbal-pattern reference inventory (MSA, LAO-sourced).

Reference DATA and the small tools that read and check it. Nothing here
generates, recognizes or classifies; the engine modules are untouched.
"""
'@

# ---- backend/app/root_pattern/reference/normalization.py
Write-NewText 'backend/app/root_pattern/reference/normalization.py' @'
"""Mechanical, orthographic normalization with an explicit diff (Decision 1).

Policy MZN-NORM-1 makes NO linguistic judgement:

  N1  duplicate_mark_removal  A run of the SAME combining mark repeated on one
      letter (two fathas, two sukuns, two shaddas) is reduced to one.

Anything else that looks wrong is DETECTED and reported in
`normalization_diff.unresolved`, but the text is left as it is:

  conflicting_short_vowels  two different short vowels on one letter. Which
      one is meant is a linguistic question, so no choice is made.

The source string is never changed; it is stored beside the result.
"""

import difflib
from dataclasses import dataclass

from app.schemas.root_pattern_reference import (
    COMBINING_MARKS,
    SHORT_VOWEL_MARKS,
    CharOp,
    FormValue,
    NormalizationDiff,
    NormalizationStep,
)

POLICY_ID = "MZN-NORM-1"
RULE_DUPLICATE_MARK = "N1-duplicate_mark_removal"


def clusters(text: str) -> list[tuple[str, list[str]]]:
    """Split into (base character, [combining marks]) clusters."""
    out: list[tuple[str, list[str]]] = []
    for ch in text:
        if ch in COMBINING_MARKS and out:
            out[-1][1].append(ch)
        else:
            out.append((ch, []))
    return out


def _dedupe_marks(text: str) -> str:
    result: list[str] = []
    for base, marks in clusters(text):
        kept: list[str] = []
        for mark in marks:
            if not kept or kept[-1] != mark:
                kept.append(mark)
        result.append(base + "".join(kept))
    return "".join(result)


def detect_unresolved(text: str) -> list[str]:
    """Anomalies that are reported but never changed."""
    found: list[str] = []
    for index, (base, marks) in enumerate(clusters(text)):
        shorts = [m for m in marks if m in SHORT_VOWEL_MARKS]
        if len(set(shorts)) > 1:
            codes = " ".join(f"U+{ord(m):04X}" for m in marks)
            found.append(
                f"conflicting_short_vowels at cluster {index} (letter U+{ord(base):04X}): "
                f"marks {codes}; not resolved")
    return found


def char_ops(source: str, normalized: str) -> list[CharOp]:
    ops: list[CharOp] = []
    matcher = difflib.SequenceMatcher(None, source, normalized, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        ops.append(CharOp(
            op={"delete": "delete", "insert": "insert", "replace": "replace"}[tag],
            source_start=i1, source_end=i2,
            source_text=source[i1:i2], normalized_text=normalized[j1:j2]))
    return ops


@dataclass(frozen=True)
class NormalizationResult:
    normalized: str
    diff: NormalizationDiff


def normalize(source_form: str) -> NormalizationResult:
    steps: list[NormalizationStep] = []
    current = source_form
    deduped = _dedupe_marks(current)
    if deduped != current:
        steps.append(NormalizationStep(rule_id=RULE_DUPLICATE_MARK, before=current, after=deduped))
        current = deduped
    diff = NormalizationDiff(
        policy_id=POLICY_ID,
        steps=steps,
        char_ops=char_ops(source_form, current) if steps else [],
        unresolved=detect_unresolved(current),
    )
    return NormalizationResult(normalized=current, diff=diff)


def make_form_value(source_form: str, qualifier: str | None = None) -> FormValue:
    result = normalize(source_form)
    return FormValue(
        source_form=source_form,
        normalized_form=result.normalized,
        normalization_diff=result.diff,
        qualifier=qualifier,
    )
'@

# ---- backend/app/root_pattern/reference/templates.py
Write-NewText 'backend/app/root_pattern/reference/templates.py' @'
"""Derive stem templates from normalized source forms, and render them back.

parse_template reads ONE vocalized form (a normalized_form) and the record's
radical_letter_map and returns an ordered StemTemplate. It refuses (raises
TemplateParseError) whenever a string has more than one reading, instead of
choosing one. render_template does the reverse, so tests can check that a
template and the source form it came from agree (modulo explicit sukun marks
and marks written on alif, see comparison_key).

These are dataset authoring/validation tools. They are not the generation or
recognition engine and do not import it.
"""

from app.root_pattern.reference.normalization import clusters
from app.schemas.root_pattern_reference import (
    LONG_QUALITIES,
    LONG_VOWEL_LETTERS,
    MARK_DAMMA,
    MARK_FATHA,
    MARK_KASRA,
    MARK_SHADDA,
    MARK_SUKUN,
    SHORT_VOWEL_MARKS,
    StemTemplate,
    TemplateElement,
)

ALIF, ALIF_MAKSURA, YA, WAW = "\u0627", "\u0649", "\u064a", "\u0648"

_MARK_TO_VOWEL = {MARK_FATHA: "a", MARK_KASRA: "i", MARK_DAMMA: "u"}
_MARK_TO_ENDING = {MARK_FATHA: "fatha", MARK_KASRA: "kasra", MARK_DAMMA: "damma"}
_VOWEL_TO_MARK = {"a": MARK_FATHA, "i": MARK_KASRA, "u": MARK_DAMMA,
                  "aa": MARK_FATHA, "ii": MARK_KASRA, "uu": MARK_DAMMA}
_ENDING_TO_MARK = {"fatha": MARK_FATHA, "kasra": MARK_KASRA,
                   "damma": MARK_DAMMA, "sukun": MARK_SUKUN}


class TemplateParseError(ValueError):
    """The form has no single unambiguous reading."""


def _last_short_vowel(elements: list[TemplateElement]) -> str | None:
    if elements and elements[-1].kind == "vowel" and elements[-1].vowel in ("a", "i", "u"):
        return elements[-1].vowel
    return None


def parse_template(form: str, stem: str, radical_letters: list[str]) -> StemTemplate:
    arity = len(radical_letters)
    cl = clusters(form)
    if not cl:
        raise TemplateParseError("Empty form.")
    elements: list[TemplateElement] = []
    next_new = 0
    start = 0

    if stem == "imperfective_active":
        base, marks = cl[0]
        if base != YA or len(marks) != 1 or marks[0] not in (MARK_FATHA, MARK_DAMMA):
            raise TemplateParseError("Imperfect form does not start with ya' plus a or u.")
        elements.append(TemplateElement(kind="person_prefix", letter=YA,
                                        vowel=_MARK_TO_VOWEL[marks[0]]))
        start = 1

    for idx in range(start, len(cl)):
        base, marks = cl[idx]
        last = idx == len(cl) - 1
        shorts = [m for m in marks if m in SHORT_VOWEL_MARKS]
        if len(set(shorts)) > 1:
            raise TemplateParseError(f"Conflicting vowels on cluster {idx}.")
        short = shorts[0] if shorts else None
        shadda = MARK_SHADDA in marks
        sukun = MARK_SUKUN in marks
        plain = short is None and not shadda  # no vowel, no gemination (sukun allowed)

        if idx == start and stem != "imperfective_active" and base == ALIF \
                and short in (MARK_KASRA, MARK_DAMMA) and not shadda:
            elements.append(TemplateElement(kind="wasl", letter=ALIF,
                                            vowel=_MARK_TO_VOWEL[short]))
            continue

        if base in (ALIF, ALIF_MAKSURA) and not shadda and not sukun \
                and short in (None, MARK_FATHA):
            if _last_short_vowel(elements) != "a":
                raise TemplateParseError(f"Long a at cluster {idx} does not follow a fatha.")
            elements[-1] = TemplateElement(kind="vowel", vowel="aa", letter=base)
            continue

        if base in (YA, WAW) and plain and elements:
            prev = _last_short_vowel(elements)
            if base == YA and prev == "i":
                elements[-1] = TemplateElement(kind="vowel", vowel="ii", letter=YA)
                continue
            if base == WAW and prev == "u":
                elements[-1] = TemplateElement(kind="vowel", vowel="uu", letter=WAW)
                continue
            if prev is not None and not (prev == "a" and sukun):
                raise TemplateParseError(
                    f"{base!r} after vowel {prev!r} at cluster {idx} has more than one reading.")

        # A consonant: radical (first or repeated) or pattern consonant.
        element: TemplateElement
        if next_new < arity and base == radical_letters[next_new]:
            element = TemplateElement(kind="radical", radical_index=next_new + 1, geminate=shadda)
            next_new += 1
        elif base in radical_letters[:next_new]:
            if shadda:
                raise TemplateParseError("A repeated radical with shadda is ambiguous.")
            index = max(j for j in range(next_new) if radical_letters[j] == base) + 1
            element = TemplateElement(kind="radical", radical_index=index,
                                      repeated_placement=True)
        else:
            element = TemplateElement(kind="pattern_consonant", letter=base, geminate=shadda)
        elements.append(element)

        if last:
            if short is not None:
                elements.append(TemplateElement(kind="citation_ending",
                                                ending=_MARK_TO_ENDING[short]))
            elif sukun:
                elements.append(TemplateElement(kind="citation_ending", ending="sukun"))
        elif short is not None:
            elements.append(TemplateElement(kind="vowel", vowel=_MARK_TO_VOWEL[short]))

    template = StemTemplate(elements=elements)
    template.check_radicals(arity)
    return template


def render_template(template: StemTemplate, radical_letters: list[str]) -> str:
    """Render a template as vocalized Arabic (marks are canonical, not source order)."""
    cl: list[tuple[str, list[str]]] = []

    def add(letter: str, *marks: str) -> None:
        cl.append((letter, list(marks)))

    def mark(m: str) -> None:
        if not cl:
            raise ValueError("A vowel or ending needs a preceding letter.")
        cl[-1][1].append(m)

    for e in template.elements:
        if e.kind == "wasl":
            add(e.letter, _VOWEL_TO_MARK[e.vowel])
        elif e.kind == "person_prefix":
            add(e.letter, _VOWEL_TO_MARK[e.vowel])
        elif e.kind == "radical":
            add(radical_letters[e.radical_index - 1], *([MARK_SHADDA] if e.geminate else []))
        elif e.kind == "pattern_consonant":
            add(e.letter, *([MARK_SHADDA] if e.geminate else []))
        elif e.kind == "vowel":
            mark(_VOWEL_TO_MARK[e.vowel])
            if e.vowel in LONG_QUALITIES:
                add(e.letter)
        else:  # citation_ending
            mark(_ENDING_TO_MARK[e.ending])
    return "".join(base + "".join(marks) for base, marks in cl)


def comparison_key(form: str) -> list[tuple[str, frozenset[str]]]:
    """Order-insensitive form key for template/source checks.

    Ignores two orthographic conventions only: explicit sukun marks, and any
    mark written on alif / alif maqsura. Everything else must agree.
    """
    key: list[tuple[str, frozenset[str]]] = []
    for base, marks in clusters(form):
        kept = frozenset(m for m in marks if m != MARK_SUKUN)
        if base in (ALIF, ALIF_MAKSURA):
            kept = frozenset()
        key.append((base, kept))
    return key


def long_letters_ok() -> bool:  # small self-check used by tests
    return all(isinstance(v, tuple) for v in LONG_VOWEL_LETTERS.values())
'@

# ---- backend/app/root_pattern/reference/loader.py
Write-NewText 'backend/app/root_pattern/reference/loader.py' @'
"""Load the versioned reference datasets (JSON) and check them against each other.

The datasets are data, not code: patterns.json, root_classes.json and
rules.json live in the data/ folder next to this module. They are validated
by the schemas in app.schemas.root_pattern_reference on every load. Returned
objects are deep copies, so callers cannot change the cached data.
"""

import json
from functools import lru_cache
from pathlib import Path

from app.schemas.root_pattern_reference import (
    PatternInventory,
    PatternRecord,
    RootClassInventory,
    RuleInventory,
)

DATA_DIR = Path(__file__).resolve().parent / "data"


def _read(name: str) -> dict:
    # utf-8-sig tolerates a byte-order mark added by some Windows editors.
    return json.loads((DATA_DIR / name).read_text(encoding="utf-8-sig"))


@lru_cache(maxsize=1)
def _patterns() -> PatternInventory:
    return PatternInventory.model_validate(_read("patterns.json"))


@lru_cache(maxsize=1)
def _classes() -> RootClassInventory:
    return RootClassInventory.model_validate(_read("root_classes.json"))


@lru_cache(maxsize=1)
def _rules() -> RuleInventory:
    return RuleInventory.model_validate(_read("rules.json"))


def load_patterns() -> PatternInventory:
    return _patterns().model_copy(deep=True)


def load_root_classes() -> RootClassInventory:
    return _classes().model_copy(deep=True)


def load_rules() -> RuleInventory:
    return _rules().model_copy(deep=True)


def get_pattern(pattern_id: str) -> PatternRecord | None:
    for record in _patterns().patterns:
        if record.pattern_id == pattern_id:
            return record.model_copy(deep=True)
    return None


def check_cross_references() -> list[str]:
    """Return a list of problems between the three datasets (empty when consistent)."""
    patterns, classes, rules = _patterns(), _classes(), _rules()
    problems: list[str] = []
    pattern_ids = {p.pattern_id for p in patterns.patterns}
    class_ids = {c.class_id for c in classes.classes}
    rule_ids = {r.rule_id for r in rules.rules}
    affected: dict[str, set[str]] = {}
    for rule in rules.rules:
        for pid in rule.affected_pattern_ids:
            if pid not in pattern_ids:
                problems.append(f"{rule.rule_id} names unknown pattern {pid}.")
            affected.setdefault(pid, set()).add(rule.rule_id)
        for cid in rule.related_root_classes:
            if cid not in class_ids:
                problems.append(f"{rule.rule_id} names unknown root class {cid}.")
    for record in patterns.patterns:
        listed = set(record.rule_ids)
        if not listed <= rule_ids:
            problems.append(f"{record.pattern_id} lists unknown rules {sorted(listed - rule_ids)}.")
        if listed != affected.get(record.pattern_id, set()):
            problems.append(f"{record.pattern_id}.rule_ids does not match the rules that name it.")
    return problems
'@

# ---- backend/app/root_pattern/reference/classes.py
Write-NewText 'backend/app/root_pattern/reference/classes.py' @'
"""Map the engine's root classification onto the inventory's root classes.

A root can have several properties at once, so the result is a LIST of class
ids, never one exclusive class. The mapping is read from root_classes.json;
nothing here changes or extends the engine's classification rules.
"""

from app.root_pattern.reference.loader import load_root_classes
from app.schemas.root_classification import RootClassification


def inventory_classes_for(result: RootClassification) -> list[str]:
    """Inventory class ids that apply to a classification result.

    A failed classification gives an empty list (it never becomes a class).
    Quadriliteral roots only get 'sound' or 'hamzated': the engine defines no
    positional classes for four radicals (RC-10).
    """
    if not result.success:
        return []
    inventory = {c.class_id: c for c in load_root_classes().classes}
    properties = set(result.properties)
    weak = set(result.weak_positions)
    found: list[str] = []
    if result.arity == 4:
        if "hamzated" in properties:
            found.append("RCL-HAMZATED")
        if not properties and not weak:
            found.append("RCL-SOUND")
        return found
    if not properties:
        return ["RCL-SOUND"]
    for class_id, record in inventory.items():
        if not record.engine_properties:
            continue
        if record.class_id.startswith("RCL-LAFEEF"):
            if set(record.positions) <= weak:
                found.append(class_id)
        elif set(record.engine_properties) <= properties and len(record.engine_properties) == 1:
            found.append(class_id)
    return found
'@

# ---- backend/tests/test_root_pattern_reference_schema.py
Write-NewText 'backend/tests/test_root_pattern_reference_schema.py' @'
"""M5 consolidated inventory: schema, normalization and template-tool tests.

Structural tests only. They establish no linguistic truth.
"""

import ast
import importlib.util

import pytest
from pydantic import ValidationError

from app.root_pattern.reference.loader import get_pattern
from app.root_pattern.reference.normalization import (
    POLICY_ID,
    detect_unresolved,
    make_form_value,
    normalize,
)
from app.root_pattern.reference.templates import (
    TemplateParseError,
    comparison_key,
    parse_template,
    render_template,
)
from app.schemas.root_pattern_reference import (
    CharOp,
    FormValue,
    NormalizationDiff,
    NormalizationStep,
    ReferenceStatus,
    StemTemplate,
    TemplateElement,
    apply_char_ops,
)

FA, AIN, LAM = "\u0641", "\u0639", "\u0644"
FATHA, KASRA, DAMMA, SHADDA, SUKUN = "\u064e", "\u0650", "\u064f", "\u0651", "\u0652"
WAW, YA, ALIF = "\u0648", "\u064a", "\u0627"
LETTERS = [FA, AIN, LAM]


def R(i, **kw):
    return TemplateElement(kind="radical", radical_index=i, **kw)


def V(q, letter=None):
    return TemplateElement(kind="vowel", vowel=q, letter=letter)


def PC(letter, **kw):
    return TemplateElement(kind="pattern_consonant", letter=letter, **kw)


# ---- Decision 3: five independent status dimensions ----
def test_status_has_exactly_five_independent_dimensions():
    assert set(ReferenceStatus.model_fields) == {
        "source", "owner_scope", "teacher", "transcription", "engine"}


def test_status_defaults_keep_teacher_pending_and_engine_not_implemented():
    status = ReferenceStatus(source="verified_against_LAO", owner_scope="approved",
                             transcription="certain")
    assert status.teacher == "pending" and status.engine == "not_implemented"


@pytest.mark.parametrize("field,value", [
    ("source", "teacher_verified"), ("owner_scope", "implemented"),
    ("teacher", "verified"), ("transcription", "unknown"), ("engine", "implemented"),
])
def test_status_rejects_values_that_would_merge_dimensions(field, value):
    good = dict(source="verified_against_LAO", owner_scope="approved",
                teacher="pending", transcription="certain", engine="not_implemented")
    good[field] = value
    with pytest.raises(ValidationError):
        ReferenceStatus(**good)


def test_status_extra_fields_forbidden():
    with pytest.raises(ValidationError):
        ReferenceStatus(source="verified_against_LAO", owner_scope="approved",
                        transcription="certain", verified=True)


# ---- Decision 1: source_form / normalized_form / normalization_diff ----
def test_unchanged_form_has_empty_diff():
    value = make_form_value("\u0641" + FATHA + "\u0639" + FATHA + "\u0644" + FATHA)
    assert value.source_form == value.normalized_form
    assert value.normalization_diff.steps == [] and value.normalization_diff.char_ops == []
    assert value.normalization_diff.policy_id == POLICY_ID


def test_duplicate_mark_is_removed_and_recorded_not_overwritten():
    source = FA + FATHA + FATHA + AIN + SHADDA + FATHA + LAM + FATHA
    result = normalize(source)
    assert result.normalized == FA + FATHA + AIN + SHADDA + FATHA + LAM + FATHA
    assert [s.rule_id for s in result.diff.steps] == ["N1-duplicate_mark_removal"]
    assert apply_char_ops(source, result.diff.char_ops) == result.normalized
    value = make_form_value(source)
    assert value.source_form == source and value.is_changed


def test_conflicting_vowels_are_reported_but_not_resolved():
    source = LAM + FATHA + KASRA + SHADDA
    result = normalize(source)
    assert result.normalized == source
    assert result.diff.steps == []
    assert any("conflicting_short_vowels" in u for u in result.diff.unresolved)
    assert detect_unresolved(source) == result.diff.unresolved


def test_normalization_is_idempotent():
    source = FA + FATHA + FATHA + AIN + SUKUN + SUKUN
    once = normalize(source).normalized
    assert normalize(once).normalized == once and normalize(once).diff.steps == []


def test_form_value_rejects_inconsistent_diff():
    step = NormalizationStep(rule_id="N1", before="ab", after="a")
    op = CharOp(op="delete", source_start=1, source_end=2, source_text="b", normalized_text="")
    ok = NormalizationDiff(policy_id=POLICY_ID, steps=[step], char_ops=[op])
    assert FormValue(source_form="ab", normalized_form="a", normalization_diff=ok).is_changed
    empty = NormalizationDiff(policy_id=POLICY_ID)
    with pytest.raises(ValidationError):  # differing forms need an explicit diff
        FormValue(source_form="ab", normalized_form="a", normalization_diff=empty)
    with pytest.raises(ValidationError):  # identical forms must have an empty diff
        FormValue(source_form="a", normalized_form="a", normalization_diff=ok)
    with pytest.raises(ValidationError):  # steps not chained from the source form
        FormValue(source_form="xb", normalized_form="a", normalization_diff=ok)
    with pytest.raises(ValidationError):  # steps end somewhere else
        FormValue(source_form="ab", normalized_form="b", normalization_diff=ok)


def test_char_op_rejects_bad_spans():
    with pytest.raises(ValidationError):
        CharOp(op="delete", source_start=2, source_end=1, source_text="", normalized_text="")
    with pytest.raises(ValidationError):
        CharOp(op="delete", source_start=0, source_end=2, source_text="a", normalized_text="")
    with pytest.raises(ValidationError):
        CharOp(op="insert", source_start=0, source_end=1, source_text="a", normalized_text="b")
    with pytest.raises(ValueError):
        apply_char_ops("abc", [CharOp(op="delete", source_start=0, source_end=1,
                                      source_text="x", normalized_text="")])


# ---- Decision 2: radical slots, repeated placement, gemination, consonants ----
def test_repeated_placement_and_gemination_are_distinct_and_exclusive():
    assert R(3, repeated_placement=True).repeated_placement
    assert R(3, geminate=True).geminate and not R(3, geminate=True).repeated_placement
    with pytest.raises(ValidationError):
        R(3, geminate=True, repeated_placement=True)


def test_pattern_consonant_may_be_geminate_but_other_kinds_may_not():
    assert PC(WAW, geminate=True).geminate
    for bad in (dict(kind="vowel", vowel="a", geminate=True),
                dict(kind="wasl", letter=ALIF, vowel="i", geminate=True),
                dict(kind="pattern_consonant", letter=WAW, repeated_placement=True),
                dict(kind="pattern_consonant", letter=WAW, radical_index=1),
                dict(kind="pattern_consonant", letter="w")):
        with pytest.raises(ValidationError):
            TemplateElement(**bad)


def test_vowel_letter_rules():
    assert V("aa", ALIF).letter == ALIF and V("ii", YA).letter == YA
    for bad in (dict(kind="vowel", vowel="aa"), dict(kind="vowel", vowel="a", letter=ALIF),
                dict(kind="vowel", vowel="ii", letter=ALIF), dict(kind="vowel")):
        with pytest.raises(ValidationError):
            TemplateElement(**bad)


def test_marker_elements_are_constrained():
    TemplateElement(kind="wasl", letter=ALIF, vowel="i")
    TemplateElement(kind="person_prefix", letter=YA, vowel="u")
    TemplateElement(kind="citation_ending", ending="sukun")
    for bad in (dict(kind="wasl", letter=ALIF, vowel="a"), dict(kind="wasl", letter=ALIF),
                dict(kind="person_prefix", letter=YA, vowel="i"),
                dict(kind="citation_ending"), dict(kind="citation_ending", ending="sukun", vowel="a")):
        with pytest.raises(ValidationError):
            TemplateElement(**bad)


def test_template_first_occurrences_stay_in_order_and_repeats_are_explicit():
    ok = StemTemplate(elements=[R(1), V("a"), R(2), R(3), V("a"), R(3, repeated_placement=True)])
    ok.check_radicals(3)
    assert ok.radical_slots() == [1, 2, 3]
    for elements in (
        [R(1), V("a"), R(2), R(2), R(3)],                                   # repeat without flag
        [R(1, repeated_placement=True), V("a"), R(2), R(3)],                # first occurrence flagged
        [R(1), V("a"), R(3), V("a"), R(2)],                                 # out of order
        [R(1), V("a"), R(2), V("a")],                                       # missing slot
    ):
        with pytest.raises(ValueError):
            StemTemplate(elements=elements).check_radicals(3)
    with pytest.raises(ValueError):                                         # arity 4 needs C4
        StemTemplate(elements=[R(1), V("a"), R(2), R(3)]).check_radicals(4)


def test_repeated_placement_is_not_a_fourth_radical():
    template = StemTemplate(elements=[R(1), V("a"), R(2), R(3), V("a"), R(3, repeated_placement=True)])
    template.check_radicals(3)
    with pytest.raises(ValueError):
        template.check_radicals(4)


# ---- pattern record invariants (mutating a real record) ----
def _mutated(pattern_id, change):
    data = get_pattern(pattern_id).model_dump(mode="json")
    change(data)
    from app.schemas.root_pattern_reference import PatternRecord
    return PatternRecord.model_validate(data)


@pytest.mark.parametrize("change", [
    lambda d: d.update(arity=4),                                           # group/arity mismatch
    lambda d: d["status"].update(source="owner_summary_unchecked"),        # pattern must be LAO-verified
    lambda d: d["status"].update(owner_scope="not_assessed"),
    lambda d: d.update(transcription_notes=[]) or d["status"].update(transcription="uncertain"),
    lambda d: d["forms"].pop("perfect"),                                   # column neither present nor absent
    lambda d: d["absent_forms"].update(perfect="blank_in_source"),         # column both present and absent
    lambda d: d["unavailable_templates"].pop("perfective_passive"),        # stem neither present nor absent
    lambda d: d.update(radical_letter_map=["\u0641", "\u0639"]),
    lambda d: d.update(group="resembling_triliteral"),                     # wrong group for the id
])
def test_record_invariants_reject_bad_data(change):
    with pytest.raises(ValidationError):
        _mutated("F-II", change)


def test_anomalous_record_cannot_claim_certain_transcription():
    def change(d):
        d["status"]["transcription"] = "certain"
        d["transcription_notes"] = []
    with pytest.raises(ValidationError):
        _mutated("F-II", change)


def test_structure_must_match_the_perfective_template():
    def change(d):
        d["structure"]["geminated_radical_slots"] = []
    with pytest.raises(ValidationError):
        _mutated("F-II", change)


# ---- template parser / renderer ----
@pytest.mark.parametrize("form,stem,expected", [
    ("\u0641\u064e\u0639\u064e\u0644\u064e", "perfective_active", "C1 a C2 a C3"),
    ("\u0641\u064e\u0639\u0651\u064e\u0644\u064e", "perfective_active", "C1 a C2* a C3"),
    ("\u064a\u064f\u0641\u064e\u0639\u0651\u0650\u0644", "imperfective_active", "C1 a C2* i C3"),
    ("\u0627\u0650\u0641\u0652\u0639\u064e\u0644\u0651\u064e", "perfective_active", "C1 C2 a C3*"),
])
def test_parse_basic_templates(form, stem, expected):
    template = parse_template(form, stem, LETTERS)
    tokens = []
    for e in template.elements:
        if e.kind in ("wasl", "person_prefix", "citation_ending"):
            continue
        tokens.append(f"C{e.radical_index}" + ("*" if e.geminate else "") if e.kind == "radical"
                      else e.vowel)
    assert " ".join(tokens) == expected


@pytest.mark.parametrize("form,stem", [
    # ya after fatha with no sukun: more than one reading
    (YA + FATHA + "\u062a" + FATHA + FA + FATHA + AIN + SUKUN + LAM + FATHA + YA, "imperfective_active"),
    # waw after fatha with no mark: more than one reading
    (FA + FATHA + AIN + FATHA + WAW + LAM + FATHA, "perfective_active"),
])
def test_ambiguous_forms_are_refused_not_guessed(form, stem):
    with pytest.raises(TemplateParseError):
        parse_template(form, stem, LETTERS)


def test_parser_refuses_conflicting_vowels():
    with pytest.raises(TemplateParseError):
        parse_template(LAM + FATHA + KASRA, "perfective_active", LETTERS)


def test_render_round_trips_modulo_documented_conventions():
    for pid in ("F-II", "F-XII", "F-XIII", "R-01", "R-20", "Q-IV"):
        record = get_pattern(pid)
        rendered = render_template(record.templates["perfective_active"], record.radical_letter_map)
        source = record.forms["perfect"].values[0].normalized_form
        assert comparison_key(rendered) == comparison_key(source), pid


def test_comparison_key_ignores_only_sukun_and_marks_on_alif():
    a = FA + SUKUN + ALIF + FATHA + AIN
    b = FA + ALIF + AIN
    assert comparison_key(a) == comparison_key(b)
    assert comparison_key(FA + FATHA) != comparison_key(FA + KASRA)


# ---- boundary ----
@pytest.mark.parametrize("module,allowed", [
    ("app.schemas.root_pattern_reference", {"app.schemas.base"}),
    ("app.root_pattern.reference.normalization", {"app.schemas.root_pattern_reference"}),
    ("app.root_pattern.reference.templates",
     {"app.schemas.root_pattern_reference", "app.root_pattern.reference.normalization"}),
    ("app.root_pattern.reference.loader", {"app.schemas.root_pattern_reference"}),
    ("app.root_pattern.reference.classes",
     {"app.schemas.root_classification", "app.root_pattern.reference.loader"}),
])
def test_reference_modules_do_not_import_the_engine(module, allowed):
    origin = importlib.util.find_spec(module).origin
    with open(origin, encoding="utf-8-sig") as handle:
        tree = ast.parse(handle.read())
    found = {n.module for n in ast.walk(tree)
             if isinstance(n, ast.ImportFrom) and n.module and n.module.startswith("app.")}
    assert found <= allowed, found - allowed
'@

# ---- backend/tests/test_root_pattern_reference_patterns.py
Write-NewText 'backend/tests/test_root_pattern_reference_patterns.py' @'
"""M5 consolidated inventory: pattern dataset integrity tests.

Structural and data-integrity tests. They establish no linguistic truth.
"""

import hashlib
import re
from collections import Counter

import pytest

from app.root_pattern.measures import list_measures
from app.root_pattern.reference.loader import (
    check_cross_references,
    get_pattern,
    load_patterns,
)
from app.root_pattern.reference.normalization import normalize
from app.root_pattern.reference.templates import comparison_key, render_template
from app.schemas.root_pattern_reference import (
    COMBINING_MARKS,
    FORM_COLUMNS,
    STEM_NAMES,
)

INVENTORY = load_patterns()
BY_ID = {p.pattern_id: p for p in INVENTORY.patterns}

FORM_I = [f"I-{n}" for n in range(1, 7)]
GENERAL = [f"F-{x}" for x in
           ["II", "III", "IV", "V", "VI", "VII", "VIII", "IX", "X", "XI", "XII", "XIII", "XIV", "XV"]]
RESEMBLING = [f"R-{n:02d}" for n in range(1, 21)]
QUAD = ["Q-I", "Q-II", "Q-III", "Q-IV"]

# SHA-256 over every source cell, in dataset order. Any edit to a source string
# changes it. Update ONLY after a deliberate, reviewed change to source text.
SOURCE_DIGEST = "69cb9785cc48258263c3e0b2e848ff20e044a6d7b68573b06133badb0472fafa"

# Source strings the extraction flags as malformed, as code points.
MALFORMED = {
    ("F-IV", "perfect"): "0623 064E 064E 0641 0652 0639 064E 0644 064E",
    ("F-II", "perfect"): "0641 064E 064E 0639 0651 064E 0644 064E",
    ("F-IX", "command"): "0627 0650 0641 0652 0652 0639 064E 0644 0651 064E 0650",
    ("F-IX", "active_participle"): "0645 064F 0641 0652 0639 064E 0644 0651 0651",
    ("F-XI", "command"): "0627 0650 0641 0652 0652 0639 064E 0627 0644 0651 064E 0650",
    ("Q-IV", "command"): "0627 0650 0641 0652 0639 064E 0644 0650 0644 0651 064E 0650",
}


def codepoints(text):
    return " ".join(f"{ord(c):04X}" for c in text)


# ---- catalogue integrity ----
def test_all_44_entries_in_source_order_with_unique_ids():
    ids = [p.pattern_id for p in INVENTORY.patterns]
    assert len(ids) == 44 and len(set(ids)) == 44
    assert [p.source_order for p in INVENTORY.patterns] == list(range(1, 45))
    assert set(ids) == set(FORM_I + GENERAL + RESEMBLING + QUAD)


def test_group_counts_and_membership():
    counts = Counter(p.group for p in INVENTORY.patterns)
    assert counts == {"basic_triliteral": 6, "general_additional_triliteral": 14,
                      "resembling_triliteral": 20, "basic_quadriliteral": 1,
                      "additional_quadriliteral": 3}
    assert {p.pattern_id for p in INVENTORY.patterns if p.group == "resembling_triliteral"} \
        == set(RESEMBLING)
    assert not any(pid in RESEMBLING for pid in GENERAL)   # distinct families
    for info in INVENTORY.groups:
        assert info.count == counts[info.group]


def test_root_arity():
    for p in INVENTORY.patterns:
        assert p.arity == (4 if p.pattern_id.startswith("Q-") else 3), p.pattern_id
        assert len(p.radical_letter_map) == p.arity


def test_resembling_patterns_all_use_arity_3():
    assert all(BY_ID[pid].arity == 3 for pid in RESEMBLING)


def test_six_form_i_classes_are_the_six_vowel_pairs():
    pairs = {(BY_ID[pid].form_i_class.perfect_vowel, BY_ID[pid].form_i_class.imperfect_vowel)
             for pid in FORM_I}
    assert pairs == {("a", "u"), ("a", "i"), ("a", "a"), ("i", "a"), ("i", "i"), ("u", "u")}
    assert all(BY_ID[pid].engine_measure_id == "I" for pid in FORM_I)


# ---- Decision 3: status dimensions ----
def test_status_dimensions_on_every_record():
    for p in INVENTORY.patterns:
        s = p.status
        assert s.source == "verified_against_LAO" and s.owner_scope == "approved"
        assert s.teacher == "pending" and s.engine == "not_implemented"
        assert s.transcription in ("certain", "uncertain")


def test_uncertain_records_match_the_extraction_flags():
    uncertain = {p.pattern_id for p in INVENTORY.patterns if p.status.transcription == "uncertain"}
    assert uncertain == set(FORM_I) | {"F-IV", "F-II", "F-IX", "F-XI", "R-13", "R-14", "R-19", "R-20", "Q-IV"}
    for pid in uncertain:
        assert BY_ID[pid].transcription_notes, pid


def test_every_anomalous_string_belongs_to_an_uncertain_record():
    for p in INVENTORY.patterns:
        for cell in p.forms.values():
            for v in cell.values:
                if v.is_changed or v.normalization_diff.unresolved:
                    assert p.status.transcription == "uncertain", p.pattern_id


def test_certain_does_not_imply_teacher_or_engine_status():
    assert all(p.status.teacher == "pending" for p in INVENTORY.patterns
               if p.status.transcription == "certain")


# ---- Decision 1: source strings preserved ----
def test_source_cells_are_pinned():
    digest = hashlib.sha256()
    for p in INVENTORY.patterns:
        for col, cell in p.forms.items():
            digest.update(f"{p.pattern_id}|{col}|{cell.source_cell}\n".encode("utf-8"))
    assert digest.hexdigest() == SOURCE_DIGEST


@pytest.mark.parametrize("key,expected", list(MALFORMED.items()))
def test_malformed_source_strings_are_preserved_exactly(key, expected):
    pid, col = key
    value = BY_ID[pid].forms[col].values[0]
    assert codepoints(value.source_form) == expected


def test_normalized_form_is_recomputable_and_diff_explicit():
    for p in INVENTORY.patterns:
        for cell in p.forms.values():
            for v in cell.values:
                assert normalize(v.source_form).normalized == v.normalized_form
                if v.source_form != v.normalized_form:
                    assert v.normalization_diff.steps and v.normalization_diff.char_ops


def test_exactly_the_duplicate_mark_strings_are_normalized():
    changed = {(p.pattern_id, col) for p in INVENTORY.patterns
               for col, c in p.forms.items() for v in c.values if v.is_changed}
    assert changed == set(MALFORMED) - {("Q-IV", "command")}


def test_unresolved_conflicts_are_kept_not_repaired():
    for key in [("F-IX", "command"), ("F-XI", "command"), ("Q-IV", "command")]:
        v = BY_ID[key[0]].forms[key[1]].values[0]
        assert v.normalization_diff.unresolved
        assert BY_ID[key[0]].unavailable_templates["imperative"] == "unresolved_diacritic_conflict"


def test_arabic_and_diacritics_preserved():
    for p in INVENTORY.patterns:
        for col, cell in p.forms.items():
            for v in cell.values:
                assert re.search(r"[\u0600-\u06ff]", v.source_form)
                if col in ("command", "perfect", "imperfect"):
                    assert any(ch in COMBINING_MARKS for ch in v.source_form), (p.pattern_id, col)


def test_blank_cells_are_recorded_as_blank_not_inferred():
    assert BY_ID["I-2"].absent_forms["passive_participle"] == "blank_in_source"
    assert BY_ID["F-VII"].absent_forms["passive_participle"] == "blank_in_source"
    for p in INVENTORY.patterns:
        assert set(p.forms) | set(p.absent_forms) == set(FORM_COLUMNS)
        assert not set(p.forms) & set(p.absent_forms)


def test_gerunds_label_kept_with_documented_mapping():
    assert "gerunds" in FORM_COLUMNS and "verbal_noun" not in FORM_COLUMNS
    assert INVENTORY.terminology["gerunds"].source_label == "Gerunds"
    assert INVENTORY.terminology["gerunds"].mizan_field == "verbal_nouns"


def test_source_locators_present():
    for p in INVENTORY.patterns:
        assert p.source_ref.url == "https://www.learnarabiconline.com/verbal-paradigms/"
        assert p.source_ref.section_heading in {g.source_heading for g in INVENTORY.groups}


# ---- templates: radical slots, repeated placement, gemination, consonants ----
def tokens(template):
    out = []
    for e in template.elements:
        if e.kind == "radical":
            out.append(f"C{e.radical_index}" + ("*" if e.geminate else "") + ("^" if e.repeated_placement else ""))
        elif e.kind == "vowel":
            out.append(e.vowel)
        elif e.kind == "pattern_consonant":
            out.append(e.letter + ("*" if e.geminate else ""))
    return out


W, Y, N, T, M = "\u0648", "\u064a", "\u0646", "\u062a", "\u0645"
EXPECTED_PERFECTIVE = {   # written by hand, independent of the parser
    "F-II": ["C1", "a", "C2*", "a", "C3"],
    "F-III": ["C1", "aa", "C2", "a", "C3"],
    "F-IX": ["C1", "C2", "a", "C3*"],
    "F-XI": ["C1", "C2", "aa", "C3*"],
    "F-XII": ["C1", "C2", "a", W, "C2^", "a", "C3"],
    "F-XIII": ["C1", "C2", "a", W + "*", "a", "C3"],
    "F-XIV": ["C1*", "a", "C2*", "a", "C3"],
    "F-XV": ["C1*", "aa", "C2", "a", "C3"],
    "R-01": ["C1", "a", "C2", "C3", "a", "C3^"],
    "R-03": ["C1", "a", "C2", W, "a", "C3"],
    "R-05": ["C1", "a", W, "C2", "a", "C3"],
    "R-07": ["C1", "a", "C2", Y, "a", "C3"],
    "R-13": ["C1", "a", "C2", "C3", "aa"],
    "R-15": [M, "a", "C1", "C2", "a", "C3"],
    "R-18": ["C1", "C2", "a", N, "C3", "a", "C3^"],
    "R-20": ["C1", T, "a", "C2", "C3", "aa"],
    "Q-III": ["C1", "C2", "a", N, "C3", "a", "C4"],
    "Q-IV": ["C1", "C2", "a", "C3", "a", "C4*"],
}


@pytest.mark.parametrize("pid", sorted(EXPECTED_PERFECTIVE))
def test_perfective_templates_match_hand_written_expectations(pid):
    assert tokens(BY_ID[pid].templates["perfective_active"]) == EXPECTED_PERFECTIVE[pid]


def test_repeated_placement_exactly_where_expected_and_never_with_gemination():
    repeated = {p.pattern_id: p.structure.repeated_radical_slots
                for p in INVENTORY.patterns if p.structure and p.structure.repeated_radical_slots}
    assert repeated == {"F-XII": [2], "R-01": [3], "R-02": [3], "R-18": [3]}
    for p in INVENTORY.patterns:
        for t in p.templates.values():
            for e in t.elements:
                assert not (e.geminate and e.repeated_placement)


def test_gemination_is_separate_from_repeated_placement_and_from_pattern_consonants():
    assert BY_ID["F-II"].structure.geminated_radical_slots == [2]
    assert BY_ID["F-II"].structure.repeated_radical_slots == []
    assert BY_ID["F-XIII"].structure.geminated_pattern_consonants == [W]
    assert BY_ID["F-XIII"].structure.geminated_radical_slots == []
    assert BY_ID["F-XIV"].structure.geminated_radical_slots == [1, 2]
    assert BY_ID["Q-IV"].structure.geminated_radical_slots == [4]


def test_resembling_and_quadriliteral_twins_stay_distinct_records():
    for r, q in [("R-01", "Q-I"), ("R-02", "Q-II"), ("R-18", "Q-III")]:
        assert BY_ID[r].arity == 3 and BY_ID[q].arity == 4
        assert BY_ID[r].group != BY_ID[q].group
        assert [l.pattern_id for l in BY_ID[r].links] == [q]
        assert [l.pattern_id for l in BY_ID[q].links] == [r]
        assert BY_ID[r].source_ref.section_heading != BY_ID[q].source_ref.section_heading
        assert BY_ID[r].structure.repeated_radical_slots and not BY_ID[q].structure.repeated_radical_slots


def test_radical_first_occurrences_in_order_for_every_template():
    for p in INVENTORY.patterns:
        for stem, t in p.templates.items():
            t.check_radicals(p.arity)
            assert t.radical_slots() == list(range(1, p.arity + 1)), (p.pattern_id, stem)


def test_every_stem_is_a_template_or_has_a_stated_reason():
    for p in INVENTORY.patterns:
        for stem in STEM_NAMES:
            assert (stem in p.templates) != (stem in p.unavailable_templates), (p.pattern_id, stem)
        assert p.unavailable_templates["perfective_passive"] == "not_given_by_source"
        assert p.unavailable_templates["imperfective_passive"] == "not_given_by_source"


def test_withheld_templates_are_exactly_the_unresolved_ones():
    withheld = {(p.pattern_id, s): r for p in INVENTORY.patterns
                for s, r in p.unavailable_templates.items() if r != "not_given_by_source"}
    assert withheld == {
        ("F-IX", "imperative"): "unresolved_diacritic_conflict",
        ("F-XI", "imperative"): "unresolved_diacritic_conflict",
        ("Q-IV", "imperative"): "unresolved_diacritic_conflict",
        ("R-14", "imperfective_active"): "ambiguous_parse",
    }


def test_templates_render_back_to_their_source_forms():
    columns = {"perfective_active": "perfect", "imperfective_active": "imperfect", "imperative": "command"}
    checked = 0
    for p in INVENTORY.patterns:
        for stem, template in p.templates.items():
            rendered = render_template(template, p.radical_letter_map)
            source = p.forms[columns[stem]].values[0].normalized_form
            assert comparison_key(rendered) == comparison_key(source), (p.pattern_id, stem)
            checked += 1
    assert checked == 44 * 3 - 4


def test_structure_summary_comes_from_the_perfective_template():
    for p in INVENTORY.patterns:
        assert p.structure is not None and p.structure.radical_slots == list(range(1, p.arity + 1))


# ---- consistency with the existing engine catalogue (read-only comparison) ----
def _ref_tokens(template):
    return [t for e, t in zip(template.elements, _all_tokens(template)) if e.kind in
            ("radical", "vowel", "pattern_consonant")]


def _all_tokens(template):
    out = []
    for e in template.elements:
        if e.kind == "radical":
            out.append(f"C{e.radical_index}" + ("*" if e.geminate else "") + ("^" if e.repeated_placement else ""))
        elif e.kind == "vowel":
            out.append(e.vowel)
        elif e.kind == "pattern_consonant":
            out.append(e.letter + ("*" if e.geminate else ""))
        else:
            out.append(None)
    return out


def _engine_tokens(template):
    out = []
    for e in template.elements:
        if e.kind == "radical":
            out.append(f"C{e.radical_index}" + ("*" if e.geminate else "") + ("^" if e.repeated_placement else ""))
        elif e.kind == "vowel":
            out.append(e.vowel)
        elif e.kind == "affix":
            out.extend(list(e.affix))
        else:
            out.extend(list(e.consonant))
    return out


def test_derived_templates_agree_with_the_existing_catalogue_where_both_exist():
    engine = {m.definition.measure_id: m.definition.templates for m in list_measures()}
    compared = 0
    for p in INVENTORY.patterns:
        mid = p.engine_measure_id
        if mid in (None, "I"):
            continue
        for stem, template in p.templates.items():
            other = engine.get(mid, {}).get(stem)
            if other is None:
                continue
            assert _ref_tokens(template) == _engine_tokens(other), (p.pattern_id, stem)
            compared += 1
    assert compared == 23


def test_engine_measure_ids_exist_in_the_catalogue():
    ids = {m.definition.measure_id for m in list_measures()}
    assert {p.engine_measure_id for p in INVENTORY.patterns if p.engine_measure_id} <= ids


def test_inventory_is_data_not_engine_state():
    assert len(list_measures()) == 19           # the existing catalogue is untouched
    assert not any(m.engine_enabled for m in list_measures())


# ---- links, rules, isolation ----
def test_cross_references_between_datasets_are_consistent():
    assert check_cross_references() == []


def test_loader_returns_independent_copies():
    first = load_patterns()
    first.patterns[0].notes.append("changed")
    first.patterns.pop()
    again = load_patterns()
    assert len(again.patterns) == 44 and "changed" not in again.patterns[0].notes
    assert get_pattern("XX") is None and get_pattern("F-II").pattern_id == "F-II"
'@

# ---- backend/tests/test_root_pattern_reference_rules.py
Write-NewText 'backend/tests/test_root_pattern_reference_rules.py' @'
"""M5 consolidated inventory: morphophonological rule dataset tests.

Structural tests only. They establish no linguistic truth, and they do not
test that any rule is correct or executable (no rule is implemented).
"""

import pytest
from pydantic import ValidationError

from app.root_pattern.reference.loader import check_cross_references, load_patterns, load_rules
from app.schemas.root_pattern_reference import (
    RuleInventory,
    RuleOperation,
    RuleOrdering,
    RuleRecord,
)

RULES = load_rules()
BY_ID = {r.rule_id: r for r in RULES.rules}
PATTERN_IDS = {p.pattern_id for p in load_patterns().patterns}
FAMILIES = {f.family: f for f in RULES.families}


def test_rule_ids_unique_and_well_formed():
    ids = [r.rule_id for r in RULES.rules]
    assert len(ids) == len(set(ids)) == 32
    assert all(i.startswith("MR-") for i in ids)


def test_every_rule_family_is_declared_with_an_extraction_status():
    assert set(FAMILIES) == {"hamza", "assimilated", "hollow", "deficient",
                             "doubled_geminate", "lafeef", "paradigm_specific"}
    assert {r.family for r in RULES.rules} <= set(FAMILIES)
    assert FAMILIES["paradigm_specific"].extraction_status == "extracted_from_supplied_reference"
    assert FAMILIES["doubled_geminate"].extraction_status == "summary_only"
    for name in ("hamza", "assimilated", "hollow", "deficient", "lafeef"):
        assert FAMILIES[name].extraction_status == "pending_source_extraction"


def test_no_invented_rules_for_families_whose_text_was_not_supplied():
    # Rules recorded in these families come only from paradigm-specific source prose.
    allowed = {"MR-IV-02": "hamza", "MR-VIII-01": "assimilated", "MR-VIII-02": "assimilated",
               "MR-IV-01": "hollow", "MR-II-02": "hollow", "MR-X-01": "hollow"}
    for family in ("hamza", "assimilated", "hollow", "deficient", "lafeef"):
        found = {r.rule_id for r in RULES.rules if r.family == family}
        assert found == {k for k, v in allowed.items() if v == family}, family


def test_doubled_family_has_the_seven_rules_plus_the_alternatives_placeholder():
    ids = sorted(r.rule_id for r in RULES.rules if r.family == "doubled_geminate")
    assert ids == [f"MR-DBL-{n:02d}" for n in range(1, 9)]
    for rid in ids:
        rule = BY_ID[rid]
        assert rule.status.source == "owner_summary_unchecked"
        assert rule.status.transcription == "uncertain" and rule.unresolved
        assert not rule.operations and not rule.examples and not rule.exceptions


def test_doubled_rule_two_states_vowel_transfer_precedes_gemination():
    ordering = BY_ID["MR-DBL-02"].ordering
    assert ordering.basis == "stated_in_source_text" and "before gemination" in BY_ID["MR-DBL-02"].description


def test_every_rule_has_explicit_scope_and_source():
    for r in RULES.rules:
        assert r.scope and r.scope_note
        assert set(r.scope) <= {"M5", "M6", "M7", "derived_nouns_reference"}
        assert r.source_ref.section_heading and r.source_ref.extraction_reference
        assert r.status.teacher == "pending" and r.status.engine == "not_implemented"


def test_scope_assignments_follow_the_stated_boundaries():
    assert BY_ID["MR-DBL-05"].scope == ["M7"] and BY_ID["MR-DBL-08"].scope == ["M7"]
    assert BY_ID["MR-V-01"].scope == ["M7"]                 # depends on a person prefix
    assert "M5" in BY_ID["MR-VIII-04"].scope
    assert BY_ID["MR-II-02"].scope == ["derived_nouns_reference"]
    assert BY_ID["MR-FI-01"].scope == ["M6"]


def test_operations_and_targets_use_the_controlled_vocabulary():
    for r in RULES.rules:
        for op in r.operations:
            assert op.operation and op.target
    with pytest.raises(ValidationError):
        RuleOperation(operation="invented_operation", target="C1")
    with pytest.raises(ValidationError):
        RuleOperation(operation="gemination", target="C9")


def test_ordering_is_only_numbered_where_the_source_states_it():
    stated = {r.rule_id for r in RULES.rules if r.operations and r.ordering.basis == "stated_in_source_text"}
    assert stated == {"MR-II-02", "MR-VIII-01"}
    for rid in stated:
        assert [o.order for o in BY_ID[rid].operations] == [1, 2]
    for r in RULES.rules:
        if r.ordering.basis == "not_stated":
            assert all(o.order is None for o in r.operations), r.rule_id


def test_ordering_validation_rejects_invented_sequences():
    data = BY_ID["MR-V-03"].model_dump(mode="json")
    data["operations"][0]["order"] = 1
    data["operations"][1]["order"] = 2
    with pytest.raises(ValidationError):
        RuleRecord.model_validate(data)
    data = BY_ID["MR-II-02"].model_dump(mode="json")
    data["operations"][1]["order"] = 1                       # not ascending
    with pytest.raises(ValidationError):
        RuleRecord.model_validate(data)


def test_exceptions_are_represented_where_the_source_gives_them():
    assert BY_ID["MR-IV-02"].exceptions and BY_ID["MR-X-01"].exceptions
    assert BY_ID["MR-VIII-02"].exceptions[0].source_text is not None


def test_uncertain_rules_say_why():
    uncertain = [r for r in RULES.rules if r.status.transcription == "uncertain"]
    assert uncertain and all(r.unresolved for r in uncertain)
    assert {"MR-III-02", "MR-V-03", "MR-VI-01", "MR-VI-02", "MR-VIII-02", "MR-VIII-03",
            "MR-VIII-05", "MR-VIII-06"} <= {r.rule_id for r in uncertain}


def test_pattern_and_class_references_resolve():
    assert check_cross_references() == []
    for r in RULES.rules:
        assert set(r.affected_pattern_ids) <= PATTERN_IDS


def test_dependencies_must_exist_and_not_be_self_referential():
    data = RULES.model_dump(mode="json")
    data["rules"][0]["ordering"] = {"basis": "not_stated", "depends_on": ["MR-NOPE-01"], "note": None}
    with pytest.raises(ValidationError):
        RuleInventory.model_validate(data)
    data = RULES.model_dump(mode="json")
    data["rules"][0]["ordering"] = {"basis": "not_stated", "depends_on": [data["rules"][0]["rule_id"]], "note": None}
    with pytest.raises(ValidationError):
        RuleInventory.model_validate(data)
    assert BY_ID["MR-VI-02"].ordering.depends_on == ["MR-V-03"]


def test_duplicate_rule_ids_and_undeclared_families_are_rejected():
    data = RULES.model_dump(mode="json")
    data["rules"].append(dict(data["rules"][0]))
    with pytest.raises(ValidationError):
        RuleInventory.model_validate(data)
    data = RULES.model_dump(mode="json")
    data["families"] = [f for f in data["families"] if f["family"] != "hamza"]
    with pytest.raises(ValidationError):
        RuleInventory.model_validate(data)


def test_examples_keep_source_text_and_forms_with_diffs():
    for r in RULES.rules:
        for e in r.examples:
            assert e.source_text
            for form in (e.underlying, e.result):
                if form is not None:
                    assert form.source_form and form.normalization_diff.policy_id
    assert BY_ID["MR-II-02"].underlying_form.source_form != BY_ID["MR-II-02"].resulting_form.source_form


def test_form_viii_environments_are_separate_rules():
    viii = [r for r in RULES.rules if "F-VIII" in r.affected_pattern_ids]
    assert len(viii) == 6 and all(r.rule_id.startswith("MR-VIII-") for r in viii)


def test_rules_are_not_implemented_and_not_engine_connected():
    assert all(r.status.engine == "not_implemented" for r in RULES.rules)
    assert all(not p.status.engine == "implemented" for p in load_patterns().patterns)
'@

# ---- backend/tests/test_root_pattern_reference_classes.py
Write-NewText 'backend/tests/test_root_pattern_reference_classes.py' @'
"""M5 consolidated inventory: root classification inventory tests.

Roots here are fixtures, not linguistic claims.
"""

import pytest
from pydantic import ValidationError

from app.root_pattern.classification import (
    RootClassificationError,
    apply_classification,
    classify_root,
)
from app.root_pattern.reference.classes import inventory_classes_for
from app.root_pattern.reference.loader import load_root_classes
from app.schemas.root_pattern import Root

CLASSES = load_root_classes()
BY_ID = {c.class_id: c for c in CLASSES.classes}

W, Y, HAMZA, ALEF_HAMZA = "\u0648", "\u064a", "\u0621", "\u0623"
K, T, B, L, Q, R, M, D, A = ("\u0643", "\u062a", "\u0628", "\u0644", "\u0642",
                             "\u0631", "\u0645", "\u062f", "\u0639")
ALEF, MAKSURA, MARBUTA = "\u0627", "\u0649", "\u0629"


def classes(*radicals):
    return inventory_classes_for(classify_root(Root(radicals=list(radicals))))


def test_the_eight_required_classes_are_present():
    assert set(BY_ID) == {"RCL-SOUND", "RCL-HAMZATED", "RCL-ASSIMILATED", "RCL-HOLLOW",
                          "RCL-DEFICIENT", "RCL-DOUBLED", "RCL-LAFEEF_SEPARATED", "RCL-LAFEEF_JOINED"}
    assert BY_ID["RCL-LAFEEF_SEPARATED"].positions == [1, 3]
    assert BY_ID["RCL-LAFEEF_JOINED"].positions == [2, 3]


def test_no_class_is_exclusive_and_status_is_independent():
    for c in CLASSES.classes:
        assert c.exclusive is False
        assert c.status.teacher == "pending" and c.status.engine == "not_implemented"
        assert c.status.source == "owner_summary_unchecked"   # not claimed as LAO-verified


def test_engine_property_names_are_mapped_not_renamed_silently():
    assert BY_ID["RCL-DEFICIENT"].engine_properties == ["defective"]
    assert BY_ID["RCL-DOUBLED"].engine_properties == ["geminate"]
    assert any("defective" in n for n in BY_ID["RCL-DEFICIENT"].notes)


@pytest.mark.parametrize("radicals,expected", [
    ((K, T, B), ["RCL-SOUND"]),
    ((W, A, D), ["RCL-ASSIMILATED"]),
    ((Y, T, B), ["RCL-ASSIMILATED"]),
    ((Q, W, L), ["RCL-HOLLOW"]),
    ((R, M, Y), ["RCL-DEFICIENT"]),
    ((M, D, D), ["RCL-DOUBLED"]),
])
def test_single_property_roots(radicals, expected):
    assert classes(*radicals) == expected


@pytest.mark.parametrize("radicals", [
    (ALEF_HAMZA, K, L), (K, ALEF_HAMZA, L), (K, L, ALEF_HAMZA),            # hamza in each position
    (HAMZA, K, L), (K, HAMZA, L), (K, L, HAMZA),
])
def test_hamzated_in_every_position(radicals):
    assert classes(*radicals) == ["RCL-HAMZATED"]


@pytest.mark.parametrize("radicals,expected", [
    ((W, Q, Y), {"RCL-ASSIMILATED", "RCL-DEFICIENT", "RCL-LAFEEF_SEPARATED"}),
    ((R, W, Y), {"RCL-HOLLOW", "RCL-DEFICIENT", "RCL-LAFEEF_JOINED"}),
    ((W, W, Y), {"RCL-ASSIMILATED", "RCL-HOLLOW", "RCL-DEFICIENT",
                 "RCL-LAFEEF_SEPARATED", "RCL-LAFEEF_JOINED"}),
    ((Y, K, ALEF_HAMZA), {"RCL-ASSIMILATED", "RCL-HAMZATED"}),
])
def test_combined_classifications_keep_every_property(radicals, expected):
    assert set(classes(*radicals)) == expected


def test_owner_examples_classify_as_stated():
    for c in CLASSES.classes:
        for example in c.examples:
            assert c.class_id in classes(*example.root), example.word.source_form


def test_preserves_underlying_radicals_separately_from_surface_forms():
    example = BY_ID["RCL-DEFICIENT"].examples[0]
    assert example.root == [R, M, Y]                      # underlying root: ya
    assert MAKSURA in example.word.source_form            # surface realization: alif maqsura
    assert MAKSURA not in "".join(example.root)


def test_quadriliterals_only_get_defined_classes():
    assert inventory_classes_for(classify_root(Root(radicals=["\u062f", "\u062d", R, "\u062c"]))) == ["RCL-SOUND"]
    assert inventory_classes_for(classify_root(Root(radicals=[ALEF_HAMZA, "\u0633", K, L]))) == ["RCL-HAMZATED"]
    assert inventory_classes_for(classify_root(Root(radicals=[W, "\u0633", W, "\u0633"]))) == []


@pytest.mark.parametrize("radicals", [[K, T], [K, T, B, L, Q], [], [K, "", B], ["k", "t", "b"]])
def test_invalid_root_lengths_and_characters_never_reach_classification(radicals):
    with pytest.raises(ValidationError):
        Root(radicals=radicals)


@pytest.mark.parametrize("bad", [ALEF, MAKSURA, MARBUTA])
def test_failed_classification_never_becomes_a_successful_class(bad):
    result = classify_root(Root(radicals=[K, bad, L]))
    assert result.success is False and result.root_class == "unclassified"
    assert result.issues and result.issues[0].severity == "error"
    assert inventory_classes_for(result) == []
    with pytest.raises(RootClassificationError):
        apply_classification(Root(radicals=[K, bad, L]))


def test_failed_result_cannot_be_constructed_as_success():
    from app.schemas.root_classification import RootClassification
    with pytest.raises(ValidationError):
        RootClassification(success=False, radicals=[K, T, B], arity=3, root_class="unclassified", notice="n")
    with pytest.raises(ValidationError):
        RootClassification(success=True, radicals=[K, T, B], arity=3, root_class="hollow",
                           is_mixed=True, notice="n")


def test_mixed_roots_keep_the_full_property_list():
    result = classify_root(Root(radicals=[Y, K, ALEF_HAMZA]))
    assert result.is_mixed and result.root_class == "unclassified"
    assert set(result.properties) == {"assimilated", "hamzated"}
'@

# ---- docs/specs/m5-inventory-consolidation.md
Write-NewText 'docs/specs/m5-inventory-consolidation.md' @'
# M5: Consolidated MSA Verbal Pattern and Morphophonological Inventory

Status: delivered for owner review. Not committed. Every record has teacher verification PENDING and engine status NOT IMPLEMENTED.
Code: backend/app/schemas/root_pattern_reference.py and backend/app/root_pattern/reference/ (data in reference/data/*.json).
Nothing in the generation, recognition, classification or API code was changed. The T05 catalogue (measures.py) is untouched.

## 1. Purpose and scope
One structured, versioned reference inventory of the Arabic verbal patterns in the designated source, kept SEPARATE from engine logic: 44 pattern records, 8 root classes and a morphophonological rule dataset. Data and small data-checking tools only. No engine integration (deferred, section 12).

## 2. Source and provenance policy
- Designated source: Learn Arabic Online, Arabic Verb Paradigms, https://www.learnarabiconline.com/verbal-paradigms/ (section headings: "3-Lettered with no Extra", "3-Lettered with General Extra", "3-Lettered with Resembling Extra", "4-Lettered with no Extra", "4-Lettered with Extra", "Paradigm Specific Rules"). The tables are NOT on /arabic-morphology-introduction/, which only links to them.
- Pattern strings come from the owner-supplied extraction reference (MIZAN_M5_Verbal_Pattern_Inventory_Reference.md). It is not a byte-for-byte HTML archive. The live page could not be loaded during this work (bot-check page), so the rendered page has NOT been re-checked here. A visual check against the page is still owed.
- Verification against Learn Arabic Online is not teacher verification. Owner approval of MSA scope is not engine implementation.
- The existing Provenance model (evidence_status plus a single verification flag) is shared with M3 and M4 and was not changed.

## 3. Status model (five independent dimensions)
Each record carries ReferenceStatus: source, owner_scope, teacher, transcription, engine. None implies another.
- source: verified_against_LAO (owner decision). EXTENSION: owner_summary_unchecked, used only where the Learn Arabic Online text itself was not available (root classes, doubled-verb rule summaries). Pattern records may not use it.
- owner_scope: approved (owner decision for the 44 patterns and 8 root classes). EXTENSION: not_assessed for rule records the owner has not explicitly approved.
- teacher: pending (only value allowed).
- transcription: certain or uncertain. "certain" means no malformed or inconsistent string was called out in the extraction; it does not replace a visual check. "uncertain" requires written notes.
- engine: not_implemented (only value allowed).
The two extension values are schema additions beyond the owner's wording. Please confirm or reject them.

## 4. Inventory structure
Files in backend/app/root_pattern/reference/data/: patterns.json, root_classes.json, rules.json (UTF-8, ASCII escapes, schema_version 1, dataset_version 1.0.0).

Pattern record: pattern_id, group, arity, source_order, english_name, arabic_name (only where the source summary names it), engine_measure_id (link to the T05 catalogue, read-only), form_i_class, radical_letter_map, forms, absent_forms, templates, unavailable_templates, structure, rule_ids, links, source_ref, status, transcription_notes, notes, unresolved.

Decision 1 (original and normalized forms): every written form is a FormValue with source_form (exact source string, never overwritten), normalized_form and normalization_diff. The diff holds the policy id (MZN-NORM-1), chained steps, character-level edits and "unresolved" anomalies. A source cell is also kept whole (source_cell) with its qualifiers.
- Policy MZN-NORM-1 is mechanical and makes no linguistic judgement: it only removes an immediately repeated identical combining mark (rule N1).
- Anything else suspicious is reported in unresolved and NOT changed (for example two different short vowels on one letter).

Decision 2 (repeated placement vs gemination): a template element is exactly one of radical, pattern_consonant, vowel, wasl, person_prefix, citation_ending.
- radical carries radical_index, repeated_placement (the slot is placed again) and geminate (the slot is doubled). The two flags are mutually exclusive.
- pattern_consonant is a consonant of the pattern, not of the root. It may be geminate (Form XIII).
- First occurrences of radical slots must be C1..Cn in order; a repeat must be marked.
- Resembling patterns have root arity 3. Repeated placement occurs in R-01, R-02, R-18 (C3 again) and, outside that group, Form XII (C2 again). The quadriliteral twins Q-I, Q-II, Q-III have arity 4 with a real C4.
- wasl, person_prefix and citation_ending mark citation-form material (initial connective alif, imperfect person prefix, final ending mark). They are slots for M7; stripping them gives the stem comparable with the engine.

Stem names follow the engine (perfective_active, perfective_passive, imperfective_active, imperfective_passive, imperative). Source column labels are kept (command, perfect, imperfect, active_participle, passive_participle, gerunds). The source label "Gerunds" is kept as the field name; it is documented as MIZAN's verbal-noun column.
Templates are derived only for perfective_active, imperfective_active and imperative (the stems the source gives). Passive stems are "not_given_by_source". A blank source cell is recorded as blank_in_source. Nothing is inferred.

## 5. Pattern groups
| Group | Count | IDs | Root arity |
|---|---|---|---|
| basic_triliteral (Form I classes) | 6 | I-1 .. I-6 | 3 |
| general_additional_triliteral (Forms II-XV) | 14 | F-II .. F-XV | 3 |
| resembling_triliteral | 20 | R-01 .. R-20 | 3 |
| basic_quadriliteral | 1 | Q-I | 4 |
| additional_quadriliteral | 3 | Q-II .. Q-IV | 4 |
The six Form I records are six vowel classes of one form, not six derived forms. Resembling patterns are a separate family and are never counted as Forms II-XV. R-01/Q-I, R-02/Q-II and R-18/Q-III are linked but stay separate records (different section, heading and arity).

## 6. Root classes (root_classes.json)
Eight classes: sound, hamzated, assimilated, hollow, deficient, doubled, dispersed weak (lafeef mafruq), contiguous weak (lafeef maqrun). Classes are never exclusive. Each records its structural condition, the radical positions and the engine properties it maps to. The engine calls "deficient" defective and "doubled" geminate; the dataset keeps the source terms and records the mapping. The engine has no lafeef class: it is derived from two properties by inventory_classes_for() in reference/classes.py. Underlying root radicals are stored separately from surface words; the roots of the example words are MIZAN analysis, not source statements.

## 7. Rule dataset (rules.json)
32 rule records in seven declared families, each with an extraction status.
- 24 paradigm-specific records extracted from the extraction reference (section 8 prose): Form I class remarks (3), IV (3), II (2), III (2), V (3), VI (2), VII (1), VIII (6), X (1), IX/XI (1).
- 8 doubled/gemination records (seven numbered rules plus the jussive/imperative alternatives placeholder). Only the owner's one-line summaries exist; preconditions, operations, exceptions and examples are NOT extracted and not invented.
- Families hamza, assimilated, hollow, deficient and lafeef have extraction_status pending_source_extraction: their tutorial text was not supplied. No rules are invented for them.
Rule fields: rule_id, names, family, kind, description, preconditions, affected positions, underlying and resulting form, required environment, affected patterns and stem categories, related root classes, operations (controlled vocabulary), exceptions, ordering, examples, scope (M5/M6/M7/derived_nouns_reference), source_ref, status, unresolved.
Ordering: an operation sequence is numbered only where the source text states it (MR-II-02, MR-VIII-01; MR-DBL-02 states it in words). Otherwise ordering.basis is not_stated. No universal rule order is assumed.

## 8. Supported and unsupported information
Supported: source strings, normalized forms with diffs, perfective_active / imperfective_active / imperative templates, source participle and gerund strings, cross-links, root class structure, rule summaries from the extraction.
Not supported / not recorded: passive stems and passive participles for patterns where the source is blank; any rule text not supplied; any rule order the source does not state; generated surface forms (no claim is made that any generated form is correct).

## 9. M5 / M6 / M7 boundaries
M5: classification, pattern inventory, stem templates, stem-level alternations. M6: lexical vowel selection, lexical exceptions, stored stems (for example Form I class tendencies, Form VII initial-radical restriction). M7: person/number/gender, mood, jussive and imperative alternatives, clitics (for example ta deletion in imperfect prefixes, feminine plural simplification). Derived nouns: verbal-noun rules are tagged derived_nouns_reference and are not M5 generation rules.

## 10. Known source transcription issues (15 records are transcription=uncertain)
- Malformed strings preserved as source_form: Form IV perfect and Form II perfect (doubled fatha), Form IX command and Form XI command (doubled sukun plus a fatha and kasra both on the final lam), Form IX active participle (doubled shadda), QIV command (fatha and kasra both on one lam). The doubled marks are normalized; the fatha/kasra conflicts are NOT resolved. Templates are withheld for the three conflicting commands.
- R-13, R-14, R-19, R-20: final-alif-maqsura endings flagged for visual check. R-14 imperfect (no sukun on final ya) has two readings; its template is withheld.
- Form I (I-1..I-6): merged cells and intransitive/transitive sub-columns are flattened in the extraction; column alignment is unverified.
- R-01/Q-I, R-02/Q-II, R-18/Q-III: cross-section duplicates, preserved and linked, not resolved.
- Q-I: the source row shows a concrete example verb, not the abstract pattern. Its radical_letter_map records the example's letters.
- Rules MR-III-02, MR-V-03, MR-VI-01, MR-VI-02, MR-VIII-02/03/05/06 are flagged uncertain; their examples are quoted as the extraction gives them. MR-III-02 says "passive imperfect" but cites a perfect-shaped example.

## 11. Known implementation limitations
- The rendered source page has not been re-checked (see section 2).
- Imperfective templates include the person prefix and perfective/imperative templates include citation endings as marked M7 slots; stripping them is needed to compare with the engine.
- The engine catalogue (T05) is not updated. It still marks Forms XI-XV as archaic_poetic / not_established, which conflicts with the owner's approved scope.

## 12. Deferred engine changes (not done here)
1. Allow geminate on the engine's template_consonant element and render the shadda in combination._render (needed for the geminated waw of Form XIII; the engine schema cannot express it today).
2. Extend SurfaceOperation beyond initial_epenthesis, or consume the rule dataset.
3. Load LAO templates for IV imperfective, VI-X, XI-XV and QIII-QIV into the catalogue; reconcile the owner-scope conflict above and the T02 Q2 question for Form IV imperfect stems (the source says the pattern hamza drops in most conjugated positions).
4. Decide whether the engine consumes this dataset directly or through an adapter.

## 13. Findings on the investigated issues
1. Repeated radical placement: already supported by the T1 template schema (repeated_placement); no engine change needed to represent Form XII.
2. Repeated placement vs gemination: distinct in both schemas.
3/4. Existing inventory incomplete (missing templates for XI-XV, QIII-QIV, IV and others): the LAO templates now exist in the reference dataset; the catalogue is unchanged.
5. The engine SurfaceOperation can only express initial_epenthesis: rules are held in a separate dataset.
6. Imperative assumption: not reproduced in the supplied code; generate_measure reports TEMPLATE_NOT_ENCODED instead.
7. Provenance: separate five-dimension model added; Provenance unchanged.
8. Failed classification: the supplied code returns success False and apply_classification raises; not reproduced. New tests cover it.

## 14. Tests
New files in backend/tests/: test_root_pattern_reference_schema.py, _patterns.py, _rules.py, _classes.py. Existing tests were not edited. Run: docker compose exec mizan-backend pytest -q tests/test_root_pattern_reference_schema.py tests/test_root_pattern_reference_patterns.py tests/test_root_pattern_reference_rules.py tests/test_root_pattern_reference_classes.py
Then the full backend suite. The source-cell digest test (SOURCE_DIGEST) must be updated only after a deliberate, reviewed change to source text.
'@

# ---- backend/app/root_pattern/reference/data/patterns.json (gzip+base64 of the exact JSON file, 396560 bytes)
Write-NewGzip 'backend/app/root_pattern/reference/data/patterns.json' @'
H4sIAAAAAAAC/+2dW3PjNrLH3+dToPRiT+3YY10tz1QecnI2e1SVZHdms66pPSeloiXKZlkXL0nNxLuV736aN4mSeAFAgJKI/0sy
1qWbRIMNCP8fGv95w1re5MleWOOvtus5q2XrA2u1W+/o9anlW57tj51p8NrC+be1vF70r+lzD9Z8/GL5vu0uvZ2Ppm1c31zfhG++
uKuv9tJaTmx6/T9vGHlcrd2JPfYdfx681vrJttwl+961HpwJ++ty7ixtdpX8fU/+2N8s15o6j4vQ3cbA2p0HX3/y/Rfvw/v33759
u54Hpqzwm6vQ0PVktXgfXfPVS2LlfWTG/t13rYlPVzx27Znt2tE1tn4e/fP7X8Y/98f30b3+LbrX8WhJN+Kv3Nfx5+Tj14vpga3l
yg/N/N13neWjx+gKbDZzVwvmP9ls9W1pu1fe+uVl7thTtv0e21zDO/btyZk80QvUdtP1xPbCb/rWw9wma0ufroLe9Nfukiw8vDJr
yawJfcxzgk+8WI92yu41G/nM8RhdFrPo0759NVu5V8E/2P/8+vNPzHInT85X+5r9+kQf+7Zyn8nJej4NvzFfWdPQ+5w+Epm+fFj5
V9RpJs9v3zFvFb5L1z2li59Gn3iyIncPth3cVvRhevOJPnIdtRddvuvYX6l1qfMEzbVcz+dRcH3LX3vjB8tzvKAZo2B/RzF0ZtRi
Y+vRcpaeP/7p+7++i1pz7E1WL/Z31kvY1abUHHTJtkVe3e9e6MIoCnST9rb5Lzy6qsnKndKHp/bECTqtxy6f6ItkwGWeHUWk+zZo
FPs1/LZDdxhYCxp/NWOBfbYik27oj16hBl96E9d5Cb8bvGgvH4O+HN1RfOMT2/XpBsYLmz4d3N/O176L32bh29SIbGHNKVwLutKV
S9dA4ad2CXuAF/Yv9o0ae2LN58En1hTpZXife/GfruwoJNSn5tbEpp7w1fHW1pyFsWFxox7G8rr1hv0RPMaP7mr9Elzw/9JdBI9x
/FJwC0GsJmO6nLlDD4o1D+9085g+2VYQguCD3auf7OBZIuPfHP8puL8/Bxcaf8FyHf+VPteN/qReuPTpz0H059TeNFP4eDm/sx+p
ZdiIfV19s+lO5pbn0W1evtjujCL43lnE/4o/8GI5rkd9dh40YPjgBLcbXSWjVtzkhyCaKwpc0PDvwmbzyBk1ihN0r+BVL2iXsGH2
2+LRXgZNMLamUye4VPqnRMP8JbLC0zrtXmbzBE3jsdHo6sv9B+o65MhyXznvwbU9e/FA6fNR5to/b77Nc/mdm8zL//UbdfFXtr0S
low47LJ7FcSJ+jxzVys/SI4W9VzrOejV/1pb080lX80detF7sl5sepI/r4IMGFwF636kjyZGvDm9vrBeKV2x8OGYRo/DNfueMkHQ
KShTzqyFM3/9EHaGVNPmNmH0SOxcTW4D9vieit5e3DPb7b8Cv7utEAabfRrlXmuqq8pdMMfVdjOv9vuN54xL9uiaR1efRnEjv2G/
BXmI3l84y9V89fiazCcebXe9nHrxn5sLnlsPdjhB+Ev8fnQJ4UxmTEPJPJzYxPOZJV1n8olkAP91mx0mq/l6sQyG0dBqkGwvYrMX
1yycMFD+ty3qjY4f5JIgs8TTjsB0bOBjOuOElgKTz/bL5jvhdbGltbC34aJGXCxoPMm9wR/i9zNvMMyClk+PfentXcSGLoKrCq5m
+90kBuFYsJn8pUeD+MV4vji6asfuykaJvbwQ31swOLvbXk4jKWXtp3HQMEl22038rL2xF8z+kk8m04rQBA3GwbjrrV07ucz4S0F/
Gzvj0FLSzHRL0fAxDt2ET0r08bhRd99bBy0UBYwyaJRbxvPwORkvrJe4rei9/1vfDHrtxFLwV/cu/VevF1r6Lb6dBy8cyZMZ9849
7b+5mTVtPxI+Sdtb2utK2wafUK8ObiO4gs5teB2z6EqD//Y70XWmXu9Fr8dXTg+SNV/b3uY2WeJg6yK4lCouwr7r0oTI+TfNAxVa
s8J5+9SZzbbtEsZ/NXcmr3FX+fmfv1z98tfPPycdO741345mRb+lXpw8We54dfj6eknj2WpOA3D4TvLGH9sroiw4D6a5bhzD+I0/
ov9H34g/nvTO4lBGrdGzU61hb1ujZ0uGj9dsfsgkLJxnmDapoiRQVqoNcruwbLiEjBcETdbOeYYu+AH11abk6vrOxHmZ2/zPWpSR
onbp30Ttwi6dZfhrzwnMvv3I+L6U+oqCpzXLh9jTymnhNEPeSoeg9Wbvs2hFzlbMaMPMIYqmU0JPUJ8jvwy3r8snRGlHBdFVYfM8
E+XeL7Ci9Bj19fSIH0/ewnH/ZsLKJwfxF6JXBodfm/F7mBUHqPCS4qfWSn+hNMXHX+2oTu75zcqbloQsNDq5l/W4qpPbUmtNbd1Z
1T4qZMGEVpQbqGTtGPDUZyV1meed044JLVqlFTtNmxin1ghp8Y40jvFmgS5+2bcXpEL49uE6ZDCTjn6SpiZa9txekJns6cKzEy71
JcuRqWZMFigDVfP3zTpr9BbJnOR/Og7FkMA4vT+z5p69/cyjTYvwkXC790604plegozmNPEy6e6rkTi7N8F8l3sbkZH8m9g1rvU+
NkvBErdRHo0OonFC0eieQzQmjh+lxPh7JxGXnDtqzSzSbPcTZPLzZ0N+7A8T2cuq8lmRDHjUYC8E3ji/191g8Xpqq+7OfBaJHhlS
eYZcG5Ih5ZOJJZNDiL6aHyV1dG5bdUcZqQOpA5Ork59ceevn9VJycpX6ebpeWl8tZx5Ax+Pi36SxyhNZ9ceP9G8iUV7H0fJAK2vC
VvKV1GUQ4LKeEOq8zcybNg/AvVR2TtJT8nx336TufBuKg2//thExokAUfCTBbAIKl6i1ZZ6BnM+lAaH1PGCQUt9vEeX4nP47Xl2h
2en21isi74HViG3mp3JpRSLsA/PVxCL4vegLEaL+LqHK3NU3tuHAVOH2Gzi7s9tLAsR6205xP4r4vgNuPLmiFD0ezrtjgHxz3xFD
Hv1USD/4u8x2mCKXMbi9udmQNkv6N/X9aDJBxlNXvWMm3Dew7c6tv0eNGFH/AVG/sN1HavHFeu47V0HbBuKa95GlF+veb//JvPXD
VQT2eSHAPpsHDbtMAPkn2yF0fe48LoMLS3YIJM2VT4Szy030klh4rBPabLeJfrQXrEe07Q90cUTh/+6zlwDidUMw30u4dHt6nYbc
Nrf+W5J79hfdUtzqPmjYUQIadrhBw86RQUOnaaBhvFZ+IJknWIQC0FDMRRloKG0NoCFAw9MGDfdRJKWgoQApJWvnzEJXIAflI4it
h7m1fKafHHsz7EzaKu/DW2Tn4BPpGQrEKIhRiAbEKIhREKOwoowMqSZDOhCjDBCjHKQOpA6kDohREKMgRp2GGNWBGAUxSqcY1VUi
RnW5xajukcUoyxQxKi0aaBKjsl3IilGl1iBGQYw68aoXts6qF7aiqhc2xCiIUfiFDjEKYhTWSyBGQYzCijIyJMQoiFFIHUgdmFxB
jIIYJStGRd/++fPVj6Orm3Z6gbih+lQX+hT0KZ36VE+JPtXj1qd6NehTDvQp6FNnrk+lt44p1KeyzUoUsoM+BX3q/KuyH3bp/Oq+
HY6Cw52uzu6Re+FVnuOz7AYVS0+qKeErZK0hbSrWwQumAl2jUpRAPfQsFkQ5nlIFTDGAa+BjFUAiYHkWi+XYuQESASQCSARkSMiJ
IBFAIiB1IHVgcgUSAdtizxg76AE7AHagEzvoK8EO+tzYQf/I2AFqtKJGK7ADYAeo0YptsdgWi1/oEKMgRmG9BGIUxCisKCNDQoyC
GIXUgdSByRXEKIhRFbfFdg3YFtuHPgV9Sqc+NVCiTw249alBDfrUukCfWjdNn+rNcraWzJTpU2IuyvQpaWtmlW2d6SnbOqtctnUG
fSp3O9dM57bYmaJtsTNsi82UXK39vY5cW2RzP5Te5n/UXbM791VBki6z0/jdtFX2zprUXsZuvsTO4tPYWTw7GO2G+2k7ap/OHUcK
j6etO1+rlqMFro/7Gapms+G5qCiE4tmJ0xo2i4PPAZ+DaIhFYw0JCXwO+ByI7MiQhmdIs/mcNVIHUgdSB/gc8Dlnyud0DOBzBuBz
wOfo43N+vBrd7wM6j3SXxOWMrenUCa6P/ilI69wW0Tr3mYBONFHrb1dFo/XQZCW0VQTv3GfTO1v45cwxnC7PbtBqGI6EC1nhyORt
4jstY5dX75cGc+QdVdUDtWI7m5dSBrYzhMDAL+2r6fqFLNLkgh5095lGy8Xqa3peHc7tbLozW0VrhQ/+LP1rU6SZtlb+2Pwzr+/m
3PwqTNpT+gnu711W3C9odHf9nd+kqTftMPt0st4Khp/N6tue6VQXST5Wei/H5KlmOvf7zxTt9581fb+/JE/V1xnCvqIQ9o0KYaZU
Kx3DqmCakHHZGJoJvERT8uKThnYn6eJzFQkXBbOUataaw1RoZCQO1myOs6zfbQGagDwBeQK1bMF+GMh+QMBFhkSBhfNgPzBjxIwR
+RD5EDNGAC2NAlripo1Hlx2vlRmX0f3VzUaZjv/u7P19mjVq/hIhBIIgzM63MmiYLaygHIfpNhyHiR+/D+xCTu+8YNucwR5e2XYF
lF3mSq5vPybRoweZbpg92y++OnBlpB5cGRaBK6MCcMXaB1diSa8YXBk1G1zJ2KzeVoasiBkX2lHfxmkG+/kh3TJKABUZF+JBPGco
Ra6FDnAUzqYBiFI7iJKfc5ThKOUuRKAUIWuGoinqg9pXGtS+gUGtDqvkp0+NUa0CrghZazK+wnOSTnFdruhDh02ZLtKR+4Xcj3Jd
mIqKMOItwMHYqLDZqIowZZ2EdworYaex7Vi9BU1pO/lkUvEZN6dCESoOQQqtrCGSnIFgQEIEdAboDHkeeR6oCNA5TA+RNpA2MD0E
YWYuYRYb3jGouXzSaLSHlp1sOSVtKNkIKJkClEyEUjhJiEwDRXZXSJEVYGS9VP2jaNU6XsfupVdY82Ayg2iydOMop8nKjfOBSEJ2
DKHJdnq1ao6s3Lh44GohyE79NLIZT9dWDC0VuRCHljitGQ0tqQxqX2lQ+wYGVRW0lJXMNEa1OrTEaa3Jh0wJtEzhUVPlLITGHiB4
FJI6ywBimgzEANg460XgggMZLJwTBWwD6/LANoBtINsj20OFBbyB5IHkgeSBqSIQDpx6FWEaB9yGgeCGEeSGQm5DBSih4ZSo9k0B
J3EvUmwnhk0Ki+00/ZCog+16xTSO/FFR0o5E9hpK2GzysVGC7SN/bJS0I3XBNZaysEVbqxpxIe2ulL5QYdk4EoOnvRRSGTLu+NTb
ipbNozXqeOQrulMXeZShyW2ZWU6RmJ2zjDjrg+gY92fy5WGErDWqKIdM8MpatqJNMB7nc2CBhQMLoKtgUyyCAUUF8M25wjcVOjOG
YQzDyPwYhjEM4zQ4ZHVkdUQDWR1ZHbgacLWaKg6lz7ezFJ9vt3e83d7pdsYdbncPrK1+rE1D+Z92u4hr4zxFbrf8TyHYNjKTbMvb
Ga6cbCt3JC6FCtk0kGxTXidI3pG64IJs420tjWSbZLESdZZBtumtNyTjrhrfhDpEFSJfA9lWvT6RkY98JbJtp2VmWuC0IhcVB+0Z
4CnAU1jfx/o+NqXjAcEqPxAqIFQYjDEYYzDGYIzBGCAVcjtyO3I7cjt+aAGnAk5VVv1LK0K1Vw/s3rhyYPeoBnYMbErHuWntTiE4
VXRyWrzdvb1VeCIlZ3cbfB5A1fSj06JW2Ckb0NnXwhQeplbVXYF4p85yk6Eq7lZSg1ZVdKci3MCsdjXtssdCAWAl5ogPrZK2aejB
bbrCLO1I5IAnY8Jc/Si3srSnPc5VjnWTsNlkYKpwTFN+YltVd7KDM04dUw1VfbO8U1qEdYxfFof4Yuy+aaz0Y6UfSJWxSBUGMAxg
GMBwUBUwJPw0QWZHZkdmR2bHTxNASMZCSKMDDCk6l3D/le7BK72DV/oHrwwMA5pwwOERkKYvGnimbgHP9KUMZup2sw875EGavpjD
M0XNdKgxpiUpTWxTVdd82ppCL4YwT/wtppx/qupadZcAF7VhDoQfIwWMlLxTPl5KiX3j2Kn6uoISp3ysjcFdoQpfJZ5Ka+0LctyV
EvuGMFiHbXWINGnisaq6lp0sSHsBp2WUGHIaKkK324I6AnXk7DQ4iDzgz8CfgT9rbEkvDMzIoRiYMTCDqwNXhxELIxZGLIxYGLHw
UxK8YLN4we2oqQcf/BKwgyYRfl+A9x2jYpkGwK9XXLCstF7ZQAbuuzeqXNlgq1Kmj+vRVa5Mwh1niYxqlk0pV1bYSurLlUm4UxFu
YHmbNuB6LFSUKxNyxFmuTNameeXKtIZZ2hFnGSuzwixexuqgffSWsZJwJ5u0DS1jVcBVth7m1vKZ1gYyftcCpzr9teLeoFX76iRO
ucDeckQDa8XAjoAdYQBDysQABrETeA5+miCzI7MjsyOzA2MBxqIdY+kN1Je9Mo1cuUdpqiOwKyMdtan6BejKKLs41ZbqyORSRl/M
PEUvr95OPyUV9m8Un98i5lT8FBcJyyrkr81LKQPb/BsY+KV9NV2/kEVK3dSD3GdKP4vV1/REJhxMbbpLW3Urhr1rtvNLTLL5thb/
2PwzT/vLaZRVmAqm9FPVt3cvMe5HlEZdf2cel3rTDrt7L+stn3J7coNpGGmvGyUfK72X3WS3/TQ9dssZRdKnXDz2nlauPw4nUB6z
fDaZr6lXuKzLLqN0wf7xp6At335gQdS98M9+O3r1z9FfNx8ZJVq28ba9mmMeu5jfFxTnhHJHKvMADlnMbyHFxysWuRA/WJHTmtFH
KuZ1e/nQSjsSP2qvxgBrGq+rtNbBGC3UTHWOy8P8cfmudFxuqx6Xj3r64SEFHXNWtpbTD3ndyY6XQpaBjQEbwx5WLP43hUuiVWGs
/QNLwml8SJBIkHUkyLPUEbPom9QUlebDFqkpNIEcJ6uEJyc9ZhnM0RJVaY4j4zbLj4zYLb9eKtQcdzStD+yiugJywba5hD28su2v
UXaZu8Dz9mMSSXpa6ebZs/2SgGWKr063kJC3uBhfvvhylcIGTSWDYpX5HBv+TbzuUHRwk47CDoOik5tGMur4lxHU8d0dlEfQyMtd
V1PIhOw3Qi/nuWMp1bzAMLRzTu281yjtPKtHaFTQi9ypzxJQ08vaSaOmnu2omrJeahP6utIwSzuqpq83NMzqxFwrVVKjZmGX03VF
kVfcCwRfCL7QM6BnSHUsC6ovVF+ovsiSyJLIkpB+If02uE76CNJvrdJv/pr76QjARddYx5p4DVLr0W+xTHDVobjeFiqukpKroZrr
jm4/LNqcoKZofkXXFXclinsxpZg+d4upL6xf0bXqLoGC+6U7QXMfI52bWUudVtzeKmIfgpy2rqDEacWNsM3vClpEu51zieoV7Ypc
qxPtOL1AtINoh+VoLEfXuQnpRMqyDlsn18t219HRyXBEAVRhqMIYhjEMYxjGMIxy3DhoAT8TMT5hfML4hE6G4yJwXIQZx0XE38o5
5qHC0RFDNUdHmAPu4ZiI+o+JoFbXAWYNi8EsWTILaFYiSbePAWW1NeNYbYBYYm1VN4LV1gxftYFdCRBK7XqBq7Y21KoNyEqIR2rX
i1e1tYFVbSBVhcTRQVZMKH+dMFWp04oYlYh9AFQAqLAyjpXxRq6M5+zr1bQwDvIIS8ogj0AeYfzC+IXxC5IokB38MEFiR2JHYgfr
AtbFDNblmHxL1leBvIB5OQbzcq8BebkrRF7u5YiXe+OAl5QuFKtGB1CAStRFyJ2Q8CVr2Sy8haOVVIItQu5UhxswS3k7qcNYOB0J
ASziNk1FV3JaSj20wulICFcRt2kWqJL3GMxUwymcjpQk6hkgFEAop7bWW98BCcbgAR0EA6wGWA2wGkjzSPMIhmlpHkgD8h/yH4KB
aS6Ufyj/BQ5qOKbKHJ3/HjJ//TK/BpW/c1Ok8suJ/EZr/NG7h+etaNL4y93JaglClo3V+PNaSZPGX+5Odbih8Ze3kxaNv8iRrMbP
aRMa/05LadX4ixzJavycNo3V+HceA50af5EjJYkaGj80fix+GnLgOramYQkUSj+UfiR7JHske+j90PuRBZEFkQUx5YXqD9V/zwHU
fnVqP8T+usX+z1c37X2xn75sLx6opzwKi/ztbJH/88Yi21pk8ZWwzRWIqP+70noD1f/e4Xa7TkocV3GAhYyLAqmomrUGK/vFLaNE
zZdxIRtKqPa7imhZl6+m2ks4KlXtq9k0VLXXFea+hjD3jQ1zpnyrJM5VIRxpRyri3DgIh4vOEBnHwpWnuxqG311HagbhXJvNoTM0
0hYNqTmLHVrnVQG4i051RmvOp3C4NSiLxlAWa+NLpGO4wnDV6E7lmDFc1cyJIPsh+yH7Ifthsg4+5Hh8SNanpc+GUM2HvEl1yD29
/9PVaLPE6dpzK4ESPNLcx6TZp53PrIUzf918PKAM9sR8156Q9M9Iy2a0vDfdSvvxGx6tFtrMf7JZZHoj+T+sfUYcxisRGgGB4tvx
Nzx2GaxVBgSHn7AhMcSxYUViMCX06q5WPguZhLfXqd54bEAm1URijMz+FzMwmS2xoRyT6ZmMyURufnBXnneVNMh0/ULL5NQ9P7Dk
YfGenBfmr+JOvXy2c7q+47GXAKRxyfw7Rq5Z4oxdbmKVtLzHbsPu3G4zsrJg3bg3l6E7HYXoTkcK3ekA3cnYFHywN55HxZEv3FHR
XcEGYXWWm1y4Q6qV5At3VHSnOtxmF+4QbzMFRTzknfIV9FBi3zhMiL/VFCJD8k75sBIl9ptcAIT/UalYAETakZKEjwIgtRYAqe3E
2uKdeFYLy94QISBCQIRAp4IIAWLoTOuyYDaB2QQSP2YTmE1gNnFyQBcGJwxOyCMYnDA4YXACbwfeTj9vFzdzPOzn2NSJ4IHBO3sG
rwMGDwxewOB1FTJ4XSkGrwsGT6D0w1B/+ayh0vJZQ5TPKmoZveWzhkrLZw3BznFVoBrWVT5rqKF81hDlszgrEw3rKp811FA+a4jy
WUJNVUf5rKGG8llDlM/iGcf0lM8aaiifNUT5LJTPgkJw4tE4DVWwN4QqiDMcgMehoBYGMAxgGMBQY8aEo9iQD5EPkQ+RDzGhBwR0
ZoeycYM/lAi0gD8Nx166wF7qP6GtpxAx6UkhJj0gJpKlH4b1lnkaaivzNESZJ5lW0lvmaaitzBNQFfGKSMNjlHkaai7zNESZJ4mK
SMNjlHkaai7zNESZJ45HpYYyT0MNZZ6GKPOEMk9YesVCOBbCsRCOXoaFcJAtKPyE+QXmF4gG5heYX5g5v0ApKHRdDFcYrjBcoZfh
5zC4sOZzYdvBH5iYPCbWAyZWPybWV4iJ9aUwsT4wseJd9LGE3kmpr6orEfG64Ns5L2HNkEpEhy2jvBIRrwvZUALvyqr+kd/lFVci
KnckXolIyKbRlYjUh7mvIcx9Y8OsqhJRftrTHufqlYiEbBpSiahsHIuK+QT/vZmw7ZfjB8TK/nLntlqfEL4+tWP3GRcwesffvmIh
LGtZaWsoCoU95Ge2itvURfaGaCDQCqAVAJ1DUSikFgxgGMBQBAVFoZAPkQ+RD5EPAf8A/kFRqBOnffqgfeqnfQYKaZ+BFO0zAO3D
XyiiWMFRXhSK15140QgJywYWhdJEB1V1pzrcKAol1mYai0JVwg9U20dRqDooI3mn1YpCGUAfVSoKlfGo6CkKVe5IScJHUSgUhcLS
KxbCsRCOhXA881gIB9mColCYX2B+gfkF5hfoZSgKhaJQ6LoYrjBcYbjCM4+fw+DCUBQKmFgGJjYAJlY/JnarEBO7lcLEboGJFRc0
2DmGx9JSFIrXBV81AglrhhSFOmwZ5UWheF3IhhJ4V1Yhlvwur7goVLkj8aJQQjaNLgqlPsx9DWHuGxtmVUWh8tOe9jhXLwolZNOQ
olBl49hugSSNw69MdSdpm6hEhI3LOLXA4FMLIEphgRq8FioRYQDDAIYBDJU3UIkI+RD5EPkQ+RATehAn51yJyAJiIoGY3AIxqR8x
GSpETIZSiMkQiAl/dYJitUF5JSJed+KVCiQsG1iJSBOSUtWd6nCjEpFYm2msRFRJ81ZtH5WI6kBb5J1Wq0RkAPJSqRJRxqOipxJR
uSMlCR+ViFCJCEuvWAjHQjgWwtHLsBAOsgWViDC/wPwC0cD8AvMLVCJCJSJ0XQxXGK4wXKGX4ecwuLDGVyICJiaDiQ2BidWPid0p
xMTupDCxO2BixbvoYwk942AfZZWIeF3w7ZyXsGZIJaLDllFeiYjXhWwogXdlVf/I7/KKKxGVOxKvRCRk0+hKROrD3NcQ5r6xYVZV
iSg/7WmPc/VKREI2DalEVDaOKatEJOZIzSCMSkSoRIRS+ae9sotS+VigBq8FXguViDCAYQBDL0MlIlQiQj5EPkQvQyUiECcgTlCJ
qA7E5A6ISe2ISftGHWLSvZFBTDZXAMSEozpBsdqgvBIRrzvxSgUSlg2sRKQJSanqTnW4UYlIrM00ViKqpHmrto9KRHWgLfJOq1Ui
MgB5qVSJKONR0VOJqNyRkoSPSkSoRISlVyyEYyEcC+F45rEQDrIFlYgwv8D8AvMLzC/Qy1CJCJWI0HUxXGG4wnCFZx4/h8GFoRIR
MLFDTCzhhYCJ1YmJtRViYm0pTKwNTKx4F/3O2S8DLZWIeF3w7ZyXsGZIJaLDllFeiYjXhWwogXdlVf/I7/KKKxGVOxKvRCRk0+hK
ROrD3NcQ5r6xYVZViSg/7WmPc/VKREI2DalEVDaOKatEJOZIzSCMSkSoRIRS+SiVf7jOPoAohQVq8FqoRIQBDAMYBjBU3kAlIuRD
5EPkQ+RDTOhBnJxxJaIBEBMJxKQNxKR+xKSjEDHpSCEmHSAm/NUJitUG5ZWIeN2JVyqQsGxgJSJNSEpVd6rDjUpEYm2msRJRJc1b
tX1UIqoDbZF3Wq0SkQHIS6VKRBmPip5KROWOlCR8VCJCJSIsvWIhHAvhWAhHL8NCOMgWVCLC/ALzC0QD8wvML1CJCJWI0HUxXGG4
wnCFXoafw+DCGl+JCJiYDCbWASZWPybWVYiJdaUwsS4wMYFd9BFFdaN6z/yeWYkd8vkWTKwylKoR0LvTEqx947IhK7CDmkK9FLxi
Vav7VdFdxfpCfJZRZWj30ZjqrDuz56JixZl8a6gptNdI0fFpD/pju+dISYTzbZpYUyhsk86tzmpCBS5kh9xSa6gghA3HWFg+RjQa
snJ5lE7VOvghse1YpT0L/A4q0yAxIjE2NzFmPuaO00IZFyQPJA/owYr14GfLcy3owfXpwVB7hdTerglq73qpUO+NLPxInWt+FazK
XC2sf5EkajEy4L5+YI7vMRJeyRjbPGXvt+unLLpWj32jRmOzufX4SJ+kp559dTxa5mF0U5NnRtIks+gD5Ja59uN6TqIvpQf28Epv
WfPV4yu73MQpaXWP9cIvttt0FfaCdd5epxXUahJ1T6FE3ZOSqHuQqCV3N9dQzkJtCYumla1QV6VEhaQt70hNWI2Wum2p1rLqqkmS
6VRhTZIy+6hJolcIl3GnsA5J0wRydRVIqoVYbVjNCiXqjWCDFTZYYcUWK7bQwbF5FtkEuR25HbkdxYqOo8Ztfh20rMWD87herb3g
h4dn3F5ObN4Ul/N6kPMg502395WRWSg7rliStRgJcvTalF1eRCuyF8yaUYdgYSZlF8HfPpvM117wYp89WR5brOhGKI8u2WpJHS/q
69dvk55IeSbopBfVV4cvorst0SX7CnXJvpQu2YcumbvEnQp3FOI43DcKTlWQcVG6lC1rrcnbawtbRsmJCTIuZEOJkxE2m9y4uryK
rbZCjjg32craNG97rdYw9zWEuW9smCttuOVKe9rjLHCgiQqbTd5wyz2OyW+4lXChYuDFhtvz1oF7fWgFTdYKGrLIjkqO0ApwsMFp
bYzGAIYBDAMYjqhH5XzkQ+RD5EPkQ0zoUZq92TgPjS7AecRxnj5qsddfi32gECgZSAElAwAlJZvouHUGabikqjvOzXXVLJuyGV4/
gFLVnepwGwum2HJtpnp7vCqFW7V9s7fH1wWyyDuV2CpvFuAivmG++FGZVQq6vCMlCX/WlOBiCz22WTbkxHMshGMhHAvhIFtAtphJ
tpz9AIb5BeYXmF9gfoFOBfAIP4cxXGG4wnCF4QrDFX4Ogws7wTJP74CJVcXEBsDE6sfEbhViYrdSmNgtMLHiQ6p7Az11hyRc8B1S
LWGtyXWHCltGTd0hCReyoQTetSEeuLq8irpDQo446w7J2jSv7pDWMPc1hLlvbJgr1R3iSnva4yxZd0jWZpPrDgmMY9WqD0k7UjMI
oxJRFQUfZfEhFxzIBYMWFqixQI0FavBap1+JCAMYBjAMYKi8ASAI+RD5EPkQ+RATehAnDa9ENABiIoGY3AIxqR8xGSpETIZSiMkQ
iElGdYLblASYV7xjsH+qmRL0RKXrggoGerw0uVqRVIupqVyk0LXqLgHkpbTIT+5jpKCikbxTvopGSuwbisXU0RWUOBXBKIzsCnwV
jQrzZ/z6QVtF36pI0Kh0LTtASHtBHSQN4MY3y5sfZ6/nbavu1StswsPCOxbem7TUC5Imvgtad8W6O0CaEyh8hGEYCRLDMIZhI/Xv
+obhmnEg/EzE+ITxCeMTxieMT8CzgGfl4VlZnz5lVOtNqo/uQTefrkaj0UZnce25lbBBHqEvY0Jn0u5n1sKZv24+HsA+e0yNa0+I
wGGElDDSD6ZbwiZ+wyM5wmb+k80i0xvy5mHtM8KhXgmUCnAw346/4bHLQAwJQCo/QbRilmqDbMWUWOjVXa18FqJBb69TXbThtNoQ
tJp6Wi1y84O78ryrpEGm6xfS4ah7fmDJw+I9OS/MX8Wdevls53R9x2MvAc/mkvl3jFyzxBm73MQqaXmP3Ybdud1mZGXBunFvLiPo
7hQSdHdSBN0dCDp1BF3N1Jw+Ug50HDc8dncMLu5OMxF3BxZOgBWyqpVrU+haExdnNYyZrYWO601r5eK27lQTcZmWwcIVoGKd9tFY
uE67DhYu0wtYOLBwEDkgckDkgMhxzF7WOvgJs+1ppV0N1BWoKyR8JHwk/HNL+Jnpy3FagJYwn0d6R3pHejeMk3m2PNcCJ4MyRucD
htyZAIaslwrRkMjCj9S55lfBou/VwvoXkQoWIwPu6wfCMbyEXdo8eO+3K7osulaPfaNGY7O59fhIn6REwL46Hq0iM7qpyXPIdgQk
VISBPK7nxGJQxmAPr/SWNV89vmZCIb0dKKSTQCEKai91btSRI70bGXJkcwUgRzi0o05Kfo1lFp3kCK87cY1IwrKB5EhxK2kiR8Sc
qg49yBGxB0UjOSLjWpwcqejFaHKk5FFSTY7wuhMnRyQsG0iORK0UvX7YSlrJERnXskODtBeQIyBHmr/SfBprmx2rhaXnBgsBEBJB
joAcQcJHwkfCR8IHOYL5PNI70jvSO8gRkCPnQI50LJAj4uRIosaDHAE5UkSOUAGhfXAkyGeT8U4NlD1spJeNjbSzsZFPO9VURhKU
SOtT8i1pSqQzzKdEOg8777VLmJGdvr4rirU5BPHdw4Vy9bUKprLUkzLp5FA3yRRNMhWT5KdMllbyRwld0/o+fmfDEdHwaM/ZzF0t
wpI8YbK48NgT9X/KEi6jvBg8JmubXW5y0n+//Rh+OJUC6Wm15zMqWLX65oXvUd6euDYVprJ/t4K8wILkfd2qgPYMs0PUeUhpX+1q
x6dJuCgQ66pZazK2U9gy8evtaseeSbiQDWWpNRMAnBl/l6+G20g4KoVrqtk0DqXRG+a+hjD3jQ1zJguhJM5J2tMe531HKuJcYLPB
gJTINDdsq/AzNxOWAo44ICP5IwmFr4+jT6iwefp94h1/+4qFsKxlpa01hzrTSJE1RKuBpgFNA51KNho9KEw46q1G9mJtPFuA8Qrj
FY6cacB4VTMkhvSH9If0h/SH6TqO3NIBhMX/79UFhtV4ttbnq5t21aO1PmWdJBSec3Vw5pYpR2v19nC25aqEf8v7Qgb3tqGZlGNv
fUNO0oos/rrL0gQQ26dRzNJY2SQNo55Jl08d2FqGvdjaA3s+skNGa9OTgy/E1oj1iT7g7TBuYkzbAdRmTadOcOfkXoJs63CRbZJo
W2W2raQC0mnVQzooHsIjhMkDVBXdFRA46iw3GaySaiV5yKqiO9XhNha+suXaTEHdI3mnfBWPlNg3D9DibrW4lkxPBcQj7ZQT6FFh
v8nVj/gflVmloMs7UpLwZwYQJSdUxwjbbM98jRuKAxQHKA4AhKA4ABA6fm0pTCcwnUDmx3QC0wlMJ06P38LohNEJiQSjE0YnjE7A
64DXnX/dtWLirgPiTjtxJ4bbFbB2umC7gSGwnRzappht6/KxbbJwm1l0W85xOJFoHIvJgzw6oBrpptC1+Hk/Fb0YeCJgcYupoeEU
ulbdJUDJZR2hx/cYKT4dUMyp+LmA0vaNPhFQb1dQ4lT8dEDDukKlMwJj0Owmu62UVLdS6Vp2gJD2ArYOZwQ2f2W+IUvaDVkLPg01
rjdoQXGA4gDFAXgdjm7EOIxxGOMwehnqiuHwSQxQGKAwQGGAwgCFH4pA05qLpvUGR0DT2kOgaWeEpoFNOwKbdq8WTetxoWn3cmTa
PcC0PUH+kNVK1T3p3+ikkDhdV6SQxL0cR2TevB5EdzkjVz5lgTHVX3T9cThBoTKMPpvM1+TEpbOBL6M+yv7xp+DO3n5gC8t99sI/
++3o1T9Hf918jE8ejr1tXJ0ODHdYNK+tH4Mrdaqi63HaB/qW8aDqhN4K3FXE3fgsA3TTEPiK7irCbU0OvDqsrXc8rK1XC9bWA9YG
rA1qBdSKMweOsKrfDPyLlnuxqA/6C/QXhisMV4jGqYvQqoers5Rrs1it1M83+q1okZxDP67GyWLxySq8WQbrOeerMcLmvQm65nqp
UNnckck+sAtVctEFq0Oc4dJlz/wW34TJ9rc3f7z5fzISH1EQDQYA
'@

# ---- backend/app/root_pattern/reference/data/rules.json (gzip+base64 of the exact JSON file, 60530 bytes)
Write-NewGzip 'backend/app/root_pattern/reference/data/rules.json' @'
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
'@

# ---- backend/app/root_pattern/reference/data/root_classes.json (gzip+base64 of the exact JSON file, 10568 bytes)
Write-NewGzip 'backend/app/root_pattern/reference/data/root_classes.json' @'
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
/1fL/x683fu89x/Vp9yNSCkAAA==
'@

# ---- docs/m5-root-pattern-morphology.md (append marked block)
Add-Block 'docs/m5-root-pattern-morphology.md' @'

<!-- m5-inventory-consolidation -->
## Consolidated pattern inventory (Learn Arabic Online)
Added after the engine work: a separate reference dataset of 44 pattern records (6 Form I classes, Forms II-XV, 20 resembling patterns, QI-QIV), 8 root classes and 32 morphophonological rule records. Reference data only: the engine, API and the 19-measure catalogue are unchanged and not wired to it.
- Every form keeps source_form, normalized_form and an explicit diff; repeated radical placement is separate from gemination; status has five independent dimensions (source, owner_scope, teacher, transcription, engine).
- All records: teacher pending, engine not_implemented. 15 pattern records are transcription uncertain.
- Details, limits and deferred engine changes: docs/specs/m5-inventory-consolidation.md.
'@ '<!-- m5-inventory-consolidation -->'

# ---- docs/progress.md (append marked block)
Add-Block 'docs/progress.md' @'

<!-- m5-inventory-consolidation -->
- [~] M5 inventory consolidation (Learn Arabic Online): 44 pattern records, 8 root classes, 32 rule records as separate reference data (backend/app/root_pattern/reference/). Delivered for owner review; NOT committed. Teacher verification pending; engine not implemented; rendered source page not yet re-checked. Spec: docs/specs/m5-inventory-consolidation.md.
- Next authorized task: none; waiting for owner review of the inventory.
'@ '<!-- m5-inventory-consolidation -->'

Write-Host ""
Write-Host "Created / changed:" -ForegroundColor Green
$created | ForEach-Object { Write-Host "  $_" }
if ($skipped.Count -gt 0) {
    Write-Host "Skipped (already present):" -ForegroundColor Yellow
    $skipped | ForEach-Object { Write-Host "  $_" }
}
Write-Host ""
Write-Host "Next (run yourself):" -ForegroundColor Cyan
Write-Host "  git status"
Write-Host "  docker compose exec mizan-backend pytest -q tests/test_root_pattern_reference_schema.py tests/test_root_pattern_reference_patterns.py tests/test_root_pattern_reference_rules.py tests/test_root_pattern_reference_classes.py"
Write-Host "  docker compose exec mizan-backend pytest -q"