
import pytest
from pydantic import ValidationError

from app.schemas.inflection import (
    ArabicFormSet,
    InflectionFeatures,
    InflectionRequest,
    map_m6_person_to_canonical,
)


def test_valid_verbal_inflection_request():
    request = InflectionRequest(
        entry_id="verb_001",
        domain="verbal",
        profile="msa",
        features=InflectionFeatures(
            person="third",
            number="singular",
            gender="masculine",
            aspect="imperfective",
            mood="indicative",
            voice="active",
        ),
    )

    assert request.domain == "verbal"
    assert request.features.person == "third"
    assert request.features.mood == "indicative"


def test_valid_nominal_inflection_request():
    request = InflectionRequest(
        entry_id="noun_001",
        domain="nominal",
        features=InflectionFeatures(
            number="singular",
            gender="masculine",
            case="nominative",
            definiteness="definite",
            state="free",
            declension="triptote",
        ),
    )

    assert request.domain == "nominal"
    assert request.features.case == "nominative"


def test_verbal_request_rejects_nominal_features():
    with pytest.raises(ValidationError):
        InflectionRequest(
            entry_id="verb_001",
            domain="verbal",
            features=InflectionFeatures(
                aspect="perfective",
                case="nominative",
            ),
        )


def test_nominal_request_rejects_verbal_features():
    with pytest.raises(ValidationError):
        InflectionRequest(
            entry_id="noun_001",
            domain="nominal",
            features=InflectionFeatures(
                number="singular",
                aspect="imperfective",
            ),
        )


def test_imperative_rejects_first_person():
    with pytest.raises(ValidationError):
        InflectionFeatures(
            person="first",
            aspect="imperative",
        )


def test_imperative_rejects_passive_voice():
    with pytest.raises(ValidationError):
        InflectionFeatures(
            person="second",
            aspect="imperative",
            voice="passive",
        )


def test_mood_is_restricted_to_imperfective():
    with pytest.raises(ValidationError):
        InflectionFeatures(
            aspect="perfective",
            mood="indicative",
        )


def test_m6_person_mapping():
    assert map_m6_person_to_canonical("1") == "first"
    assert map_m6_person_to_canonical("2") == "second"
    assert map_m6_person_to_canonical("3") == "third"


def test_m6_person_mapping_rejects_invalid_value():
    with pytest.raises(ValueError):
        map_m6_person_to_canonical("4")


def test_arabic_form_representations_are_preserved():
    form = ArabicFormSet(
        original_form="كَتَبَ",
        vocalized_form="كَتَبَ",
        unvocalized_form="كتب",
        normalized_comparison_form="كتب",
    )

    assert form.original_form == "كَتَبَ"
    assert form.vocalized_form == "كَتَبَ"
    assert form.unvocalized_form == "كتب"
