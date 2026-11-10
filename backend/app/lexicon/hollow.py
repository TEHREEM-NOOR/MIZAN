"""M6 Hollow Verb Morphophonological Operations.

Grounded strictly in:
Cavalli-Sforza & Soudi (2007), Chapter 6: 'Arabic Computational Morphology:
A Trade-off Between Multiple Operations and Multiple Stems', pp. 91-95, 98-100.

Four Hollow Verb Classes (p. 92):
- Class 1 (CawaC): Perf CuC / CuwC; Imperf CuC / CuwC (e.g. zaara/zurtu/yazuwru)
- Class 2 (CawiC): Perf CiC / CaAC; Imperf CaC / CaAC (e.g. naama/nimtu/yanaamu)
- Class 3 (CayaC): Perf CiC / CaAC; Imperf CiC / CiyC (e.g. baa'a/bi'tu/yabiy'u)
- Class 4 (CayiC): Perf CiC / CaAC; Imperf CaC / CaAC (e.g. haaba/hibtu/yahaabu)
"""

from typing import Literal
from app.lexicon.errors import MorphophonemicError
from app.schemas.lexicon import HollowClass, StemRole

FATHA = "\u064e"
DAMMA = "\u064f"
KASRA = "\u0650"
SUKUN = "\u0652"
ALIF = "\u0627"
WAW = "\u0648"
YAA = "\u064a"

HollowStemVariety = Literal["short", "long"]
HollowTense = Literal["perfective", "imperfective"]


def determine_hollow_stem_variety(
    tense: HollowTense,
    person: Literal["1", "2", "3"] | None,
    number: Literal["singular", "dual", "plural"] | None,
    gender: Literal["masculine", "feminine"] | None,
) -> HollowStemVariety:
    """Determine whether hollow verb requires short or long stem (Syncretism rules).

    Cavalli-Sforza & Soudi (2007, pp. 93-94, Table 6.1):
    Perfective:
      - 1st & 2nd person (all numbers/genders): SHORT STEM
      - 3rd person plural feminine: SHORT STEM (Rule of Referral)
      - 3rd person (sing, dual, plural masc): LONG STEM
    Imperfective:
      - 2nd person plural feminine & 3rd person plural feminine: SHORT STEM
      - Other persons: LONG STEM
    """
    if tense == "perfective":
        if person in ("1", "2"):
            return "short"
        if person == "3" and number == "plural" and gender == "feminine":
            return "short"
        return "long"
    elif tense == "imperfective":
        if number == "plural" and gender == "feminine" and person in ("2", "3"):
            return "short"
        return "long"
    return "long"


def resolve_hollow_role(tense: HollowTense, variety: HollowStemVariety) -> StemRole:
    """Map tense and variety to the canonical StemRole."""
    if tense == "perfective":
        return "hollow_short_perf" if variety == "short" else "hollow_long_perf"
    else:
        return "hollow_short_imperf" if variety == "short" else "hollow_long_imperf"


def compute_hollow_stem_form(
    radicals: list[str],
    hollow_class: HollowClass,
    tense: HollowTense,
    variety: HollowStemVariety,
) -> tuple[str, str]:
    """Compute the Arabic vocalized and unvocalized hollow stem strings.

    Args:
        radicals: 3-radical list [C1, C2, C3] where C2 is 'w' or 'y'.
        hollow_class: 1, 2, 3, or 4.
        tense: 'perfective' or 'imperfective'.
        variety: 'short' or 'long'.

    Returns:
        tuple of (vocalized_form, unvocalized_form).
    """
    if len(radicals) != 3:
        raise MorphophonemicError(
            f"Hollow verb requires exactly 3 radicals, got {len(radicals)}.",
            code="HOLLOW_ARITY_ERROR",
        )
    c1, _, c3 = radicals[0], radicals[1], radicals[2]

    if hollow_class == 1:
        # Class 1: CawaC (z-w-r)
        if tense == "perfective":
            if variety == "short":
                # CuC (e.g. zur)
                vocalized = c1 + DAMMA + c3 + SUKUN
                unvocalized = c1 + c3
            else:
                # CaAC (e.g. zaar)
                vocalized = c1 + FATHA + ALIF + c3 + SUKUN
                unvocalized = c1 + ALIF + c3
        else:  # imperfective
            if variety == "short":
                # CuC (e.g. zur)
                vocalized = c1 + DAMMA + c3 + SUKUN
                unvocalized = c1 + c3
            else:
                # CuwC (e.g. zuwr)
                vocalized = c1 + DAMMA + WAW + c3 + SUKUN
                unvocalized = c1 + WAW + c3

    elif hollow_class == 2:
        # Class 2: CawiC (n-w-m)
        if tense == "perfective":
            if variety == "short":
                # CiC (e.g. nim)
                vocalized = c1 + KASRA + c3 + SUKUN
                unvocalized = c1 + c3
            else:
                # CaAC (e.g. naam)
                vocalized = c1 + FATHA + ALIF + c3 + SUKUN
                unvocalized = c1 + ALIF + c3
        else:  # imperfective
            if variety == "short":
                # CaC (e.g. nam)
                vocalized = c1 + FATHA + c3 + SUKUN
                unvocalized = c1 + c3
            else:
                # CaAC (e.g. naam)
                vocalized = c1 + FATHA + ALIF + c3 + SUKUN
                unvocalized = c1 + ALIF + c3

    elif hollow_class == 3:
        # Class 3: CayaC (b-y-')
        if tense == "perfective":
            if variety == "short":
                # CiC (e.g. bi')
                vocalized = c1 + KASRA + c3 + SUKUN
                unvocalized = c1 + c3
            else:
                # CaAC (e.g. baa')
                vocalized = c1 + FATHA + ALIF + c3 + SUKUN
                unvocalized = c1 + ALIF + c3
        else:  # imperfective
            if variety == "short":
                # CiC (e.g. bi')
                vocalized = c1 + KASRA + c3 + SUKUN
                unvocalized = c1 + c3
            else:
                # CiyC (e.g. biy')
                vocalized = c1 + KASRA + YAA + c3 + SUKUN
                unvocalized = c1 + YAA + c3

    elif hollow_class == 4:
        # Class 4: CayiC (h-y-b)
        if tense == "perfective":
            if variety == "short":
                # CiC (e.g. hib)
                vocalized = c1 + KASRA + c3 + SUKUN
                unvocalized = c1 + c3
            else:
                # CaAC (e.g. haab)
                vocalized = c1 + FATHA + ALIF + c3 + SUKUN
                unvocalized = c1 + ALIF + c3
        else:  # imperfective
            if variety == "short":
                # CaC (e.g. hab)
                vocalized = c1 + FATHA + c3 + SUKUN
                unvocalized = c1 + c3
            else:
                # CaAC (e.g. haab)
                vocalized = c1 + FATHA + ALIF + c3 + SUKUN
                unvocalized = c1 + ALIF + c3
    else:
        raise MorphophonemicError(
            f"Unsupported hollow verb class: '{hollow_class}'. Must be 1, 2, 3, or 4.",
            code="INVALID_HOLLOW_CLASS",
        )

    return vocalized, unvocalized
