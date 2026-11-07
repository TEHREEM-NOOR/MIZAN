"""Arabic orthographic classification (M2.2).

Builds on the Unicode layer (character_classifier) and the explicit tables
in arabic_characters. It describes how a character is used in the Arabic
writing system. It does NOT interpret morphology: an alif is labelled as an
alif, not as a definite article, and hamza forms are never merged.

The input is never modified.
"""

from collections import Counter
from dataclasses import dataclass
from enum import Enum

from app.text_processing.arabic_characters import (
    ARABIC_INDIC_DIGITS,
    ARABIC_PUNCTUATION,
    DIACRITIC_FORMS,
    EXTENDED_ARABIC_INDIC_DIGITS,
    LETTER_FORMS,
    ORDINARY_DIACRITIC_CATEGORIES,
    OTHER_ARABIC_MARKS,
    QURANIC_CATEGORIES,
    QURANIC_CHARACTERS,
    TATWEEL,
    OrthographicCategory ,
)
from app.text_processing.character_classifier import (
    CharacterType,
    classify_character,
)


class OrthographicFamily(str, Enum):
    LETTER = "letter"
    ELONGATION = "elongation"
    DIACRITIC = "diacritic"
    OTHER_MARK = "other_mark"
    PUNCTUATION = "punctuation"
    DIGIT = "digit"
    QURANIC = "quranic"
    WHITESPACE = "whitespace"
    FORMATTING = "formatting"
    NON_ARABIC = "non_arabic"
    OTHER = "other"


_FAMILY: dict[OrthographicCategory, OrthographicFamily] = {
   OrthographicCategory.BASE_LETTER: OrthographicFamily.LETTER,
   OrthographicCategory.ALIF: OrthographicFamily.LETTER,
   OrthographicCategory.ALIF_WITH_HAMZA_ABOVE: OrthographicFamily.LETTER,
   OrthographicCategory.ALIF_WITH_HAMZA_BELOW: OrthographicFamily.LETTER,
   OrthographicCategory.ALIF_WITH_MADDA: OrthographicFamily.LETTER,
   OrthographicCategory.ALIF_WASLA: OrthographicFamily.LETTER,
   OrthographicCategory.HAMZA: OrthographicFamily.LETTER,
   OrthographicCategory.WAW_WITH_HAMZA: OrthographicFamily.LETTER,
   OrthographicCategory.YA_WITH_HAMZA: OrthographicFamily.LETTER,
   OrthographicCategory.ALIF_MAKSURA: OrthographicFamily.LETTER,
   OrthographicCategory.TA_MARBUTA: OrthographicFamily.LETTER,
   OrthographicCategory.TATWEEL: OrthographicFamily.ELONGATION,
   OrthographicCategory.SHORT_VOWEL: OrthographicFamily.DIACRITIC,
   OrthographicCategory.SUKUN: OrthographicFamily.DIACRITIC,
   OrthographicCategory.SHADDA: OrthographicFamily.DIACRITIC,
   OrthographicCategory.TANWIN: OrthographicFamily.DIACRITIC,
   OrthographicCategory.OTHER_ARABIC_MARK: OrthographicFamily.OTHER_MARK,
   OrthographicCategory.OTHER_COMBINING_MARK: OrthographicFamily.OTHER_MARK,
   OrthographicCategory.ARABIC_PUNCTUATION: OrthographicFamily.PUNCTUATION,
   OrthographicCategory.OTHER_PUNCTUATION: OrthographicFamily.PUNCTUATION,
   OrthographicCategory.ARABIC_INDIC_DIGIT: OrthographicFamily.DIGIT,
   OrthographicCategory.EXTENDED_ARABIC_INDIC_DIGIT: OrthographicFamily.DIGIT,
   OrthographicCategory.OTHER_DIGIT: OrthographicFamily.DIGIT,
   OrthographicCategory.QURANIC_ANNOTATION_SIGN: OrthographicFamily.QURANIC,
   OrthographicCategory.QURANIC_PAUSE_SIGN: OrthographicFamily.QURANIC,
   OrthographicCategory.QURANIC_RECITATION_MARK: OrthographicFamily.QURANIC,
   OrthographicCategory.QURANIC_SMALL_LETTER_SIGN: OrthographicFamily.QURANIC,
   OrthographicCategory.WHITESPACE: OrthographicFamily.WHITESPACE,
   OrthographicCategory.FORMATTING: OrthographicFamily.FORMATTING,
   OrthographicCategory.NON_ARABIC: OrthographicFamily.NON_ARABIC,
   OrthographicCategory.OTHER: OrthographicFamily.OTHER,
}

CLASSIFICATION_SOURCE = (
    "Unicode Arabic blockOrthographicCategoryhart; explicit MIZAN tables "
    "(Quranic grouping is a documented MIZAN decision)"
)


@dataclass(frozen=True)
class OrthographicInfo:
    position: int
    character: str
    category: OrthographicCategory
    family: OrthographicFamily
    is_letter: bool
    is_ordinary_diacritic: bool
    is_quranic_specific: bool
    is_arabic_punctuation: bool


def classify_orthography(ch: str) ->OrthographicCategory:
    """Return the orthographic category of one character."""
    if len(ch) != 1:
        raise ValueError("Expected exactly one character.")

    if ch.isspace():
        return OrthographicCategory.WHITESPACE
    if ch in QURANIC_CHARACTERS:
        return QURANIC_CHARACTERS[ch]
    if ch in LETTER_FORMS:
        return LETTER_FORMS[ch]
    if ch in DIACRITIC_FORMS:
        return DIACRITIC_FORMS[ch]
    if ch in OTHER_ARABIC_MARKS:
        return OrthographicCategory.OTHER_ARABIC_MARK
    if ch == TATWEEL:
        return OrthographicCategory.TATWEEL
    if ch in ARABIC_PUNCTUATION:
        return OrthographicCategory.ARABIC_PUNCTUATION
    if ch in ARABIC_INDIC_DIGITS:
        return OrthographicCategory.ARABIC_INDIC_DIGIT
    if ch in EXTENDED_ARABIC_INDIC_DIGITS:
        return OrthographicCategory.EXTENDED_ARABIC_INDIC_DIGIT

    # Fall back on the Unicode-level classification (M2.1).
    base = classify_character(ch)
    if base is CharacterType.ARABIC_LETTER:
        return OrthographicCategory.BASE_LETTER
    if base is CharacterType.COMBINING_MARK:
        return OrthographicCategory.OTHER_COMBINING_MARK
    if base is CharacterType.FORMATTING:
        return OrthographicCategory.FORMATTING
    if base is CharacterType.PUNCTUATION:
        return OrthographicCategory.OTHER_PUNCTUATION
    if base is CharacterType.DIGIT:
        return OrthographicCategory.OTHER_DIGIT
    if ch.isalpha():
        return OrthographicCategory.NON_ARABIC
    return OrthographicCategory.OTHER


def orthography_of(ch: str, position: int) -> OrthographicInfo:
    category = classify_orthography(ch)
    family = _FAMILY[category]
    return OrthographicInfo(
        position=position,
        character=ch,
        category=category,
        family=family,
        is_letter=family is OrthographicFamily.LETTER,
        is_ordinary_diacritic=category in ORDINARY_DIACRITIC_CATEGORIES,
        is_quranic_specific=category in QURANIC_CATEGORIES,
        is_arabic_punctuation=category is OrthographicCategory  .ARABIC_PUNCTUATION,
    )


def classify_orthography_text(text: str) -> list[OrthographicInfo]:
    """Classify every code point of `text`, in order."""
    return [orthography_of(ch, i) for i, ch in enumerate(text)]


def summarize_categories(text: str) -> dict[str, int]:
    """Count characters per orthographic category (for the lab display)."""
    counts = Counter(classify_orthography(ch).value for ch in text)
    return dict(counts)