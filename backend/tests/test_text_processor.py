import pytest
from pydantic import ValidationError

from app.schemas.text_processing import TextProcessRequest
from app.text_processing.normalization.policies import (
    PolicyNotAllowedError,
    UnknownPolicyError,
)
from app.text_processing.processor import ArabicTextProcessor

KAF, TA, BA = "\u0643", "\u062a", "\u0628"
FATHA, SHADDA = "\u064e", "\u0651"
KATABA = KAF + FATHA + TA + FATHA + BA + FATHA
ALTALIB = "\u0627\u0644\u0637\u0651\u064e\u0627\u0644\u0650\u0628\u064f"
ALDARS = "\u0627\u0644\u062f\u0651\u064e\u0631\u0652\u0633\u064e"
SENTENCE = f"{KATABA} {ALTALIB} {ALDARS}."
BISMILLAH = "\u0628\u0650\u0633\u0652\u0645\u0650 \u0627\u0644\u0644\u0651\u064e\u0647\u0650"


def test_default_processing_preserves_everything():
    result = ArabicTextProcessor().process(SENTENCE)
    assert result.original_text == SENTENCE
    assert result.normalized_text == SENTENCE
    assert result.profile == "msa"
    assert result.normalization_policy == "none"
    assert result.normalization.changed is False
    assert result.warnings == []
    assert len(result.characters) == len(SENTENCE)
    assert len(result.orthography) == len(SENTENCE)
    assert [t.text for t in result.tokens] == [KATABA, ALTALIB, ALDARS, "."]


def test_metadata_is_honest():
    result = ArabicTextProcessor().process(SENTENCE)
    assert result.metadata.morphological_analysis_performed is False
    assert result.metadata.normalization_applied is False
    assert result.metadata.character_count == len(SENTENCE)
    assert result.metadata.token_count == 4
    assert result.metadata.offsets_unit == "unicode_code_points"


def test_analysis_uses_original_text_not_normalized_text():
    result = ArabicTextProcessor("msa", "remove_diacritics").process(KATABA)
    assert result.normalized_text == KAF + TA + BA
    assert result.original_text == KATABA
    assert len(result.characters) == 6  # inspected from the original
    assert result.tokens[0].text == KATABA
    assert result.normalization.changed is True
    assert result.metadata.normalization_applied is True
    assert any("cannot be recovered" in w for w in result.warnings)


def test_quranic_profile_with_safe_policy():
    result = ArabicTextProcessor("quranic", "unicode_nfc").process(BISMILLAH)
    assert result.profile == "quranic"
    assert len(result.tokens) == 2
    assert "Quranic" in result.metadata.profile_note
    assert "not implemented" in result.metadata.profile_note


def test_quranic_profile_rejects_destructive_policy():
    with pytest.raises(PolicyNotAllowedError):
        ArabicTextProcessor("quranic", "remove_diacritics")


def test_unknown_policy_and_profile():
    with pytest.raises(UnknownPolicyError):
        ArabicTextProcessor("msa", "strip_all")
    with pytest.raises(ValueError):
        ArabicTextProcessor("klingon")


def test_quranic_sign_in_msa_profile_gives_warning():
    result = ArabicTextProcessor("msa").process(KAF + " \u06de")
    assert [t.token_type for t in result.tokens] == ["arabic_word", "quranic_sign"]
    assert any("Quranic" in w for w in result.warnings)
    assert result.orthography_summary["quranic_annotation_sign"] == 1


def test_quranic_sign_in_quranic_profile_has_no_msa_warning():
    result = ArabicTextProcessor("quranic").process(KAF + " \u06de")
    assert result.warnings == []


def test_validate_reuses_m1_rules():
    processor = ArabicTextProcessor()
    with pytest.raises(ValueError):
        processor.validate("")
    with pytest.raises(ValueError):
        processor.validate("hello")
    with pytest.raises(ValueError):
        processor.process("   ")
    assert processor.validate("  " + KAF) == "  " + KAF  # not stripped


def test_stage_methods_work_independently():
    processor = ArabicTextProcessor()
    assert [c.code_point for c in processor.inspect_characters(KAF + FATHA)] == [
        "U+0643", "U+064E",
    ]
    assert processor.classify_orthography(KAF)[0].category == "base_letter"
    assert processor.tokenize(KATABA)[0].end == 6
    assert processor.apply_normalization(KATABA).policy == "none"


def test_maximum_length_and_over_limit():
    ArabicTextProcessor().process(KAF * 1000)
    with pytest.raises(ValueError):
        ArabicTextProcessor().process(KAF * 1001)


def test_result_is_json_serializable_with_plain_strings():
    data = ArabicTextProcessor().process(KATABA).model_dump(mode="json")
    assert data["characters"][0]["character_type"] == "arabic_letter"
    assert data["tokens"][0]["token_type"] == "arabic_word"
    assert data["normalization"]["policy"] == "none"


def test_processing_is_deterministic():
    processor = ArabicTextProcessor()
    assert processor.process(SENTENCE) == processor.process(SENTENCE)


def test_request_schema_defaults_and_preservation():
    request = TextProcessRequest(text="  " + KATABA)
    assert request.text == "  " + KATABA
    assert request.profile == "msa"
    assert request.normalization_policy == "none"


def test_request_schema_rejections():
    with pytest.raises(ValidationError):
        TextProcessRequest(text=KATABA, profile="klingon")
    with pytest.raises(ValidationError):
        TextProcessRequest(text=KATABA, normalization_policy="strip_all")
    with pytest.raises(ValidationError):
        TextProcessRequest(
            text=KATABA, profile="quranic", normalization_policy="remove_diacritics"
        )
    with pytest.raises(ValidationError):
        TextProcessRequest(text="")
    with pytest.raises(ValidationError):
        TextProcessRequest(text="hello")
    with pytest.raises(ValidationError):
        TextProcessRequest(text=KATABA, extra_field=1)


def test_request_schema_accepts_quranic_with_nfc():
    request = TextProcessRequest(
        text=BISMILLAH, profile="quranic", normalization_policy="unicode_nfc"
    )
    assert request.profile == "quranic"