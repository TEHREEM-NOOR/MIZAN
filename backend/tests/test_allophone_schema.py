import pytest
from pydantic import ValidationError

from app.schemas.allophone import AllophoneRecord
from app.schemas.provenance import Provenance, SourceRef


def make(**overrides):
    data = dict(
        allophone_id="msa-allo-test",
        phoneme_id="msa-c-q",
        phonetic="\u0294",
        kind="dialectal_variant",
        status="profile_specific",
        profile="msa",
        provenance=Provenance(evidence_status="profile_specific"),
    )
    data.update(overrides)
    return AllophoneRecord(**data)


def test_valid_profile_specific_record():
    assert make().status == "profile_specific"


def test_documented_rule_needs_a_source():
    with pytest.raises(ValidationError):
        make(status="documented_rule", condition="x",
             provenance=Provenance(evidence_status="profile_specific"))


def test_documented_rule_needs_a_condition():
    with pytest.raises(ValidationError):
        make(status="documented_rule", provenance=Provenance(
            evidence_status="source_supported", sources=[SourceRef(title="Example")]))


def test_documented_rule_with_source_and_condition_is_valid():
    r = make(status="documented_rule", condition="test condition",
             provenance=Provenance(evidence_status="source_supported",
                                   sources=[SourceRef(title="Example")]))
    assert r.status == "documented_rule"


def test_hypothesis_requires_hypothesis_evidence():
    with pytest.raises(ValidationError):
        make(status="hypothesis")
    make(status="hypothesis", provenance=Provenance(evidence_status="hypothesis"))


def test_unimplemented_must_not_model_a_phonetic_value():
    with pytest.raises(ValidationError):
        make(status="unimplemented",
             provenance=Provenance(evidence_status="engineering_assumption"))


def test_phonetic_required_unless_unimplemented():
    with pytest.raises(ValidationError):
        make(phonetic=None)


@pytest.mark.parametrize("bad", ["\u0642", "[q]", "q/"])
def test_phonetic_rejects_arabic_and_delimiters(bad):
    with pytest.raises(ValidationError):
        make(phonetic=bad)


@pytest.mark.parametrize("bad_id", ["msa-q", "quranic-allo-x", "MSA-allo-x"])
def test_bad_allophone_id(bad_id):
    with pytest.raises(ValidationError):
        make(allophone_id=bad_id)


def test_bad_phoneme_id():
    with pytest.raises(ValidationError):
        make(phoneme_id="not an id")