"""Full MSA analysis pipeline for the lab (M4-T08).

reader -> phonotactics -> syllabification -> weight -> clusters -> stress.
Domain failures (bad input, rule violations) are RESULTS (HTTP 200, success
false, with the failing stage), not HTTP errors.
"""

from app.phonology.queries import get_sound_by_id
from app.schemas.phonotactics import PronunciationForm
from app.schemas.syllabification import InputKind
from app.schemas.syllable_api import AnalysisResponse, SyllableView
from app.syllable.clusters import analyze_clusters
from app.syllable.phonotactics import validate_sequence
from app.syllable.stress import stress_syllabification
from app.syllable.syllabifier import (
    syllabify_arabic,
    syllabify_ipa,
    syllabify_sound_ids,
)
from app.syllable.representation import syllable_ipa
from app.syllable.weight import weigh_syllabification

NOTICE = (
    "MSA only. Every rule comes from Ryding (2005), Chapter 2, and is unverified; "
    "inferences are labelled. Phonological analysis only: no repairs or inferred "
    "vowels."
)


def _ipa(ids: list[str]) -> str:
    return "".join(get_sound_by_id(s).ipa for s in ids)


def analyze(kind: InputKind, text: str | None, sound_ids: list[str] | None,
            form: PronunciationForm, use_inference: bool) -> AnalysisResponse:
    if kind == "sound_ids":
        syl = syllabify_sound_ids(sound_ids or [], form)
    elif kind == "ipa":
        syl = syllabify_ipa(text or "", form)
    else:
        syl = syllabify_arabic(text or "", form)

    ids = list(syl.sound_ids)
    phonotactics = validate_sequence(ids, form) if ids else None
    clusters = analyze_clusters(ids, form) if ids else None
    weight = weigh_syllabification(syl) if syl.success else None
    stress = stress_syllabification(syl, use_inference)

    views: list[SyllableView] = []
    if syl.word is not None:
        for s, st in zip(syl.word.syllables, stress.syllables):
            views.append(SyllableView(
                index=s.index, position=s.position, pattern=s.pattern,
                weight=st.weight, stressed=st.stressed, ipa=syllable_ipa(s),
                onset=s.onset, nucleus=s.nucleus, coda=s.coda,
                onset_ipa=_ipa(s.onset), nucleus_ipa=_ipa(s.nucleus),
                coda_ipa=_ipa(s.coda)))

    return AnalysisResponse(
        success=syl.success, input_kind=kind, input_text=syl.input_text,
        form=form, use_inference=use_inference, failed_stage=stress.failed_stage,
        sound_ids=ids, tokens=syl.tokens, phonotactics=phonotactics,
        syllabification=syl, weight=weight, clusters=clusters, stress=stress,
        ipa=syl.ipa, syllables=views, notice=NOTICE,
        all_rules_unverified=syl.all_rules_unverified and stress.all_rules_unverified,
    )
