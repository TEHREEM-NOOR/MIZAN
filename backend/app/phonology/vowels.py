"""Provisional MSA vowel and vowel-plus-glide data (M3.2).

STATUS: every record is 'unverified'. This is a WORKING HYPOTHESIS.

Three layers stay separate:
  graphemes: diacritics (short vowels) or letters (long vowels)
  ipa:       phoneme, bare; length marked with U+02D0 for long vowels
  realizations: none stored (no source; vowel allophony near emphatics
                and phonetic duration are deliberately NOT included)

Decisions needing source verification before M3 completes:
  - three-quality, two-length analysis
  - height/backness values, especially for /a/ (central vs front)
  - graphemes assigned to the long vowels
  - vowel-plus-glide analysis of /aj/ and /aw/ (vs diphthong phonemes)

Diphthongs are NOT vowel phonemes here. They are SoundSequence records.
"""

from app.schemas.phonology import VowelFeatures
from app.schemas.provenance import Provenance
from app.schemas.sound import SoundSequence, Vowel

_LONG = "\u02d0"

_HEIGHT_NOTE = "Height and backness are approximate modeling choices."


def _prov(note: str | None = None) -> Provenance:
    return Provenance(
        evidence_status="generalization", verification="unverified", notes=note
    )


def _v(
    name: str,
    ipa: str,
    graphemes: list[str],
    quality: str,
    length: str,
    height: str,
    backness: str,
    explanation: str,
    note: str | None = None,
) -> Vowel:
    return Vowel(
        sound_id=f"msa-v-{name}",
        profile="msa",
        ipa=ipa,
        graphemes=graphemes,
        features=VowelFeatures(
            quality=quality, length=length, height=height, backness=backness
        ),
        explanation=explanation,
        provenance=_prov(note),
    )


VOWELS: tuple[Vowel, ...] = (
    _v("a_short", "a", ["\u064e"], "a", "short", "low", "central",
       "Short low vowel, written with fatha.", _HEIGHT_NOTE),
    _v("i_short", "i", ["\u0650"], "i", "short", "high", "front",
       "Short high front vowel, written with kasra.", _HEIGHT_NOTE),
    _v("u_short", "u", ["\u064f"], "u", "short", "high", "back",
       "Short high back vowel, written with damma.", _HEIGHT_NOTE),
    _v("a_long", "a" + _LONG, ["\u0627", "\u0649"], "a", "long", "low", "central",
       "Long counterpart of /a/. Length is phonological, not a duration value.",
       _HEIGHT_NOTE + " The letter alif also serves as a hamza seat; alif maksura "
       "writes this vowel word-finally in some words."),
    _v("i_long", "i" + _LONG, ["\u064a"], "i", "long", "high", "front",
       "Long counterpart of /i/. Length is phonological, not a duration value.",
       _HEIGHT_NOTE + " The same letter also writes the consonant /j/."),
    _v("u_long", "u" + _LONG, ["\u0648"], "u", "long", "high", "back",
       "Long counterpart of /u/. Length is phonological, not a duration value.",
       _HEIGHT_NOTE + " The same letter also writes the consonant /w/."),
)

_BY_ID: dict[str, Vowel] = {v.sound_id: v for v in VOWELS}


def list_vowels() -> list[Vowel]:
    return list(VOWELS)


def get_vowel(sound_id: str) -> Vowel | None:
    return _BY_ID.get(sound_id)


_SEQ_NOTE = (
    "Represented as vowel + glide, not as a diphthong phoneme. "
    "Competing analyses exist; needs a source."
)

SEQUENCES: tuple[SoundSequence, ...] = (
    SoundSequence(
        sequence_id="msa-seq-aj",
        profile="msa",
        sound_ids=["msa-v-a_short", "msa-c-y"],
        explanation="Short /a/ followed by the glide /j/.",
        provenance=Provenance(
            evidence_status="engineering_assumption",
            verification="unverified",
            notes=_SEQ_NOTE,
        ),
    ),
    SoundSequence(
        sequence_id="msa-seq-aw",
        profile="msa",
        sound_ids=["msa-v-a_short", "msa-c-w"],
        explanation="Short /a/ followed by the glide /w/.",
        provenance=Provenance(
            evidence_status="engineering_assumption",
            verification="unverified",
            notes=_SEQ_NOTE,
        ),
    ),
)


def list_sequences() -> list[SoundSequence]:
    return list(SEQUENCES)