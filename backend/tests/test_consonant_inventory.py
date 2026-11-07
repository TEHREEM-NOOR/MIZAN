import unicodedata

import pytest

from app.phonology.consonants import CONSONANTS, get_consonant, list_consonants

HAMZA_SEATS = {"\u0621", "\u0623", "\u0625", "\u0624", "\u0626"}
EMPHATIC_PAIRS = [
    ("msa-c-t", "msa-c-t_emph"),
    ("msa-c-d", "msa-c-d_emph"),
    ("msa-c-s", "msa-c-s_emph"),
    ("msa-c-dh", "msa-c-dh_emph"),
]


def test_ids_are_unique():
    ids = [c.sound_id for c in CONSONANTS]
    assert len(ids) == len(set(ids))


def test_all_records_are_msa():
    assert all(c.profile == "msa" for c in CONSONANTS)


def test_everything_is_unverified():
    for c in CONSONANTS:
        assert c.provenance.verification == "unverified", c.sound_id
        for r in c.realizations:
            assert r.provenance.verification == "unverified", c.sound_id


def test_ipa_values_are_unique():
    ipas = [c.ipa for c in CONSONANTS]
    assert len(ipas) == len(set(ipas))


def test_feature_combinations_are_unique():
    combos = [
        (c.features.place, c.features.manner, c.features.voicing,
         c.features.pharyngealized)
        for c in CONSONANTS
    ]
    assert len(combos) == len(set(combos))


def test_no_grapheme_belongs_to_two_consonants():
    seen: dict[str, str] = {}
    for c in CONSONANTS:
        for g in c.graphemes:
            assert g not in seen, f"{g!r} in {seen.get(g)} and {c.sound_id}"
            seen[g] = c.sound_id


def test_hamza_seats_belong_to_exactly_one_phoneme():
    owners = {
        c.sound_id for c in CONSONANTS if HAMZA_SEATS & set(c.graphemes)
    }
    assert owners == {"msa-c-hamza"}
    hamza = get_consonant("msa-c-hamza")
    assert set(hamza.graphemes) == HAMZA_SEATS


@pytest.mark.parametrize(
    "letter",
    ["\u0627", "\u0629", "\u0649", "\u0671"],  # alif, ta marbuta, alif maksura, alif wasla
)
def test_non_consonant_letters_are_not_assigned(letter):
    assert all(letter not in c.graphemes for c in CONSONANTS)


def test_graphemes_are_arabic_letters_by_unicode_name():
    for c in CONSONANTS:
        for g in c.graphemes:
            assert unicodedata.name(g).startswith("ARABIC LETTER"), (c.sound_id, g)


@pytest.mark.parametrize("plain_id,emph_id", EMPHATIC_PAIRS)
def test_emphatic_differs_from_plain_only_by_pharyngealization(plain_id, emph_id):
    plain = get_consonant(plain_id).features
    emph = get_consonant(emph_id).features
    assert plain.pharyngealized is False
    assert emph.pharyngealized is True
    assert (plain.place, plain.manner, plain.voicing) == (
        emph.place, emph.manner, emph.voicing,
    )


def test_only_the_four_emphatics_are_pharyngealized():
    ids = {c.sound_id for c in CONSONANTS if c.features.pharyngealized}
    assert ids == {emph for _, emph in EMPHATIC_PAIRS}


def test_t_is_provisionally_alveolar_with_a_note():
    t = get_consonant("msa-c-t")
    assert t.features.place == "alveolar"
    assert t.provenance.verification == "unverified"
    assert "dental" in t.provenance.notes


def test_k_and_q_differ_only_by_place():
    k = get_consonant("msa-c-k").features
    q = get_consonant("msa-c-q").features
    assert (k.manner, k.voicing) == (q.manner, q.voicing)
    assert k.place == "velar" and q.place == "uvular"


def test_pharyngeal_and_glottal_sounds_are_distinct():
    assert get_consonant("msa-c-hha").features.place == "pharyngeal"
    assert get_consonant("msa-c-ayn").features.place == "pharyngeal"
    assert get_consonant("msa-c-h").features.place == "glottal"


@pytest.mark.parametrize(
    "sound_id,expected",
    [
        ("msa-c-j", {"\u0292", "\u0261"}),
        ("msa-c-q", {"\u0294", "\u0261"}),
    ],
)
def test_variable_realizations_are_profile_specific_and_unverified(sound_id, expected):
    c = get_consonant(sound_id)
    assert {r.phonetic for r in c.realizations} == expected
    for r in c.realizations:
        assert r.provenance.evidence_status == "profile_specific"
        assert r.provenance.verification == "unverified"


def test_realizations_differ_from_the_phoneme():
    for c in CONSONANTS:
        for r in c.realizations:
            assert r.phonetic != c.ipa, c.sound_id


def test_get_consonant_known():
    assert get_consonant("msa-c-b").ipa == "b"


def test_get_consonant_unknown_returns_none():
    assert get_consonant("msa-c-zzz") is None


def test_list_consonants_matches_inventory():
    assert len(list_consonants()) == len(CONSONANTS)