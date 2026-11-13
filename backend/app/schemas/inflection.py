
"""M7 Inflectional Morphology domain schemas.

M7 owns inflectional feature representation and processing contracts.
M6 remains the authority for lexical entries and stem selection.

The models in this module establish the shared domain vocabulary.
They do not implement linguistic realization rules.
"""

from typing import Literal

from pydantic import Field, model_validator

from app.schemas.lexicon import StrictModel
from app.schemas.lexicon_engine import EngineStemResult


# ---------------------------------------------------------------------------
# Canonical feature vocabularies
# ---------------------------------------------------------------------------

LanguageProfile = Literal["msa"]

InflectionDomain = Literal["verbal", "nominal"]

Person = Literal["first", "second", "third"]
Number = Literal["singular", "dual", "plural"]
Gender = Literal["masculine", "feminine"]

Aspect = Literal["perfective", "imperfective", "imperative"]
Mood = Literal["indicative", "subjunctive", "jussive"]
Voice = Literal["active", "passive"]

GrammaticalCase = Literal["nominative", "accusative", "genitive"]

Definiteness = Literal["definite", "indefinite"]
NominalState = Literal["free", "construct"]

Declension = Literal[
    "triptote",
    "diptote",
    "dual",
    "sound_masculine_plural",
    "sound_feminine_plural",
    "indeclinable",
]

PartOfSpeechDomain = Literal["verb", "noun", "adjective", "other"]


# ---------------------------------------------------------------------------
# Arabic surface-form preservation
# ---------------------------------------------------------------------------

class ArabicFormSet(StrictModel):
    """Preserves distinct representations of an Arabic form.

    No field is automatically derived from another. In particular,
    normalized_comparison_form is not a replacement for original_form.
    """

    original_form: str = Field(min_length=1)
    vocalized_form: str | None = None
    unvocalized_form: str | None = None
    normalized_comparison_form: str | None = None
    phonological_form: str | None = None


# ---------------------------------------------------------------------------
# Feature bundle
# ---------------------------------------------------------------------------

class InflectionFeatures(StrictModel):
    """Canonical grammatical feature bundle shared by M7 operations.

    Fields are optional because requests may be partial during staged
    analysis. Domain-specific incompatibilities are rejected.
    """

    person: Person | None = None
    number: Number | None = None
    gender: Gender | None = None

    aspect: Aspect | None = None
    mood: Mood | None = None
    voice: Voice | None = None

    case: GrammaticalCase | None = None
    definiteness: Definiteness | None = None
    state: NominalState | None = None
    declension: Declension | None = None

    @model_validator(mode="after")
    def validate_feature_combinations(self):
        # Imperative is a verbal category, not a nominal feature.
        if self.aspect == "imperative":
            if self.person not in (None, "second"):
                raise ValueError(
                    "Imperative forms are restricted to second person."
                )
            if self.voice == "passive":
                raise ValueError(
                    "Passive imperative is outside the initial M7 scope."
                )
            if self.mood is not None:
                raise ValueError(
                    "Imperative forms do not receive an imperfective mood."
                )

        # Mood is relevant to imperfective forms in the initial MSA model.
        if self.mood is not None and self.aspect != "imperfective":
            raise ValueError(
                "Mood can only be specified for imperfective forms."
            )

        return self


# ---------------------------------------------------------------------------
# Request context and processing policy
# ---------------------------------------------------------------------------

class InflectionContext(StrictModel):
    """Caller-supplied linguistic context.

    M7 preserves the supplied strings. Clitic interpretation and ordering
    are implemented in a later phase.
    """

    proclitics: list[str] = Field(default_factory=list)
    enclitics: list[str] = Field(default_factory=list)

    # Optional contextual information; not inferred by M7.
    syntactic_context: str | None = None


class InflectionPolicy(StrictModel):
    """Explicit controls for an inflection operation."""

    allow_alternatives: bool = True
    strict_feature_validation: bool = True
    preserve_diacritics: bool = True
    include_explanation: bool = True


# ---------------------------------------------------------------------------
# Inflection request
# ---------------------------------------------------------------------------

class InflectionRequest(StrictModel):
    """Input contract for a future M7 inflection operation."""

    entry_id: str = Field(min_length=1)
    domain: InflectionDomain
    profile: LanguageProfile = "msa"

    features: InflectionFeatures
    context: InflectionContext = Field(default_factory=InflectionContext)
    policy: InflectionPolicy = Field(default_factory=InflectionPolicy)

    @model_validator(mode="after")
    def validate_domain_features(self):
        features = self.features

        verbal_only = (
            features.person,
            features.aspect,
            features.mood,
            features.voice,
        )

        nominal_only = (
            features.case,
            features.definiteness,
            features.state,
            features.declension,
        )

        if self.domain == "verbal" and any(
            value is not None for value in nominal_only
        ):
            raise ValueError(
                "Verbal requests cannot contain nominal case, "
                "definiteness, state, or declension features."
            )

        if self.domain == "nominal" and any(
            value is not None for value in verbal_only
        ):
            raise ValueError(
                "Nominal requests cannot contain verbal person, "
                "aspect, mood, or voice features."
            )

        return self


# ---------------------------------------------------------------------------
# M6 -> M7 handover
# ---------------------------------------------------------------------------

class M6StemHandover(StrictModel):
    """Preserves the complete result returned by the M6 StemEngine.

    M7 must inspect success and package before attempting realization.
    It must not discard operation records, WFG results, or issues.
    """

    result: EngineStemResult

    @model_validator(mode="after")
    def validate_successful_handover(self):
        if self.result.success and self.result.package is None:
            raise ValueError(
                "A successful M6 stem result must contain a package."
            )
        return self


# ---------------------------------------------------------------------------
# Result and alternative contracts
# ---------------------------------------------------------------------------

class InflectionAlternative(StrictModel):
    """An explicitly represented alternative realization."""

    form: ArabicFormSet
    features: InflectionFeatures
    explanation: str | None = None


class InflectionIssue(StrictModel):
    """Structured diagnostic emitted during an M7 operation."""

    code: str = Field(min_length=1)
    message: str = Field(min_length=1)
    severity: Literal["info", "warning", "error"] = "warning"


class InflectionResult(StrictModel):
    """Stable result contract for M7 inflection operations."""

    success: bool
    entry_id: str
    domain: InflectionDomain
    profile: LanguageProfile

    requested_features: InflectionFeatures
    realized_form: ArabicFormSet | None = None

    alternatives: list[InflectionAlternative] = Field(default_factory=list)
    issues: list[InflectionIssue] = Field(default_factory=list)
    explanation: str | None = None

    # Retain the complete M6 evidence used for this operation.
    m6_handover: M6StemHandover | None = None

    @model_validator(mode="after")
    def validate_result_state(self):
        if self.success and self.realized_form is None:
            raise ValueError(
                "A successful inflection result must contain a realized form."
            )

        if not self.success and self.realized_form is not None:
            raise ValueError(
                "A failed inflection result cannot contain a realized form."
            )

        return self


# ---------------------------------------------------------------------------
# M6 person mapping
# ---------------------------------------------------------------------------

_M6_PERSON_MAP: dict[str, Person] = {
    "1": "first",
    "2": "second",
    "3": "third",
}


def map_m6_person_to_canonical(person: str) -> Person:
    """Translate M6's numeric person representation into M7 vocabulary.

    The conversion occurs only at the integration boundary.
    M6's own schema and stored values remain unchanged.
    """

    try:
        return _M6_PERSON_MAP[person]
    except KeyError as exc:
        raise ValueError(
            f"Unsupported M6 person value: {person!r}. "
            "Expected '1', '2', or '3'."
        ) from exc



# ---------------------------------------------------------------------------
# MSA verbal paradigm and grammatical slots
# ---------------------------------------------------------------------------

VerbalSlotId = Literal[
    "third_singular_masculine",
    "third_singular_feminine",
    "third_dual_masculine",
    "third_dual_feminine",
    "third_plural_masculine",
    "third_plural_feminine",
    "second_singular_masculine",
    "second_singular_feminine",
    "second_dual_shared",
    "second_plural_masculine",
    "second_plural_feminine",
    "first_singular_shared",
    "first_plural_shared",
]


# Each identifier maps to one canonical grammatical feature tuple.
# None represents a genuinely shared-gender slot, not missing information.
_VERBAL_SLOT_FEATURES: dict[
    VerbalSlotId,
    tuple[Person, Number, Gender | None],
] = {
    "third_singular_masculine": ("third", "singular", "masculine"),
    "third_singular_feminine": ("third", "singular", "feminine"),
    "third_dual_masculine": ("third", "dual", "masculine"),
    "third_dual_feminine": ("third", "dual", "feminine"),
    "third_plural_masculine": ("third", "plural", "masculine"),
    "third_plural_feminine": ("third", "plural", "feminine"),
    "second_singular_masculine": ("second", "singular", "masculine"),
    "second_singular_feminine": ("second", "singular", "feminine"),
    "second_dual_shared": ("second", "dual", None),
    "second_plural_masculine": ("second", "plural", "masculine"),
    "second_plural_feminine": ("second", "plural", "feminine"),
    "first_singular_shared": ("first", "singular", None),
    "first_plural_shared": ("first", "plural", None),
}


class VerbalParadigmSlot(StrictModel):
    """One grammatical slot in the initial MSA verbal paradigm.

    Slots describe grammatical distinctions independently of the
    surface realization rules used for a particular aspect or voice.
    """

    slot_id: VerbalSlotId
    person: Person
    number: Number
    gender: Gender | None = None
    imperative_eligible: bool = False

    @model_validator(mode="after")
    def validate_slot_definition(self):
        expected = _VERBAL_SLOT_FEATURES[self.slot_id]
        actual = (self.person, self.number, self.gender)

        if actual != expected:
            raise ValueError(
                f"Slot '{self.slot_id}' requires features {expected}; "
                f"received {actual}."
            )

        expected_imperative_eligibility = self.person == "second"
        if self.imperative_eligible != expected_imperative_eligibility:
            raise ValueError(
                "Only second-person verbal slots are imperative-eligible."
            )

        return self


# Stable ordering: third person, second person, first person.
# The ordering is an inventory convention, not a claim about frequency.
VERBAL_PARADIGM_SLOTS: tuple[VerbalParadigmSlot, ...] = tuple(
    VerbalParadigmSlot(
        slot_id=slot_id,
        person=features[0],
        number=features[1],
        gender=features[2],
        imperative_eligible=(features[0] == "second"),
    )
    for slot_id, features in _VERBAL_SLOT_FEATURES.items()
)


IMPERATIVE_SLOT_IDS: tuple[VerbalSlotId, ...] = (
    "second_singular_masculine",
    "second_singular_feminine",
    "second_dual_shared",
    "second_plural_masculine",
    "second_plural_feminine",
)


def get_verbal_paradigm_slot(
    slot_id: VerbalSlotId,
) -> VerbalParadigmSlot:
    """Return a validated slot definition by its stable identifier."""

    for slot in VERBAL_PARADIGM_SLOTS:
        if slot.slot_id == slot_id:
            return slot

    # The Literal type prevents ordinary invalid calls. This guard also
    # protects callers that bypass static type checking.
    raise ValueError(f"Unknown MSA verbal paradigm slot: {slot_id!r}")


def get_imperative_paradigm_slots() -> tuple[VerbalParadigmSlot, ...]:
    """Return the five second-person slots eligible for imperative forms."""

    return tuple(
        get_verbal_paradigm_slot(slot_id)
        for slot_id in IMPERATIVE_SLOT_IDS
    )

# ---------------------------------------------------------------------------
# MSA verbal paradigm and grammatical slots
# ---------------------------------------------------------------------------

VerbalSlotId = Literal[
    "third_singular_masculine",
    "third_singular_feminine",
    "third_dual_masculine",
    "third_dual_feminine",
    "third_plural_masculine",
    "third_plural_feminine",
    "second_singular_masculine",
    "second_singular_feminine",
    "second_dual_shared",
    "second_plural_masculine",
    "second_plural_feminine",
    "first_singular_shared",
    "first_plural_shared",
]

_VERBAL_SLOT_FEATURES: dict[
    VerbalSlotId,
    tuple[Person, Number, Gender | None],
] = {
    "third_singular_masculine": ("third", "singular", "masculine"),
    "third_singular_feminine": ("third", "singular", "feminine"),
    "third_dual_masculine": ("third", "dual", "masculine"),
    "third_dual_feminine": ("third", "dual", "feminine"),
    "third_plural_masculine": ("third", "plural", "masculine"),
    "third_plural_feminine": ("third", "plural", "feminine"),
    "second_singular_masculine": ("second", "singular", "masculine"),
    "second_singular_feminine": ("second", "singular", "feminine"),
    "second_dual_shared": ("second", "dual", None),
    "second_plural_masculine": ("second", "plural", "masculine"),
    "second_plural_feminine": ("second", "plural", "feminine"),
    "first_singular_shared": ("first", "singular", None),
    "first_plural_shared": ("first", "plural", None),
}


class VerbalParadigmSlot(StrictModel):
    """One grammatical slot in the initial MSA verbal paradigm."""

    slot_id: VerbalSlotId
    person: Person
    number: Number
    gender: Gender | None = None
    imperative_eligible: bool = False

    @model_validator(mode="after")
    def validate_slot_definition(self):
        expected = _VERBAL_SLOT_FEATURES[self.slot_id]
        actual = (self.person, self.number, self.gender)

        if actual != expected:
            raise ValueError(
                f"Slot '{self.slot_id}' requires features {expected}; "
                f"received {actual}."
            )

        if self.imperative_eligible != (self.person == "second"):
            raise ValueError(
                "Only second-person verbal slots are imperative-eligible."
            )

        return self


VERBAL_PARADIGM_SLOTS: tuple[VerbalParadigmSlot, ...] = tuple(
    VerbalParadigmSlot(
        slot_id=slot_id,
        person=features[0],
        number=features[1],
        gender=features[2],
        imperative_eligible=(features[0] == "second"),
    )
    for slot_id, features in _VERBAL_SLOT_FEATURES.items()
)


IMPERATIVE_SLOT_IDS: tuple[VerbalSlotId, ...] = (
    "second_singular_masculine",
    "second_singular_feminine",
    "second_dual_shared",
    "second_plural_masculine",
    "second_plural_feminine",
)


def get_verbal_paradigm_slot(
    slot_id: VerbalSlotId,
) -> VerbalParadigmSlot:
    """Return a validated slot definition by its stable identifier."""

    for slot in VERBAL_PARADIGM_SLOTS:
        if slot.slot_id == slot_id:
            return slot

    raise ValueError(f"Unknown MSA verbal paradigm slot: {slot_id!r}")


def get_imperative_paradigm_slots() -> tuple[VerbalParadigmSlot, ...]:
    """Return the five second-person slots eligible for imperative forms."""

    return tuple(
        get_verbal_paradigm_slot(slot_id)
        for slot_id in IMPERATIVE_SLOT_IDS
    )
