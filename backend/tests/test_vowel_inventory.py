import unicodedata

import pytest
from pydantic import ValidationError

from app.phonology.consonants import CONSONANTS, get_consonant
from app.phonology.vowels import (
    SEQUENCES,
    VOWELS,
    get_vowel,
    list_vowels,
)
from app.schemas.phonology import VowelFeatures
from app.schemas.provenance import Provenance
from app.schemas.sound import SoundSequence, Vowel

LONG_MARK = "\u02d0"
EXPECTED_IDS = {
    "msa-v-a_short", "msa-v-i_short", "msa-v-u_short",
    "msa-v-a_long", "msa-v-i_long", "msa-v-u_long",
}


def _prov():
    return Provenance(evidence_status="engineering_assumption")


def test_expected_vowel_ids():
    assert {v.sound_id for v in VOWELS} == EXPECTED_IDS


def test_ids_unique():
    ids = [v.sound_id for v in VOWELS]
    assert len(ids) == len(set(ids))


def test_all_msa():
    assert all(v.profile == "msa" for v in VOWELS)


def test_everything_unverified():
    for v in VOWELS:
        assert v.provenance.verification == "unverified"
    for s in SEQUENCES:
        assert s.provenance.verification == "unverified"


def test_ipa_unique_and_disjoint_from_consonants():
    ipas = [v.ipa for v in VOWELS]
    assert len(ipas) == len(set(ipas))
    assert set(ipas).isdisjoint({c.ipa for c in CONSONANTS})


def test_each_quality_has_short_and_long():
    for q in ("a", "i", "u"):
        lengths = {v.features.length for v in VOWELS if v.features.quality == q}
        assert lengths == {"short", "long"}


def test_length_is_marked_in_ipa():
    for v in VOWELS:
        assert v.ipa.endswith(LONG_MARK) == (v.features.length == "long")


def test_short_and_long_differ_only_by_length():
    for q in ("a", "i", "u"):
        short = get_vowel(f"msa-v-{q}_short").features
        long_ = get_vowel(f"msa-v-{q}_long").features
        assert (short.height, short.backness) == (long_.height, long_.backness)
        assert short.length != long_.length


def test_short_graphemes_are_combining_marks():
    for v in VOWELS:
        if v.features.length == "short":
            for g in v.graphemes:
                assert unicodedata.category(g) == "Mn"


def test_long_graphemes_are_arabic_letters():
    for v in VOWELS:
        if v.features.length == "long":
            for g in v.graphemes:
                assert unicodedata.name(g).startswith("ARABIC LETTER")


def test_no_diphthongs_in_the_vowel_inventory():
    for v in VOWELS:
        assert "j" not in v.ipa and "w" not in v.ipa


def test_no_phonetic_duration_field():
    assert not any("duration" in name for name in Vowel.model_fields)
    assert not any("duration" in name for name in VowelFeatures.model_fields)


def test_get_vowel_known():
    assert get_vowel("msa-v-a_long").features.length == "long"


def test_get_vowel_unknown():
    assert get_vowel("msa-v-zzz") is None
    assert len(list_vowels()) == len(VOWELS)


def test_sequences_reference_existing_sounds():
    for s in SEQUENCES:
        for sid in s.sound_ids:
            assert get_vowel(sid) or get_consonant(sid), sid


def test_sequences_are_vowel_plus_glide():
    for s in SEQUENCES:
        assert get_vowel(s.sound_ids[0]) is not None
        assert get_consonant(s.sound_ids[1]).features.manner == "approximant"
    assert {s.sequence_id for s in SEQUENCES} == {"msa-seq-aj", "msa-seq-aw"}


def test_sequences_are_not_vowel_phonemes():
    ids = {v.sound_id for v in VOWELS}
    assert all(s.sequence_id not in ids for s in SEQUENCES)


def test_vowel_ipa_rejects_arabic_script():
    with pytest.raises(ValidationError):
        Vowel(
            sound_id="msa-v-x", profile="msa", ipa="\u0627",
            features=VowelFeatures(
                quality="a", length="short", height="low", backness="central"
            ),
            provenance=_prov(),
        )


def test_vowel_id_must_use_v_kind():
    with pytest.raises(ValidationError):
        Vowel(
            sound_id="msa-c-x", profile="msa", ipa="a",
            features=VowelFeatures(
                quality="a", length="short", height="low", backness="central"
            ),
            provenance=_prov(),
        )


def test_sequence_needs_two_sounds():
    with pytest.raises(ValidationError):
        SoundSequence(
            sequence_id="msa-seq-x", profile="msa",
            sound_ids=["msa-v-a_short"], provenance=_prov(),
        )


def test_sequence_bad_id_is_rejected():
    with pytest.raises(ValidationError):
        SoundSequence(
            sequence_id="msa-x", profile="msa",
            sound_ids=["msa-v-a_short", "msa-c-y"], provenance=_prov(),
        )