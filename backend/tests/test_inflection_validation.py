
"""Tests for M7 verbal grammatical and lexical validation."""

import pytest

from app.inflection.validation import (
    validate_passive_eligibility,
    validate_verbal_features,
    validate_voice_request,
)
from app.schemas.inflection import (
    InflectionFeatures,
    M6StemHandover,
)


def make_handover(
    *,
    pos="verb",
    admits_passive=True,
    success=True,
):
    """Construct an M6 handover using valid M6 schema values."""

    from app.schemas.lexicon import StemPackage
    from app.schemas.lexicon_engine import EngineStemResult

    stem_role = (
        "verbal_imperf_act" if pos == "verb" else "base_nominal"
    )

    package = StemPackage(
        entry_id="validation-test",
        lemma="كَتَبَ" if pos == "verb" else "كِتَاب",
        selected_stem="كْتُب" if pos == "verb" else "كِتَاب",
        stem_role=stem_role,
        pos=pos,
        admits_passive=admits_passive,
    )

    result = EngineStemResult(
        success=success,
        package=package if success else None,
    )

    return M6StemHandover(result=result)

# ------------------------------------------------------------------
# Feature compatibility
# ------------------------------------------------------------------

@pytest.mark.parametrize(
    "features",
    [
        InflectionFeatures(
            person="third",
            number="singular",
            gender="masculine",
            aspect="perfective",
            voice="active",
        ),
        InflectionFeatures(
            person="second",
            number="dual",
            aspect="imperfective",
            mood="indicative",
            voice="active",
        ),
        InflectionFeatures(
            person="first",
            number="singular",
            aspect="perfective",
            voice="active",
        ),
        InflectionFeatures(
            person="first",
            number="plural",
            aspect="imperfective",
            mood="subjunctive",
        ),
    ],
)
def test_valid_verbal_feature_combinations(features):
    validate_verbal_features(features)


@pytest.mark.parametrize(
    "features",
    [
        InflectionFeatures(
            person="first",
            number="singular",
            gender="masculine",
        ),
        InflectionFeatures(
            person="second",
            number="dual",
            gender="feminine",
        ),
    ],
)
def test_incompatible_complete_feature_combinations_are_rejected(features):
    with pytest.raises(ValueError):
        validate_verbal_features(features)


def test_partial_feature_bundle_is_allowed():
    validate_verbal_features(
        InflectionFeatures(person="third")
    )


def test_imperative_rejects_first_person():
    with pytest.raises(ValueError, match="second person"):
        validate_verbal_features(
            InflectionFeatures(
                person="first",
                aspect="imperative",
            )
        )


def test_passive_imperative_is_rejected():
    with pytest.raises(ValueError, match="Passive imperative"):
        validate_verbal_features(
            InflectionFeatures(
                person="second",
                aspect="imperative",
                voice="passive",
            )
        )


@pytest.mark.parametrize("mood", ["indicative", "subjunctive", "jussive"])
def test_mood_is_valid_for_imperfective(mood):
    validate_verbal_features(
        InflectionFeatures(
            aspect="imperfective",
            mood=mood,
        )
    )


def test_mood_is_invalid_for_perfective():
    with pytest.raises(ValueError, match="Mood can only"):
        validate_verbal_features(
            InflectionFeatures(
                aspect="perfective",
                mood="indicative",
            )
        )


def test_imperative_mood_is_rejected_by_feature_schema():
    from pydantic import ValidationError

    with pytest.raises(ValidationError):
        InflectionFeatures(
            aspect="imperative",
            mood="indicative",
        )


# ------------------------------------------------------------------
# M6 passive lexical eligibility
# ------------------------------------------------------------------

def test_passive_eligibility_accepts_eligible_verb():
    validate_passive_eligibility(
        make_handover(admits_passive=True)
    )


def test_passive_eligibility_rejects_ineligible_verb():
    with pytest.raises(ValueError, match="does not admit passive"):
        validate_passive_eligibility(
            make_handover(admits_passive=False)
        )


def test_passive_eligibility_rejects_non_verbal_entry():
    with pytest.raises(ValueError, match="only be checked for verbs"):
        validate_passive_eligibility(
            make_handover(pos="noun")
        )


def test_passive_eligibility_rejects_failed_handover():
    from app.schemas.lexicon_engine import EngineStemResult

    handover = M6StemHandover(
        result=EngineStemResult(
            success=False,
            package=None,
        )
    )

    with pytest.raises(ValueError, match="successful M6"):
        validate_passive_eligibility(handover)


# ------------------------------------------------------------------
# Integrated voice request validation
# ------------------------------------------------------------------

def test_active_voice_request_is_accepted():
    validate_voice_request(
        InflectionFeatures(
            person="third",
            number="singular",
            gender="masculine",
            aspect="perfective",
            voice="active",
        ),
        make_handover(),
    )


def test_passive_voice_request_is_rejected_when_lexically_ineligible():
    with pytest.raises(ValueError, match="does not admit passive"):
        validate_voice_request(
            InflectionFeatures(
                person="third",
                number="singular",
                gender="masculine",
                aspect="perfective",
                voice="passive",
            ),
            make_handover(admits_passive=False),
        )


def test_passive_voice_request_is_rejected_when_realization_is_unsupported():
    with pytest.raises(ValueError, match="not yet implemented"):
        validate_voice_request(
            InflectionFeatures(
                person="third",
                number="singular",
                gender="masculine",
                aspect="perfective",
                voice="passive",
            ),
            make_handover(admits_passive=True),
        )


def test_active_voice_request_rejects_non_verbal_package():
    with pytest.raises(ValueError, match="verbal stem package"):
        validate_voice_request(
            InflectionFeatures(
                aspect="perfective",
                voice="active",
            ),
            make_handover(pos="noun"),
        )
