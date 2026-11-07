"""Apply one explicit normalization policy (M2.4).

Each transformation is a small, separate function. The original text is
never modified: the result keeps both the original and the output.
"""

import unicodedata
from collections.abc import Callable
from dataclasses import dataclass

from app.text_processing.character_classifier import ARABIC_DIACRITICS
from app.text_processing.normalization.policies import (
    DEFAULT_POLICY,
    NormalizationPolicy,
    check_allowed,
)

TATWEEL = "\u0640"

ALIF_MAP = {"\u0623": "\u0627", "\u0625": "\u0627", "\u0622": "\u0627", "\u0671": "\u0627"}
HAMZA_MAP = {"\u0624": "\u0621", "\u0626": "\u0621"}
_DECOMPOSED_MARKS = ("\u0653", "\u0654", "\u0655")  # madda, hamza above/below


def nfc(text: str) -> str:
    return unicodedata.normalize("NFC", text)


def nfd(text: str) -> str:
    return unicodedata.normalize("NFD", text)


def remove_diacritics(text: str) -> str:
    return "".join(ch for ch in text if ch not in ARABIC_DIACRITICS)


def remove_tatweel(text: str) -> str:
    return text.replace(TATWEEL, "")


def normalize_alif(text: str) -> str:
    return "".join(ALIF_MAP.get(ch, ch) for ch in text)


def normalize_hamza(text: str) -> str:
    return "".join(HAMZA_MAP.get(ch, ch) for ch in text)


_TRANSFORMS: dict[NormalizationPolicy, Callable[[str], str]] = {
    NormalizationPolicy.NONE: lambda t: t,
    NormalizationPolicy.UNICODE_NFC: nfc,
    NormalizationPolicy.UNICODE_NFD: nfd,
    NormalizationPolicy.REMOVE_DIACRITICS: remove_diacritics,
    NormalizationPolicy.REMOVE_TATWEEL: remove_tatweel,
    NormalizationPolicy.NORMALIZE_ALIF: normalize_alif,
    NormalizationPolicy.NORMALIZE_HAMZA: normalize_hamza,
}

_LOSSY = {
    NormalizationPolicy.REMOVE_DIACRITICS,
    NormalizationPolicy.REMOVE_TATWEEL,
    NormalizationPolicy.NORMALIZE_ALIF,
    NormalizationPolicy.NORMALIZE_HAMZA,
}


@dataclass(frozen=True)
class NormalizationResult:
    original_text: str
    normalized_text: str
    policy: NormalizationPolicy
    profile: str
    changed: bool
    warnings: tuple[str, ...]
    length_before: int
    length_after: int


def _warnings(
    policy: NormalizationPolicy, profile: str, original: str, result: str
) -> tuple[str, ...]:
    changed = original != result
    notes: list[str] = []

    if profile == "quranic" and changed:
        notes.append(
            "Unicode normalization changed Quranic text (combining marks may "
            "have been reordered). Verify the result against the source text."
        )
    if policy in _LOSSY and changed:
        notes.append(
            "This policy removes or merges orthographic distinctions; the "
            "original cannot be recovered from the output alone."
        )
    if policy is NormalizationPolicy.REMOVE_DIACRITICS:
        remaining = sum(1 for ch in result if unicodedata.category(ch).startswith("M"))
        if remaining:
            notes.append(
                f"{remaining} other combining mark(s) were not removed; only "
                "the eight core Arabic diacritics (U+064B..U+0652) are removed."
            )
    if policy in (NormalizationPolicy.NORMALIZE_ALIF, NormalizationPolicy.NORMALIZE_HAMZA):
        if any(mark in result for mark in _DECOMPOSED_MARKS):
            notes.append(
                "Decomposed hamza or madda marks are present and were not "
                "handled; apply unicode_nfc first if composed forms are wanted."
            )
    return tuple(notes)


def normalize(
    text: str,
    policy: "str | NormalizationPolicy" = DEFAULT_POLICY,
    profile: str = "msa",
) -> NormalizationResult:
    """Apply `policy` to `text` for `profile`.

    Raises UnknownPolicyError for an unknown policy, PolicyNotAllowedError
    if the profile does not allow it, and ValueError for an unknown profile.
    """
    parsed = check_allowed(policy, profile)
    output = _TRANSFORMS[parsed](text)
    return NormalizationResult(
        original_text=text,
        normalized_text=output,
        policy=parsed,
        profile=profile,
        changed=output != text,
        warnings=_warnings(parsed, profile, text, output),
        length_before=len(text),
        length_after=len(output),
    )