"""Provisional contrast data (M3.5).

STATUS: no contrast here is source-checked. The example words are CANDIDATES
proposed during development and must be checked in a dictionary. Nothing is
claimed to be a phonemic contrast.

Source verification needed before M3 completes: every example below, and
the choice of contrasts.
"""

from app.schemas.contrast import (
    ContrastExample,
    ContrastRecord,
    ContrastStatusDefinition,
)
from app.schemas.provenance import Provenance

NOTICE = (
    "Provisional contrasts. Example words are unverified candidates, and a "
    "feature difference is not automatically a phonemic contrast."
)

STATUS_DEFINITIONS: tuple[ContrastStatusDefinition, ...] = (
    ContrastStatusDefinition(
        status="verified_minimal_pair", label="Verified minimal pair",
        description="Examples checked against a source.",
    ),
    ContrastStatusDefinition(
        status="unverified_example", label="Unverified example",
        description="Candidate example words that have not been checked.",
    ),
    ContrastStatusDefinition(
        status="no_example", label="No example",
        description="A feature difference with no example word proposed yet.",
    ),
)

_EX_NOTE = "Candidate example proposed during development; check in a dictionary."
_REC_NOTE = "Feature difference only. No phonemic claim is made without a checked example."


def _example(wa, ia, ga, wb, ib, gb) -> ContrastExample:
    return ContrastExample(
        word_a=wa, ipa_a=ia, gloss_a=ga, word_b=wb, ipa_b=ib, gloss_b=gb,
        provenance=Provenance(
            evidence_status="hypothesis", verification="unverified", notes=_EX_NOTE
        ),
    )


def _contrast(name, a, b, explanation, examples=()) -> ContrastRecord:
    return ContrastRecord(
        contrast_id=f"msa-contrast-{name}",
        profile="msa",
        sound_a_id=a,
        sound_b_id=b,
        kind="feature_difference_only",
        status="unverified_example" if examples else "no_example",
        examples=list(examples),
        explanation=explanation,
        provenance=Provenance(
            evidence_status="generalization", verification="unverified", notes=_REC_NOTE
        ),
    )


CONTRASTS: tuple[ContrastRecord, ...] = (
    _contrast(
        "t_vs_t_emph", "msa-c-t", "msa-c-t_emph",
        "Plain and emphatic stop; they differ in pharyngealization.",
        [_example("\u062a\u064a\u0646", "ti\u02d0n", "fig",
                  "\u0637\u064a\u0646", "t\u02e4i\u02d0n", "mud")],
    ),
    _contrast(
        "s_vs_s_emph", "msa-c-s", "msa-c-s_emph",
        "Plain and emphatic fricative; they differ in pharyngealization.",
        [_example("\u0633\u064a\u0641", "sajf", "sword",
                  "\u0635\u064a\u0641", "s\u02e4ajf", "summer")],
    ),
    _contrast(
        "k_vs_q", "msa-c-k", "msa-c-q",
        "Two voiceless stops that differ only in place: velar and uvular.",
        [_example("\u0643\u0644\u0628", "kalb", "dog",
                  "\u0642\u0644\u0628", "qalb", "heart")],
    ),
    _contrast(
        "s_vs_z", "msa-c-s", "msa-c-z",
        "Two alveolar fricatives that differ only in voicing.",
        [_example("\u0633\u0648\u0631", "su\u02d0r", "wall",
                  "\u0632\u0648\u0631", "zu\u02d0r", "falsehood")],
    ),
    _contrast(
        "hha_vs_h", "msa-c-hha", "msa-c-h",
        "Two voiceless fricatives that differ only in place: pharyngeal and glottal.",
        [_example("\u062d\u0631\u0645", "\u0127aram", "sanctuary",
                  "\u0647\u0631\u0645", "haram", "pyramid")],
    ),
    _contrast(
        "a_short_vs_a_long", "msa-v-a_short", "msa-v-a_long",
        "Short and long /a/ differ in phonological length. No example word "
        "has been proposed yet.",
    ),
)


def search_contrasts(
    *,
    sound_id: str | None = None,
    status: str | None = None,
    profile: str | None = None,
) -> list[ContrastRecord]:
    return [
        c for c in CONTRASTS
        if (sound_id is None or sound_id in (c.sound_a_id, c.sound_b_id))
        and (status is None or c.status == status)
        and (profile is None or c.profile == profile)
    ]