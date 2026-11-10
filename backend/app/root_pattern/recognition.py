"""M5-T3 recognition of derived stems (MSA). All output is UNVERIFIED.

Narrow by design: fully vocalized single words in the engine's own rendering.
Each template match is verified by regenerating through combine(); a candidate
is kept only if the regenerated surface equals the input.
"""

import re

from app.root_pattern.combination import (
    DAMMA, EPENTHETIC_PREFIX, FATHA, KASRA, NOTICE, SHADDA, _LONG, _SHORT, combine,
)
from app.root_pattern.derivation import FEATURES
from app.root_pattern.measures import list_measures, template_notation
from app.schemas.root_pattern import Root, StemTemplate, ValidationIssue
from app.schemas.root_pattern_analysis import (
    AnalysisCandidate, AnalysisResult, RejectedCandidate,
)

_LETTER = "[\u0621-\u063a\u0641-\u064a]"   # Arabic letters, no tatweel
_DIACRITICS = frozenset("\u064b\u064c\u064d\u064e\u064f\u0650\u0651\u0652")
_LEX_BACK = {FATHA: "a", KASRA: "i", DAMMA: "u"}


def _compile(template: StemTemplate, prefixed: bool) -> re.Pattern[str]:
    parts: list[str] = []
    seen: set[int] = set()
    for el in template.elements:
        if el.kind == "radical":
            i = el.radical_index
            if i in seen:
                parts.append(f"(?P=r{i})")
            else:
                parts.append(f"(?P<r{i}>{_LETTER})")
                seen.add(i)
            if el.geminate:
                parts.append(re.escape(SHADDA))
        elif el.kind == "vowel":
            if el.vowel == "lexical":
                parts.append(f"(?P<lex>[{FATHA}{KASRA}{DAMMA}])")
            elif el.vowel in _SHORT:
                parts.append(re.escape(_SHORT[el.vowel]))
            else:
                parts.append(re.escape(_LONG[el.vowel]))
        elif el.kind == "affix":
            parts.append(re.escape(el.affix))
        else:
            parts.append(re.escape(el.consonant))
    prefix = re.escape(EPENTHETIC_PREFIX) if prefixed else ""
    return re.compile("^" + prefix + "".join(parts) + "$")


def _fail(text: str, code: str, message: str,
          rejected: list[RejectedCandidate] | None = None) -> AnalysisResult:
    return AnalysisResult(
        success=False, input=text, rejected=rejected or [],
        issues=[ValidationIssue(code=code, message=message)], notice=NOTICE)


def analyze(text: str, *, acknowledge_unverified: bool = False) -> AnalysisResult:
    if not acknowledge_unverified:
        return _fail(text, "UNVERIFIED_NOT_ACKNOWLEDGED",
                     "All templates are unverified; pass acknowledge_unverified=True to proceed.")
    if not text or not text.strip():
        return _fail(text, "EMPTY_INPUT", "No text was given.")
    if any(ch.isspace() for ch in text):
        return _fail(text, "INPUT_NOT_SINGLE_WORD", "Recognition accepts one word at a time.")
    if not any(ch in _DIACRITICS for ch in text):
        return _fail(text, "UNVOCALIZED_INPUT_UNSUPPORTED",
                     "Only fully vocalized input is supported; unvocalized analysis is not implemented.")

    candidates: list[AnalysisCandidate] = []
    rejected: list[RejectedCandidate] = []
    seen: set[tuple] = set()

    for entry in list_measures():
        measure_id = entry.definition.measure_id
        if entry.msa_status == "not_established":
            continue
        for stem_type, template in entry.definition.templates.items():
            prefixed = any(o.operation == "initial_epenthesis" and stem_type in o.stem_types
                           for o in entry.surface_operations)
            match = _compile(template, prefixed).match(text)
            if match is None:
                continue
            radicals = [match.group(f"r{i}") for i in range(1, entry.definition.arity + 1)]
            lexical = _LEX_BACK.get(match.groupdict().get("lex"))
            try:
                root = Root(radicals=radicals)
            except ValueError as exc:
                rejected.append(RejectedCandidate(
                    measure_id=measure_id, stem_type=stem_type,
                    code="INVALID_ROOT", message=str(exc)))
                continue
            result = combine(root, measure_id, stem_type,
                             lexical_vowel=lexical, acknowledge_unverified=True)
            if not result.success:
                issue = next(i for i in result.issues if i.severity == "error")
                rejected.append(RejectedCandidate(
                    measure_id=measure_id, stem_type=stem_type,
                    code=issue.code, message=issue.message))
                continue
            if result.stem.surface != text:
                rejected.append(RejectedCandidate(
                    measure_id=measure_id, stem_type=stem_type,
                    code="ROUND_TRIP_MISMATCH",
                    message="Regenerated surface form differs from the input."))
                continue
            key = (tuple(radicals), measure_id, stem_type, lexical)
            if key in seen:
                continue
            seen.add(key)
            candidates.append(AnalysisCandidate(
                root=result.stem.root, measure_id=measure_id, stem_type=stem_type,
                lexical_vowel=lexical, surface=text, features=dict(FEATURES[stem_type]),
                explanation=(
                    f"Matched template {template_notation(template)} of measure {measure_id} "
                    f"({stem_type}); verified by regenerating the form from the root. "
                    "Unverified: the template is not source-checked.")))

    if not candidates:
        if rejected:
            return _fail(text, "NO_SUPPORTED_ANALYSIS",
                         "Templates matched but every candidate was rejected; see 'rejected'.",
                         rejected)
        return _fail(text, "NO_MATCHING_TEMPLATE",
                     "No encoded template matches this form. This is not evidence that the "
                     "word is invalid: coverage is limited to the encoded templates.")

    issues = [ValidationIssue(code="UNVERIFIED_OUTPUT", severity="warning", message=NOTICE)]
    ambiguous = len(candidates) > 1
    if ambiguous:
        issues.append(ValidationIssue(
            code="AMBIGUOUS_ANALYSIS", severity="warning",
            message=f"{len(candidates)} analyses fit this form; none is preferred."))
    return AnalysisResult(success=True, input=text, candidates=candidates, rejected=rejected,
                          ambiguous=ambiguous, issues=issues, notice=NOTICE)