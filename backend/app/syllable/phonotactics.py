"""MSA phonotactic rules and sound-sequence validation (M4-T03).

Source: Karin C. Ryding (2005), A Reference Grammar of Modern Standard Arabic,
Chapter 2. All rules are 'source_supported' but 'unverified' until the owner
checks the passage. Operates on M3 sound ids. Does not syllabify, repair or
infer anything. No prohibitions on specific consonant pairs are encoded,
because the source gives none.
"""

from collections.abc import Sequence
import re

from app.phonology.queries import get_sound_by_id
from app.schemas.phonotactics import (
    PhonotacticIssue,
    PhonotacticRule,
    PhonotacticValidation,
    PronunciationForm,
)
from app.schemas.provenance import Provenance, SourceRef

MAX_SEQUENCE_LENGTH = 64

NOTICE = (
    "Rules come from Ryding (2005), Chapter 2, and are unverified. This checks "
    "sound-sequence phonotactics only; it does not syllabify or repair input."
)


def _prov(locator: str, note: str | None = None) -> Provenance:
    return Provenance(
        evidence_status="source_supported",
        verification="unverified",
        sources=[
            SourceRef(
                title="A Reference Grammar of Modern Standard Arabic",
                author="Karin C. Ryding",
                year=2005,
                locator=locator,
            )
        ],
        notes=note,
    )


RULES: tuple[PhonotacticRule, ...] = (
    PhonotacticRule(
        rule_id="PT-01",
        title="No vowel-initial words",
        description="No word or syllable begins with a vowel; apparent "
        "vowel-initial words begin with hamza.",
        scope="word_initial",
        severity="error",
        forms=["full", "pause"],
        implemented=True,
        provenance=_prov("Chapter 2, Section 6 (p. 35, owner-supplied)"),
    ),
    PhonotacticRule(
        rule_id="PT-02",
        title="No word-initial consonant cluster",
        description="No word or syllable begins with a consonant cluster.",
        scope="word_initial",
        severity="error",
        forms=["full", "pause"],
        implemented=True,
        provenance=_prov("Chapter 2, Section 6 (p. 35, owner-supplied)"),
    ),
    PhonotacticRule(
        rule_id="PT-03",
        title="No syllable-internal clusters except word-final in pause form",
        description="Consonant clusters inside a syllable are prohibited, "
        "except a word-final cluster in pause form. Checked on consonant runs: "
        "a medial run of 3 or more, a final run of 3 or more, and a final run "
        "of 2 in full form are violations.",
        scope="sequence",
        severity="error",
        forms=["full", "pause"],
        implemented=True,
        provenance=_prov(
            "Chapter 2, Section 6 (p. 35, owner-supplied)",
            "Run-length check is an implementation of the stated rule; it does "
            "not depend on syllabification.",
        ),
    ),
    PhonotacticRule(
        rule_id="PT-04",
        title="Glide sequences iw and uy are usually prohibited",
        description="The sequences aw, ay, iy, uw occur; iw and uy are "
        "'usually prohibited'. Reported as a warning, not an error.",
        scope="sequence",
        severity="warning",
        forms=["full", "pause"],
        implemented=True,
        provenance=_prov(
            "Chapter 2, Section 4.4 (page pending)",
            "Implementation assumption: flagged only when the glide is not "
            "followed by a vowel (a glide before a vowel is an onset).",
        ),
    ),
    PhonotacticRule(
        rule_id="PT-05",
        title="Initial clusters take a helping vowel",
        description="Words that would begin with a cluster (hamzat al-wasl, "
        "borrowed words) get a helping vowel. Recorded only; no automatic "
        "repair is implemented.",
        scope="word_initial",
        severity="info",
        forms=["full", "pause"],
        implemented=False,
        provenance=_prov("Chapter 2, Sections 3.3.3 and 3.3.3.5 (page pending)"),
    ),
)

_BY_ID = {r.rule_id: r for r in RULES}

_MARGINAL_GLIDES = {
    ("msa-v-i_short", "msa-c-w"): "iw",
    ("msa-v-u_short", "msa-c-y"): "uy",
}


def list_rules() -> list[PhonotacticRule]:
    return list(RULES)


def get_rule(rule_id: str) -> PhonotacticRule | None:
    return _BY_ID.get(rule_id)


def _input_issue(code: str, message: str, ids: list[str], start=None, end=None):
    return PhonotacticIssue(
        code=code, severity="error", message=message,
        start=start, end=end, sound_ids=ids,
    )


def _rule_issue(rule_id: str, message: str, ids: list[str], start: int, end: int):
    rule = _BY_ID[rule_id]
    return PhonotacticIssue(
        code=rule_id,
        severity=rule.severity,
        message=message,
        start=start,
        end=end,
        sound_ids=ids[start:end],
        verification=rule.provenance.verification,
    )


def _result(ids, form, issues, ran_rules: bool) -> PhonotacticValidation:
    return PhonotacticValidation(
        valid=not any(i.severity == "error" for i in issues),
        form=form,
        sound_ids=ids,
        issues=issues,
        checked_rules=(
            [r.rule_id for r in RULES if r.implemented and form in r.forms]
            if ran_rules else []
        ),
        not_implemented_rules=[r.rule_id for r in RULES if not r.implemented],
        all_rules_unverified=all(
            r.provenance.verification == "unverified" for r in RULES
        ),
        notice=NOTICE,
    )


def validate_sequence(
    sound_ids: Sequence[str], form: PronunciationForm = "full"
) -> PhonotacticValidation:
    """Validate an M3 sound-id sequence against the MSA phonotactic rules."""
    if form not in ("full", "pause"):
        raise ValueError("form must be 'full' or 'pause'.")
    ids = list(sound_ids)

    if not ids:
        return _result(
            ids, form,
            [_input_issue("INPUT-EMPTY", "The sound sequence is empty.", [])],
            False,
        )
    if len(ids) > MAX_SEQUENCE_LENGTH:
        return _result(
            ids, form,
            [_input_issue(
                "INPUT-TOO-LONG",
                f"The sound sequence exceeds {MAX_SEQUENCE_LENGTH} sounds.", [],
            )],
            False,
        )

    sounds = []
    input_issues: list[PhonotacticIssue] = []
    for i, sid in enumerate(ids):
        sound = get_sound_by_id(sid)
        if sound is None:
            input_issues.append(_input_issue(
                "INPUT-UNKNOWN-SOUND",
                f"Unknown M3 sound id: {sid!r}.", [sid], i, i + 1))
        elif sound.profile != "msa":
            input_issues.append(_input_issue(
                "INPUT-PROFILE",
                f"Sound {sid!r} is not an MSA sound.", [sid], i, i + 1))
        sounds.append(sound)
    if input_issues:
        return _result(ids, form, input_issues, False)

    kinds = "".join("C" if s.kind == "consonant" else "V" for s in sounds)
    n = len(kinds)
    issues: list[PhonotacticIssue] = []

    # PT-01
    if kinds[0] == "V":
        issues.append(_rule_issue(
            "PT-01", "The word begins with a vowel; MSA words begin with a consonant "
            "(apparent vowel-initial words begin with hamza).", ids, 0, 1))

    # PT-02 (+ PT-05 notice)
    lead = n - len(kinds.lstrip("C"))
    if lead >= 2:
        issues.append(_rule_issue(
            "PT-02", f"The word begins with a cluster of {lead} consonants.", ids, 0, lead))
        issues.append(_rule_issue(
            "PT-05", "A helping vowel would normally be used here; automatic repair "
            "is not implemented.", ids, 0, lead))

    # PT-03 (initial runs are covered by PT-02)
    for m in re.finditer(r"C+", kinds):
        s, e = m.start(), m.end()
        length = e - s
        if s == 0:
            continue
        if e == n:
            if length >= 3:
                issues.append(_rule_issue(
                    "PT-03", f"A word-final cluster of {length} consonants is not "
                    "among the syllable patterns listed.", ids, s, e))
            elif length == 2 and form == "full":
                issues.append(_rule_issue(
                    "PT-03", "A word-final consonant cluster occurs only in pause form.",
                    ids, s, e))
        elif length >= 3:
            issues.append(_rule_issue(
                "PT-03", f"A medial cluster of {length} consonants cannot be divided "
                "into syllables without a syllable-internal cluster.", ids, s, e))

    # PT-04
    for i in range(n - 1):
        label = _MARGINAL_GLIDES.get((ids[i], ids[i + 1]))
        if label is None:
            continue
        if i + 2 < n and kinds[i + 2] == "V":
            continue
        issues.append(_rule_issue(
            "PT-04", f"The sequence '{label}' is usually prohibited.", ids, i, i + 2))

    return _result(ids, form, issues, True)
