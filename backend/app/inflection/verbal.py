"""M7 verbal inflection realization.

Initial implementation:
- MSA regular, consonant-final perfective verbs.
- Thirteen canonical verbal paradigm slots.
- Explicit rejection of unsupported weak-final and geminate stems.

M6 remains responsible for lexical stem selection.
M7 is responsible for grammatical realization.

Arabic literals are written as Unicode escapes so that source-file
encoding can never corrupt them.
"""

import unicodedata

from app.schemas.inflection import (
    ArabicFormSet,
    VerbalSlotId,
    get_verbal_paradigm_slot,
)

FATHA = "\u064E"
DAMMA = "\u064F"
SUKUN = "\u0652"
SHADDA = "\u0651"

_ALEF = "\u0627"
_ALEF_MAKSURA = "\u0649"
_YEH = "\u064A"
_WEAK_FINAL_LETTERS = {_ALEF, _ALEF_MAKSURA, _YEH}

# Regular MSA perfective endings. 3ms and 3mp are handled separately.
_PERFECTIVE_SUFFIXES: dict[str, str] = {
    "third_singular_feminine": "\u062A\u0652",                      # تْ
    "third_dual_masculine": "\u0627",                               # ا
    "third_dual_feminine": "\u062A\u064E\u0627",                    # تَا
    "third_plural_feminine": "\u0646\u064E",                        # نَ
    "second_singular_masculine": "\u062A\u064E",                    # تَ
    "second_singular_feminine": "\u062A\u0650",                     # تِ
    "second_dual_shared": "\u062A\u064F\u0645\u064E\u0627",         # تُمَا
    "second_plural_masculine": "\u062A\u064F\u0645\u0652",          # تُمْ
    "second_plural_feminine": "\u062A\u064F\u0646\u064E\u0651",     # تُنَّ
    "first_singular_shared": "\u062A\u064F",                        # تُ
    "first_plural_shared": "\u0646\u064E\u0627",                    # نَا
}

_PLURAL_WAW_ALEF = "\u0648\u0627"  # وا

_RETAINS_FATHA = {
    "third_singular_feminine",
    "third_dual_masculine",
    "third_dual_feminine",
}


def _strip_diacritics(form: str) -> str:
    """Remove combining marks without changing Arabic base letters."""

    return "".join(
        character
        for character in form
        if unicodedata.category(character) != "Mn"
    )


def _normalize_perfective_stem(stem: str) -> str:
    """Normalize a supported perfective stem to a fatha-ending form.

    Accepts the fatha-ending representation and the M6 radical-sukun
    representation; both become the fatha-ending form internally.
    """

    if not isinstance(stem, str) or not stem:
        raise ValueError("Perfective stem must be a non-empty string.")

    if stem != stem.strip():
        raise ValueError("Perfective stem cannot contain outer whitespace.")

    if SHADDA in stem:
        raise ValueError(
            "Geminate perfective stems require dedicated "
            "morphophonological realization."
        )

    base_letters = [
        character
        for character in stem
        if unicodedata.category(character)[0] != "M"
    ]

    if not base_letters:
        raise ValueError("Perfective stem must contain Arabic letters.")

    if base_letters[-1] in _WEAK_FINAL_LETTERS:
        raise ValueError(
            "Weak-final perfective stems require dedicated "
            "morphophonological realization."
        )

    if stem.endswith(FATHA):
        pass
    elif stem.endswith(SUKUN):
        stem = stem[:-1] + FATHA
    else:
        raise ValueError(
            "Expected a vocalized stem ending in fatha or radical sukun. "
            "Unvocalized stems are not supported."
        )

    if len(stem) < 2 or unicodedata.category(stem[-2])[0] != "L":
        raise ValueError(
            "The final vowel mark must follow a consonant letter."
        )

    return stem


def _replace_final_fatha(stem: str, replacement: str) -> str:
    """Replace the final radical's fatha with another short-vowel mark."""

    return stem[:-1] + replacement


def realize_perfective(
    stem: str,
    slot_id: VerbalSlotId,
) -> ArabicFormSet:
    """Realize one regular MSA perfective active form from a selected stem.

    Raises:
        ValueError: if the slot is invalid or the stem is outside the
            supported regular consonant-final pattern.
    """

    slot = get_verbal_paradigm_slot(slot_id)
    stem = _normalize_perfective_stem(stem)

    if slot.slot_id == "third_singular_masculine":
        realized = stem

    elif slot.slot_id == "third_plural_masculine":
        realized = _replace_final_fatha(stem, DAMMA) + _PLURAL_WAW_ALEF

    else:
        suffix = _PERFECTIVE_SUFFIXES.get(slot.slot_id)

        if suffix is None:
            raise ValueError(
                f"No perfective realization rule exists for {slot.slot_id!r}."
            )

        if slot.slot_id in _RETAINS_FATHA:
            base = stem
        else:
            base = _replace_final_fatha(stem, SUKUN)

        realized = base + suffix

    return ArabicFormSet(
        original_form=realized,
        vocalized_form=realized,
        unvocalized_form=_strip_diacritics(realized),
    )