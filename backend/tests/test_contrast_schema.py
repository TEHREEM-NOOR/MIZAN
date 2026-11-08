import pytest
from pydantic import ValidationError

from app.schemas.contrast import ContrastExample, ContrastRecord
from app.schemas.provenance import Provenance, SourceRef

CHECKED = Provenance(
    evidence_status="source_supported",
    verification="source_checked",
    sources=[SourceRef(title="Example", locator="p. 1")],
)
UNCHECKED = Provenance(evidence_status="hypothesis")


def example(prov=UNCHECKED, **overrides):
    data = dict(
        word_a="\u062a\u064a\u0646", ipa_a="ti\u02d0n", gloss_a="fig",
        word_b="\u0637\u064a\u0646", ipa_b="t\u02e4i\u02d0n", gloss_b="mud",
        provenance=prov,
    )
    data.update(overrides)
    return ContrastExample(**data)


def make(**overrides):
    data = dict(
        contrast_id="msa-contrast-test",
        profile="msa",
        sound_a_id="msa-c-t",
        sound_b_id="msa-c-t_emph",
        kind="feature_difference_only",
        status="unverified_example",
        examples=[example()],
        provenance=Provenance(evidence_status="generalization"),
    )
    data.update(overrides)
    return ContrastRecord(**data)


def test_valid_unverified_record():
    assert make().status == "unverified_example"


def test_no_example_record_is_valid():
    assert make(status="no_example", examples=[]).examples == []


def test_no_example_must_have_no_examples():
    with pytest.raises(ValidationError):
        make(status="no_example")


def test_unverified_example_needs_examples():
    with pytest.raises(ValidationError):
        make(examples=[])


def test_claimed_phonemic_needs_verified_status():
    with pytest.raises(ValidationError):
        make(kind="claimed_phonemic_contrast")


def test_verified_pair_needs_checked_examples():
    with pytest.raises(ValidationError):
        make(status="verified_minimal_pair", kind="claimed_phonemic_contrast")


def test_verified_pair_must_be_claimed_phonemic():
    with pytest.raises(ValidationError):
        make(status="verified_minimal_pair", examples=[example(CHECKED)])


def test_verified_pair_with_checked_examples_is_valid():
    r = make(
        status="verified_minimal_pair",
        kind="claimed_phonemic_contrast",
        examples=[example(CHECKED)],
    )
    assert r.kind == "claimed_phonemic_contrast"


def test_sounds_must_differ():
    with pytest.raises(ValidationError):
        make(sound_b_id="msa-c-t")


@pytest.mark.parametrize("bad", ["msa-x", "quranic-contrast-x", "MSA-contrast-x"])
def test_bad_contrast_id(bad):
    with pytest.raises(ValidationError):
        make(contrast_id=bad)


def test_example_word_must_be_arabic():
    with pytest.raises(ValidationError):
        example(word_a="tin")


def test_example_ipa_rejects_arabic_and_delimiters():
    with pytest.raises(ValidationError):
        example(ipa_a="\u062a\u064a\u0646")
    with pytest.raises(ValidationError):
        example(ipa_b="/tin/")


def test_example_gloss_required():
    with pytest.raises(ValidationError):
        example(gloss_a="")