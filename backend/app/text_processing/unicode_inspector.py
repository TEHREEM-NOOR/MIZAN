"""Character-by-character Unicode inspection (M2.1).

The inspector reads text and describes every code point. It never changes,
reorders, strips or normalizes the input: joining the `character` fields of
the result always gives back the exact original string.

Positions are code point indexes (Python string indexes), not byte offsets.
Limitation: `is_arabic_script` is based on the Unicode character name
starting with "ARABIC" and is only a script hint, not a linguistic claim.
"""

import unicodedata
from dataclasses import dataclass

from app.text_processing.character_classifier import (
    CharacterType,
    classify_character,
    diacritic_name,
)


@dataclass(frozen=True)
class CharacterInfo:
    position: int
    character: str
    code_point: str  # for example "U+0643"
    unicode_name: str | None
    unicode_category: str  # for example "Lo", "Mn"
    combining_class: int  # Unicode canonical combining class
    character_type: CharacterType
    is_arabic_letter: bool
    is_combining_mark: bool
    is_arabic_script: bool
    diacritic_name: str | None


def inspect_character(ch: str, position: int) -> CharacterInfo:
    """Describe one character found at `position`."""
    character_type = classify_character(ch)
    name = unicodedata.name(ch, "") or None
    return CharacterInfo(
        position=position,
        character=ch,
        code_point=f"U+{ord(ch):04X}",
        unicode_name=name,
        unicode_category=unicodedata.category(ch),
        combining_class=unicodedata.combining(ch),
        character_type=character_type,
        is_arabic_letter=character_type is CharacterType.ARABIC_LETTER,
        is_combining_mark=unicodedata.category(ch).startswith("M"),
        is_arabic_script=bool(name and name.startswith("ARABIC")),
        diacritic_name=diacritic_name(ch),
    )


def inspect_text(text: str) -> list[CharacterInfo]:
    """Inspect every code point of `text`, in order. Empty text gives []."""
    return [inspect_character(ch, i) for i, ch in enumerate(text)]