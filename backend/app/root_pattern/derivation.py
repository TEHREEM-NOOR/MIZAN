"""M5-T3 generation of derived stems (MSA). All output is UNVERIFIED.

Calls the T2 combiner for each stem type. Generation only; recognition is a
separate module. Measures with a different arity are skipped; catalogue-only
and not-established measures are listed in `skipped`.
"""

from typing import get_args

from app.root_pattern.combination import NOTICE, combine
from app.root_pattern.measures import list_measures
from app.schemas.root_pattern import Root, StemType, ValidationIssue
from app.schemas.root_pattern_analysis import (
    GenerationEntry, GenerationReport, GenerationSummary,
)

STEM_TYPES: tuple[str, ...] = get_args(StemType)

# Imperative voice 'active' is an engineering assumption (imperative is
# derived from the imperfective active template).
FEATURES: dict[str, dict[str, str]] = {
    "perfective_active": {"aspect": "perfective", "voice": "active"},
    "perfective_passive": {"aspect": "perfective", "voice": "passive"},
    "imperfective_active": {"aspect": "imperfective", "voice": "active"},
    "imperfective_passive": {"aspect": "imperfective", "voice": "passive"},
    "imperative": {"mood": "imperative", "voice": "active"},
}


def generate_measure(
    root: Root,
    measure_id: str,
    *,
    lexical_vowel: str | None = None,
    acknowledge_unverified: bool = False,
) -> GenerationReport:
    entries = [
        GenerationEntry(
            stem_type=stem_type,
            features=dict(FEATURES[stem_type]),
            result=combine(
                root, measure_id, stem_type,
                lexical_vowel=lexical_vowel,
                acknowledge_unverified=acknowledge_unverified,
            ),
        )
        for stem_type in STEM_TYPES
    ]
    return GenerationReport(root=root, measure_id=measure_id, entries=entries, notice=NOTICE)


def generate_all_measures(
    root: Root,
    *,
    lexical_vowel_for_i: str | None = None,
    acknowledge_unverified: bool = False,
) -> GenerationSummary:
    reports: list[GenerationReport] = []
    skipped: list[ValidationIssue] = []
    for entry in list_measures():
        measure_id = entry.definition.measure_id
        if entry.msa_status == "not_established":
            skipped.append(ValidationIssue(
                code="NOT_ESTABLISHED_FOR_MSA", severity="warning",
                message=f"Measure {measure_id} skipped: not established for MSA."))
            continue
        if not entry.definition.templates:
            skipped.append(ValidationIssue(
                code="CATALOGUE_ONLY", severity="warning",
                message=f"Measure {measure_id} skipped: no template is encoded."))
            continue
        if entry.definition.arity != root.arity:
            continue
        reports.append(generate_measure(
            root, measure_id,
            lexical_vowel=lexical_vowel_for_i if measure_id == "I" else None,
            acknowledge_unverified=acknowledge_unverified))
    return GenerationSummary(root=root, reports=reports, skipped=skipped, notice=NOTICE)