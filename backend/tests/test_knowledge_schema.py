import pytest
from pydantic import ValidationError

from app.schemas.knowledge import Concept
from app.schemas.provenance import Provenance


def make(**overrides):
    data = dict(
        concept_id="kb-test",
        term="Test",
        definition="A test.",
        provenance=Provenance(evidence_status="generalization"),
    )
    data.update(overrides)
    return Concept(**data)


def test_valid_concept():
    assert make().profile == "msa"


@pytest.mark.parametrize("bad", ["test", "KB-test", "kb-", "kb-Test"])
def test_bad_concept_id(bad):
    with pytest.raises(ValidationError):
        make(concept_id=bad)


def test_related_must_be_concept_ids():
    with pytest.raises(ValidationError):
        make(related=["voicing"])


def test_concept_cannot_relate_to_itself():
    with pytest.raises(ValidationError):
        make(related=["kb-test"])


def test_example_sound_ids_must_be_valid():
    with pytest.raises(ValidationError):
        make(example_sound_ids=["BAD ID"])


def test_arabic_term_must_be_arabic():
    with pytest.raises(ValidationError):
        make(arabic_term="voicing")


def test_arabic_term_accepts_arabic_with_a_space():
    assert make(arabic_term="\u0627\u0644 \u0645").arabic_term


def test_definition_must_not_be_empty():
    with pytest.raises(ValidationError):
        make(definition="")