import pytest
from pydantic import ValidationError

from app.schemas.syllable import Syllable, SyllabifiedWord, derive_pattern
from app.syllable.representation import (
    PATTERNS,
    build_syllable,
    build_word,
    syllable_ipa,
    word_ipa,
    word_warnings,
)

M, K, T, B, R, Y, W = ("msa-c-m", "msa-c-k", "msa-c-t", "msa-c-b",
                       "msa-c-r", "msa-c-y", "msa-c-w")
A, I, U = "msa-v-a_short", "msa-v-i_short", "msa-v-u_short"
AA, II, UU = "msa-v-a_long", "msa-v-i_long", "msa-v-u_long"


# ---------- pattern derivation ----------

@pytest.mark.parametrize("long_v,coda,expected", [
    (False, 0, "CV"), (True, 0, "CVV"), (False, 1, "CVC"),
    (True, 1, "CVVC"), (False, 2, "CVCC"), (True, 2, None), (False, 3, None),
])
def test_derive_pattern(long_v, coda, expected):
    assert derive_pattern(long_v, coda) == expected


# ---------- single syllables ----------

@pytest.mark.parametrize("onset,nuc,coda,pattern", [
    (M, A, [], "CV"), (M, AA, [], "CVV"), (R, A, [T], "CVC"),
    (R, II, [M], "CVVC"), (R, A, [B, T], "CVCC"),
])
def test_build_valid_patterns(onset, nuc, coda, pattern):
    s = build_syllable(onset, nuc, coda)
    assert s.pattern == pattern
    assert s.sound_ids == [onset, nuc, *coda]
    assert s.profile == "msa"


def test_glide_in_coda_is_a_consonant():
    s = build_syllable(B, A, [Y])  # bay-
    assert s.pattern == "CVC" and s.coda == [Y]


def test_glide_as_onset():
    assert build_syllable(W, A).pattern == "CV"


def test_serialization_round_trip():
    s = build_syllable(R, A, [B, T])
    again = Syllable.model_validate_json(s.model_dump_json())
    assert again == s


# ---------- invalid syllables ----------

def test_long_vowel_with_two_coda_rejected():
    with pytest.raises(ValueError):
        build_syllable(R, AA, [B, T])


def test_pattern_mismatch_rejected():
    with pytest.raises(ValidationError):
        Syllable(index=0, position="only", onset=[M], nucleus=[A], coda=[],
                 pattern="CVV")


def test_vowel_in_onset_rejected():
    with pytest.raises(ValidationError):
        Syllable(index=0, position="only", onset=[A], nucleus=[A], coda=[],
                 pattern="CV")


def test_consonant_as_nucleus_rejected():
    with pytest.raises(ValidationError):
        Syllable(index=0, position="only", onset=[M], nucleus=[T], coda=[],
                 pattern="CV")


def test_vowel_in_coda_rejected():
    with pytest.raises(ValidationError):
        Syllable(index=0, position="only", onset=[M], nucleus=[A], coda=[U],
                 pattern="CVC")


def test_unknown_sound_rejected():
    with pytest.raises(ValidationError):
        Syllable(index=0, position="only", onset=["msa-c-zzz"], nucleus=[A],
                 coda=[], pattern="CV")


def test_empty_onset_rejected():
    with pytest.raises(ValidationError):
        Syllable(index=0, position="only", onset=[], nucleus=[A], coda=[],
                 pattern="CV")


def test_two_onset_consonants_rejected():
    with pytest.raises(ValidationError):
        Syllable(index=0, position="only", onset=[K, T], nucleus=[A], coda=[],
                 pattern="CV")


def test_three_coda_consonants_rejected():
    with pytest.raises(ValidationError):
        Syllable(index=0, position="only", onset=[M], nucleus=[A],
                 coda=[K, T, B], pattern="CVCC")


def test_arabic_script_rejected_as_sound_id():
    with pytest.raises(ValidationError):
        Syllable(index=0, position="only", onset=["\u0645"], nucleus=[A],
                 coda=[], pattern="CV")


def test_unknown_field_rejected():
    with pytest.raises(ValidationError):
        Syllable(index=0, position="only", onset=[M], nucleus=[A], coda=[],
                 pattern="CV", weight="light")


def test_other_profile_rejected():
    with pytest.raises(ValidationError):
        Syllable(index=0, position="only", onset=[M], nucleus=[A], coda=[],
                 pattern="CV", profile="quranic")


# ---------- words ----------

def test_word_maktab_mak_tab():
    w = build_word([(M, A, [K]), (T, A, [B])])
    assert [s.pattern for s in w.syllables] == ["CVC", "CVC"]
    assert [s.position for s in w.syllables] == ["initial", "final"]
    assert w.sound_ids == [M, A, K, T, A, B]
    assert word_ipa(w) == "mak.tab"


def test_three_syllable_positions():
    w = build_word([(M, A, []), (K, A, []), (T, A, [B])])
    assert [s.position for s in w.syllables] == ["initial", "medial", "final"]


def test_single_syllable_position_only():
    assert build_word([(M, A, [])]).syllables[0].position == "only"


def test_pause_form_allows_superheavy():
    w = build_word([(R, A, []), (R, II, [M])], form="pause")
    assert w.syllables[-1].pattern == "CVVC"


def test_full_form_rejects_superheavy():
    with pytest.raises(ValidationError):
        build_word([(R, A, []), (R, II, [M])], form="full")


def test_word_rejects_bad_index_and_position():
    s0 = build_syllable(M, A, [], 0, "initial")
    s1 = build_syllable(K, A, [], 5, "final")
    with pytest.raises(ValidationError):
        SyllabifiedWord(form="full", syllables=[s0, s1])
    s1b = build_syllable(K, A, [], 1, "medial")
    with pytest.raises(ValidationError):
        SyllabifiedWord(form="full", syllables=[s0, s1b])


def test_empty_word_rejected():
    with pytest.raises(ValidationError):
        SyllabifiedWord(form="full", syllables=[])


def test_non_final_superheavy_warns():
    w = build_word([(R, II, [M]), (K, A, [])], form="pause")
    assert len(word_warnings(w)) == 1


def test_final_superheavy_no_warning():
    w = build_word([(R, A, []), (R, II, [M])], form="pause")
    assert word_warnings(w) == []


def test_word_round_trip():
    w = build_word([(M, A, [K]), (T, A, [B])])
    assert SyllabifiedWord.model_validate_json(w.model_dump_json()) == w


# ---------- registry ----------

def test_pattern_registry():
    assert set(PATTERNS) == {"CV", "CVV", "CVC", "CVVC", "CVCC"}
    for p in PATTERNS.values():
        assert p.provenance.evidence_status == "source_supported"
        assert p.provenance.verification == "unverified"
        assert p.provenance.sources[0].author == "Karin C. Ryding"
    assert PATTERNS["CV"].forms == ["full", "pause"]
    assert PATTERNS["CVVC"].forms == ["pause"]
    assert PATTERNS["CVCC"].forms == ["pause"]


def test_syllable_ipa_uses_m3_ipa():
    assert syllable_ipa(build_syllable(M, AA)) == "ma\u02d0"
