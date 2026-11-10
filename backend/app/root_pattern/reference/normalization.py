"""Mechanical, orthographic normalization with an explicit diff (Decision 1).

Policy MZN-NORM-1 makes NO linguistic judgement:

  N1  duplicate_mark_removal  A run of the SAME combining mark repeated on one
      letter (two fathas, two sukuns, two shaddas) is reduced to one.

Anything else that looks wrong is DETECTED and reported in
`normalization_diff.unresolved`, but the text is left as it is:

  conflicting_short_vowels  two different short vowels on one letter. Which
      one is meant is a linguistic question, so no choice is made.

The source string is never changed; it is stored beside the result.
"""

import difflib
from dataclasses import dataclass

from app.schemas.root_pattern_reference import (
    COMBINING_MARKS,
    SHORT_VOWEL_MARKS,
    CharOp,
    FormValue,
    NormalizationDiff,
    NormalizationStep,
)

POLICY_ID = "MZN-NORM-1"
RULE_DUPLICATE_MARK = "N1-duplicate_mark_removal"


def clusters(text: str) -> list[tuple[str, list[str]]]:
    """Split into (base character, [combining marks]) clusters."""
    out: list[tuple[str, list[str]]] = []
    for ch in text:
        if ch in COMBINING_MARKS and out:
            out[-1][1].append(ch)
        else:
            out.append((ch, []))
    return out


def _dedupe_marks(text: str) -> str:
    result: list[str] = []
    for base, marks in clusters(text):
        kept: list[str] = []
        for mark in marks:
            if not kept or kept[-1] != mark:
                kept.append(mark)
        result.append(base + "".join(kept))
    return "".join(result)


def detect_unresolved(text: str) -> list[str]:
    """Anomalies that are reported but never changed."""
    found: list[str] = []
    for index, (base, marks) in enumerate(clusters(text)):
        shorts = [m for m in marks if m in SHORT_VOWEL_MARKS]
        if len(set(shorts)) > 1:
            codes = " ".join(f"U+{ord(m):04X}" for m in marks)
            found.append(
                f"conflicting_short_vowels at cluster {index} (letter U+{ord(base):04X}): "
                f"marks {codes}; not resolved")
    return found


def char_ops(source: str, normalized: str) -> list[CharOp]:
    ops: list[CharOp] = []
    matcher = difflib.SequenceMatcher(None, source, normalized, autojunk=False)
    for tag, i1, i2, j1, j2 in matcher.get_opcodes():
        if tag == "equal":
            continue
        ops.append(CharOp(
            op={"delete": "delete", "insert": "insert", "replace": "replace"}[tag],
            source_start=i1, source_end=i2,
            source_text=source[i1:i2], normalized_text=normalized[j1:j2]))
    return ops


@dataclass(frozen=True)
class NormalizationResult:
    normalized: str
    diff: NormalizationDiff


def normalize(source_form: str) -> NormalizationResult:
    steps: list[NormalizationStep] = []
    current = source_form
    deduped = _dedupe_marks(current)
    if deduped != current:
        steps.append(NormalizationStep(rule_id=RULE_DUPLICATE_MARK, before=current, after=deduped))
        current = deduped
    diff = NormalizationDiff(
        policy_id=POLICY_ID,
        steps=steps,
        char_ops=char_ops(source_form, current) if steps else [],
        unresolved=detect_unresolved(current),
    )
    return NormalizationResult(normalized=current, diff=diff)


def make_form_value(source_form: str, qualifier: str | None = None) -> FormValue:
    result = normalize(source_form)
    return FormValue(
        source_form=source_form,
        normalized_form=result.normalized,
        normalization_diff=result.diff,
        qualifier=qualifier,
    )