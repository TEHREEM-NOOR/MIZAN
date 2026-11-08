from app.knowledge.concepts import CONCEPTS, get_concept
from app.phonology.queries import get_sound_by_id

EXPECTED = {
    "kb-phonetics", "kb-phonology", "kb-articulation",
    "kb-place_of_articulation", "kb-manner_of_articulation", "kb-voicing",
    "kb-vowel_quality", "kb-vowel_quantity", "kb-phoneme", "kb-allophone",
    "kb-phonological_contrast",
}


def test_the_eleven_expected_concepts_exist():
    assert {c.concept_id for c in CONCEPTS} == EXPECTED
    assert len(CONCEPTS) == 11


def test_related_concepts_exist():
    for c in CONCEPTS:
        for r in c.related:
            assert get_concept(r) is not None, (c.concept_id, r)


def test_example_sounds_exist_in_the_inventory():
    for c in CONCEPTS:
        for sid in c.example_sound_ids:
            assert get_sound_by_id(sid) is not None, (c.concept_id, sid)


def test_everything_is_unverified_and_has_no_invented_sources():
    for c in CONCEPTS:
        assert c.provenance.verification == "unverified"
        assert c.provenance.sources == []


def test_vowel_quantity_says_length_is_not_duration():
    assert "not a phonetic duration" in get_concept("kb-vowel_quantity").limitations


def test_contrast_and_allophone_state_their_limits():
    assert "not automatically" in get_concept("kb-phonological_contrast").limitations
    assert "not automatically" in get_concept("kb-allophone").limitations


def test_only_three_concepts_have_arabic_terms():
    assert {c.concept_id for c in CONCEPTS if c.arabic_term} == {
        "kb-phonetics", "kb-place_of_articulation", "kb-voicing",
    }