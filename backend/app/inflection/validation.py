
"""M7 grammatical and lexical validation.

M7 validates verbal feature compatibility and M6 lexical eligibility.
This module does not perform morphological realization.

M6 remains the authority for lexical stem selection and lexical
passive eligibility. M7 remains responsible for grammatical
validation and supported realization.
"""

from app.schemas.inflection import (
    InflectionFeatures,
    M6StemHandover,
    get_verbal_paradigm_slot,
)

_CANONICAL_SLOT_IDS = (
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
)


def validate_verbal_features(features: InflectionFeatures) -> None:
    """Validate grammatical compatibility of a verbal feature bundle.

    Partial feature bundles are supported. Supplied person, number,
    and gender values must be compatible with at least one canonical
    M7 paradigm slot.

    Raises:
        ValueError: when the feature combination is incompatible.
    """

    if features.aspect == "imperative":
        if features.person not in (None, "second"):
            raise ValueError(
                "Imperative forms are restricted to second person."
            )

        if features.voice == "passive":
            raise ValueError(
                "Passive imperative is not grammatically supported."
            )

        if features.mood is not None:
            raise ValueError(
                "Imperative forms cannot specify imperfective mood."
            )

    if features.mood is not None and features.aspect != "imperfective":
        raise ValueError(
            "Mood can only be specified for imperfective forms."
        )

    if any(
        value is not None
        for value in (
            features.person,
            features.number,
            features.gender,
        )
    ):
        compatible_slot_exists = False

        for slot_id in _CANONICAL_SLOT_IDS:
            slot = get_verbal_paradigm_slot(slot_id)

            if features.person is not None and slot.person != features.person:
                continue

            if features.number is not None and slot.number != features.number:
                continue

            if features.gender is not None and slot.gender != features.gender:
                continue

            compatible_slot_exists = True
            break

        if not compatible_slot_exists:
            raise ValueError(
                "The supplied person, number, and gender features "
                "do not match any canonical M7 verbal paradigm slot."
            )


def validate_passive_eligibility(
    handover: M6StemHandover,
) -> None:
    """Check whether M6 permits passive voice for the selected verb.

    This validates lexical eligibility only. It does not perform
    passive morphological realization.

    Raises:
        ValueError: when the handover is unsuccessful, incomplete,
            non-verbal, or lexically ineligible for passive voice.
    """

    result = handover.result

    if not result.success:
        raise ValueError(
            "Passive validation requires a successful M6 stem handover."
        )

    if result.package is None:
        raise ValueError(
            "Successful M6 handover is missing its stem package."
        )

    if result.package.pos != "verb":
        raise ValueError(
            "Passive voice eligibility can only be checked for verbs."
        )

    if not result.package.admits_passive:
        raise ValueError(
            "The selected lexical entry does not admit passive voice "
            "according to M6."
        )


def validate_voice_request(
    features: InflectionFeatures,
    handover: M6StemHandover,
) -> None:
    """Validate voice-related grammatical and lexical constraints.

    Active requests require a successful M6 handover containing a
    verbal stem package.

    Passive requests additionally require M6 lexical eligibility.
    They are then rejected because passive morphological realization
    is not yet implemented in the initial M7 realization engine.

    Raises:
        ValueError: when the request is invalid or unsupported.
    """

    validate_verbal_features(features)

    result = handover.result

    if not result.success:
        raise ValueError(
            "M7 requires a successful M6 stem selection."
        )

    if result.package is None:
        raise ValueError(
            "Successful M6 handover is missing its stem package."
        )

    if result.package.pos != "verb":
        raise ValueError(
            "Verbal inflection requires an M6 verbal stem package."
        )

    if features.voice == "passive":
        if features.aspect == "imperative":
            raise ValueError(
                "Passive imperative is not supported."
            )

        validate_passive_eligibility(handover)

        raise ValueError(
            "The lexical entry admits passive voice, but passive "
            "morphological realization is not yet implemented in M7."
        )
