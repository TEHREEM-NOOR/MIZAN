"""Coarse, Unicode-based classification of a single character.

This is the M2.1 layer. It answers "what kind of character is this?" using
Unicode categories and one explicit list of Arabic diacritics. Finer Arabic
orthographic and Quranic distinctions are added in M2.2.

Limitations:
- Classification is per code point. It does not look at neighbouring
  characters.
- Unicode categories say nothing about linguistic function. A combining
  mark is not automatically a morphological feature.
- Marks outside the eight listed diacritics (for example U+0670 superscript
  alef, or Quranic signs) are reported only as "combining_mark" until M2.2.
"""

import unicodedata
from enum import Enum

from app.schemas.arabic import is_arabic_letter


class CharacterType(str, Enum):
    ARABIC_LETTER = "arabic_letter"
    ARABIC_DIACRITIC = "arabic_diacritic"
    COMBINING_MARK = "combining_mark"  # any other mark (Unicode category M*)
    FORMATTING = "formatting"  # Unicode category Cf (ZWJ, LRM, ...)
    CONTROL = "control"  # Unicode category Cc
    WHITESPACE = "whitespace"
    DIGIT = "digit"
    PUNCTUATION = "punctuation"
    SYMBOL = "symbol"
    OTHER = "other"


# The eight core Arabic diacritics (Unicode block "Arabic", U+064B..U+0652).
# This is an explicit list on purpose: no range check, no name guessing.
ARABIC_DIACRITICS: dict[str, str] = {
    "\u064b": "fathatan",
    "\u064c": "dammatan",
    "\u064d": "kasratan",
    "\u064e": "fatha",
    "\u064f": "damma",
    "\u0650": "kasra",
    "\u0651": "shadda",
    "\u0652": "sukun",
}


def _require_single_character(ch: str) -> None:
    if len(ch) != 1:
        raise ValueError("Expected exactly one character.")


def classify_character(ch: str) -> CharacterType:
    """Return the coarse type of one character. Never modifies it."""
    _require_single_character(ch)

    # Explicit diacritic list first.
    if ch in ARABIC_DIACRITICS:
        return CharacterType.ARABIC_DIACRITIC
    if ch.isspace():
        return CharacterType.WHITESPACE

    category = unicodedata.category(ch)

    # Marks are checked BEFORE letters: U+0670 has the name
    # "ARABIC LETTER SUPERSCRIPT ALEF" but is a combining mark (Mn).
    if category.startswith("M"):
        return CharacterType.COMBINING_MARK
    if category.startswith("L") and is_arabic_letter(ch):
        return CharacterType.ARABIC_LETTER
    if category == "Cf":
        return CharacterType.FORMATTING
    if category == "Cc":
        return CharacterType.CONTROL
    if category == "Nd":
        return CharacterType.DIGIT
    if category.startswith("P"):
        return CharacterType.PUNCTUATION
    if category.startswith("S"):
        return CharacterType.SYMBOL
    return CharacterType.OTHER

def diacritic_name(ch: str) -> str | None:
    """Name of a core Arabic diacritic (for example 'fatha'), else None."""
    _require_single_character(ch)
    return ARABIC_DIACRITICS.get(ch)