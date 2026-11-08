"""Provisional MSA consonant inventory (M3 Task 4).

STATUS: every record is a 'generalization' and 'unverified'. No source has
been checked. The inventory is a WORKING HYPOTHESIS, not an established list.

Three layers stay separate:
  graphemes:    Arabic letters (orthography)
  ipa:          the phoneme (bare, no slashes)
  realizations: phonetic variants (profile-specific, unverified)

Modeling decisions that need source verification before M3 completes:
  - the consonant list and its count
  - dental vs alveolar for /t d/ and their emphatic counterparts
  - the reference realization of jeem, qaf and dad
  - the manner of the pharyngeal voiced sound (fricative or approximant)
  - velar vs uvular for the sounds written with kha and ghayn
  - the emphatic analysis (pharyngealized as a feature)

Excluded on purpose (not consonant phonemes of their own):
  - plain alif, alif maksura, alif wasla (hamzat al-wasl is not a phoneme)
  - ta marbuta (a spelling of /t/ or /h/ depending on context)
  - loan phonemes (/p/, /v/): reserved for a later profile extension
"""

from app.schemas.phonology import ConsonantFeatures
from app.schemas.provenance import Provenance
from app.schemas.sound import Consonant, Realization

_SOUND_ID_PREFIX = "msa-c-"

_NOT_UNIVERSAL = (
    "Dialect- or profile-specific realization; not a universal MSA pronunciation."
)


def _prov(note: str | None = None) -> Provenance:
    return Provenance(
        evidence_status="generalization", verification="unverified", notes=note
    )


def _realization(phonetic: str, note: str) -> Realization:
    return Realization(
        phonetic=phonetic,
        profile="msa",
        context_note=f"{note} {_NOT_UNIVERSAL}",
        provenance=Provenance(
            evidence_status="profile_specific",
            verification="unverified",
            notes="Needs a source before it can be presented as documented.",
        ),
    )


def _c(
    name: str,
    ipa: str,
    graphemes: list[str],
    place: str,
    manner: str,
    voicing: str,
    explanation: str,
    pharyngealized: bool = False,
    note: str | None = None,
    realizations: list[Realization] | None = None,
) -> Consonant:
    return Consonant(
        sound_id=f"{_SOUND_ID_PREFIX}{name}",
        profile="msa",
        ipa=ipa,
        graphemes=graphemes,
        features=ConsonantFeatures(
            place=place,
            manner=manner,
            voicing=voicing,
            pharyngealized=pharyngealized,
        ),
        realizations=realizations or [],
        explanation=explanation,
        provenance=_prov(note),
    )


_DENTAL_ALVEOLAR = "Sources describe this place as dental or alveolar; alveolar is the provisional choice."

CONSONANTS: tuple[Consonant, ...] = (
    _c("hamza", "\u0294", ["\u0621", "\u0623", "\u0625", "\u0624", "\u0626"],
       "glottal", "stop", "voiceless",
       "Glottal stop. One phoneme written with several hamza seats.",
       note="Voicing is not really applicable to a glottal stop; 'voiceless' is a modeling choice."),
    _c("b", "b", ["\u0628"], "bilabial", "stop", "voiced",
       "Voiced bilabial stop."),
    _c("t", "t", ["\u062a"], "alveolar", "stop", "voiceless",
       "Voiceless alveolar stop.", note=_DENTAL_ALVEOLAR),
    _c("th", "\u03b8", ["\u062b"], "dental", "fricative", "voiceless",
       "Voiceless dental fricative."),
    _c("j", "d\u0292", ["\u062c"], "postalveolar", "affricate", "voiced",
       "Reference phoneme for jeem, analysed here as a voiced postalveolar affricate.",
       note="Realization of jeem varies by dialect; the affricate is a provisional reference choice.",
       realizations=[
           _realization("\u0292", "Fricative realization."),
           _realization("\u0261", "Velar stop realization."),
       ]),
    _c("hha", "\u0127", ["\u062d"], "pharyngeal", "fricative", "voiceless",
       "Voiceless pharyngeal fricative."),
    _c("kh", "x", ["\u062e"], "uvular", "fricative", "voiceless",
       "Voiceless uvular fricative.",
       note="Some descriptions classify this sound as velar."),
    _c("d", "d", ["\u062f"], "alveolar", "stop", "voiced",
       "Voiced alveolar stop.", note=_DENTAL_ALVEOLAR),
    _c("dh", "\u00f0", ["\u0630"], "dental", "fricative", "voiced",
       "Voiced dental fricative."),
    _c("r", "r", ["\u0631"], "alveolar", "trill", "voiced",
       "Voiced alveolar trill."),
    _c("z", "z", ["\u0632"], "alveolar", "fricative", "voiced",
       "Voiced alveolar fricative."),
    _c("s", "s", ["\u0633"], "alveolar", "fricative", "voiceless",
       "Voiceless alveolar fricative."),
    _c("sh", "\u0283", ["\u0634"], "postalveolar", "fricative", "voiceless",
       "Voiceless postalveolar fricative."),
    _c("s_emph", "s\u02e4", ["\u0635"], "alveolar", "fricative", "voiceless",
       "Emphatic counterpart of /s/.", pharyngealized=True,
       note="Pharyngealization is a documented modeling choice, not an uncontested analysis."),
    _c("d_emph", "d\u02e4", ["\u0636"], "alveolar", "stop", "voiced",
       "Emphatic counterpart of /d/. Reference phoneme for dad.", pharyngealized=True,
       note="Realization of dad varies; pharyngealization is a modeling choice. " + _DENTAL_ALVEOLAR),
    _c("t_emph", "t\u02e4", ["\u0637"], "alveolar", "stop", "voiceless",
       "Emphatic counterpart of /t/.", pharyngealized=True,
       note="Pharyngealization is a modeling choice. " + _DENTAL_ALVEOLAR),
    _c("dh_emph", "\u00f0\u02e4", ["\u0638"], "dental", "fricative", "voiced",
       "Emphatic counterpart of the voiced dental fricative.", pharyngealized=True,
       note="Pharyngealization is a modeling choice."),
    _c("ayn", "\u0295", ["\u0639"], "pharyngeal", "fricative", "voiced",
       "Voiced pharyngeal sound.",
       note="Manner is described as fricative or approximant by different authors."),
    _c("gh", "\u0263", ["\u063a"], "uvular", "fricative", "voiced",
       "Voiced uvular fricative.",
       note="Some descriptions classify this sound as velar."),
    _c("f", "f", ["\u0641"], "labiodental", "fricative", "voiceless",
       "Voiceless labiodental fricative."),
    _c("q", "q", ["\u0642"], "uvular", "stop", "voiceless",
       "Reference phoneme for qaf: voiceless uvular stop.",
       note="Realization of qaf varies by dialect.",
       realizations=[
           _realization("\u0294", "Glottal stop realization."),
           _realization("\u0261", "Voiced velar stop realization."),
       ]),
    _c("k", "k", ["\u0643"], "velar", "stop", "voiceless",
       "Voiceless velar stop."),
    _c("l", "l", ["\u0644"], "alveolar", "lateral", "voiced",
       "Voiced alveolar lateral."),
    _c("m", "m", ["\u0645"], "bilabial", "nasal", "voiced",
       "Voiced bilabial nasal."),
    _c("n", "n", ["\u0646"], "alveolar", "nasal", "voiced",
       "Voiced alveolar nasal."),
    _c("h", "h", ["\u0647"], "glottal", "fricative", "voiceless",
       "Voiceless glottal fricative."),
    _c("w", "w", ["\u0648"], "labiovelar", "approximant", "voiced",
       "Labial-velar glide.",
       note="The same letter also writes the long vowel /u:/ (a vowel, not this consonant)."),
    _c("y", "j", ["\u064a"], "palatal", "approximant", "voiced",
       "Palatal glide.",
       note="The same letter also writes the long vowel /i:/ (a vowel, not this consonant)."),
)

_BY_ID: dict[str, Consonant] = {c.sound_id: c for c in CONSONANTS}


def list_consonants() -> list[Consonant]:
    return list(CONSONANTS)


def get_consonant(sound_id: str) -> Consonant | None:
    return _BY_ID.get(sound_id)