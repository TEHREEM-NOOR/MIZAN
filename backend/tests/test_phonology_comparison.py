from app.phonology.comparison import compare_sounds
from app.phonology.queries import get_sound_by_id


def cmp(*ids):
    return compare_sounds([get_sound_by_id(i) for i in ids])


def names(entries):
    return {e.feature for e in entries}


def test_emphatic_differs_from_plain_only_by_pharyngealization():
    r = cmp("msa-c-t", "msa-c-t_emph")
    assert r.comparable
    assert names(r.differing) == {"pharyngealized"}
    assert names(r.shared) == {"place", "manner", "voicing"}
    assert r.differing_count == 1


def test_s_and_emphatic_s_are_not_identical():
    assert cmp("msa-c-s", "msa-c-s_emph").differing_count == 1


def test_k_and_q_differ_only_by_place():
    r = cmp("msa-c-k", "msa-c-q")
    assert names(r.differing) == {"place"}
    values = {v.sound_id: v.value for v in r.differing[0].values}
    assert values == {"msa-c-k": "velar", "msa-c-q": "uvular"}


def test_s_and_z_differ_only_by_voicing():
    assert names(cmp("msa-c-s", "msa-c-z").differing) == {"voicing"}


def test_pharyngeal_and_glottal_fricatives_differ_only_by_place():
    r = cmp("msa-c-hha", "msa-c-h")
    assert names(r.differing) == {"place"}


def test_short_and_long_vowel_differ_only_by_length():
    r = cmp("msa-v-a_short", "msa-v-a_long")
    assert names(r.differing) == {"length"}
    assert names(r.shared) == {"quality", "height", "backness"}


def test_i_and_u_short_differ_in_quality_and_backness():
    r = cmp("msa-v-i_short", "msa-v-u_short")
    assert names(r.differing) == {"quality", "backness"}
    assert names(r.shared) == {"length", "height"}


def test_consonant_and_vowel_are_not_comparable():
    r = cmp("msa-c-t", "msa-v-a_short")
    assert r.comparable is False
    assert r.shared == [] and r.differing == []
    assert r.notes


def test_three_way_comparison():
    r = cmp("msa-c-s", "msa-c-z", "msa-c-s_emph")
    assert names(r.shared) == {"place", "manner"}
    assert names(r.differing) == {"voicing", "pharyngealized"}


def test_every_value_is_listed_for_every_sound():
    r = cmp("msa-c-b", "msa-c-m")
    for entry in r.shared + r.differing:
        assert [v.sound_id for v in entry.values] == ["msa-c-b", "msa-c-m"]


def test_unverified_count_and_notice():
    r = cmp("msa-c-b", "msa-c-m")
    assert r.unverified_count == 2
    assert "not automatically a phonemic contrast" in r.notice


def test_descriptions_come_from_definitions():
    r = cmp("msa-c-k", "msa-c-q")
    assert all(v.description for v in r.differing[0].values)