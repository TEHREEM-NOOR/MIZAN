import unicodedata

import pytest

from app.text_processing.character_classifier import (
    CharacterType,
    classify_character,
)
from app.text_processing.unicode_inspector import inspect_text

KAF, TA, BA = "\u0643", "\u062a", "\u0628"
FATHA, KASRA, SHADDA, SUKUN = "\u064e", "\u0650", "\u0651", "\u0652"
FATHATAN = "\u064b"
KATABA = KAF + FATHA + TA + FATHA + BA + FATHA


def types(text):
    return [c.character_type for c in inspect_text(text)]


def test_vocalized_word_kataba():
    result = inspect_text(KATABA)
    assert [c.code_point for c in result] == [
        "U+0643", "U+064E", "U+062A", "U+064E", "U+0628", "U+064E",
    ]
    assert types(KATABA) == [
        CharacterType.ARABIC_LETTER, CharacterType.ARABIC_DIACRITIC,
    ] * 3
    assert [c.position for c in result] == [0, 1, 2, 3, 4, 5]
    assert result[1].diacritic_name == "fatha"
    assert result[1].is_combining_mark is True
    assert result[0].is_combining_mark is False
    assert result[0].unicode_name == "ARABIC LETTER KAF"


def test_unvocalized_word():
    assert types(KAF + TA + BA) == [CharacterType.ARABIC_LETTER] * 3


def test_input_is_preserved_exactly():
    text = "\u0623\u064e\u0643\u064e\u0644\u064e " + "Arabic" + "\u060c" + SHADDA + FATHA
    assert "".join(c.character for c in inspect_text(text)) == text


def test_shadda_with_vowel_two_orders_are_different_sequences():
    a = KAF + SHADDA + FATHA
    b = KAF + FATHA + SHADDA
    assert a != b  # genuinely different code point sequences
    assert [c.character for c in inspect_text(a)] == [KAF, SHADDA, FATHA]
    assert [c.character for c in inspect_text(b)] == [KAF, FATHA, SHADDA]
    # The inspector does not reorder them. Unicode NFC would (see M2.4).
    assert unicodedata.normalize("NFC", a) == unicodedata.normalize("NFC", b)


def test_combining_classes():
    result = inspect_text(KAF + FATHA + SHADDA + SUKUN)
    assert result[0].combining_class == 0
    assert result[1].combining_class == 30  # fatha
    assert result[2].combining_class == 33  # shadda
    assert result[3].combining_class == 34  # sukun


def test_tanwin_and_sukun():
    result = inspect_text(KAF + FATHATAN + SUKUN)
    assert result[1].diacritic_name == "fathatan"
    assert result[2].diacritic_name == "sukun"


def test_superscript_alef_is_combining_mark_not_letter():
    result = inspect_text("\u0670")
    assert result[0].character_type is CharacterType.COMBINING_MARK
    assert result[0].is_arabic_letter is False


def test_mixed_arabic_and_latin():
    result = inspect_text("Ab " + KAF)
    assert [c.character_type for c in result] == [
        CharacterType.OTHER, CharacterType.OTHER,
        CharacterType.WHITESPACE, CharacterType.ARABIC_LETTER,
    ]
    assert result[0].is_arabic_script is False
    assert result[3].is_arabic_script is True


def test_arabic_punctuation():
    for ch in ("\u060c", "\u061b", "\u061f"):
        assert classify_character(ch) is CharacterType.PUNCTUATION


def test_arabic_indic_digit():
    assert classify_character("\u0661") is CharacterType.DIGIT


def test_special_unicode_characters():
    assert classify_character("\u200d") is CharacterType.FORMATTING  # ZWJ
    assert classify_character("\u200f") is CharacterType.FORMATTING  # RLM
    assert classify_character("\u0640") is CharacterType.OTHER  # tatweel, M2.2
    assert classify_character("\u06de") is CharacterType.SYMBOL  # rub el hizb
    assert classify_character("\u0000") is CharacterType.CONTROL


def test_hamza_forms_are_letters():
    for ch in ("\u0623", "\u0625", "\u0622", "\u0621", "\u0624", "\u0626"):
        assert classify_character(ch) is CharacterType.ARABIC_LETTER


def test_empty_input():
    assert inspect_text("") == []


def test_maximum_length_input():
    result = inspect_text(KAF * 1000)
    assert len(result) == 1000
    assert result[-1].position == 999


def test_classify_rejects_more_than_one_character():
    with pytest.raises(ValueError):
        classify_character(KAF + FATHA)
    with pytest.raises(ValueError):
        classify_character("")