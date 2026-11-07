import unicodedata

from app.text_processing.arabic_characters import (
    ARABIC_PUNCTUATION,
    DIACRITIC_FORMS,
    LETTER_FORMS,
    OTHER_ARABIC_MARKS,
    QURANIC_CHARACTERS,
)
from app.text_processing.orthography import (
    OrthographicCategory as C,
    OrthographicFamily,
    classify_orthography,
    classify_orthography_text,
    summarize_categories,
)

RAHMAN = "\u0627\u0644\u0631\u064e\u0651\u062d\u0652\u0645\u064e\u0670\u0646\u0650"


def cats(text):
    return [i.category for i in classify_orthography_text(text)]


def test_alif_and_hamza_forms_are_distinguished():
    assert classify_orthography("\u0627") is C.ALIF
    assert classify_orthography("\u0623") is C.ALIF_WITH_HAMZA_ABOVE
    assert classify_orthography("\u0625") is C.ALIF_WITH_HAMZA_BELOW
    assert classify_orthography("\u0622") is C.ALIF_WITH_MADDA
    assert classify_orthography("\u0671") is C.ALIF_WASLA
    assert classify_orthography("\u0621") is C.HAMZA
    assert classify_orthography("\u0624") is C.WAW_WITH_HAMZA
    assert classify_orthography("\u0626") is C.YA_WITH_HAMZA


def test_alif_maksura_and_ta_marbuta():
    assert classify_orthography("\u0649") is C.ALIF_MAKSURA
    assert classify_orthography("\u0629") is C.TA_MARBUTA


def test_ordinary_letters_are_base_letters():
    for ch in ("\u0628", "\u062a", "\u062b", "\u062c"):
        assert classify_orthography(ch) is C.BASE_LETTER


def test_tatweel():
    assert classify_orthography("\u0640") is C.TATWEEL
    info = classify_orthography_text("\u0640")[0]
    assert info.family is OrthographicFamily.ELONGATION
    assert info.is_letter is False


def test_core_diacritics():
    assert classify_orthography("\u064e") is C.SHORT_VOWEL
    assert classify_orthography("\u064f") is C.SHORT_VOWEL
    assert classify_orthography("\u0650") is C.SHORT_VOWEL
    assert classify_orthography("\u0652") is C.SUKUN
    assert classify_orthography("\u0651") is C.SHADDA
    for ch in ("\u064b", "\u064c", "\u064d"):
        assert classify_orthography(ch) is C.TANWIN


def test_arabic_punctuation_vs_other_punctuation():
    for ch in ("\u060c", "\u061b", "\u061f"):
        assert classify_orthography(ch) is C.ARABIC_PUNCTUATION
    assert classify_orthography(".") is C.OTHER_PUNCTUATION
    assert classify_orthography(",") is C.OTHER_PUNCTUATION


def test_digits():
    assert classify_orthography("\u0661") is C.ARABIC_INDIC_DIGIT
    assert classify_orthography("\u06f1") is C.EXTENDED_ARABIC_INDIC_DIGIT
    assert classify_orthography("1") is C.OTHER_DIGIT


def test_quranic_marks_are_not_ordinary_diacritics():
    for ch in ("\u06dd", "\u06de", "\u06d6", "\u06da", "\u06e1", "\u06e5"):
        info = classify_orthography_text(ch)[0]
        assert info.is_quranic_specific is True
        assert info.is_ordinary_diacritic is False
        assert info.family is OrthographicFamily.QURANIC


def test_quranic_subcategories():
    assert classify_orthography("\u06de") is C.QURANIC_ANNOTATION_SIGN
    assert classify_orthography("\u06dd") is C.QURANIC_ANNOTATION_SIGN
    assert classify_orthography("\u06d6") is C.QURANIC_PAUSE_SIGN
    assert classify_orthography("\u06e1") is C.QURANIC_RECITATION_MARK
    assert classify_orthography("\u06e5") is C.QURANIC_SMALL_LETTER_SIGN


def test_rub_el_hizb_symbol():
    assert classify_orthography("\u06de") is C.QURANIC_ANNOTATION_SIGN


def test_superscript_alef_is_a_mark_not_a_letter():
    info = classify_orthography_text("\u0670")[0]
    assert info.category is C.OTHER_ARABIC_MARK
    assert info.is_letter is False
    assert info.is_quranic_specific is False


def test_unlisted_arabic_mark_is_not_guessed():
    assert classify_orthography("\u0615") is C.OTHER_COMBINING_MARK


def test_rahman_example():
    result = cats(RAHMAN)
    assert result[0] is C.ALIF
    assert C.SHADDA in result
    assert C.SUKUN in result
    assert C.OTHER_ARABIC_MARK in result
    assert len(result) == len(RAHMAN)


def test_akala_hamza_and_diacritics():
    text = "\u0623\u064e\u0643\u064e\u0644\u064e"
    assert cats(text) == [
        C.ALIF_WITH_HAMZA_ABOVE, C.SHORT_VOWEL,
        C.BASE_LETTER, C.SHORT_VOWEL,
        C.BASE_LETTER, C.SHORT_VOWEL,
    ]


def test_mixed_arabic_and_latin():
    result = cats("Arabic \u0643")
    assert result[0] is C.NON_ARABIC
    assert result[-1] is C.BASE_LETTER
    assert C.WHITESPACE in result


def test_comma_in_arabic_sentence():
    text = "\u0643\u0650\u062a\u064e\u0627\u0628\u060c \u0642\u064e\u0644\u064e\u0645\u064c."
    result = cats(text)
    assert C.ARABIC_PUNCTUATION in result
    assert C.OTHER_PUNCTUATION in result
    assert C.TANWIN in result


def test_formatting_and_control():
    assert classify_orthography("\u200d") is C.FORMATTING
    assert classify_orthography("\u0000") is C.OTHER


def test_classification_does_not_change_input():
    text = RAHMAN + "\u06de"
    infos = classify_orthography_text(text)
    assert "".join(i.character for i in infos) == text
    assert [i.position for i in infos] == list(range(len(text)))


def test_summary_counts():
    summary = summarize_categories("\u0643\u064e\u062a\u064e\u0628\u064e")
    assert summary == {"base_letter": 3, "short_vowel": 3}


def test_empty_input():
    assert classify_orthography_text("") == []
    assert summarize_categories("") == {}


def test_table_integrity():
    tables = [
        LETTER_FORMS, DIACRITIC_FORMS, OTHER_ARABIC_MARKS,
        ARABIC_PUNCTUATION, QURANIC_CHARACTERS,
    ]
    seen = set()
    for table in tables:
        for ch in table:
            assert len(ch) == 1
            assert unicodedata.name(ch, "") != ""  # a real, named character
            assert ch not in seen  # no character in two tables
            seen.add(ch)
    assert "\u0640" not in seen  # tatweel is handled separately