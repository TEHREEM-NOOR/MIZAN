from app.phonology.allophones import ALLOPHONES, STATUS_DEFINITIONS
from app.phonology.queries import get_sound_by_id


def test_ids_unique():
    ids = [a.allophone_id for a in ALLOPHONES]
    assert len(ids) == len(set(ids))


def test_every_phoneme_exists():
    for a in ALLOPHONES:
        assert get_sound_by_id(a.phoneme_id) is not None, a.allophone_id


def test_everything_is_unverified():
    assert all(a.provenance.verification == "unverified" for a in ALLOPHONES)


def test_no_documented_rule_without_a_checked_source():
    assert not [a for a in ALLOPHONES if a.status == "documented_rule"]


def test_phonetic_values_match_stored_realizations():
    for a in ALLOPHONES:
        if a.phonetic is not None:
            phoneme = get_sound_by_id(a.phoneme_id)
            assert a.phonetic in {r.phonetic for r in phoneme.realizations}, a.allophone_id


def test_phonetic_value_is_not_the_phoneme():
    for a in ALLOPHONES:
        if a.phonetic is not None:
            assert a.phonetic != get_sound_by_id(a.phoneme_id).ipa


def test_dialect_variants_say_so():
    for a in ALLOPHONES:
        if a.kind == "dialectal_variant":
            assert "not complementary distribution" in a.provenance.notes


def test_unimplemented_gap_is_listed():
    gaps = [a for a in ALLOPHONES if a.status == "unimplemented"]
    assert len(gaps) == 1 and gaps[0].phonetic is None


def test_all_four_statuses_are_defined():
    assert {d.status for d in STATUS_DEFINITIONS} == {
        "documented_rule", "profile_specific", "hypothesis", "unimplemented",
    }