"""MSA consonant-cluster analysis (M4-T06).

Reports every run of 2+ consonants with its position, role and status, and
names the rule behind the status. Independent of the syllabifier and of
weight. No pair-specific prohibitions exist: Chapter 2 gives none, so none
are applied. A cluster is never reported without an applicable rule.
"""

import re
from collections.abc import Sequence

from app.phonology.queries import get_sound_by_id
from app.schemas.phonotactics import PhonotacticIssue, PronunciationForm
from app.schemas.weight_clusters import ClusterAnalysis, ClusterItem
from app.syllable.phonotactics import MAX_SEQUENCE_LENGTH, get_rule

NOTICE = (
    "Cluster rules come from Ryding (2005), Chapter 2, and are unverified. "
    "Medial division relies on inference SY-05/SY-06."
)
NOTES = [
    "No consonant-pair restrictions are applied: Chapter 2 gives none.",
    "Only consonant runs of length 2 or more are reported as clusters.",
]


def _input_error(code: str, message: str, ids, start=None, end=None):
    return PhonotacticIssue(
        code=code, severity="error", message=message,
        start=start, end=end, sound_ids=list(ids[start:end]) if start is not None else [],
    )


def _result(ok_issues, ids, form, clusters) -> ClusterAnalysis:
    return ClusterAnalysis(
        ok=not any(i.severity == "error" for i in ok_issues),
        form=form, sound_ids=ids, clusters=clusters,
        cluster_count=len(clusters),
        prohibited_count=sum(1 for c in clusters if c.status == "prohibited"),
        issues=ok_issues, notes=list(NOTES), notice=NOTICE,
    )


def _item(ids, kinds_start, end, position, role, status, rule_ids,
          inference, evidence, explanation, boundary=None) -> ClusterItem:
    seg = list(ids[kinds_start:end])
    return ClusterItem(
        start=kinds_start, end=end, length=end - kinds_start,
        position=position, role=role, sound_ids=seg,
        ipa="".join(get_sound_by_id(s).ipa for s in seg),
        geminate=len(seg) == 2 and seg[0] == seg[1],
        boundary_index=boundary, status=status, rule_ids=rule_ids,
        inference=inference, evidence_status=evidence,
        verification="unverified", explanation=explanation,
    )


def analyze_clusters(sound_ids: Sequence[str],
                     form: PronunciationForm = "full") -> ClusterAnalysis:
    if form not in ("full", "pause"):
        raise ValueError("form must be 'full' or 'pause'.")
    ids = list(sound_ids)

    if not ids:
        return _result([_input_error("INPUT-EMPTY", "The sound sequence is empty.", ids)],
                       ids, form, [])
    if len(ids) > MAX_SEQUENCE_LENGTH:
        return _result([_input_error(
            "INPUT-TOO-LONG",
            f"The sound sequence exceeds {MAX_SEQUENCE_LENGTH} sounds.", ids)], ids, form, [])

    errors, sounds = [], []
    for i, sid in enumerate(ids):
        s = get_sound_by_id(sid)
        if s is None:
            errors.append(_input_error("INPUT-UNKNOWN-SOUND",
                                       f"Unknown M3 sound id: {sid!r}.", ids, i, i + 1))
        elif s.profile != "msa":
            errors.append(_input_error("INPUT-PROFILE",
                                       f"Sound {sid!r} is not an MSA sound.", ids, i, i + 1))
        sounds.append(s)
    if errors:
        return _result(errors, ids, form, [])

    kinds = "".join("C" if s.kind == "consonant" else "V" for s in sounds)
    n = len(kinds)
    clusters: list[ClusterItem] = []

    for m in re.finditer(r"C{2,}", kinds):
        s, e = m.start(), m.end()
        length = e - s
        gem = length == 2 and ids[s] == ids[s + 1]

        if s == 0:
            clusters.append(_item(
                ids, s, e, "initial", "onset_cluster", "prohibited", ["PT-02"],
                False, get_rule("PT-02").provenance.evidence_status,
                f"A word-initial cluster of {length} consonants: no word or syllable "
                "begins with a consonant cluster (Section 6)."))
        elif e == n:
            if length == 2 and form == "pause":
                clusters.append(_item(
                    ids, s, e, "final", "coda_cluster", "permitted", ["PT-03"],
                    False, get_rule("PT-03").provenance.evidence_status,
                    "A word-final cluster of two consonants is allowed in pause form "
                    "(pattern CVCC, Section 6.2)."))
            elif length == 2:
                clusters.append(_item(
                    ids, s, e, "final", "coda_cluster", "prohibited", ["PT-03"],
                    False, get_rule("PT-03").provenance.evidence_status,
                    "A word-final cluster occurs only in pause form; this input is "
                    "in full form."))
            else:
                clusters.append(_item(
                    ids, s, e, "final", "coda_cluster", "prohibited", ["PT-03"],
                    False, get_rule("PT-03").provenance.evidence_status,
                    f"A word-final cluster of {length} consonants matches no listed "
                    "syllable pattern."))
        else:
            if length == 2:
                rules = ["PT-03", "SY-06" if gem else "SY-05"]
                clusters.append(_item(
                    ids, s, e, "medial", "heterosyllabic", "permitted", rules,
                    True, "generalization",
                    ("A geminate split across two syllables: the first closes one "
                     "syllable, the second begins the next.") if gem else
                    ("A two-consonant run divided between syllables: the first "
                     "consonant closes one syllable, the second begins the next. "
                     "No syllable-internal cluster results."),
                    boundary=s + 1))
            else:
                clusters.append(_item(
                    ids, s, e, "medial", "heterosyllabic", "prohibited", ["PT-03"],
                    False, get_rule("PT-03").provenance.evidence_status,
                    f"A medial run of {length} consonants cannot be divided without "
                    "a syllable-internal cluster."))

    return _result([], ids, form, clusters)
