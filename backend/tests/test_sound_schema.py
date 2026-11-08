import pytest
from pydantic import ValidationError

from app.schemas.phonology import ConsonantFeatures
from app.schemas.provenance import Provenance
from app.schemas.sound import SCHEMA_VERSION, Consonant, Realization

TA = "\u062a"
QAF = "\u0642"
GLOTTAL_STOP = "\u0294"


def _prov() -> Provenance:
    return Provenance(evidence_status="engineering_assumption")


def _features() -> ConsonantFeatures:
    return ConsonantFeatures(place="alveolar", manner="stop", voicing="voiceless")


def make(**overrides) -> Consonant:
    data = dict(
        sound_id="msa-c-t",
        profile="msa",
        ipa="t",
        graphemes=[TA],
        features=_features(),
        provenance=_prov(),
    )
    data.update(overrides)
    return Consonant(**data)


def test_minimal_consonant_is_valid():
    c = make()
    assert c.kind == "consonant"
    assert c.realizations == []


def test_ipa_rejects_arabic_script():
    with pytest.raises(ValidationError):
        make(ipa=TA)


@pytest.mark.parametrize("bad", ["/t/", "[t]", "t/"])
def test_ipa_rejects_slashes_and_brackets(bad):
    with pytest.raises(ValidationError):
        make(ipa=bad)


def test_ipa_rejects_empty():
    with pytest.raises(ValidationError):
        make(ipa="")


def test_ipa_rejects_whitespace():
    with pytest.raises(ValidationError):
        make(ipa="t s")


def test_graphemes_reject_latin_letters():
    with pytest.raises(ValidationError):
        make(graphemes=["t"])


def test_graphemes_reject_mixed_script():
    with pytest.raises(ValidationError):
        make(graphemes=[TA + "a"])


def test_graphemes_accept_arabic_letter():
    assert make(graphemes=[TA]).graphemes == [TA]


def test_graphemes_reject_duplicates():
    with pytest.raises(ValidationError):
        make(graphemes=[TA, TA])


def test_sound_id_must_match_kind():
    with pytest.raises(ValidationError):
        make(sound_id="msa-v-t")


def test_sound_id_must_match_profile():
    with pytest.raises(ValidationError):
        make(sound_id="quranic-c-t")


@pytest.mark.parametrize("bad", ["MSA-c-t", "msa-c-", "msa_c_t"])
def test_sound_id_bad_format(bad):
    with pytest.raises(ValidationError):
        make(sound_id=bad)


def test_phoneme_and_realization_are_separate_fields():
    c = make(
        sound_id="msa-c-q",
        ipa="q",
        graphemes=[QAF],
        features=ConsonantFeatures(place="uvular", manner="stop", voicing="voiceless"),
        realizations=[
            Realization(
                phonetic=GLOTTAL_STOP,
                profile="msa",
                context_note="validation test only",
                provenance=_prov(),
            )
        ],
    )
    assert c.ipa != c.realizations[0].phonetic


def test_realization_rejects_arabic_script():
    with pytest.raises(ValidationError):
        Realization(phonetic=QAF, profile="msa", provenance=_prov())


def test_realization_rejects_brackets():
    with pytest.raises(ValidationError):
        Realization(phonetic="[q]", profile="msa", provenance=_prov())


def test_default_schema_version():
    assert make().schema_version == SCHEMA_VERSION == "1"


def test_unknown_field_is_rejected():
    with pytest.raises(ValidationError):
        make(extra_field="x")