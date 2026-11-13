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
    IMPERATIVE_SLOT_IDS,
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




# ---------------------------------------------------------------------------
# MSA imperfective realization
# ---------------------------------------------------------------------------

# Person prefixes. The imperfective stem supplied to this function does
# not include a person prefix.
_IMPERFECTIVE_PREFIXES: dict[str, str] = {
    "third_singular_masculine": "\u064A\u064E",  # يَ
    "third_singular_feminine": "\u062A\u064E",    # تَ
    "third_dual_masculine": "\u064A\u064E",       # يَ
    "third_dual_feminine": "\u062A\u064E",        # تَ
    "third_plural_masculine": "\u064A\u064E",     # يَ
    "third_plural_feminine": "\u064A\u064E",     # يَ
    "second_singular_masculine": "\u062A\u064E",  # تَ
    "second_singular_feminine": "\u062A\u064E",  # تَ
    "second_dual_shared": "\u062A\u064E",         # تَ
    "second_plural_masculine": "\u062A\u064E",    # تَ
    "second_plural_feminine": "\u062A\u064E",    # تَ
    "first_singular_shared": "\u0623\u064E",      # أَ
    "first_plural_shared": "\u0646\u064E",        # نَ
}

# Suffixes for the indicative mood.
_IMPERFECTIVE_INDICATIVE_SUFFIXES: dict[str, str] = {
    "third_singular_masculine": "\u064F",                 # ُ
    "third_singular_feminine": "\u064F",                  # ُ
    "third_dual_masculine": "\u064E\u0627\u0646\u0650",  # َانِ
    "third_dual_feminine": "\u064E\u0627\u0646\u0650",   # َانِ
    "third_plural_masculine": "\u064F\u0648\u0646\u064E", # ُونَ
    "third_plural_feminine": "\u0652\u0646\u064E",       # ْنَ
    "second_singular_masculine": "\u064F",                # ُ
    "second_singular_feminine": "\u0650\u064A\u0646\u064E", # ِينَ
    "second_dual_shared": "\u064E\u0627\u0646\u0650",    # َانِ
    "second_plural_masculine": "\u064F\u0648\u0646\u064E", # ُونَ
    "second_plural_feminine": "\u0652\u0646\u064E",      # ْنَ
    "first_singular_shared": "\u064F",                   # ُ
    "first_plural_shared": "\u064F",                      # ُ
}

# Subjunctive and jussive suffixes for the five nūn-retaining
# imperfective forms. The indicative nūn is deleted in both moods.
_IMPERFECTIVE_NON_INDICATIVE_SUFFIXES: dict[str, str] = {
    "third_dual_masculine": "\u064E\u0627",  # َا
    "third_dual_feminine": "\u064E\u0627",   # َا
    "third_plural_masculine": "\u064F\u0648\u0627",  # ُوا
    "second_singular_feminine": "\u0650\u064A",      # ِي
    "second_dual_shared": "\u064E\u0627",            # َا
    "second_plural_masculine": "\u064F\u0648\u0627", # ُوا
}

_IMPERFECTIVE_FEMININE_PLURAL_SLOTS = {
    "third_plural_feminine",
    "second_plural_feminine",
}


def _normalize_imperfective_stem(stem: str) -> str:
    """Validate a prefixless, consonant-final imperfective stem.

    The stem contains its lexical internal vocalism but has no person
    prefix and no final mood vowel.

    Example: كْتُب

    Weak-final and geminate stems are intentionally unsupported in
    this initial regular MSA implementation.
    """

    if not isinstance(stem, str) or not stem:
        raise ValueError(
            "Imperfective stem must be a non-empty string."
        )

    if stem != stem.strip():
        raise ValueError(
            "Imperfective stem cannot contain outer whitespace."
        )

    if any(character.isspace() for character in stem):
        raise ValueError(
            "Imperfective stem cannot contain internal whitespace."
        )

    if SHADDA in stem:
        raise ValueError(
            "Geminate imperfective stems require dedicated "
            "morphophonological realization."
        )

    base_letters = [
        character
        for character in stem
        if unicodedata.category(character)[0] != "M"
    ]

    if len(base_letters) < 3:
        raise ValueError(
            "Imperfective stem must contain at least three base letters."
        )

    if any(
        unicodedata.category(character)[0] != "L"
        for character in base_letters
    ):
        raise ValueError(
            "Imperfective stem must contain letters rather than "
            "digits or punctuation."
        )

    if any(
        not unicodedata.name(character, "").startswith("ARABIC LETTER")
        for character in base_letters
    ):
        raise ValueError(
            "Imperfective stem must contain Arabic letters."
        )

    if base_letters[-1] in _WEAK_FINAL_LETTERS:
        raise ValueError(
            "Weak-final imperfective stems require dedicated "
            "morphophonological realization."
        )

    # The input ends in the bare final radical. A final vowel or
    # combining mark would conflict with the mood-specific ending.
    if unicodedata.category(stem[-1])[0] != "L":
        raise ValueError(
            "Imperfective stem must end with an unmarked consonant letter."
        )
        # The lexical internal vocalism must be supplied explicitly.
    # At least one combining Arabic vowel mark is required.
    if not any(
        unicodedata.category(character) == "Mn"
        for character in stem
    ):
        raise ValueError(
            "Imperfective stem must contain explicit internal "
            "vocalization."
        )

    return stem


def realize_imperfective(
    stem: str,
    slot_id: VerbalSlotId,
    mood: str = "indicative",
) -> ArabicFormSet:
    """Realize one regular MSA active imperfective form.

    Args:
        stem:
            Prefixless imperfective stem containing lexical internal
            vocalism and ending in an unmarked consonant.
        slot_id:
            One of the thirteen canonical MSA verbal paradigm slots.
        mood:
            'indicative', 'subjunctive', or 'jussive'.

    Returns:
        ArabicFormSet preserving the vocalized and unvocalized forms.

    Raises:
        ValueError:
            For invalid moods, invalid slots, or unsupported stems.

    Notes:
        This implementation supports regular consonant-final stems.
        Weak-final and geminate stems require separate morphophonological
        rules and are deliberately rejected.
    """

    if mood not in {"indicative", "subjunctive", "jussive"}:
        raise ValueError(
            f"Unsupported imperfective mood: {mood!r}. "
            "Expected 'indicative', 'subjunctive', or 'jussive'."
        )

    slot = get_verbal_paradigm_slot(slot_id)
    stem = _normalize_imperfective_stem(stem)

    prefix = _IMPERFECTIVE_PREFIXES.get(slot.slot_id)
    if prefix is None:
        raise ValueError(
            f"No imperfective prefix rule exists for {slot.slot_id!r}."
        )

    if mood == "indicative":
        suffix = _IMPERFECTIVE_INDICATIVE_SUFFIXES.get(slot.slot_id)

        if suffix is None:
            raise ValueError(
                f"No indicative imperfective rule exists for "
                f"{slot.slot_id!r}."
            )

    elif slot.slot_id in _IMPERFECTIVE_FEMININE_PLURAL_SLOTS:
        # Feminine plural forms retain their nūn in all three moods.
        suffix = "\u0652\u0646\u064E"  # ْنَ

    elif slot.slot_id in _IMPERFECTIVE_NON_INDICATIVE_SUFFIXES:
        # The five nūn forms lose their nūn in subjunctive and jussive.
        suffix = _IMPERFECTIVE_NON_INDICATIVE_SUFFIXES[slot.slot_id]

    else:
        # Ordinary singular forms distinguish subjunctive fatḥa
        # from jussive sukūn on the final radical.
        final_mark = (
            FATHA if mood == "subjunctive" else SUKUN
        )
        suffix = final_mark

    realized = prefix + stem + suffix

    return ArabicFormSet(
        original_form=realized,
        vocalized_form=realized,
        unvocalized_form=_strip_diacritics(realized),
    )


# ---------------------------------------------------------------------------
# MSA Form I imperative realization
# ---------------------------------------------------------------------------

_IMPERATIVE_SUFFIXES: dict[str, str] = {
    "second_singular_masculine": SUKUN,
    "second_singular_feminine": "\u0650\u064A",  # ِي
    "second_dual_shared": "\u064E\u0627",        # َا
    "second_plural_masculine": "\u064F\u0648\u0627",  # ُوا
    "second_plural_feminine": "\u0652\u0646\u064E",   # ْنَ
}


def _get_imperative_hamza_vowel(stem: str) -> str:
    """Determine the Form I hamzat al-wasl vowel from the second radical.

    In the supported Form I pattern:
    - imperfective second-radical damma -> imperative hamza damma
    - imperfective second-radical fatha or kasra -> imperative hamza kasra
    """

    radical_index = -1
    first_radical_marks: list[str] = []
    second_radical_marks: list[str] = []

    for character in stem:
        category = unicodedata.category(character)

        if category.startswith("L"):
            radical_index += 1
        elif category == "Mn":
            if radical_index == 0:
                first_radical_marks.append(character)
            elif radical_index == 1:
                second_radical_marks.append(character)

    if SUKUN not in first_radical_marks:
        raise ValueError(
            "Form I imperative stem must have sukun on its first radical."
        )

    short_vowels = {
        FATHA,
        DAMMA,
        "\u0650",  # Kasra
    }

    second_radical_vowels = [
        mark for mark in second_radical_marks
        if mark in short_vowels
    ]

    if len(second_radical_vowels) != 1:
        raise ValueError(
            "Form I imperative stem must have exactly one short vowel "
            "on its second radical."
        )

    if second_radical_vowels[0] == DAMMA:
        return DAMMA

    return "\u0650"  # Kasra


def realize_imperative(
    stem: str,
    slot_id: VerbalSlotId,
) -> ArabicFormSet:
    """Realize a regular MSA triliteral Form I active imperative.

    Args:
        stem:
            Prefixless imperfective stem containing lexical internal
            vocalism, e.g. كْتُب.
        slot_id:
            One of the five second-person imperative paradigm slots.

    Returns:
        ArabicFormSet containing the vocalized and unvocalized forms.

    Raises:
        ValueError:
            If the slot is not an imperative slot or the stem is
            outside the supported regular triliteral Form I pattern.

    Scope:
        This initial implementation supports regular triliteral Form I
        verbs with hamzat al-wasl. Derived forms and irregular,
        weak-final, and geminate verbs require separate rules.
    """

    slot = get_verbal_paradigm_slot(slot_id)

    if slot.slot_id not in IMPERATIVE_SLOT_IDS:
        raise ValueError(
            f"Imperative is restricted to second-person slots; "
            f"{slot.slot_id!r} is not an imperative slot."
        )

    stem = _normalize_imperfective_stem(stem)

    base_letters = [
        character
        for character in stem
        if unicodedata.category(character).startswith("L")
    ]

    if len(base_letters) != 3:
        raise ValueError(
            "Initial imperative realization supports triliteral "
            "Form I stems only."
        )

    hamza_vowel = _get_imperative_hamza_vowel(stem)
    suffix = _IMPERATIVE_SUFFIXES.get(slot.slot_id)

    if suffix is None:
        raise ValueError(
            f"No imperative realization rule exists for "
            f"{slot.slot_id!r}."
        )

    # Hamzat al-wasl is written as alif with the selected short vowel.
    hamzat_al_wasl = _ALEF + hamza_vowel

    realized = hamzat_al_wasl + stem + suffix

    return ArabicFormSet(
        original_form=realized,
        vocalized_form=realized,
        unvocalized_form=_strip_diacritics(realized),
    )