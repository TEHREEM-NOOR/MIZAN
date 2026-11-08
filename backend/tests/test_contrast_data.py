from app.phonology.comparison import compare_sounds
from app.phonology.contrasts import CONTRASTS, STATUS_DEFINITIONS
from app.phonology.queries import get_sound_by_id


def differing(c):
    r = compare_sounds([get_sound_by_id(c.sound_a_id), get_sound_by_id(c.sound_b_id)])
    return r


def test_ids_unique():
    ids = [c.contrast_id for c in CONTRASTS]
    assert len(ids) == len(set(ids)) == 6


def test_sounds_exist_and_are_comparable():
    for c in CONTRASTS:
        assert get_sound_by_id(c.sound_a_id) and get_sound_by_id(c.sound_b_id)
        assert differing(c).comparable


def test_nothing_is_verified_or_claimed_phonemic():
    for c in CONTRASTS:
        assert c.provenance.verification == "unverified"
        assert c.kind == "feature_difference_only"
        assert c.status != "verified_minimal_pair"
        for e in c.examples:
            assert e.provenance.verification == "unverified"


def test_expected_feature_differences():
    expected = {
        "msa-contrast-t_vs_t_emph": {"pharyngealized"},
        "msa-contrast-s_vs_s_emph": {"pharyngealized"},
        "msa-contrast-k_vs_q": {"place"},
        "msa-contrast-s_vs_z": {"voicing"},
        "msa-contrast-hha_vs_h": {"place"},
        "msa-contrast-a_short_vs_a_long": {"length"},
    }
    for c in CONTRASTS:
        assert {e.feature for e in differing(c).differing} == expected[c.contrast_id]


def test_example_ipa_starts_with_the_contrasted_sound():
    for c in CONTRASTS:
        a = get_sound_by_id(c.sound_a_id)
        b = get_sound_by_id(c.sound_b_id)
        for e in c.examples:
            assert e.ipa_a.startswith(a.ipa), c.contrast_id
            assert e.ipa_b.startswith(b.ipa), c.contrast_id


def test_example_words_start_with_the_sound_graphemes():
    for c in CONTRASTS:
        a = get_sound_by_id(c.sound_a_id)
        b = get_sound_by_id(c.sound_b_id)
        for e in c.examples:
            assert e.word_a[0] in a.graphemes, c.contrast_id
            assert e.word_b[0] in b.graphemes, c.contrast_id


def test_vowel_length_contrast_has_no_example():
    c = next(c for c in CONTRASTS if c.contrast_id.endswith("a_short_vs_a_long"))
    assert c.status == "no_example" and c.examples == []


def test_all_statuses_defined():
    assert {d.status for d in STATUS_DEFINITIONS} == {
        "verified_minimal_pair", "unverified_example", "no_example",
    }