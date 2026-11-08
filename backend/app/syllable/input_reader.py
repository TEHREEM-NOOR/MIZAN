"""Narrow input readers for M4: IPA and fully vocalized Arabic (M4-T05). MSA only.

Both readers convert text to M3 sound ids. They reject unsupported or
ambiguous input with an explicit code and NEVER infer a missing vowel or
pronunciation. Input text is never normalized or modified.
"""

import unicodedata

from app.phonology.queries import ALL_SOUNDS
from app.schemas.phonotactics import PhonotacticIssue
from app.schemas.syllabification import InputKind, ReaderToken, ReadResult

MAX_INPUT_CHARS = 128

FATHA, DAMMA, KASRA = "\u064e", "\u064f", "\u0650"
SUKUN, SHADDA = "\u0652", "\u0651"
ALIF, WAW, YAA = "\u0627", "\u0648", "\u064a"

_SHORT_VOWEL_MARKS = {
    FATHA: "msa-v-a_short",
    KASRA: "msa-v-i_short",
    DAMMA: "msa-v-u_short",
}
_ALLOWED_MARKS = set(_SHORT_VOWEL_MARKS) | {SUKUN, SHADDA}

# bare long-vowel letter -> (short vowel it must follow, long vowel it becomes)
_LONG_AFTER = {
    ALIF: ("msa-v-a_short", "msa-v-a_long"),
    WAW: ("msa-v-u_short", "msa-v-u_long"),
    YAA: ("msa-v-i_short", "msa-v-i_long"),
}

_CONSONANT_LETTERS: dict[str, str] = {}
_IPA_TO_IDS: dict[str, list[str]] = {}
for _s in ALL_SOUNDS:
    if _s.profile != "msa":
        continue
    _IPA_TO_IDS.setdefault(_s.ipa, []).append(_s.sound_id)
    if _s.kind == "consonant":
        for _g in _s.graphemes:
            _CONSONANT_LETTERS[_g] = _s.sound_id
_IPA_SYMBOLS = sorted(_IPA_TO_IDS, key=len, reverse=True)


def _issue(code: str, message: str, start: int | None = None, end: int | None = None):
    return PhonotacticIssue(
        code=code, severity="error", message=message, start=start, end=end
    )


def _fail(kind: InputKind, text: str, code: str, message: str, start=None, end=None):
    return ReadResult(
        ok=False, kind=kind, input_text=text,
        issues=[_issue(code, message, start, end)],
    )


def _ok(kind: InputKind, text: str, tokens: list[list]) -> ReadResult:
    return ReadResult(
        ok=True, kind=kind, input_text=text,
        sound_ids=[t[0] for t in tokens],
        tokens=[ReaderToken(sound_id=t[0], start=t[1], end=t[2]) for t in tokens],
    )


def _precheck(kind: InputKind, text: str) -> ReadResult | None:
    if text == "":
        return _fail(kind, text, "INPUT-EMPTY", "The input is empty.")
    if len(text) > MAX_INPUT_CHARS:
        return _fail(kind, text, "INPUT-TOO-LONG",
                     f"The input exceeds {MAX_INPUT_CHARS} characters.")
    for i, ch in enumerate(text):
        if ch.isspace():
            return _fail(kind, text, "INPUT-WHITESPACE",
                         "Only a single word without whitespace is supported.", i, i + 1)
    return None


def read_ipa(text: str) -> ReadResult:
    """Read bare M3 IPA (no slashes or brackets) into sound ids."""
    early = _precheck("ipa", text)
    if early:
        return early
    for i, ch in enumerate(text):
        if ch in "/[]":
            return _fail("ipa", text, "INPUT-DELIMITERS",
                         "IPA must be given bare, without slashes or brackets.", i, i + 1)
    tokens: list[list] = []
    i = 0
    while i < len(text):
        for sym in _IPA_SYMBOLS:
            if text.startswith(sym, i):
                ids = _IPA_TO_IDS[sym]
                if len(ids) != 1:
                    return _fail("ipa", text, "INPUT-AMBIGUOUS-SYMBOL",
                                 f"IPA symbol {sym!r} matches several M3 sounds.",
                                 i, i + len(sym))
                tokens.append([ids[0], i, i + len(sym)])
                i += len(sym)
                break
        else:
            ch = text[i]
            return _fail("ipa", text, "INPUT-UNSUPPORTED-SYMBOL",
                         f"Unsupported IPA symbol {ch!r} (U+{ord(ch):04X}).", i, i + 1)
    return _ok("ipa", text, tokens)


def read_arabic(text: str) -> ReadResult:
    """Read fully vocalized Arabic into M3 sound ids. Rejects anything else."""
    early = _precheck("arabic", text)
    if early:
        return early

    # Pre-validate all base characters in the input string
    for i, ch in enumerate(text):
        if unicodedata.category(ch) != "Mn":
            if ch not in _CONSONANT_LETTERS and ch not in _LONG_AFTER:
                name = unicodedata.name(ch, "UNKNOWN")
                return _fail(
                    "arabic",
                    text,
                    "INPUT-UNSUPPORTED-CHAR",
                    f"Unsupported character U+{ord(ch):04X} ({name}).",
                    i,
                    i + 1,
                )

    tokens: list[list] = []
    n = len(text)
    i = 0
    while i < n:
        ch = text[i]
        if unicodedata.category(ch) == "Mn":
            return _fail(
                "arabic",
                text,
                "INPUT-STRAY-DIACRITIC",
                "A diacritic appears without a preceding letter.",
                i,
                i + 1,
            )

        j = i + 1
        while j < n and unicodedata.category(text[j]) == "Mn":
            j += 1
        marks = text[i + 1 : j]

        if ch in _LONG_AFTER and (ch == ALIF or not marks):
            if marks:
                return _fail(
                    "arabic",
                    text,
                    "INPUT-UNSUPPORTED-ALIF",
                    "Alif with diacritics (hamzat al-wasl, seats) is not supported.",
                    i,
                    j,
                )
            short, long_ = _LONG_AFTER[ch]
            if tokens and tokens[-1][0] == short:
                tokens[-1][0] = long_
                tokens[-1][2] = j
                i = j
                continue
            code = "INPUT-AMBIGUOUS-ALIF" if ch == ALIF else "INPUT-AMBIGUOUS-GLIDE"
            return _fail(
                "arabic",
                text,
                code,
                "This letter without a diacritic is read as a long vowel only "
                "after the matching short vowel; here its role is ambiguous.",
                i,
                j,
            )

        sid = _CONSONANT_LETTERS[ch]

        for m in marks:
            if m not in _ALLOWED_MARKS:
                return _fail(
                    "arabic",
                    text,
                    "INPUT-UNSUPPORTED-DIACRITIC",
                    f"Unsupported diacritic U+{ord(m):04X}.",
                    i,
                    j,
                )

        vowels = [m for m in marks if m in _SHORT_VOWEL_MARKS]
        sukun = marks.count(SUKUN)
        shadda = marks.count(SHADDA)
        if shadda > 1 or len(vowels) + sukun > 1 or (shadda and sukun):
            return _fail(
                "arabic",
                text,
                "INPUT-INVALID-DIACRITICS",
                "Invalid combination of diacritics on one letter.",
                i,
                j,
            )
        if not vowels and not sukun:
            return _fail(
                "arabic",
                text,
                "INPUT-MISSING-DIACRITIC",
                "Fully vocalized input is required: every consonant needs "
                "a vowel mark or sukun. Nothing is inferred.",
                i,
                j,
            )

        tokens.append([sid, i, j])
        if shadda:
            tokens.append([sid, i, j])
        if vowels:
            tokens.append([_SHORT_VOWEL_MARKS[vowels[0]], i, j])
        i = j

    return _ok("arabic", text, tokens)