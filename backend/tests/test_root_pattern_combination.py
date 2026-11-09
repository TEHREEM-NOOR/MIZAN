"""M5-T2 tests: engine behaviour only. They establish no linguistic truth."""

import pytest

from app.root_pattern.combination import (
    DAMMA, EPENTHETIC_PREFIX, FATHA, KASRA, SHADDA, combine,
)
from app.schemas.root_pattern import Root

K, T, B = "\u0643", "\u062a", "\u0628"
D, H, R, J = "\u062f", "\u0647", "\u0631", "\u062c"
ALIF = "\u0627"
KTB = Root(radicals=[K, T, B])
DHRJ = Root(radicals=[D, H, R, J])


def go(root, mid, stem, **kw):
    kw.setdefault("acknowledge_unverified", True)
    return combine(root, mid, stem, **kw)


def code(result):
    return [i.code for i in result.issues if i.severity == "error"][0]


def test_measure_i_perfective_active_uses_lexical_vowel():
    r = go(KTB, "I", "perfective_active", lexical_vowel="a")
    assert r.success and r.stem.surface == K + FATHA + T + FATHA + B
    assert r.stem.surface == r.stem.underlying and not r.stem.operations


def test_measure_ii_geminates_middle_radical():
    r = go(KTB, "II", "perfective_active")
    assert r.stem.surface == K + FATHA + T + SHADDA + FATHA + B


def test_measure_iii_long_vowel():
    r = go(KTB, "III", "perfective_active")
    assert r.stem.surface == K + FATHA + ALIF + T + FATHA + B


def test_quadriliteral_qi():
    r = go(DHRJ, "QI", "perfective_active")
    assert r.stem.surface == D + FATHA + H + R + FATHA + J


def test_imperative_epenthesis_recorded_separately():
    r = go(KTB, "I", "imperative", lexical_vowel="i")
    assert r.success
    assert r.stem.underlying == K + T + KASRA + B
    assert r.stem.surface == EPENTHETIC_PREFIX + r.stem.underlying
    assert r.stem.operations[0].rule_id == "OP-EPEN-01"
    assert any(i.code == "EPENTHESIS_VOWEL_ASSUMED" for i in r.issues)


def test_imperative_lexical_u_is_not_guessed():
    r = go(KTB, "I", "imperative", lexical_vowel="u")
    assert not r.success and code(r) == "EPENTHESIS_VOWEL_UNRESOLVED"


def test_lexical_vowel_required_for_measure_i():
    assert code(go(KTB, "I", "perfective_active")) == "LEXICAL_VOWEL_REQUIRED"


def test_every_success_carries_unverified_warning():
    r = go(KTB, "II", "perfective_active")
    assert any(i.code == "UNVERIFIED_OUTPUT" for i in r.issues) and r.all_rules_unverified


def test_requires_acknowledgement():
    r = combine(KTB, "II", "perfective_active")
    assert code(r) == "UNVERIFIED_NOT_ACKNOWLEDGED"


def test_ignored_lexical_vowel_warns():
    r = go(KTB, "II", "perfective_active", lexical_vowel="a")
    assert r.success and any(i.code == "LEXICAL_VOWEL_IGNORED" for i in r.issues)


@pytest.mark.parametrize("measure,stem,expected", [
    ("XVI", "perfective_active", "UNKNOWN_MEASURE"),
    ("XI", "perfective_active", "NOT_ESTABLISHED_FOR_MSA"),
    ("QIII", "perfective_active", "CATALOGUE_ONLY"),
    ("QI", "perfective_active", "ARITY_MISMATCH"),
    ("IV", "imperfective_active", "TEMPLATE_NOT_ENCODED"),
])
def test_rejections(measure, stem, expected):
    assert code(go(KTB, measure, stem)) == expected


@pytest.mark.parametrize("radicals", [
    ["\u0642", "\u0648", "\u0644"],   # hollow
    ["\u0648", "\u0639", "\u062f"],   # assimilated
    ["\u0645", "\u062f", "\u062f"],   # geminate
    ["\u0633", "\u0623", "\u0644"],   # hamzated
])
def test_unsupported_root_classes_rejected(radicals):
    r = go(Root(radicals=radicals), "II", "perfective_active")
    assert not r.success and code(r) == "ROOT_CLASS_UNSUPPORTED"


def test_non_radical_letter_rejected():
    r = go(Root(radicals=["\u0642", ALIF, "\u0644"]), "II", "perfective_active")
    assert code(r) == "NON_RADICAL_LETTER"


def test_unused_name_check():
    assert DAMMA  # imported for symmetry with the engine's vowel table