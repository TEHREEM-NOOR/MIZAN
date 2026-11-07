"""Explicit Arabic character tables (M2.2).

Every entry is listed individually on purpose. No Unicode block is treated
as one linguistic type.

Source of code points: the Unicode "Arabic" block chart (U+0600..U+06FF).
Source of the functional grouping of Quranic signs: MIZAN's own documented
decision (the grouping is NOT an official Unicode category) and should be
reviewed against Quranic orthography references.

Limitations:
- Persian/Urdu/other Arabic-script letters count as base letters. This
  table does not decide whether a letter belongs to standard Arabic.
- Marks not listed here (for example U+0615..U+061A) are not guessed;
  the orthography layer reports them as "other_combining_mark".
"""

from enum import Enum


class OrthographicCategory(str, Enum):
    # Letters
    BASE_LETTER = "base_letter"
    ALIF = "alif"
    ALIF_WITH_HAMZA_ABOVE = "alif_with_hamza_above"
    ALIF_WITH_HAMZA_BELOW = "alif_with_hamza_below"
    ALIF_WITH_MADDA = "alif_with_madda"
    ALIF_WASLA = "alif_wasla"
    HAMZA = "hamza"
    WAW_WITH_HAMZA = "waw_with_hamza"
    YA_WITH_HAMZA = "ya_with_hamza"
    ALIF_MAKSURA = "alif_maksura"
    TA_MARBUTA = "ta_marbuta"
    TATWEEL = "tatweel"
    # Ordinary diacritics
    SHORT_VOWEL = "short_vowel"
    SUKUN = "sukun"
    SHADDA = "shadda"
    TANWIN = "tanwin"
    OTHER_ARABIC_MARK = "other_arabic_mark"
    # Punctuation and digits
    ARABIC_PUNCTUATION = "arabic_punctuation"
    ARABIC_INDIC_DIGIT = "arabic_indic_digit"
    EXTENDED_ARABIC_INDIC_DIGIT = "extended_arabic_indic_digit"
    # Quranic-specific characters
    QURANIC_ANNOTATION_SIGN = "quranic_annotation_sign"
    QURANIC_PAUSE_SIGN = "quranic_pause_sign"
    QURANIC_RECITATION_MARK = "quranic_recitation_mark"
    QURANIC_SMALL_LETTER_SIGN = "quranic_small_letter_sign"
    # Everything else
    WHITESPACE = "whitespace"
    FORMATTING = "formatting"
    OTHER_PUNCTUATION = "other_punctuation"
    OTHER_DIGIT = "other_digit"
    OTHER_COMBINING_MARK = "other_combining_mark"
    NON_ARABIC = "non_arabic"  # letters of other scripts (Latin, ...)
    OTHER = "other"  # symbols, controls and anything unclassified


C = OrthographicCategory

# Special letter forms. Any other Arabic letter is a BASE_LETTER.
LETTER_FORMS: dict[str, OrthographicCategory] = {
    "\u0627": C.ALIF,
    "\u0623": C.ALIF_WITH_HAMZA_ABOVE,
    "\u0625": C.ALIF_WITH_HAMZA_BELOW,
    "\u0622": C.ALIF_WITH_MADDA,
    "\u0671": C.ALIF_WASLA,
    "\u0621": C.HAMZA,
    "\u0624": C.WAW_WITH_HAMZA,
    "\u0626": C.YA_WITH_HAMZA,
    "\u0649": C.ALIF_MAKSURA,
    "\u0629": C.TA_MARBUTA,
}

TATWEEL = "\u0640"

# The eight core diacritics, mapped to their orthographic category.
DIACRITIC_FORMS: dict[str, OrthographicCategory] = {
    "\u064e": C.SHORT_VOWEL,  # fatha
    "\u064f": C.SHORT_VOWEL,  # damma
    "\u0650": C.SHORT_VOWEL,  # kasra
    "\u0652": C.SUKUN,
    "\u0651": C.SHADDA,
    "\u064b": C.TANWIN,  # fathatan
    "\u064c": C.TANWIN,  # dammatan
    "\u064d": C.TANWIN,  # kasratan
}

# Arabic combining marks outside the core eight. They occur in vocalized
# and Quranic text. Names follow the Unicode character names.
OTHER_ARABIC_MARKS: dict[str, str] = {
    "\u0653": "maddah above",
    "\u0654": "hamza above (mark)",
    "\u0655": "hamza below (mark)",
    "\u0656": "subscript alef",
    "\u0657": "inverted damma",
    "\u0658": "mark noon ghunna",
    "\u0670": "superscript alef",
}

ARABIC_PUNCTUATION: dict[str, str] = {
    "\u060c": "arabic comma",
    "\u061b": "arabic semicolon",
    "\u061f": "arabic question mark",
    "\u06d4": "arabic full stop",
}

# Quranic-specific characters, listed one by one.
QURANIC_CHARACTERS: dict[str, OrthographicCategory] = {
    # Text-structure annotation signs
    "\u06dd": C.QURANIC_ANNOTATION_SIGN,  # end of ayah
    "\u06de": C.QURANIC_ANNOTATION_SIGN,  # start of rub el hizb
    "\u06e9": C.QURANIC_ANNOTATION_SIGN,  # place of sajdah
    # Stop and pause signs
    "\u06d6": C.QURANIC_PAUSE_SIGN,  # small high ligature sad with lam with alef maksura
    "\u06d7": C.QURANIC_PAUSE_SIGN,  # small high ligature qaf with lam with alef maksura
    "\u06d8": C.QURANIC_PAUSE_SIGN,  # small high meem initial form
    "\u06d9": C.QURANIC_PAUSE_SIGN,  # small high lam alef
    "\u06da": C.QURANIC_PAUSE_SIGN,  # small high jeem
    "\u06db": C.QURANIC_PAUSE_SIGN,  # small high three dots
    # Recitation-related marks
    "\u06dc": C.QURANIC_RECITATION_MARK,  # small high seen
    "\u06df": C.QURANIC_RECITATION_MARK,  # small high rounded zero
    "\u06e0": C.QURANIC_RECITATION_MARK,  # small high upright rectangular zero
    "\u06e1": C.QURANIC_RECITATION_MARK,  # small high dotless head of khah
    "\u06e2": C.QURANIC_RECITATION_MARK,  # small high meem isolated form
    "\u06e4": C.QURANIC_RECITATION_MARK,  # small high madda
    "\u06ea": C.QURANIC_RECITATION_MARK,  # empty centre low stop
    "\u06eb": C.QURANIC_RECITATION_MARK,  # empty centre high stop
    "\u06ec": C.QURANIC_RECITATION_MARK,  # rounded high stop with filled centre
    # Small letter-like signs
    "\u06e3": C.QURANIC_SMALL_LETTER_SIGN,  # small low seen
    "\u06e5": C.QURANIC_SMALL_LETTER_SIGN,  # small waw
    "\u06e6": C.QURANIC_SMALL_LETTER_SIGN,  # small yeh
    "\u06e7": C.QURANIC_SMALL_LETTER_SIGN,  # small high yeh
    "\u06e8": C.QURANIC_SMALL_LETTER_SIGN,  # small high noon
    "\u06ed": C.QURANIC_SMALL_LETTER_SIGN,  # small low meem
}

QURANIC_CATEGORIES = frozenset(
    {
        C.QURANIC_ANNOTATION_SIGN,
        C.QURANIC_PAUSE_SIGN,
        C.QURANIC_RECITATION_MARK,
        C.QURANIC_SMALL_LETTER_SIGN,
    }
)

ORDINARY_DIACRITIC_CATEGORIES = frozenset(
    {C.SHORT_VOWEL, C.SUKUN, C.SHADDA, C.TANWIN}
)

ARABIC_INDIC_DIGITS = frozenset(chr(c) for c in range(0x0660, 0x066A))
EXTENDED_ARABIC_INDIC_DIGITS = frozenset(chr(c) for c in range(0x06F0, 0x06FA))