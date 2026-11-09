"""M5-T2 root-and-pattern combination engine (MSA). All output is UNVERIFIED.

Combines a classified sound root with an encoded stem template. It never
generates a form silently: every unsupported case returns a failed StemResult
with an error code. Weak, hamzated and geminate roots are not transformed.
Source: templates come from the T05 inventory; nothing here is source_checked.
"""

from typing import Literal

from app.root_pattern.classification import classify_root
from app.root_pattern.measures import get_measure
from app.schemas.root_pattern import (
    DerivedStem,
    Root,
    RuleApplication,
    StemResult,
    StemType,
    StemTemplate,
    ValidationIssue,
)

NOTICE = (
    "Unverified output: templates, vowel mapping and surface operations are "
    "provisional and not source-checked. A generated string does not show that "
    "the word exists."
)

FATHA, KASRA, DAMMA, SHADDA = "\u064e", "\u0650", "\u064f", "\u0651"
_SHORT = {"a": FATHA, "i": KASRA, "u": DAMMA}
_LONG = {"aa": FATHA + "\u0627", "ii": KASRA + "\u064a", "uu": DAMMA + "\u0648"}
# Engineering assumption: epenthetic alif with kasra. Vowel quality is not
# encoded in the inventory.
EPENTHETIC_PREFIX = "\u0627" + KASRA

LexicalVowel = Literal["a", "i", "u"]


def _fail(code: str, message: str) -> StemResult:
    return StemResult(
        success=False,
        issues=[ValidationIssue(code=code, message=message)],
        notice=NOTICE,
    )


def _render(template: StemTemplate, root: Root, lexical: str | None) -> str:
    out: list[str] = []
    for el in template.elements:
        if el.kind == "radical":
            letter = root.radicals[el.radical_index - 1]
            out.append(letter + (SHADDA if el.geminate else ""))
        elif el.kind == "vowel":
            if el.vowel == "lexical":
                out.append(_SHORT[lexical])
            elif el.vowel in _SHORT:
                out.append(_SHORT[el.vowel])
            else:
                out.append(_LONG[el.vowel])
        elif el.kind == "affix":
            out.append(el.affix)
        else:
            out.append(el.consonant)
    return "".join(out)


def combine(
    root: Root,
    measure_id: str,
    stem_type: StemType,
    *,
    lexical_vowel: LexicalVowel | None = None,
    acknowledge_unverified: bool = False,
) -> StemResult:
    entry = get_measure(measure_id)
    if entry is None:
        return _fail("UNKNOWN_MEASURE", f"Measure {measure_id!r} is not in the inventory.")
    if entry.msa_status == "not_established":
        return _fail("NOT_ESTABLISHED_FOR_MSA",
                     f"Measure {measure_id} is not established for MSA.")
    if not entry.definition.templates:
        return _fail("CATALOGUE_ONLY",
                     f"Measure {measure_id} is catalogue-only: no template is encoded.")
    if not acknowledge_unverified:
        return _fail("UNVERIFIED_NOT_ACKNOWLEDGED",
                     "All templates are unverified; pass acknowledge_unverified=True to proceed.")
    if root.arity != entry.definition.arity:
        return _fail("ARITY_MISMATCH",
                     f"Measure {measure_id} needs {entry.definition.arity} radicals; "
                     f"the root has {root.arity}.")
    template = entry.definition.templates.get(stem_type)
    if template is None:
        detail = " ".join(entry.unresolved)
        return _fail("TEMPLATE_NOT_ENCODED",
                     f"No template for {stem_type} in measure {measure_id}. {detail}".strip())

    cls = classify_root(root)
    if not cls.success:
        issue = cls.issues[0]
        return _fail(issue.code, issue.message)
    if cls.root_class != "sound" or cls.is_mixed:
        return _fail("ROOT_CLASS_UNSUPPORTED",
                     f"Root class {cls.root_class!r} (properties {cls.properties}) is not "
                     "supported: weak, hamzated and geminate transformations are not encoded.")

    needs_lexical = any(e.kind == "vowel" and e.vowel == "lexical" for e in template.elements)
    if needs_lexical and lexical_vowel is None:
        return _fail("LEXICAL_VOWEL_REQUIRED",
                     "This template needs a root-selected vowel: pass lexical_vowel 'a', 'i' or 'u'.")

    issues = [ValidationIssue(code="UNVERIFIED_OUTPUT", severity="warning", message=NOTICE)]
    if lexical_vowel is not None and not needs_lexical:
        issues.append(ValidationIssue(
            code="LEXICAL_VOWEL_IGNORED", severity="warning",
            message="lexical_vowel was supplied but this template has no lexical vowel."))

    underlying = _render(template, root, lexical_vowel)
    surface, operations = underlying, []
    epen = [o for o in entry.surface_operations
            if o.operation == "initial_epenthesis" and stem_type in o.stem_types]
    if epen:
        if needs_lexical and lexical_vowel == "u":
            return _fail("EPENTHESIS_VOWEL_UNRESOLVED",
                         "The initial vowel for a lexical-u stem is not encoded; not guessing.")
        surface = EPENTHETIC_PREFIX + underlying
        operations.append(RuleApplication(
            step=1, rule_id="OP-EPEN-01",
            description="Initial epenthetic alif with kasra before a consonant cluster "
                        "(vowel quality is an engineering assumption).",
            before=underlying, after=surface))
        issues.append(ValidationIssue(
            code="EPENTHESIS_VOWEL_ASSUMED", severity="warning",
            message=f"Operation evidence status: {epen[0].provenance.evidence_status}; unverified."))

    stem = DerivedStem(
        root=Root(radicals=list(root.radicals), root_class=cls.root_class, profile=root.profile),
        measure_id=measure_id, stem_type=stem_type,
        underlying=underlying, surface=surface, operations=operations)
    return StemResult(success=True, stem=stem, issues=issues, notice=NOTICE)