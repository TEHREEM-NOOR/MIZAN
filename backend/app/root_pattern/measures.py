
"""M5-T05 measure inventory.

The catalogue contains all 19 traditional measures:
triliteral I-XV and quadriliteral QI-QIV.

The original 12 entries retain their existing provisional templates.
XI-XV and QIII-QIV are catalogue-only in this task.

Every linguistic record remains unverified. No entry is enabled
for morphological generation.

Templates are flat ordered elements. They are data only; root-template
combination belongs to T06.
"""

from app.schemas.provenance import Provenance, SourceRef
from app.schemas.root_pattern import (
    MeasureDefinition,
    StemTemplate,
    StemType,
    TemplateElement,
)
from app.schemas.root_pattern_inventory import MeasureEntry, SurfaceOperation


HAMZA_A = "\u0623"
TA = "\u062a"
NOON = "\u0646"
SIN_TA = "\u0633\u062a"

_CH5_TITLE = "Inheritance-based Approach to Arabic Verbal Root-and-Pattern Morphology"
_MD_TITLE = "Arabic Root and Pattern Morphology - Developer Source of Truth"


def _ch5(locator: str) -> SourceRef:
    return SourceRef(
        title=_CH5_TITLE,
        author="Al-Najem",
        year=2007,
        locator=locator,
    )


def _md(locator: str) -> SourceRef:
    return SourceRef(
        title=_MD_TITLE,
        locator=locator + " (secondary summary; no printed page)",
    )


def _ryding(locator: str) -> SourceRef:
    return SourceRef(
        title="A Reference Grammar of Modern Standard Arabic",
        author="Karin C. Ryding",
        year=2005,
        locator=locator,
    )


def _epenthesis(
    stem_types: list[StemType],
    description: str,
    sources: list[SourceRef],
    evidence_status: str = "source_supported",
) -> SurfaceOperation:
    return SurfaceOperation(
        operation="initial_epenthesis",
        stem_types=stem_types,
        description=description,
        provenance=Provenance(
            evidence_status=evidence_status,
            sources=sources,
            notes="Unverified: source checking is still required.",
        ),
    )


UNSUPPORTED: dict[str, str] = {
    **{
        measure_id: (
            "Catalogue-only: chiefly archaic or poetic; not established "
            "as a productive MSA measure. Templates are not yet encoded."
        )
        for measure_id in ("XI", "XII", "XIII", "XIV", "XV")
    },
    "QIII": (
        "Catalogue-only: rare MSA quadriliteral measure; template "
        "not yet encoded or verified."
    ),
    "QIV": (
        "Catalogue-only: rare MSA quadriliteral measure; template "
        "not yet encoded or verified."
    ),
}


def _element(token: str) -> TemplateElement:
    if token.startswith("C"):
        return TemplateElement(
            kind="radical",
            radical_index=int(token[1]),
            geminate=token.endswith("*"),
        )

    if token.startswith("+"):
        return TemplateElement(kind="affix", affix=token[1:])

    return TemplateElement(
        kind="vowel",
        vowel="lexical" if token == "lex" else token,
    )


def _template(
    measure_id: str,
    stem_type: StemType,
    spec: str,
) -> StemTemplate:
    return StemTemplate(
        measure_id=measure_id,
        stem_type=stem_type,
        elements=[_element(token) for token in spec.split()],
    )


_ALL_TYPES = (
    "perfective_active",
    "perfective_passive",
    "imperfective_active",
    "imperfective_passive",
    "imperative",
)


def _entry(
    measure_id: str,
    specs: dict[str, str],
    sources: list[SourceRef],
    *,
    surface_operations: list[SurfaceOperation] | None = None,
    unresolved: list[str] | None = None,
    notes: list[str] | None = None,
    variety: str = "msa",
    msa_status: str = "provisional",
    engine_enabled: bool = False,
) -> MeasureEntry:
    templates = {
        stem_type: _template(measure_id, stem_type, spec)
        for stem_type, spec in specs.items()
    }

    active = templates.get("imperfective_active")

    # Ch. 5 S-14: imperative stem equals imperfective active stem.
    if active is not None:
        templates["imperative"] = StemTemplate(
            measure_id=measure_id,
            stem_type="imperative",
            elements=[
                element.model_copy()
                for element in active.elements
            ],
        )

    missing = [
        stem_type
        for stem_type in _ALL_TYPES
        if stem_type not in templates
    ]

    provenance = Provenance(
        evidence_status="source_supported",
        sources=sources,
        notes=(
            "Unverified. Templates are copied from the sources, "
            "not checked against print."
        ),
    )

    unresolved_items = list(unresolved or [])

    if missing and not unresolved_items:
        unresolved_items.append(
            "Not given by the supplied sources: "
            + ", ".join(missing)
            + "."
        )

    return MeasureEntry(
        definition=MeasureDefinition(
            measure_id=measure_id,
            templates=templates,
            provenance=provenance,
        ),
        variety=variety,
        msa_status=msa_status,
        engine_enabled=engine_enabled,
        surface_operations=list(surface_operations or []),
        unresolved=unresolved_items,
        notes=list(notes or []),
    )


def _catalogue_only_entry(
    measure_id: str,
    *,
    variety: str,
    msa_status: str,
    source: SourceRef,
    explanation: str,
) -> MeasureEntry:
    return MeasureEntry(
        definition=MeasureDefinition(
            measure_id=measure_id,
            templates={},
            provenance=Provenance(
                evidence_status="source_supported",
                sources=[source],
                notes=(
                    "Catalogue evidence recorded; "
                    "templates remain unverified."
                ),
            ),
        ),
        variety=variety,
        msa_status=msa_status,
        engine_enabled=False,
        unresolved=[
            "No operational stem templates are encoded in this task.",
            explanation,
        ],
        notes=[
            "Catalogue-only record. Not available for morphological generation."
        ],
        all_rules_unverified=True,
    )


_T51 = "p. 68, Table 5.1 (OCR-flattened, columns reconstructed)"

_LEX = (
    "The final vowel of the perfective active and of the imperfective active "
    "is root-selected (Ch. 5 S-09, S-10) and is encoded as 'lexical'."
)

_EPEN = (
    "The initial epenthetic vowel is represented as a surface operation, "
    "not as an element of the underlying template. Its exact realization "
    "must be checked against the relevant source."
)

_QUAD_NOTE = (
    "Quadriliteral: all four radicals are kept; no three-radical model is forced."
)


# Original 12 entries, restored.
# Their existing templates and provisional content are preserved.

_ENTRIES: tuple[MeasureEntry, ...] = (
    # Triliteral measures I-X.

    _entry(
        "I",
        {
            "perfective_active": "C1 a C2 lex C3",
            "perfective_passive": "C1 u C2 i C3",
            "imperfective_active": "C1 C2 lex C3",
            "imperfective_passive": "C1 C2 a C3",
        },
        [_ch5(_T51), _md("Section 1.1")],
        surface_operations=[
            _epenthesis(
                ["imperative"],
                "Initial epenthetic vowel in the surface imperative form.",
                [_ch5("p. 69 fn. 2")],
            )
        ],
        notes=[
            _LEX,
            "The imperative stem starts with a consonant cluster; "
            "Ch. 5 gives the surface form with an epenthetic prefix "
            "(p. 69 fn. 2).",
        ],
    ),

    _entry(
        "II",
        {
            "perfective_active": "C1 a C2* a C3",
            "perfective_passive": "C1 u C2* i C3",
            "imperfective_active": "C1 a C2* i C3",
            "imperfective_passive": "C1 a C2* a C3",
        },
        [_ch5(_T51), _md("Section 1.1")],
    ),

    _entry(
        "III",
        {
            "perfective_active": "C1 aa C2 a C3",
            "perfective_passive": "C1 uu C2 i C3",
            "imperfective_active": "C1 aa C2 i C3",
            "imperfective_passive": "C1 aa C2 a C3",
        },
        [_ch5(_T51), _md("Section 1.1")],
        notes=[
            "The chapter's 'aA' is encoded as 'aa' and 'uw' as 'uu' "
            "(interpretation)."
        ],
    ),

    _entry(
        "IV",
        {
            "perfective_active": f"+{HAMZA_A} a C1 C2 a C3",
            "perfective_passive": f"+{HAMZA_A} u C1 C2 i C3",
        },
        [_ch5(_T51), _md("Section 1.1")],
        unresolved=[
            "Imperfective active, imperfective passive and imperative "
            "are not encoded. Table 5.1 prints A-prefixed stems, which "
            "conflicts with the chapter's imperfective prefix rule "
            "(T02 question Q2)."
        ],
    ),

    _entry(
        "V",
        {
            "perfective_active": f"+{TA} a C1 a C2* a C3",
            "perfective_passive": f"+{TA} u C1 u C2* i C3",
            "imperfective_active": f"+{TA} a C1 a C2* a C3",
        },
        [_ch5(_T51), _md("Section 1.1")],
        unresolved=[
            "Imperfective passive is not encoded: Table 5.1 prints it "
            "identical to the active stem (OCR or table issue; "
            "T02 question Q2)."
        ],
    ),

    _entry(
        "VI",
        {
            "perfective_active": f"+{TA} a C1 aa C2 a C3",
        },
        [_md("Section 1.1 and 7.3.2")],
    ),

    _entry(
        "VII",
        {
            "perfective_active": f"+{NOON} C1 a C2 a C3",
        },
        [
            _ch5("pp. 71 and 78 fn. 10 (VII: nC1aC2aC3)"),
            _md("Section 1.1 and 7.3.2"),
        ],
        surface_operations=[
            _epenthesis(
                ["perfective_active"],
                "Initial epenthetic vowel before the consonant cluster.",
                [_ch5("p. 78 fn. 10")],
            )
        ],
        notes=[_EPEN],
    ),

    _entry(
        "VIII",
        {
            "perfective_active": "C1 +" + TA + " a C2 a C3",
        },
        [
            _ch5(
                "pp. 81-82 (VIII: infix t after C1; "
                "right part shared with Measure I)"
            ),
            _md("Section 1.1 and 7.3.2"),
        ],
        surface_operations=[
            _epenthesis(
                ["perfective_active"],
                "Proposed initial epenthetic vowel before the "
                "consonant cluster.",
                [
                    _ch5("pp. 81-82"),
                    _md("Section 7.3.2"),
                ],
                evidence_status="generalization",
            )
        ],
        notes=[
            _EPEN,
            "The secondary summary's abstract template omits the vowel "
            "after t; its regex in Section 7.3.2 and Ch. 5 both include it.",
        ],
    ),

    _entry(
        "IX",
        {
            "perfective_active": "C1 C2 a C3*",
        },
        [_md("Section 1.1 and 7.3.2")],
        surface_operations=[
            _epenthesis(
                ["perfective_active"],
                "Proposed initial epenthetic vowel before the "
                "consonant cluster.",
                [_md("Section 7.3.2")],
                evidence_status="generalization",
            )
        ],
        notes=[_EPEN],
    ),

    _entry(
        "X",
        {
            "perfective_active": f"+{SIN_TA} a C1 C2 a C3",
            "imperfective_active": f"+{SIN_TA} a C1 C2 i C3",
        },
        [
            _ch5("p. 70 (X imperfective stem example staksir)"),
            _md("Section 1.1 and 7.3.2"),
        ],
        surface_operations=[
            _epenthesis(
                ["perfective_active", "imperative"],
                "Proposed initial epenthetic vowel before the "
                "initial consonant cluster.",
                [
                    _ch5("p. 70"),
                    _md("Section 7.3.2"),
                ],
                evidence_status="generalization",
            )
        ],
        notes=[
            _EPEN,
            "The imperfective active comes from one chapter example only.",
        ],
    ),

    # XI-XV: chiefly archaic or poetic; catalogue-only.

    *(
        _catalogue_only_entry(
            measure_id,
            variety="archaic_poetic",
            msa_status="not_established",
            source=_ryding("pp. 596–598"),
            explanation=(
                "Ryding describes this measure among the chiefly archaic "
                "or poetic measures. Its status as a productive MSA measure "
                "is not established."
            ),
        )
        for measure_id in ("XI", "XII", "XIII", "XIV", "XV")
    ),

    # Quadriliteral measures QI and QII, restored.

    _entry(
        "QI",
        {
            "perfective_active": "C1 a C2 C3 a C4",
            "perfective_passive": "C1 u C2 C3 i C4",
            "imperfective_active": "C1 a C2 C3 i C4",
            "imperfective_passive": "C1 a C2 C3 a C4",
        },
        [_ch5(_T51), _md("Section 1.2")],
        notes=[_QUAD_NOTE],
    ),

    _entry(
        "QII",
        {
            "perfective_active": f"+{TA} a C1 a C2 C3 a C4",
            "perfective_passive": f"+{TA} u C1 u C2 C3 i C4",
            "imperfective_active": f"+{TA} a C1 a C2 C3 a C4",
        },
        [_ch5(_T51), _md("Section 1.2")],
        notes=[_QUAD_NOTE],
        unresolved=[
            "Imperfective passive is not encoded: Table 5.1 prints it "
            "identical to the active stem (OCR or table issue; "
            "T02 question Q2)."
        ],
    ),

    # QIII-QIV: rare quadriliteral MSA measures; catalogue-only.

    _catalogue_only_entry(
        "QIII",
        variety="msa",
        msa_status="rare_attested",
        source=_ryding("pp. 599–605"),
        explanation=(
            "Rare quadriliteral measure. Its template and productive "
            "MSA behaviour require separate verification."
        ),
    ),

    _catalogue_only_entry(
        "QIV",
        variety="msa",
        msa_status="rare_attested",
        source=_ryding("pp. 599–605"),
        explanation=(
            "Rare quadriliteral measure. Its template and lexical "
            "allomorphy require separate verification."
        ),
    ),
)


_BY_ID = {
    entry.definition.measure_id: entry
    for entry in _ENTRIES
}


def list_measures() -> list[MeasureEntry]:
    """Return a deep-copied list of all catalogue entries."""
    return [entry.model_copy(deep=True) for entry in _ENTRIES]


def get_measure(measure_id: str) -> MeasureEntry | None:
    """Return a deep copy of one catalogue entry, or None."""
    entry = _BY_ID.get(measure_id)
    return entry.model_copy(deep=True) if entry else None


# ---- Display helper (chapter-style notation; not canonical data) ----

_AFFIX_DISPLAY = {
    TA: "t",
    NOON: "n",
    HAMZA_A: "^A",
    SIN_TA: "st",
}

_VOWEL_DISPLAY = {
    "a": "a",
    "i": "i",
    "u": "u",
    "aa": "aA",
    "ii": "iy",
    "uu": "uw",
    "lexical": "V",
}


def template_notation(template: StemTemplate) -> str:
    """Chapter-style notation, e.g. C1aC2~aC3. For display and tests only."""
    parts: list[str] = []

    for element in template.elements:
        if element.kind == "radical":
            parts.append(
                f"C{element.radical_index}"
                + ("~" if element.geminate else "")
                + ("^r" if element.repeated_placement else "")
            )
        elif element.kind == "vowel":
            parts.append(_VOWEL_DISPLAY[element.vowel])
        elif element.kind == "template_consonant":
            parts.append(element.consonant)
        else:
            parts.append(
                _AFFIX_DISPLAY.get(element.affix, element.affix)
            )

    return "".join(parts)
