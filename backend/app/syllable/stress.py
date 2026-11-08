"""MSA word-stress engine (M4-T07).

Source: Ryding (2005), Chapter 2, Section 7 (stress begins p. 36 per owner).
All rules are unverified. ST-06 is an inference. Stress is assigned only
where the stated rules apply; otherwise the result says no rule is available.
Consumes syllables (T04/T05) and weight classes (T06). Phonological only.
"""

from collections.abc import Sequence

from app.schemas.phonotactics import PronunciationForm
from app.schemas.provenance import Provenance, SourceRef
from app.schemas.stress import StressResult, StressRule, StressStep, StressSyllable
from app.schemas.syllabification import InputKind, SyllabificationResult
from app.schemas.syllable import SyllabifiedWord
from app.syllable.input_reader import read_arabic, read_ipa  # noqa: F401
from app.syllable.representation import syllable_ipa, word_ipa, word_warnings
from app.syllable.syllabifier import (
    syllabify_arabic,
    syllabify_ipa,
    syllabify_sound_ids,
)
from app.syllable.weight import weigh_word

STRESS_MARK = "\u02c8"

NOTICE = (
    "Stress rules come from Ryding (2005), Chapter 2, Section 7, and are "
    "unverified. They describe MSA read aloud (Eastern norm), not spontaneous "
    "speech and not other varieties."
)
NOT_IMPLEMENTED = [
    "Pause-form nisba (-iyy) stress: not implemented.",
    "Taa marbuuTa pause conversion (stress shift): not implemented.",
]


def _src(locator: str) -> Provenance:
    return Provenance(
        evidence_status="source_supported",
        verification="unverified",
        sources=[SourceRef(
            title="A Reference Grammar of Modern Standard Arabic",
            author="Karin C. Ryding", year=2005, locator=locator)],
    )


def _inf(note: str) -> Provenance:
    return Provenance(evidence_status="generalization",
                      verification="unverified", notes=note)


RULES: tuple[StressRule, ...] = (
    StressRule(
        rule_id="ST-01", kind="assignment", inference=False,
        title="Final syllable is never stressed (full form)",
        description="In full form the final syllable is not stressed; a "
                    "two-syllable word is stressed on its first syllable.",
        provenance=_src("Chapter 2, Section 7.1.1 (page pending; Section 7 starts p. 36)")),
    StressRule(
        rule_id="ST-02", kind="assignment", inference=False,
        title="Strong penult is stressed",
        description="Stress the penultimate syllable if it is strong (CVC or CVV).",
        provenance=_src("Chapter 2, Section 7.1.2 (page pending)")),
    StressRule(
        rule_id="ST-03", kind="assignment", inference=False,
        title="Weak penult: stress the antepenult",
        description="If the penultimate syllable is weak (CV), stress the "
                    "antepenultimate syllable.",
        provenance=_src("Chapter 2, Section 7.1.3 (page pending)")),
    StressRule(
        rule_id="ST-04", kind="assignment", inference=False,
        title="Pause form: final super-strong syllable is stressed",
        description="In pause form a final CVVC or CVCC syllable takes stress; "
                    "otherwise ST-01 to ST-03 apply.",
        provenance=_src("Chapter 2, Section 7.2 (page pending)")),
    StressRule(
        rule_id="ST-05", kind="scope", inference=False,
        title="Scope: MSA read aloud, Eastern norm",
        description="Stress is counted from the end of the word. The rules "
                    "describe MSA read aloud in the Eastern Arab world.",
        provenance=_src("Chapter 2, Section 7 (p. 36, owner-supplied)")),
    StressRule(
        rule_id="ST-06", kind="assignment", inference=True,
        title="Non-final superheavy syllable counts as strong",
        description="ST-02 names CVC and CVV. A non-final superheavy syllable "
                    "(pause form) is treated as strong.",
        provenance=_inf("Inferred: Ryding does not address a non-final "
                        "super-strong syllable. Needs owner confirmation.")),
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


def _build(word, form, kind, text, ids, issues, extra_warnings) -> StressResult:
    weights = weigh_word(word)
    n = len(word.syllables)
    wt = [s.weight for s in weights.syllables]
    steps: list[StressStep] = []
    warnings = list(extra_warnings)
    stressed: int | None = None
    rule_id: str | None = None
    reasons: dict[int, str] = {}
    notes = list(NOT_IMPLEMENTED)
    last = n - 1

    if form == "pause" and wt[last] == "superheavy":
        stressed, rule_id = last, "ST-04"
        steps.append(_step("ST-04", f"Pause form: the final syllable is superheavy "
                           f"({word.syllables[last].pattern}), so it takes stress."))
        for i in range(last):
            reasons[i] = "Not stressed: a final superheavy syllable takes stress (ST-04)."
        reasons[last] = "Stressed: final super-strong syllable in pause form (ST-04)."
    elif n == 1:
        notes.append("Monosyllable: Ryding gives no stress rule here (ST-01 cannot "
                     "apply to a one-syllable word). No stress is assigned.")
        reasons[0] = "No rule available for this monosyllable."
    elif n == 2:
        stressed, rule_id = 0, "ST-01"
        steps.append(_step("ST-01", "Two-syllable word: stress the first syllable; "
                           "the final syllable is never stressed."))
        reasons[0] = "Stressed: first syllable of a two-syllable word (ST-01)."
        reasons[1] = "Not stressed: the final syllable is never stressed (ST-01)."
    else:
        steps.append(_step("ST-01", "The final syllable is excluded from stress."))
        penult = n - 2
        if wt[penult] in ("heavy", "superheavy"):
            stressed, rule_id = penult, "ST-02"
            steps.append(_step("ST-02", f"The penult is {wt[penult]} "
                               f"({word.syllables[penult].pattern}), i.e. strong, "
                               "so it takes stress."))
            if wt[penult] == "superheavy":
                steps.append(_step("ST-06", "A non-final superheavy syllable is "
                                   "treated as strong (inference)."))
                warnings.append("Stress relies on inference ST-06: Ryding does not "
                                "address a non-final superheavy penult.")
            reasons[penult] = f"Stressed: strong penult (ST-02)."
            for i in range(n):
                if i == last:
                    reasons[i] = "Not stressed: the final syllable is never stressed (ST-01)."
                elif i != penult:
                    reasons[i] = ("Not stressed: the penult is strong, so stress goes "
                                  "there (ST-02).")
        else:
            stressed, rule_id = n - 3, "ST-03"
            steps.append(_step("ST-03", f"The penult is light "
                               f"({word.syllables[penult].pattern}), so stress falls "
                               "on the antepenult."))
            for i in range(n):
                if i == stressed:
                    reasons[i] = "Stressed: antepenult, because the penult is weak (ST-03)."
                elif i == last:
                    reasons[i] = "Not stressed: the final syllable is never stressed (ST-01)."
                elif i == penult:
                    reasons[i] = "Not stressed: the penult is weak (CV) (ST-03)."
                else:
                    reasons[i] = (f"Not stressed: stress is counted from the word end "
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
    used = sorted({s.rule_id for s in steps})
    return StressResult(
        status="assigned" if stressed is not None else "no_rule_available",
        input_kind=kind, input_text=text, form=form, sound_ids=ids, word=word,
        ipa=word_ipa(word), marked_ipa=marked, stressed_index=stressed,
        rule_id=rule_id, syllables=syllables, steps=steps, issues=issues,
        warnings=warnings,
        inference_rules_used=[r for r in used if _BY_ID[r].inference],
        not_implemented=list(NOT_IMPLEMENTED), notes=notes, notice=NOTICE,
        all_rules_unverified=all(
            r.provenance.verification == "unverified" for r in RULES),
    )


def _from_syllabification(res: SyllabificationResult) -> StressResult:
    if not res.success:
        return StressResult(
            status="failed", input_kind=res.input_kind, input_text=res.input_text,
            form=res.form, sound_ids=res.sound_ids, issues=list(res.issues),
            not_implemented=list(NOT_IMPLEMENTED),
            notes=["Syllabification failed, so no stress was assigned."],
            notice=NOTICE)
    return _build(res.word, res.form, res.input_kind, res.input_text,
                  res.sound_ids, list(res.issues), res.warnings)


def _check_form(form: str) -> None:
    if form not in ("full", "pause"):
        raise ValueError("form must be 'full' or 'pause'.")


def stress_word(word: SyllabifiedWord) -> StressResult:
    """Assign stress to an already syllabified word."""
    return _build(word, word.form, "sound_ids", None, word.sound_ids, [],
                  word_warnings(word))


def stress_sound_ids(sound_ids: Sequence[str],
                     form: PronunciationForm = "full") -> StressResult:
    _check_form(form)
    return _from_syllabification(syllabify_sound_ids(sound_ids, form))


def stress_ipa(text: str, form: PronunciationForm = "full") -> StressResult:
    _check_form(form)
    return _from_syllabification(syllabify_ipa(text, form))


def stress_arabic(text: str, form: PronunciationForm = "full") -> StressResult:
    _check_form(form)
    return _from_syllabification(syllabify_arabic(text, form))
