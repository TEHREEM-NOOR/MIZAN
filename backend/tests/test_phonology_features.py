from typing import get_args

import pytest
from pydantic import ValidationError

from app.phonology.feature_definitions import (
    DEFINITIONS,
    PHARYNGEALIZED,
    allowed_values,
    get_definition,
)
from app.schemas.phonology import ConsonantFeatures, Manner, Place, Voicing


def test_place_values_are_exactly_the_eleven_documented():
    assert set(get_args(Place)) == {
        "bilabial", "labiodental", "dental", "alveolar", "postalveolar",
        "palatal", "velar", "labiovelar", "uvular", "pharyngeal", "glottal",
    }


def test_manner_values():
    assert set(get_args(Manner)) == {
        "stop", "fricative", "affricate", "nasal", "trill", "lateral", "approximant",
    }


def test_voicing_values():
    assert set(get_args(Voicing)) == {"voiceless", "voiced"}


@pytest.mark.parametrize("feature", ["place", "manner", "voicing"])
def test_every_value_has_a_definition(feature):
    for value in allowed_values(feature):
        assert get_definition(feature, value) is not None, (feature, value)


def test_no_definition_for_unknown_value():
    for feature, value in DEFINITIONS:
        assert value in allowed_values(feature)


def test_all_definitions_start_unverified():
    for d in DEFINITIONS.values():
        assert d.provenance.verification == "unverified"


def test_consonant_features_valid_and_default_not_pharyngealized():
    f = ConsonantFeatures(place="uvular", manner="stop", voicing="voiceless")
    assert f.pharyngealized is False


def test_velar_and_uvular_are_distinct_places():
    k = ConsonantFeatures(place="velar", manner="stop", voicing="voiceless")
    q = ConsonantFeatures(place="uvular", manner="stop", voicing="voiceless")
    assert k != q


def test_invalid_place_is_rejected():
    with pytest.raises(ValidationError):
        ConsonantFeatures(place="throat", manner="stop", voicing="voiced")


def test_pharyngealized_is_marked_as_modeling_choice():
    assert PHARYNGEALIZED.provenance.evidence_status == "engineering_assumption"
    assert "Modeling choice" in PHARYNGEALIZED.provenance.notes