"""MSA word-stress engine (M4-T07).

Source: Ryding (2005), Chapter 2, Section 7 (Section 7 begins p. 36, owner-supplied).
All rules are unverified. ST-06 is an INFERENCE, not stated by Ryding; it can be
disabled with use_inference=False and every result that depends on it carries a
warning, a step and a flag. ST-05 is scope metadata and never assigns stress.

Not implemented (stated in every result): pause-form nisba (-iyy) stress and
taa marbuuTa pause conversion. Where no stated rule applies the result is
'no_rule_available': a limit of rule coverage, not a claim that the word has
no stress. Pipeline: reader -> syllabification -> weight -> stress. If an
earlier stage fails the result is 'failed' with that stage and its issues.
"""

from collections.abc import Sequence

from app.schemas.phonotactics import PhonotacticIssue, PronunciationForm
from app.schemas.provenance import Provenance, SourceRef
from app.schemas.stress import (
    FailedStage,
    StressResult,
    StressRule,
    StressStep,
    StressSyllable,
)
from app.schemas.syllabification import SyllabificationResult
from app.schemas.syllable import SyllabifiedWord
from app.syllable.representation import syllable_ipa, word_ipa, word_warnings
from app.syllable.syllabifier import (
    syllabify_arabic,
    syllabify_ipa,
    syllabify_sound_ids,
)
from app.syllable.weight import weigh_word

STRESS_MARK = "\u02c8"
DEFAULT_USE_INFERENCE = True

NOTICE = (
    "Stress rules come from Ryding (2005), Chapter 2, Section 7, and are "
    "unverified. They describe MSA read aloud (Eastern norm), not spontaneous "
    "speech and not other varieties."
)
NOT_IMPLEMENTED = [
    "Pause-form nisba (-iyy) stress: not implemented.",
    "Taa marbuuTa pause conversion (stress shift): not implemented.",
]
PAUSE_NOTE = (
    "Pause form: the nisba (-iyy) and taa marbuuTa pause rules are not "
    "implemented, so a word with those endings may be stressed differently "
    "in Ryding's pause-form description."
)
MONO_NOTE = (
    "Monosyllable: no implemented rule applies (ST-01 cannot apply to a "
    "one-syllable word and Ryding states nothing else). This reflects the limits "
    "of the implemented rule coverage; it does not claim the word has no stress."
)
WORDING_NOTE = (
    "OCR-derived fragments with spacing corrected only. Owner to verify against "
    "the printed book."
)
_PAGE = "(page pending; Section 7 begins p. 36, owner-supplied)"


def _src(locator: str) -> Provenance:
    return Provenance(
        evidence_status="source_supported",
        verification="unverified",
        sources=[SourceRef(
            title="A Reference Grammar of Modern Standard Arabic",
            author="Karin C. Ryding", year=2005, locator=locator)],
    )


RULES: tuple[StressRule, ...] = (
    StressRule(
        rule_id="ST-01", kind="assignment", inference=False,
        evidence_type="source_supported",
        title="Final syllable is never stressed",
        description="The final syllable is not stressed; a two-syllable word is "
                    "stressed on its first syllable.",
        condition="Word of two or more syllables, outside the ST-04 case.",
        context="both",
        action="Exclude the final syllable. In a two-syllable word stress the first.",
        source_wording="Stress is never on the final syllable / "
                       "in words of two syllables, stress is on the first",
        wording_note=WORDING_NOTE,
        limitations=["Silent on monosyllables."],
        provenance=_src(f"Chapter 2, Section 7.1.1 {_PAGE}")),
    StressRule(
        rule_id="ST-02", kind="assignment", inference=False,
        evidence_type="source_supported",
        title="Strong penult is stressed",
        description="Stress the penultimate syllable if it is strong (CVC or CVV).",
        condition="The penult (second syllable from the end) is CVC or CVV.",
        context="both",
        action="Stress the penult.",
        source_wording="Stress is on the second syllable from the end / "
                       "if that syllable is strong (CVC or CVV)",
        wording_note=WORDING_NOTE,
        limitations=["Does not name a non-final CVVC or CVCC penult (see ST-06)."],
        provenance=_src(f"Chapter 2, Section 7.1.2 {_PAGE}")),
    StressRule(
        rule_id="ST-03", kind="assignment", inference=False,
        evidence_type="source_supported",
        title="Weak penult: stress the antepenult",
        description="If the penult is weak (CV), stress falls on the antepenult.",
        condition="Word of three or more syllables and the penult is CV.",
        context="both",
        action="Stress the antepenult (third syllable from the end).",
        source_wording="is weak (CV) / falls back to the third syllable from the end",
        wording_note=WORDING_NOTE,
        limitations=["The stated rules never place stress further back than the "
                     "third syllable from the end."],
        provenance=_src(f"Chapter 2, Section 7.1.3 {_PAGE}")),
    StressRule(
        rule_id="ST-04", kind="assignment", inference=False,
        evidence_type="source_supported",
        title="Pause form: final super-strong syllable is stressed",
        description="In pause form a final CVVC or CVCC syllable takes stress; "
                    "otherwise ST-01 to ST-03 apply.",
        condition="Pause form and the final syllable is CVVC or CVCC.",
        context="pause",
        action="Stress the final syllable; otherwise apply ST-01 to ST-03.",
        source_wording="Stress falls on the final syllable of a word / "
                       "if that syllable is a super-strong one",
        wording_note=WORDING_NOTE,
        limitations=["Nisba -iyy and taa marbuuTa pause forms are not implemented.",
                     "Applies literally to a pause-form monosyllable."],
        provenance=_src(f"Chapter 2, Section 7.2 {_PAGE}")),
    StressRule(
        rule_id="ST-05", kind="scope", inference=False,
        evidence_type="source_supported",
        title="Scope: MSA read aloud, Eastern norm",
        description="Stress is counted from the end of the word. The rules describe "
                    "MSA read aloud in the Eastern Arab world.",
        condition="Metadata about every result.",
        context="both",
        action="None. Scope metadata only; it never assigns or modifies stress.",
        source_wording="stress placement is calculated from the end of a word",
        wording_note=WORDING_NOTE,
        limitations=["Not spontaneous speech; not other varieties."],
        provenance=_src("Chapter 2, Section 7 (p. 36, owner-supplied)")),
    StressRule(
        rule_id="ST-06", kind="assignment", inference=True,
        evidence_type="inference", can_disable=True,
        title="Non-final superheavy penult counts as strong (INFERENCE)",
        description="ST-02 names CVC and CVV. A non-final CVVC or CVCC penult in "
                    "pause form is treated as strong. This is NOT stated by Ryding.",
        condition="Pause form, three or more syllables, the penult is a non-final "
                  "CVVC or CVCC, and the final syllable is not superheavy.",
        context="pause",
        action="Treat the penult as strong and stress it, with a warning.",
        inference_reasoning=(
            "ST-02 lists CVC and CVV as strong. Ryding classes CVVC and CVCC as "
            "'super-strong', a heavier class, and does not discuss them in "
            "non-final position. Treating them as strong extends ST-02 beyond its "
            "stated wording."),
        limitations=["Not stated by Ryding.",
                     "Ryding says super-strong syllables occur primarily word-finally.",
                     "Disable with use_inference=False to get no_rule_available."],
        provenance=Provenance(
            evidence_status="generalization", verification="unverified",
            notes="Inference. Needs owner confirmation; never described as stated "
                  "by Ryding.")),
)
_BY_ID = {r.rule_id: r for r in RULES}


def list_rules() -> list[StressRule]:
    return list(RULES)


def get_rule(rule_id: str) -> StressRule | None:
    return _BY_ID.get(rule_id)


def _step(rule_id: str, message: str) -> StressStep:
    r = _BY_ID[rule_id]
    return StressStep(rule_id=rule_id, message=message, inference=r.inference,
                      verification=r.provenance.verification)


def _from_end(index: int, n: int) -> str:
    return {1: "last", 2: "second from the end", 3: "third from the end"}.get(
        n - index, f"{n - index}th from the end")


def failed_stage(issues: Sequence[PhonotacticIssue]) -> FailedStage:
    """Pipeline stage that produced the first error issue."""
    for i in issues:
        if i.severity == "error":
            if i.code.startswith("PT-"):
                return "phonotactics"
            if i.code.startswith("SY-"):
                return "syllabification"
            return "input"
    return "input"


def _penult_reasons(n: int, penult: int, why: str) -> dict[int, str]:
    out = {}
    for i in range(n):
        if i == penult:
            out[i] = f"Stressed: {why}"
        elif i == n - 1:
            out[i] = "Not stressed: the final syllable is never stressed (ST-01)."
        else:
            out[i] = "Not stressed: the penult takes stress (ST-02)."
    return out


def _build(word, form, kind, text, ids, issues, extra_warnings,
           use_inference) -> StressResult:
    weights = weigh_word(word)
    n = len(word.syllables)
    wt = [s.weight for s in weights.syllables]
    last = n - 1
    steps: list[StressStep] = []
    warnings = list(extra_warnings)
    notes = list(NOT_IMPLEMENTED)
    if form == "pause":
        notes.append(PAUSE_NOTE)
    reasons: dict[int, str] = {}
    stressed: int | None = None
    rule_id: str | None = None
    inference_applied = False

    if form == "pause" and wt[last] == "superheavy":
        stressed, rule_id = last, "ST-04"
        steps.append(_step("ST-04", "Pause form: the final syllable is superheavy "
                           f"({word.syllables[last].pattern}), so it takes stress."))
        for i in range(last):
            reasons[i] = "Not stressed: a final superheavy syllable takes stress (ST-04)."
        reasons[last] = "Stressed: final super-strong syllable in pause form (ST-04)."
    elif n == 1:
        notes.append(MONO_NOTE)
        reasons[0] = "No stress assigned: no implemented rule applies to this monosyllable."
    elif n == 2:
        stressed, rule_id = 0, "ST-01"
        steps.append(_step("ST-01", "Two-syllable word: stress the first syllable; "
                           "the final syllable is never stressed."))
        reasons[0] = "Stressed: first syllable of a two-syllable word (ST-01)."
        reasons[1] = "Not stressed: the final syllable is never stressed (ST-01)."
    else:
        steps.append(_step("ST-01", "The final syllable is excluded from stress."))
        penult = n - 2
        pattern = word.syllables[penult].pattern
        if wt[penult] == "heavy":
            stressed, rule_id = penult, "ST-02"
            steps.append(_step("ST-02", f"The penult is heavy ({pattern}), i.e. "
                               "strong, so it takes stress."))
            reasons = _penult_reasons(n, penult, "strong penult (ST-02).")
        elif wt[penult] == "superheavy":
            if use_inference:
                stressed, rule_id = penult, "ST-02"
                inference_applied = True
                steps.append(_step(
                    "ST-06", f"INFERENCE, not stated by Ryding: the penult is a "
                    f"non-final superheavy syllable ({pattern}); it is treated as "
                    "strong, so ST-02 places stress on it."))
                warnings.append(
                    "Stress relies on inference ST-06: Ryding does not address a "
                    "non-final superheavy penult.")
                reasons = _penult_reasons(
                    n, penult,
                    "penult treated as strong by inference ST-06 (not stated by Ryding).")
            else:
                steps.append(_step(
                    "ST-06", "The penult is a non-final superheavy syllable; the "
                    "inference ST-06 is disabled (use_inference=False), so it is "
                    "not applied."))
                warnings.append(
                    "The penult is a non-final superheavy syllable. ST-02 does not "
                    "name it and inference ST-06 is disabled, so no stress is assigned.")
                notes.append("No source-stated rule covers a non-final CVVC or CVCC penult.")
                reasons = {i: "No stress assigned: no source-stated rule covers the "
                              "non-final superheavy penult (ST-06 disabled)."
                           for i in range(n)}
        else:
            stressed, rule_id = n - 3, "ST-03"
            steps.append(_step("ST-03", f"The penult is light ({pattern}), so stress "
                               "falls on the antepenult."))
            for i in range(n):
                if i == stressed:
                    reasons[i] = "Stressed: antepenult, because the penult is weak (ST-03)."
                elif i == last:
                    reasons[i] = "Not stressed: the final syllable is never stressed (ST-01)."
                elif i == penult:
                    reasons[i] = "Not stressed: the penult is weak (CV) (ST-03)."
                else:
                    reasons[i] = ("Not stressed: stress is counted from the word end "
                                  f"and falls on the {_from_end(stressed, n)} syllable.")

    if form == "pause" and stressed is not None and rule_id != "ST-04":
        steps.append(_step("ST-04", "Pause form, but the final syllable is not "
                           "superheavy, so ST-01 to ST-03 apply."))

    syllables = [
        StressSyllable(index=s.index, position=s.position, pattern=s.pattern,
                       weight=wt[i], stressed=(i == stressed), reason=reasons[i])
        for i, s in enumerate(word.syllables)
    ]
    marked = ".".join(
        (STRESS_MARK if i == stressed else "") + syllable_ipa(s)
        for i, s in enumerate(word.syllables)
    ) if stressed is not None else None
    return StressResult(
        status="assigned" if stressed is not None else "no_rule_available",
        input_kind=kind, input_text=text, form=form, sound_ids=list(ids), word=word,
        ipa=word_ipa(word), marked_ipa=marked, stressed_index=stressed,
        rule_id=rule_id, syllables=syllables, steps=steps, issues=list(issues),
        warnings=warnings, inference_enabled=use_inference,
        decided_by_inference=inference_applied,
        inference_rules_used=["ST-06"] if inference_applied else [],
        not_implemented=list(NOT_IMPLEMENTED), notes=notes, notice=NOTICE,
        all_rules_unverified=all(
            r.provenance.verification == "unverified" for r in RULES),
    )


def stress_syllabification(res: SyllabificationResult,
                           use_inference: bool = DEFAULT_USE_INFERENCE) -> StressResult:
    if not res.success:
        stage = failed_stage(res.issues)
        return StressResult(
            status="failed", input_kind=res.input_kind, input_text=res.input_text,
            form=res.form, sound_ids=list(res.sound_ids), issues=list(res.issues),
            failed_stage=stage, inference_enabled=use_inference,
            not_implemented=list(NOT_IMPLEMENTED),
            notes=[f"The pipeline stopped at the '{stage}' stage, so no stress was "
                   "assigned."],
            notice=NOTICE)
    return _build(res.word, res.form, res.input_kind, res.input_text,
                  res.sound_ids, res.issues, res.warnings, use_inference)


def _check_form(form: str) -> None:
    if form not in ("full", "pause"):
        raise ValueError("form must be 'full' or 'pause'.")


def stress_word(word: SyllabifiedWord,
                use_inference: bool = DEFAULT_USE_INFERENCE) -> StressResult:
    return _build(word, word.form, "sound_ids", None, word.sound_ids, [],
                  word_warnings(word), use_inference)


def stress_sound_ids(sound_ids: Sequence[str], form: PronunciationForm = "full",
                     use_inference: bool = DEFAULT_USE_INFERENCE) -> StressResult:
    _check_form(form)
    return stress_syllabification(syllabify_sound_ids(sound_ids, form), use_inference)


def stress_ipa(text: str, form: PronunciationForm = "full",
               use_inference: bool = DEFAULT_USE_INFERENCE) -> StressResult:
    _check_form(form)
    return stress_syllabification(syllabify_ipa(text, form), use_inference)


def stress_arabic(text: str, form: PronunciationForm = "full",
                  use_inference: bool = DEFAULT_USE_INFERENCE) -> StressResult:
    _check_form(form)
    return stress_syllabification(syllabify_arabic(text, form), use_inference)
