"""Deterministic written-token segmentation (M2.3).

Tokenization is NOT morphological analysis. A written token such as
"wakataba" stays ONE token: no clitic, article or prefix is split off.

Policy
------
- Whitespace separates tokens and is never a token itself.
- A run of letters, combining marks, tatweel and non-annotation Quranic
  marks is one word token. Formatting characters (ZWJ, ZWNJ, LRM, ...)
  directly after a word character stay inside the word.
- A run of digits is one number token.
- Every punctuation character is its own token.
- Quranic annotation signs are always their own tokens.
- A run without letters (for example a stray pause sign) is an
  "isolated_mark" token.
- Letters of different scripts written together form one
  "mixed_script_word".

Every non-whitespace character belongs to exactly one token, so the gaps
between tokens are whitespace only and the text can be rebuilt exactly.
The input is never modified. Positions are code point indexes.
"""

import unicodedata
from dataclasses import dataclass
from enum import Enum

from app.text_processing.arabic_characters import QURANIC_CHARACTERS
from app.text_processing.arabic_characters import OrthographicCategory as C


class TokenType(str, Enum):
    ARABIC_WORD = "arabic_word"
    NON_ARABIC_WORD = "non_arabic_word"
    MIXED_SCRIPT_WORD = "mixed_script_word"
    NUMBER = "number"
    PUNCTUATION = "punctuation"
    QURANIC_SIGN = "quranic_sign"
    ISOLATED_MARK = "isolated_mark"
    SYMBOL = "symbol"
    FORMATTING = "formatting"
    OTHER = "other"


class _Kind(Enum):
    SPACE = 1
    WORD = 2
    DIGIT = 3
    PUNCT = 4
    SYMBOL = 5
    FORMAT = 6
    ANNOTATION = 7
    OTHER = 8


@dataclass(frozen=True)
class Token:
    index: int
    text: str
    start: int  # inclusive code point offset
    end: int  # exclusive code point offset
    token_type: TokenType


def _kind(ch: str) -> _Kind:
    if ch.isspace():
        return _Kind.SPACE
    if ch in QURANIC_CHARACTERS:
        if QURANIC_CHARACTERS[ch] is C.QURANIC_ANNOTATION_SIGN:
            return _Kind.ANNOTATION
        return _Kind.WORD
    category = unicodedata.category(ch)
    if category[0] in "LM":
        return _Kind.WORD
    if category == "Nd":
        return _Kind.DIGIT
    if category == "Cf":
        return _Kind.FORMAT
    if category[0] == "P":
        return _Kind.PUNCT
    if category[0] == "S":
        return _Kind.SYMBOL
    return _Kind.OTHER


def _word_type(run: str) -> TokenType:
    has_arabic_letter = False
    has_other_letter = False
    for ch in run:
        if not unicodedata.category(ch).startswith("L"):
            continue
        name = unicodedata.name(ch, "")
        if name.startswith("ARABIC LETTER"):
            has_arabic_letter = True
        elif not name.startswith("ARABIC"):  # tatweel, small signs are skipped
            has_other_letter = True
    if has_arabic_letter and has_other_letter:
        return TokenType.MIXED_SCRIPT_WORD
    if has_arabic_letter:
        return TokenType.ARABIC_WORD
    if has_other_letter:
        return TokenType.NON_ARABIC_WORD
    return TokenType.ISOLATED_MARK


_SINGLE_CHAR_TYPES = {
    _Kind.PUNCT: TokenType.PUNCTUATION,
    _Kind.SYMBOL: TokenType.SYMBOL,
    _Kind.FORMAT: TokenType.FORMATTING,
    _Kind.ANNOTATION: TokenType.QURANIC_SIGN,
    _Kind.OTHER: TokenType.OTHER,
}


def tokenize(text: str) -> list[Token]:
    """Split `text` into written tokens, in order. Empty text gives []."""
    tokens: list[Token] = []
    n = len(text)
    i = 0
    while i < n:
        kind = _kind(text[i])
        if kind is _Kind.SPACE:
            i += 1
            continue

        start = i
        i += 1
        if kind is _Kind.WORD:
            while i < n and _kind(text[i]) in (_Kind.WORD, _Kind.FORMAT):
                i += 1
            token_type = _word_type(text[start:i])
        elif kind is _Kind.DIGIT:
            while i < n and _kind(text[i]) is _Kind.DIGIT:
                i += 1
            token_type = TokenType.NUMBER
        else:
            token_type = _SINGLE_CHAR_TYPES[kind]

        tokens.append(Token(len(tokens), text[start:i], start, i, token_type))
    return tokens


def separators(text: str, tokens: list[Token]) -> list[str]:
    """The text before the first token, between tokens, and after the last."""
    gaps: list[str] = []
    cursor = 0
    for token in tokens:
        gaps.append(text[cursor : token.start])
        cursor = token.end
    gaps.append(text[cursor:])
    return gaps


def reconstruct(text: str, tokens: list[Token]) -> str:
    """Rebuild the text from tokens and the separators between them."""
    gaps = separators(text, tokens)
    parts: list[str] = []
    for gap, token in zip(gaps, tokens):
        parts.append(gap)
        parts.append(token.text)
    parts.append(gaps[-1])
    return "".join(parts)