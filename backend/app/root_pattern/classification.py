"""M5-T04 root classification (MSA). Every rule is UNVERIFIED.

Classification looks only at radical identity and position. It performs
no alternation or rewrite, and no hamza or weak-letter normalization:
the radicals are never changed.

Evidence: the owner-supplied "Developer Source of Truth" document, Section 5
(a secondary summary with no printed page numbers), plus engineering
assumptions that are labelled as such on each rule.
"""

from app.schemas.provenance import Provenance, SourceRef
from app.schemas.root_classification import (
    ClassificationRule,
    RootClassification,
    RootProperty,
)
from app.schemas.root_pattern import Root, RootClass, ValidationIssue

NOTICE = ("Classification uses radical identity only and every rule is unverified. "
          "It does not show that any word exists for this root.")

# Radical identity sets (Unicode escapes keep this file ASCII).
WEAK = frozenset("\u0648\u064a")                              # waw, ya
HAMZA = frozenset("\u0621\u0623\u0625\u0624\u0626")           # hamza and its seat letters
NON_RADICAL = frozenset("\u0627\u0649\u0629\u0622\u0671")     # alif, alif maqsura, ta marbuta, alif madda, alif wasla

_WEAK_PROPERTIES = frozenset({"assimilated", "hollow", "defective"})
_ORDER: tuple[RootProperty, ...] = ("assimilated", "hollow", "defective", "geminate", "hamzated")

_SOURCE = SourceRef(
    title="Arabic Root and Pattern Morphology - Developer Source of Truth",
    locator="Section 5, root-class table (secondary summary; no printed page)",
)
_SUPPORTED = Provenance(
    evidence_status="source_supported", sources=[_SOURCE],
    notes="Secondary summary of Ryding supplied by the owner. Unverified.",
)


def _assumption(note: str) -> Provenance:
    return Provenance(evidence_status="engineering_assumption", notes=note)


_RULES: tuple[ClassificationRule, ...] = (
    ClassificationRule(rule_id="RC-01", title="Sound",
        description="No weak radical, no hamza radical and, for three radicals, C2 differs from C3.",
        provenance=_SUPPORTED),
    ClassificationRule(rule_id="RC-02", title="Assimilated",
        description="C1 is waw or ya (three radicals).", provenance=_SUPPORTED),
    ClassificationRule(rule_id="RC-03", title="Hollow",
        description="C2 is waw or ya (three radicals).", provenance=_SUPPORTED),
    ClassificationRule(rule_id="RC-04", title="Defective",
        description="C3 is waw or ya (three radicals).", provenance=_SUPPORTED),
    ClassificationRule(rule_id="RC-05", title="Geminate",
        description="C2 equals C3 (three radicals). Both radical slots are kept.",
        provenance=_SUPPORTED),
    ClassificationRule(rule_id="RC-06", title="Hamzated",
        description="Any radical is hamza or a hamza-seat letter. Seat letters keep their identity.",
        provenance=_SUPPORTED),
    ClassificationRule(rule_id="RC-07", title="Doubly weak",
        description="Two or more weak radicals and no other property map to 'doubly_weak'.",
        provenance=_assumption("Maps the source's 'mixed/weak' to the owner's doubly-weak class.")),
    ClassificationRule(rule_id="RC-08", title="Other combinations",
        description="Any other combination of properties is reported as mixed: summary class "
                    "'unclassified' with is_mixed true. The property list is the full answer.",
        provenance=_assumption("The single root_class value cannot express these combinations.")),
    ClassificationRule(rule_id="RC-09", title="Non-radical letters rejected",
        description="Alif, alif maqsura, ta marbuta, alif madda and alif wasla are not accepted as radicals.",
        provenance=_assumption("The source treats these as orthographic reflexes, not root letters.")),
    ClassificationRule(rule_id="RC-10", title="Quadriliteral limits",
        description="For four radicals only weak and hamza positions are recorded. Positional class "
                    "names are not defined, so a weak quadriliteral stays 'unclassified'.",
        provenance=_assumption("The source says not to force a three-radical model onto four radicals.")),
)


def list_rules() -> list[ClassificationRule]:
    return list(_RULES)


def _summarise(props: list[RootProperty]) -> tuple[RootClass, bool]:
    """Return (summary class, is_mixed)."""
    if not props:
        return "sound", False
    if len(props) == 1:
        return props[0], False
    if set(props) <= _WEAK_PROPERTIES:
        return "doubly_weak", False
    return "unclassified", True


def classify_root(root: Root) -> RootClassification:
    radicals = list(root.radicals)
    arity = len(radicals)
    base = dict(radicals=radicals, arity=arity, notice=NOTICE)

    bad = [i + 1 for i, ch in enumerate(radicals) if ch in NON_RADICAL]
    if bad:
        return RootClassification(
            success=False, root_class="unclassified", rules_applied=["RC-09"],
            issues=[ValidationIssue(
                code="NON_RADICAL_LETTER",
                message=f"Position(s) {bad} hold a letter that is not accepted as a radical.")],
            **base)

    weak = [i + 1 for i, ch in enumerate(radicals) if ch in WEAK]
    hamza = [i + 1 for i, ch in enumerate(radicals) if ch in HAMZA]
    found: set[str] = set()
    applied: set[str] = set()
    issues: list[ValidationIssue] = []

    if arity == 3:
        if 1 in weak:
            found.add("assimilated"); applied.add("RC-02")
        if 2 in weak:
            found.add("hollow"); applied.add("RC-03")
        if 3 in weak:
            found.add("defective"); applied.add("RC-04")
        if radicals[1] == radicals[2]:
            found.add("geminate"); applied.add("RC-05")
    else:
        applied.add("RC-10")
    if hamza:
        found.add("hamzated"); applied.add("RC-06")

    props = [p for p in _ORDER if p in found]

    if arity == 4 and weak:
        root_class: RootClass = "unclassified"
        is_mixed = False
        issues.append(ValidationIssue(
            code="QUAD_WEAK_UNDEFINED", severity="warning",
            message="Positional classes are not defined for weak quadriliteral roots."))
    else:
        root_class, is_mixed = _summarise(props)
        if root_class == "sound":
            applied.add("RC-01")
        elif root_class == "doubly_weak":
            applied.add("RC-07")
        elif is_mixed:
            applied.add("RC-08")

    return RootClassification(
        success=True, root_class=root_class, properties=props,
        weak_positions=weak, hamza_positions=hamza, is_mixed=is_mixed,
        rules_applied=sorted(applied), issues=issues, **base)



class RootClassificationError(ValueError):
    """Raised when a root cannot be classified; carries the full result."""

    def __init__(self, result: RootClassification) -> None:
        self.result = result
        super().__init__("; ".join(i.message for i in result.issues) or "Classification failed.")


def apply_classification(root: Root) -> Root:
    """Return a new Root with root_class set. Radicals are unchanged.

    Raises RootClassificationError on failure. A mixed root returns the
    summary class 'unclassified'; use classify_root for the full property list.
    """
    result = classify_root(root)
    if not result.success:
        raise RootClassificationError(result)
    return Root(radicals=list(root.radicals), root_class=result.root_class,
                profile=root.profile)