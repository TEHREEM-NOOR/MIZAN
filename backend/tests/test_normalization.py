import pytest

from app.text_processing.normalization.normalizer import normalize
from app.text_processing.normalization.policies import (
    DEFAULT_POLICY,
    POLICY_INFO,
    NormalizationPolicy as P,
    PolicyNotAllowedError,
    UnknownPolicyError,
    allowed_policies,
)

KAF, TA, BA = "\u0643", "\u062a", "\u0628"
FATHA, SHADDA = "\u064e", "\u0651"
KATABA = KAF + FATHA + TA + FATHA + BA + FATHA
RAHMAN = "\u0627\u0644\u0631\u064e\u0651\u062d\u0652\u0645\u064e\u0670\u0646\u0650"
DESTRUCTIVE = [P.REMOVE_DIACRITICS, P.REMOVE_TATWEEL, P.NORMALIZE_ALIF, P.NORMALIZE_HAMZA]


def test_default_policy_is_none():
    assert DEFAULT_POLICY is P.NONE
    result = normalize(KATABA)
    assert result.policy is P.NONE


@pytest.mark.parametrize("profile", ["msa", "quranic"])
def test_none_preserves_exactly(profile):
    text = RAHMAN + " \u06dd " + KAF + "\u0640"
    result = normalize(text, "none", profile)
    assert result.normalized_text == text
    assert result.changed is False
    assert result.warnings == ()


def test_nfc_reorders_shadda_and_fatha():
    a = KAF + SHADDA + FATHA
    b = KAF + FATHA + SHADDA
    assert a != b
    ra, rb = normalize(a, "unicode_nfc"), normalize(b, "unicode_nfc")
    assert ra.normalized_text == rb.normalized_text == b
    assert ra.changed is True and rb.changed is False
    assert ra.original_text == a  # original kept


def test_nfc_composes_alif_with_madda_mark():
    assert normalize("\u0627\u0653", "unicode_nfc").normalized_text == "\u0622"


def test_nfd_decomposes_hamza_forms():
    result = normalize("\u0623\u0624", "unicode_nfd")
    assert result.normalized_text == "\u0627\u0654\u0648\u0654"
    assert result.changed is True


def test_unicode_normalization_is_not_diacritic_removal():
    result = normalize(KATABA, "unicode_nfc")
    assert result.normalized_text == KATABA
    assert result.changed is False


def test_remove_diacritics_core_marks():
    result = normalize(KATABA, "remove_diacritics")
    assert result.normalized_text == KAF + TA + BA
    assert result.changed is True
    assert any("cannot be recovered" in w for w in result.warnings)
    tanwin = normalize(KAF + "\u064b\u064c\u064d\u0652" + SHADDA, "remove_diacritics")
    assert tanwin.normalized_text == KAF


def test_remove_diacritics_keeps_other_marks_and_warns():
    result = normalize(RAHMAN, "remove_diacritics")
    assert "\u0670" in result.normalized_text
    assert FATHA not in result.normalized_text
    assert any("other combining mark" in w for w in result.warnings)


def test_remove_diacritics_on_unvocalized_text_is_unchanged():
    result = normalize(KAF + TA + BA, "remove_diacritics")
    assert result.changed is False
    assert result.warnings == ()


def test_remove_tatweel():
    result = normalize(KAF + "\u0640\u0640" + TA, "remove_tatweel")
    assert result.normalized_text == KAF + TA
    assert result.length_before == 4 and result.length_after == 2


def test_normalize_alif_only_touches_alif_forms():
    text = "\u0623\u0625\u0622\u0671\u0627\u0624\u0626\u0649\u0629"
    result = normalize(text, "normalize_alif")
    assert result.normalized_text == "\u0627" * 5 + "\u0624\u0626\u0649\u0629"


def test_normalize_hamza_only_touches_waw_and_ya_hamza():
    text = "\u0623\u0625\u0622\u0671\u0627\u0624\u0626\u0649\u0629"
    result = normalize(text, "normalize_hamza")
    assert result.normalized_text == "\u0623\u0625\u0622\u0671\u0627\u0621\u0621\u0649\u0629"


def test_alif_and_hamza_policies_are_separate():
    text = "\u0623\u0624"
    assert normalize(text, "normalize_alif").normalized_text == "\u0627\u0624"
    assert normalize(text, "normalize_hamza").normalized_text == "\u0623\u0621"


def test_decomposed_hamza_marks_trigger_warning():
    result = normalize("\u0627\u0654", "normalize_alif")
    assert result.changed is False
    assert any("unicode_nfc" in w for w in result.warnings)


@pytest.mark.parametrize("policy", DESTRUCTIVE)
def test_quranic_rejects_destructive_policies(policy):
    with pytest.raises(PolicyNotAllowedError):
        normalize(RAHMAN, policy, "quranic")


def test_quranic_unicode_normalization_warns_only_when_changed():
    changed = normalize(KAF + SHADDA + FATHA, "unicode_nfc", "quranic")
    assert changed.changed is True and changed.warnings
    same = normalize(KATABA, "unicode_nfc", "quranic")
    assert same.changed is False and same.warnings == ()


def test_unknown_policy():
    with pytest.raises(UnknownPolicyError):
        normalize(KATABA, "strip_everything")


def test_unknown_profile():
    with pytest.raises(ValueError):
        normalize(KATABA, "none", "klingon")


def test_allowed_policies_per_profile():
    assert len(allowed_policies("msa")) == 7
    assert allowed_policies("quranic") == [P.NONE, P.UNICODE_NFC, P.UNICODE_NFD]


def test_every_policy_is_documented():
    assert set(POLICY_INFO) == set(P)
    for info in POLICY_INFO.values():
        assert info.description and info.changes and info.limitations
        assert info.suitable_for_quranic == (info.kind in ("identity", "unicode"))


def test_empty_text():
    result = normalize("", "remove_diacritics")
    assert result.normalized_text == "" and result.changed is False


def test_result_records_metadata():
    result = normalize(KATABA, "remove_diacritics", "msa")
    assert result.profile == "msa"
    assert result.policy is P.REMOVE_DIACRITICS
    assert result.original_text == KATABA
    assert result.length_before == 6 and result.length_after == 3