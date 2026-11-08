"""MSA syllabification engine (M4-T05).

Operates on M3 sound ids. Pipeline: validate (T03 phonotactics) -> divide
into syllables -> check patterns against the form -> build (T04).

Rules (Ryding 2005, Chapter 2; all unverified):
  SY-01 obligatory single-consonant onset
  SY-02 vowel nucleus
  SY-03 full-form patterns CV, CVV, CVC
  SY-04 pause form adds CVVC, CVCC
  SY-05 (inference) last consonant before a vowel is the onset, the rest coda
  SY-06 (inference) a geminate (repeated sound id) splits across coda/onset
Phonological syllabification only: no repairs, elision or inserted vowels.
No alternative analyses are offered; the source gives no basis for any.
"""

from collections.abc import Sequence

from app.phonology.queries import get_sound_by_id
from app.schemas.phonotactics import PhonotacticIssue, PronunciationForm
from app.schemas.provenance import Provenance, SourceRef
from app.schemas.syllabification import (
    InputKind,
    ReaderToken,
    SyllabificationResult,
    SyllabificationRule,
    SyllabificationStep,
)
from app.schemas.syllable import derive_pattern
from app.syllable.input_reader import read_arabic, read_ipa
from app.syllable.phonotactics import validate_sequence
from app.syllable.representation import PATTERNS, build_word, word_ipa, word_warnings

NOTICE = (
    "Rules come from Ryding (2005), Chapter 2, and are unverified. SY-05 and "
    "SY-06 are inferences. Phonological syllabification only."
)
NOTES = [
    "No alternative analyses are offered: Chapter 2 gives no basis for any.",
    "No repairs, elision or helping vowels are applied; such input is rejected.",
]


def _src(locator: str) -> Provenance:
    return Provenance(
        evidence_status="source_supported",
        verification="unverified",
        sources=[SourceRef(
            title="A Reference Grammar of Modern Standard Arabic",
            author="Karin C. Ryding", year=2005, locator=locator)],
    )


def _inference(note: str) -> Provenance:
    return Provenance(evidence_status="generalization",
                      verification="unverified", notes=note)


RULES: tuple[SyllabificationRule, ...] = (
    SyllabificationRule(
        rule_id="SY-01", title="Obligatory single-consonant onset",
        description="Every syllable begins with exactly one consonant.",
        inference=False, provenance=_src("Chapter 2, Section 6 (p. 35, owner-supplied)")),
    SyllabificationRule(
        rule_id="SY-02", title="Vowel nucleus",
        description="The nucleus is a short or long vowel.",
        inference=False, provenance=_src("Chapter 2, Section 6.1 (p. 35, owner-supplied)")),
    SyllabificationRule(
        rule_id="SY-03", title="Full-form patterns",
        description="Full form has CV, CVV and CVC.",
        inference=False, provenance=_src("Chapter 2, Section 6.1 (p. 35, owner-supplied)")),
    SyllabificationRule(
        rule_id="SY-04", title="Pause-form additions",
        description="Pause form adds CVVC and CVCC, primarily word-final.",
        inference=False, provenance=_src("Chapter 2, Section 6.2 (page pending)")),
    SyllabificationRule(
        rule_id="SY-05", title="Consonant run division",
        description="The last consonant before a vowel is its onset; earlier "
                    "consonants in the run are the coda of the previous syllable.",
        inference=True,
        provenance=_inference("Inferred from SY-01 and the no-cluster statements "
                              "in Section 6. Not stated directly by Ryding.")),
    SyllabificationRule(
        rule_id="SY-06", title="Geminate split",
        description="A geminate (a repeated sound) is divided between the coda "
                    "of one syllable and the onset of the next.",
        inference=True,
        provenance=_inference("Inferred. Section 3.5 describes gemination but does "
                              "not state its syllabification.")),
)
_BY_ID = {r.rule_id: r for r in RULES}


def list_rules() -> list[SyllabificationRule]:
    return list(RULES)


def _err(code, message, start, end, ids) -> PhonotacticIssue:
    return PhonotacticIssue(
        code=code, severity="error", message=message,
        start=start, end=end, sound_ids=list(ids[start:end]),
    )


def _step(rule_id, message, start, end) -> SyllabificationStep:
    rule = _BY_ID[rule_id]
    return SyllabificationStep(
        rule_id=rule_id, message=message, start=start, end=end,
        inference=rule.inference, verification=rule.provenance.verification,
    )


def _result(kind, text, form, ids, tokens, word, steps, issues) -> SyllabificationResult:
    applied = sorted({s.rule_id for s in steps})
    return SyllabificationResult(
        success=word is not None,
        input_kind=kind, input_text=text, form=form,
        sound_ids=ids, tokens=tokens, word=word,
        ipa=word_ipa(word) if word else None,
        patterns=[s.pattern for s in word.syllables] if word else [],
        steps=steps, issues=issues,
        warnings=word_warnings(word) if word else [],
        applied_rules=applied,
        inference_rules_used=[r for r in applied if _BY_ID[r].inference],
        alternatives=[], notes=list(NOTES), notice=NOTICE,
        all_rules_unverified=all(
            r.provenance.verification == "unverified" for r in RULES),
    )


def _syllabify(ids: list[str], form: PronunciationForm, kind: InputKind,
               text: str | None, tokens: list[ReaderToken]) -> SyllabificationResult:
    validation = validate_sequence(ids, form)
    issues = list(validation.issues)
    if not validation.valid:
        return _result(kind, text, form, ids, tokens, None, [], issues)

    sounds = [get_sound_by_id(s) for s in ids]
    nuclei = [i for i, s in enumerate(sounds) if s.kind == "vowel"]
    errors: list[PhonotacticIssue] = []
    if not nuclei:
        errors.append(_err("SY-02", "The sequence contains no vowel, so there is "
                           "no syllable nucleus.", 0, len(ids), ids))
    for a, b in zip(nuclei, nuclei[1:]):
        if b == a + 1:
            errors.append(_err(
                "SY-01", f"The vowel at position {b} directly follows another vowel "
                "and has no onset consonant.", b, b + 1, ids))
    if errors:
        return _result(kind, text, form, ids, tokens, None, [], issues + errors)

    parts, steps = [], []
    m = len(nuclei)
    for j, v in enumerate(nuclei):
        onset_i = v - 1
        end_i = nuclei[j + 1] - 1 if j + 1 < m else len(ids)
        coda_i = list(range(v + 1, end_i))
        long_v = sounds[v].features.length == "long"
        pattern = derive_pattern(long_v, len(coda_i))

        if pattern is None:
            errors.append(_err(
                "SY-03", "No syllable pattern in Chapter 2 matches a long vowel "
                "followed by two consonants (CVVCC).", onset_i, end_i, ids))
            continue
        if form not in PATTERNS[pattern].forms:
            errors.append(_err(
                "SY-04", f"Pattern {pattern} is listed only for pause form "
                "(Section 6.2); this input is in full form.", onset_i, end_i, ids))
            continue

        parts.append((ids[onset_i], ids[v], [ids[k] for k in coda_i]))
        steps.append(_step("SY-01", f"/{sounds[onset_i].ipa}/ is the onset of "
                           f"syllable {j}.", onset_i, onset_i + 1))
        steps.append(_step("SY-02", f"/{sounds[v].ipa}/ is the nucleus of "
                           f"syllable {j}.", v, v + 1))
        if j + 1 < m and coda_i:
            onset_next = end_i
            geminate = len(coda_i) == 1 and ids[coda_i[0]] == ids[onset_next]
            steps.append(_step(
                "SY-06" if geminate else "SY-05",
                ("A geminate is split: the first half closes syllable "
                 f"{j}, the second begins syllable {j + 1}.") if geminate else
                (f"The consonant run is divided: syllable {j + 1} takes the last "
                 f"consonant as its onset; the rest close syllable {j}."),
                coda_i[0], onset_next + 1))
        steps.append(_step(
            "SY-04" if pattern in ("CVVC", "CVCC") else "SY-03",
            f"Syllable {j} has pattern {pattern}, listed for "
            f"{'pause form only' if pattern in ('CVVC', 'CVCC') else 'full and pause form'}.",
            onset_i, end_i))

    if errors:
        return _result(kind, text, form, ids, tokens, None, [], issues + errors)

    word = build_word(parts, form)
    return _result(kind, text, form, ids, tokens, word, steps, issues)


def _check_form(form: str) -> None:
    if form not in ("full", "pause"):
        raise ValueError("form must be 'full' or 'pause'.")


def _from_reader(read, text: str, form: PronunciationForm) -> SyllabificationResult:
    r = read(text)
    if not r.ok:
        return _result(r.kind, text, form, [], [], None, [], list(r.issues))
    return _syllabify(r.sound_ids, form, r.kind, text, r.tokens)


def syllabify_sound_ids(sound_ids: Sequence[str],
                        form: PronunciationForm = "full") -> SyllabificationResult:
    _check_form(form)
    return _syllabify(list(sound_ids), form, "sound_ids", None, [])


def syllabify_ipa(text: str, form: PronunciationForm = "full") -> SyllabificationResult:
    _check_form(form)
    return _from_reader(read_ipa, text, form)


def syllabify_arabic(text: str, form: PronunciationForm = "full") -> SyllabificationResult:
    _check_form(form)
    return _from_reader(read_arabic, text, form)
