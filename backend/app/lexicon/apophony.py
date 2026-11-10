"""M6 Form I Strong Verb Apophony Operations.

Grounded in:
Cavalli-Sforza & Soudi (2007), Chapter 6: 'Arabic Computational Morphology:
A Trade-off Between Multiple Operations and Multiple Stems', pp. 94-95, Table 6.2.

Form I imperfective active stems have the pattern CCvC (f'al, f'il, f'ul).
The imperfective vowel v (V2) is idiosyncratic and lexically recorded as IMPV (form_1_vowel).
"""

from app.lexicon.errors import MorphophonemicError
from app.schemas.lexicon import Form1ApophonicVowel

FATHA = "\u064e"
DAMMA = "\u064f"
KASRA = "\u0650"
SUKUN = "\u0652"

VOWEL_MAP = {
    "a": FATHA,
    "i": KASRA,
    "u": DAMMA,
}


def compute_form_1_imperfective_stem(
    radicals: list[str],
    vowel: Form1ApophonicVowel,
) -> tuple[str, str]:
    """Compute the Form I imperfective active stem CCvC from radicals and lexical vowel.

    Args:
        radicals: 3 radicals [C1, C2, C3].
        vowel: 'u', 'i', or 'a'.

    Returns:
        tuple of (vocalized_form, unvocalized_form)
        e.g. ('كْتُبْ', 'كتب')
    """
    if len(radicals) != 3:
        raise MorphophonemicError(
            f"Form I triliteral verb requires exactly 3 radicals, got {len(radicals)}.",
            code="APOPHONY_ARITY_ERROR",
        )
    if vowel not in VOWEL_MAP:
        raise MorphophonemicError(
            f"Invalid Form I apophonic vowel '{vowel}'. Must be 'u', 'i', or 'a'.",
            code="INVALID_APOPHONIC_VOWEL",
        )

    c1, c2, c3 = radicals[0], radicals[1], radicals[2]
    vowel_mark = VOWEL_MAP[vowel]

    vocalized = c1 + SUKUN + c2 + vowel_mark + c3 + SUKUN
    unvocalized = c1 + c2 + c3
    return vocalized, unvocalized
