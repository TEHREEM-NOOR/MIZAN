"""M5-T05 measure (pattern) inventory (MSA). Every template is UNVERIFIED.

Templates are flat, ordered element lists (see app.schemas.root_pattern).
They are data only: nothing here combines a root with a template (that is T06).

Sources, in order of weight:
  1. Al-Najem, Ch. 5, Table 5.1 (OCR-flattened) and passing mentions of VII, VIII, X.
  2. The owner-supplied Developer Source of Truth (secondary summary, no printed
     pages): past 3ms templates for Forms I-X.
Cells that the sources contradict or leave unclear are NOT encoded. They are
listed in each entry's `unresolved` list.

Underlying templates follow Ch. 5's convention: an initial epenthetic vowel is
an operation, not part of the template (VII-X start with a consonant cluster).
"""

from app.schemas.provenance import Provenance, SourceRef
from app.schemas.root_pattern import MeasureDefinition, StemTemplate, StemType, TemplateElement
from app.schemas.root_pattern_inventory import MeasureEntry

HAMZA_A = "\u0623"   # prefix of measure IV
TA = "\u062a"        # prefix of V, VI, QII; infix of VIII
NOON = "\u0646"      # prefix of VII
SIN_TA = "\u0633\u062a"  # prefix of X

_CH5_TITLE = "Inheritance-based Approach to Arabic Verbal Root-and-Pattern Morphology"
_MD_TITLE = "Arabic Root and Pattern Morphology - Developer Source of Truth"


def _ch5(locator: str) -> SourceRef:
    return SourceRef(title=_CH5_TITLE, author="Al-Najem", year=2007, locator=locator)


def _md(locator: str) -> SourceRef:
    return SourceRef(title=_MD_TITLE, locator=locator + " (secondary summary; no printed page)")


UNSUPPORTED: dict[str, str] = {
    **{m: "Not covered by the supplied sources: Ch. 5 gives only the count of 15 triliteral "
          "measures, and the secondary summary says XI-XV templates are not established."
       for m in ("XI", "XII", "XIII", "XIV", "XV")},
    "QIII": "Rare. The secondary summary's template is uncertain and gives no productive example.",
    "QIV": "Rare. The secondary summary says stem allomorphs must be lexically verified.",
}


def _element(token: str) -> TemplateElement:
    if token.startswith("C"):
        return TemplateElement(kind="radical", radical_index=int(token[1]),
                               geminate=token.endswith("*"))
    if token.startswith("+"):
        return TemplateElement(kind="affix", affix=token[1:])
    return TemplateElement(kind="vowel", vowel="lexical" if token == "lex" else token)


def _template(measure_id: str, stem_type: StemType, spec: str) -> StemTemplate:
    return StemTemplate(measure_id=measure_id, stem_type=stem_type,
                        elements=[_element(t) for t in spec.split()])


_ALL_TYPES = ("perfective_active", "perfective_passive", "imperfective_active",
              "imperfective_passive", "imperative")


def _entry(measure_id: str, specs: dict[str, str], sources: list[SourceRef], *,
           epenthesis: bool = False, unresolved: list[str] | None = None,
           notes: list[str] | None = None) -> MeasureEntry:
    templates = {st: _template(measure_id, st, spec) for st, spec in specs.items()}
    active = templates.get("imperfective_active")
    if active is not None:  # Ch. 5 S-14: the imperative stem equals the imperfective active stem
        templates["imperative"] = StemTemplate(
            measure_id=measure_id, stem_type="imperative",
            elements=[e.model_copy() for e in active.elements])
    missing = [st for st in _ALL_TYPES if st not in templates]
    provenance = Provenance(
        evidence_status="source_supported", sources=sources,
        notes="Unverified. Templates are copied from the sources, not checked against print.")
    definition = MeasureDefinition(measure_id=measure_id, templates=templates, provenance=provenance)
    unresolved = list(unresolved or [])
    if missing and not unresolved:
        unresolved.append("Not given by the supplied sources: " + ", ".join(missing) + ".")
    return MeasureEntry(definition=definition, initial_epenthesis=epenthesis,
                        unresolved=unresolved, notes=list(notes or []))


_T51 = "p. 68, Table 5.1 (OCR-flattened, columns reconstructed)"
_LEX = ("The final vowel of the perfective active and of the imperfective active is "
        "root-selected (Ch. 5 S-09, S-10) and is encoded as 'lexical'.")
_EPEN = ("Underlying template without the epenthetic initial vowel. Ch. 5 states the epenthetic "
         "Ai- for VII only (p. 78 fn. 10); the same treatment of VIII-X is an interpretation.")
_QUAD_NOTE = "Quadriliteral: all four radicals are kept; no three-radical model is forced."

_ENTRIES: tuple[MeasureEntry, ...] = (
    _entry("I", {
        "perfective_active": "C1 a C2 lex C3",
        "perfective_passive": "C1 u C2 i C3",
        "imperfective_active": "C1 C2 lex C3",
        "imperfective_passive": "C1 C2 a C3",
    }, [_ch5(_T51), _md("Section 1.1")],
        notes=[_LEX, "The imperative stem starts with a consonant cluster; Ch. 5 gives the "
                     "surface form with an epenthetic prefix (p. 69 fn. 2)."]),
    _entry("II", {
        "perfective_active": "C1 a C2* a C3",
        "perfective_passive": "C1 u C2* i C3",
        "imperfective_active": "C1 a C2* i C3",
        "imperfective_passive": "C1 a C2* a C3",
    }, [_ch5(_T51), _md("Section 1.1")]),
    _entry("III", {
        "perfective_active": "C1 aa C2 a C3",
        "perfective_passive": "C1 uu C2 i C3",
        "imperfective_active": "C1 aa C2 i C3",
        "imperfective_passive": "C1 aa C2 a C3",
    }, [_ch5(_T51), _md("Section 1.1")],
        notes=["The chapter's 'aA' is encoded as 'aa' and 'uw' as 'uu' (interpretation)."]),
    _entry("IV", {
        "perfective_active": f"+{HAMZA_A} a C1 C2 a C3",
        "perfective_passive": f"+{HAMZA_A} u C1 C2 i C3",
    }, [_ch5(_T51), _md("Section 1.1")],
        unresolved=["Imperfective active, imperfective passive and imperative are not encoded. "
                    "Table 5.1 prints A-prefixed stems, which conflicts with the chapter's "
                    "imperfective prefix rule (T02 question Q2)."]),
    _entry("V", {
        "perfective_active": f"+{TA} a C1 a C2* a C3",
        "perfective_passive": f"+{TA} u C1 u C2* i C3",
        "imperfective_active": f"+{TA} a C1 a C2* a C3",
    }, [_ch5(_T51), _md("Section 1.1")],
        unresolved=["Imperfective passive is not encoded: Table 5.1 prints it identical to the "
                    "active stem (OCR or table issue; T02 question Q2)."]),
    _entry("VI", {
        "perfective_active": f"+{TA} a C1 aa C2 a C3",
    }, [_md("Section 1.1 and 7.3.2")]),
    _entry("VII", {
        "perfective_active": f"+{NOON} C1 a C2 a C3",
    }, [_ch5("pp. 71 and 78 fn. 10 (VII: nC1aC2aC3)"), _md("Section 1.1 and 7.3.2")],
        epenthesis=True, notes=[_EPEN]),
    _entry("VIII", {
        "perfective_active": f"C1 +{TA} a C2 a C3",
    }, [_ch5("pp. 81-82 (VIII: infix t after C1; right part shared with Measure I)"),
        _md("Section 1.1 and 7.3.2")],
        epenthesis=True,
        notes=[_EPEN, "The secondary summary's abstract template omits the vowel after t; "
                      "its regex in Section 7.3.2 and Ch. 5 both include it."]),
    _entry("IX", {
        "perfective_active": "C1 C2 a C3*",
    }, [_md("Section 1.1 and 7.3.2")], epenthesis=True, notes=[_EPEN]),
    _entry("X", {
        "perfective_active": f"+{SIN_TA} a C1 C2 a C3",
        "imperfective_active": f"+{SIN_TA} a C1 C2 i C3",
    }, [_ch5("p. 70 (X imperfective stem example staksir)"), _md("Section 1.1 and 7.3.2")],
        epenthesis=True,
        notes=[_EPEN, "The imperfective active comes from one chapter example only."]),
    _entry("QI", {
        "perfective_active": "C1 a C2 C3 a C4",
        "perfective_passive": "C1 u C2 C3 i C4",
        "imperfective_active": "C1 a C2 C3 i C4",
        "imperfective_passive": "C1 a C2 C3 a C4",
    }, [_ch5(_T51), _md("Section 1.2")], notes=[_QUAD_NOTE]),
    _entry("QII", {
        "perfective_active": f"+{TA} a C1 a C2 C3 a C4",
        "perfective_passive": f"+{TA} u C1 u C2 C3 i C4",
        "imperfective_active": f"+{TA} a C1 a C2 C3 a C4",
    }, [_ch5(_T51), _md("Section 1.2")], notes=[_QUAD_NOTE],
        unresolved=["Imperfective passive is not encoded: Table 5.1 prints it identical to the "
                    "active stem (OCR or table issue; T02 question Q2)."]),
)

_BY_ID = {e.definition.measure_id: e for e in _ENTRIES}


def list_measures() -> list[MeasureEntry]:
    return [e.model_copy(deep=True) for e in _ENTRIES]


def get_measure(measure_id: str) -> MeasureEntry | None:
    entry = _BY_ID.get(measure_id)
    return entry.model_copy(deep=True) if entry else None


# ---- display helper (chapter-style notation; not canonical data) ----
_AFFIX_DISPLAY = {TA: "t", NOON: "n", HAMZA_A: "^A", SIN_TA: "st"}
_VOWEL_DISPLAY = {"a": "a", "i": "i", "u": "u", "aa": "aA", "ii": "iy", "uu": "uw",
                  "lexical": "V"}


def template_notation(template: StemTemplate) -> str:
    """Chapter-style notation, e.g. C1aC2~aC3. For display and tests only."""
    parts: list[str] = []
    for e in template.elements:
        if e.kind == "radical":
            parts.append(f"C{e.radical_index}" + ("~" if e.geminate else ""))
        elif e.kind == "vowel":
            parts.append(_VOWEL_DISPLAY[e.vowel])
        else:
            parts.append(_AFFIX_DISPLAY.get(e.affix, e.affix))
    return "".join(parts)