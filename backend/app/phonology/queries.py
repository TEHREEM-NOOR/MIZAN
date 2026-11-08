"""Filtering and search over the sound inventory (M3).

Free-text `q` is matched by exact whole-string comparison against:
  - sound_id (case-insensitive)
  - ipa
  - graphemes
  - realization phonetic (only when include_realizations is True)
It never searches explanations, notes or features, and never does
prefix or substring matching.

Filters combine with AND. Consonant filters (place, manner, voicing,
pharyngealized) exclude vowels. Vowel filters (quality, length) exclude
consonants.
"""

import unicodedata

from app.phonology.consonants import CONSONANTS
from app.phonology.vowels import VOWELS
from app.schemas.sound import Consonant, Vowel

ALL_SOUNDS: tuple[Consonant | Vowel, ...] = tuple(CONSONANTS) + tuple(VOWELS)
_BY_ID: dict[str, Consonant | Vowel] = {s.sound_id: s for s in ALL_SOUNDS}


def _nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def get_sound_by_id(sound_id: str) -> Consonant | Vowel | None:
    return _BY_ID.get(sound_id)


def matches_query(
    sound: Consonant | Vowel, query: str, include_realizations: bool = False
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
    quality: str | None = None,
    length: str | None = None,
    q: str | None = None,
    include_realizations: bool = False,
) -> list[Consonant | Vowel]:
    consonant_filters = any(
        v is not None for v in (place, manner, voicing, pharyngealized)
    )
    vowel_filters = quality is not None or length is not None

    result: list[Consonant | Vowel] = []
    for sound in ALL_SOUNDS:
        if kind is not None and sound.kind != kind:
            continue
        if profile is not None and sound.profile != profile:
            continue

        if isinstance(sound, Consonant):
            if vowel_filters:
                continue
            f = sound.features
            if place is not None and f.place != place:
                continue
            if manner is not None and f.manner != manner:
                continue
            if voicing is not None and f.voicing != voicing:
                continue
            if pharyngealized is not None and f.pharyngealized != pharyngealized:
                continue
        else:
            if consonant_filters:
                continue
            v = sound.features
            if quality is not None and v.quality != quality:
                continue
            if length is not None and v.length != length:
                continue

        if q is not None and not matches_query(sound, q, include_realizations):
            continue
        result.append(sound)
    return result