"""Filtering and search over the sound inventory (M3 Task 5).

Only consonants exist so far. kind="vowel" returns nothing until the
vowel inventory is implemented.

The free-text query `q` is NOT validated as Arabic text. It is matched
against these fields only, by exact whole-string comparison:
  - sound_id            (case-insensitive)
  - ipa                 (exact)
  - graphemes           (exact, one Arabic letter)
  - realization phonetic (exact, only when include_realizations is True)
It never searches explanations, notes, features or definitions, and it
does no prefix or substring matching, so "s" does not match the
emphatic "s" + U+02E4.
"""

import unicodedata

from app.phonology.consonants import CONSONANTS
from app.schemas.sound import Consonant


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def matches_query(
    sound: Consonant, query: str, include_realizations: bool = False
) -> bool:
    needle = _nfc(query.strip())
    if sound.sound_id == needle.casefold():
        return True
    if _nfc(sound.ipa) == needle:
        return True
    if any(_nfc(g) == needle for g in sound.graphemes):
        return True
    if include_realizations and any(
        _nfc(r.phonetic) == needle for r in sound.realizations
    ):
        return True
    return False


def search_sounds(
    *,
    kind: str | None = None,
    profile: str | None = None,
    place: str | None = None,
    manner: str | None = None,
    voicing: str | None = None,
    pharyngealized: bool | None = None,
    q: str | None = None,
    include_realizations: bool = False,
) -> list[Consonant]:
    """Return matching sounds in inventory order. All filters combine with AND."""
    if kind == "vowel":
        return []
    result: list[Consonant] = []
    for sound in CONSONANTS:
        features = sound.features
        if profile is not None and sound.profile != profile:
            continue
        if place is not None and features.place != place:
            continue
        if manner is not None and features.manner != manner:
            continue
        if voicing is not None and features.voicing != voicing:
            continue
        if pharyngealized is not None and features.pharyngealized != pharyngealized:
            continue
        if q is not None and not matches_query(sound, q, include_realizations):
            continue
        result.append(sound)
    return result