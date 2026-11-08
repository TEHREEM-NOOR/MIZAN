"""Provisional allophone and phonetic-variant data (M3.4).

STATUS: nothing here is a source-checked rule. The profile_specific
records restate the realizations already stored on the consonants.
The unimplemented record only marks a gap; nothing is modeled.

Source verification needed before M3 completes: every record below.
"""

from app.schemas.allophone import AllophoneRecord, StatusDefinition
from app.schemas.provenance import Provenance

NOTICE = (
    "Provisional records. A dialectal variant is not automatically an "
    "allophone, and no documented (source-checked) rule exists yet."
)

STATUS_DEFINITIONS: tuple[StatusDefinition, ...] = (
    StatusDefinition(
        status="documented_rule", label="Documented rule",
        description="A relationship backed by a checked source, with a stated condition.",
    ),
    StatusDefinition(
        status="profile_specific", label="Profile-specific observation",
        description="Seen in some varieties; not claimed for all of MSA.",
    ),
    StatusDefinition(
        status="hypothesis", label="Hypothesis",
        description="Proposed but not established.",
    ),
    StatusDefinition(
        status="unimplemented", label="Unimplemented",
        description="A topic acknowledged but not modeled.",
    ),
)

_VARIANT_NOTE = (
    "Dialectal variant: it differs between varieties, so it is not "
    "complementary distribution within one variety. Needs a source."
)


def _variant(name: str, phoneme_id: str, phonetic: str, explanation: str) -> AllophoneRecord:
    return AllophoneRecord(
        allophone_id=f"msa-allo-{name}",
        phoneme_id=phoneme_id,
        phonetic=phonetic,
        kind="dialectal_variant",
        status="profile_specific",
        profile="msa",
        explanation=explanation,
        provenance=Provenance(
            evidence_status="profile_specific",
            verification="unverified",
            notes=_VARIANT_NOTE,
        ),
    )


ALLOPHONES: tuple[AllophoneRecord, ...] = (
    _variant("j_fricative", "msa-c-j", "\u0292",
             "Fricative realization of the phoneme written jeem in some varieties."),
    _variant("j_velar_stop", "msa-c-j", "\u0261",
             "Voiced velar stop realization of jeem in some varieties."),
    _variant("q_glottal_stop", "msa-c-q", "\u0294",
             "Glottal stop realization of qaf in some varieties."),
    _variant("q_voiced_velar_stop", "msa-c-q", "\u0261",
             "Voiced velar stop realization of qaf in some varieties."),
    AllophoneRecord(
        allophone_id="msa-allo-emphatic_vowel_coloring",
        phoneme_id="msa-c-t_emph",
        kind="unspecified",
        status="unimplemented",
        profile="msa",
        condition="Vowels adjacent to emphatic consonants",
        explanation=(
            "Listed as a topic to consider. No source has been checked "
            "and nothing is modeled."
        ),
        provenance=Provenance(
            evidence_status="engineering_assumption",
            verification="unverified",
            notes="Placeholder marking a gap, not a claim.",
        ),
    ),
)


def search_allophones(
    *,
    phoneme_id: str | None = None,
    status: str | None = None,
    profile: str | None = None,
) -> list[AllophoneRecord]:
    return [
        a for a in ALLOPHONES
        if (phoneme_id is None or a.phoneme_id == phoneme_id)
        and (status is None or a.status == status)
        and (profile is None or a.profile == profile)
    ]