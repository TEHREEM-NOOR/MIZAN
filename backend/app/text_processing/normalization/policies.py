"""Normalization policy definitions and profile rules (M2.4).

Every policy is explicit, named and documented. Nothing is applied unless
the caller asks for it. The default policy is "none".

Profile contract:
- "msa" allows every policy.
- "quranic" allows only none, unicode_nfc and unicode_nfd. The other
  policies remove or merge marks and letters, which can destroy
  information in Quranic text, so they are REJECTED (not silently applied).
"""

from dataclasses import dataclass
from enum import Enum


class NormalizationPolicy(str, Enum):
    NONE = "none"
    UNICODE_NFC = "unicode_nfc"
    UNICODE_NFD = "unicode_nfd"
    REMOVE_DIACRITICS = "remove_diacritics"
    REMOVE_TATWEEL = "remove_tatweel"
    NORMALIZE_ALIF = "normalize_alif"
    NORMALIZE_HAMZA = "normalize_hamza"


DEFAULT_POLICY = NormalizationPolicy.NONE
SUPPORTED_PROFILES = ("msa", "quranic")


class UnknownPolicyError(ValueError):
    """The policy identifier is not one of the supported policies."""


class PolicyNotAllowedError(ValueError):
    """The policy is not allowed for the selected profile."""


@dataclass(frozen=True)
class PolicyInfo:
    policy: NormalizationPolicy
    kind: str  # "identity", "unicode" or "orthographic"
    description: str
    changes: str
    preserves: str
    reason: str
    suitable_for_msa: bool
    suitable_for_quranic: bool
    limitations: str


_N = NormalizationPolicy

POLICY_INFO: dict[NormalizationPolicy, PolicyInfo] = {
    _N.NONE: PolicyInfo(
        _N.NONE, "identity",
        "Preserve the input exactly.",
        "Nothing.",
        "Every code point and its order.",
        "Default. Lets later engines see the text as written.",
        True, True,
        "None.",
    ),
    _N.UNICODE_NFC: PolicyInfo(
        _N.UNICODE_NFC, "unicode",
        "Unicode canonical composition (NFC).",
        "Reorders combining marks into canonical order and composes "
        "sequences such as alif + madda into one code point.",
        "Letters, marks and meaning at the Unicode level.",
        "Make canonically equivalent strings compare as equal.",
        True, True,
        "Not Arabic orthographic normalization. Mark order can change, which "
        "matters for Quranic text, so a warning is issued when it changes.",
    ),
    _N.UNICODE_NFD: PolicyInfo(
        _N.UNICODE_NFD, "unicode",
        "Unicode canonical decomposition (NFD).",
        "Reorders combining marks and splits composed characters, for "
        "example alef with hamza above into alef + hamza mark.",
        "Letters, marks and meaning at the Unicode level.",
        "Inspect or compare strings in fully decomposed form.",
        True, True,
        "After NFD, hamza and madda forms become separate marks, so "
        "normalize_alif will no longer match them.",
    ),
    _N.REMOVE_DIACRITICS: PolicyInfo(
        _N.REMOVE_DIACRITICS, "orthographic",
        "Remove the eight core Arabic diacritics (U+064B..U+0652).",
        "Fatha, damma, kasra, sukun, shadda and the three tanwin marks.",
        "Letters, tatweel, superscript alef, Quranic signs and other marks.",
        "Compare vocalized text with unvocalized spelling.",
        True, False,
        "Loses vowel and gemination information. Other marks stay, and a "
        "warning reports them. Unsuitable for Quranic text.",
    ),
    _N.REMOVE_TATWEEL: PolicyInfo(
        _N.REMOVE_TATWEEL, "orthographic",
        "Remove the tatweel (kashida) character U+0640.",
        "Only U+0640.",
        "All letters and marks.",
        "Tatweel is a typographic elongation, not a letter.",
        True, False,
        "Tatweel can carry marks in some Quranic texts, so it is not "
        "allowed for the Quranic profile.",
    ),
    _N.NORMALIZE_ALIF: PolicyInfo(
        _N.NORMALIZE_ALIF, "orthographic",
        "Map alif variants to plain alif.",
        "U+0623, U+0625, U+0622 and U+0671 become U+0627.",
        "Hamza on waw/ya, standalone hamza, alif maksura, ta marbuta.",
        "Common spelling normalization for matching.",
        True, False,
        "Merges distinct letters and drops hamza and madda information. "
        "Does not touch decomposed hamza marks (apply unicode_nfc first "
        "if needed). Not the same as hamza normalization.",
    ),
    _N.NORMALIZE_HAMZA: PolicyInfo(
        _N.NORMALIZE_HAMZA, "orthographic",
        "Map hamza carriers on waw and ya to standalone hamza.",
        "U+0624 and U+0626 become U+0621.",
        "Alif forms, alif maksura, ta marbuta.",
        "Unify hamza spelling variants for matching.",
        True, False,
        "Loses the carrier letter, which reflects orthographic rules. "
        "Not the same as alif normalization.",
    ),
}


def parse_policy(value: "str | NormalizationPolicy") -> NormalizationPolicy:
    try:
        return NormalizationPolicy(value)
    except ValueError:
        raise UnknownPolicyError(
            f"Unknown normalization policy: {value!r}."
        ) from None


def get_policy_info(policy: "str | NormalizationPolicy") -> PolicyInfo:
    return POLICY_INFO[parse_policy(policy)]


def _check_profile(profile: str) -> None:
    if profile not in SUPPORTED_PROFILES:
        raise ValueError(f"Unknown profile: {profile!r}.")


def is_allowed(policy: "str | NormalizationPolicy", profile: str) -> bool:
    _check_profile(profile)
    info = get_policy_info(policy)
    return info.suitable_for_quranic if profile == "quranic" else info.suitable_for_msa


def allowed_policies(profile: str) -> list[NormalizationPolicy]:
    """Policies allowed for `profile`, in definition order."""
    _check_profile(profile)
    return [p for p in NormalizationPolicy if is_allowed(p, profile)]


def check_allowed(policy: "str | NormalizationPolicy", profile: str) -> NormalizationPolicy:
    """Return the parsed policy, or raise if it is not allowed for `profile`."""
    parsed = parse_policy(policy)
    if not is_allowed(parsed, profile):
        raise PolicyNotAllowedError(
            f"Policy '{parsed.value}' is not allowed for the '{profile}' profile."
        )
    return parsed