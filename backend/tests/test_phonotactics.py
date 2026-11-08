import pytest
from pydantic import ValidationError

from app.phonology.queries import get_sound_by_id
from app.syllable.phonotactics import (
    MAX_SEQUENCE_LENGTH,
    RULES,
    get_rule,
    list_rules,
    validate_sequence,
)

TOKENS = {
    "m": "msa-c-m", "k": "msa-c-k", "t": "msa-c-t", "b": "msa-c-b",
    "r": "msa-c-r", "s": "msa-c-s", "h": "msa-c-h", "hha": "msa-c-hha",
    "w": "msa-c-w", "y": "msa-c-y", "l": "msa-c-l", "n": "msa-c-n",
    "a": "msa-v-a_short", "i": "msa-v-i_short", "u": "msa-v-u_short",
    "aa": "msa-v-a_long", "ii": "msa-v-i_long", "uu": "msa-v-u_long",
}


def ids(spec: str) -> list[str]:
    return [TOKENS[t] for t in spec.split()]


def codes(result) -> list[str]:
    return [i.code for i in result.issues]


# ---------- fixtures and rules ----------

def test_token_ids_exist_in_m3():
    for sid in TOKENS.values():
        assert get_sound_by_id(sid) is not None, sid


def test_rule_set():
    assert [r.rule_id for r in RULES] == ["PT-01", "PT-02", "PT-03", "PT-04", "PT-05"]
    assert list_rules() == list(RULES)
    assert get_rule("PT-03") is RULES[2]
    assert get_rule("PT-99") is None


def test_every_rule_is_source_supported_but_unverified():
    for r in RULES:
        assert r.profile == "msa"
        assert r.provenance.evidence_status == "source_supported"
        assert r.provenance.verification == "unverified"
        src = r.provenance.sources[0]
        assert src.author == "Karin C. Ryding" and src.year == 2005
        assert src.locator


def test_only_pt05_is_not_implemented():
    assert [r.rule_id for r in RULES if not r.implemented] == ["PT-05"]


def test_rule_schema_rejects_other_profiles():
    data = RULES[0].model_dump()
    data["profile"] = "quranic"
    with pytest.raises(ValidationError):
        type(RULES[0]).model_validate(data)


def test_rule_schema_rejects_unknown_fields():
    data = RULES[0].model_dump()
    data["dialect"] = "cairene"
    with pytest.raises(ValidationError):
        type(RULES[0]).model_validate(data)


# ---------- valid sequences ----------

@pytest.mark.parametrize("spec", [
    "m a", "r a s", "t a b", "m a k t a b", "m aa", "r ii m", "n uu n",
])
def test_valid_full_form(spec):
    r = validate_sequence(ids(spec))
    assert r.valid and r.issues == []
    assert r.checked_rules == ["PT-01", "PT-02", "PT-03", "PT-04"]
    assert r.not_implemented_rules == ["PT-05"]
    assert r.all_rules_unverified


# ---------- full vs pause form ----------

def test_final_cluster_pause_form_ok():
    assert validate_sequence(ids("r a b t"), "pause").valid


def test_final_cluster_full_form_error():
    r = validate_sequence(ids("r a b t"), "full")
    assert not r.valid and codes(r) == ["PT-03"]
    assert (r.issues[0].start, r.issues[0].end) == (2, 4)


def test_final_identical_consonants_pause_form_ok():
    assert validate_sequence(ids("hha u b b".replace("b b", "b b")), "pause").valid


def test_final_run_of_three_always_error():
    for form in ("full", "pause"):
        r = validate_sequence(ids("r a b t s"), form)
        assert not r.valid and codes(r) == ["PT-03"]


# ---------- PT-01 / PT-02 / PT-05 ----------

def test_initial_vowel_error():
    r = validate_sequence(ids("a m"))
    assert not r.valid and codes(r) == ["PT-01"]


def test_initial_long_vowel_error():
    assert codes(validate_sequence(ids("aa m"))) == ["PT-01"]


def test_initial_cluster_error_plus_pt05_notice():
    r = validate_sequence(ids("k t a b"))
    assert not r.valid
    assert codes(r) == ["PT-02", "PT-05"]
    assert r.issues[1].severity == "info"


def test_initial_cluster_of_three_reported_once():
    r = validate_sequence(ids("k t r a"))
    assert codes(r) == ["PT-02", "PT-05"]
    assert (r.issues[0].start, r.issues[0].end) == (0, 3)


# ---------- PT-03 medial ----------

def test_medial_two_consonants_ok():
    assert validate_sequence(ids("m a k t a b")).valid


def test_medial_three_consonants_error():
    r = validate_sequence(ids("m a k t r a"))
    assert not r.valid and codes(r) == ["PT-03"]
    assert (r.issues[0].start, r.issues[0].end) == (2, 5)


# ---------- PT-04 ----------

@pytest.mark.parametrize("spec", ["b i w", "b u y"])
def test_marginal_glide_warns_but_stays_valid(spec):
    r = validate_sequence(ids(spec))
    assert r.valid and codes(r) == ["PT-04"]
    assert r.issues[0].severity == "warning"


@pytest.mark.parametrize("spec", ["b a w", "b a y", "b i y", "b u w", "b i w a", "b u y a"])
def test_permitted_glide_sequences_no_issue(spec):
    assert validate_sequence(ids(spec)).issues == []


# ---------- input handling ----------

def test_empty_input():
    r = validate_sequence([])
    assert not r.valid and codes(r) == ["INPUT-EMPTY"]
    assert r.checked_rules == []


def test_unknown_sound_id():
    r = validate_sequence(["msa-c-m", "msa-c-zzz"])
    assert not r.valid and codes(r) == ["INPUT-UNKNOWN-SOUND"]
    assert (r.issues[0].start, r.issues[0].end) == (1, 2)
    assert r.checked_rules == []


def test_arabic_script_is_not_a_sound_id():
    r = validate_sequence(["\u0645", "\u064e"])
    assert codes(r) == ["INPUT-UNKNOWN-SOUND", "INPUT-UNKNOWN-SOUND"]


def test_too_long():
    r = validate_sequence(["msa-c-m"] * (MAX_SEQUENCE_LENGTH + 1))
    assert codes(r) == ["INPUT-TOO-LONG"]


def test_invalid_form_raises():
    with pytest.raises(ValueError):
        validate_sequence(ids("m a"), "quranic")  # type: ignore[arg-type]


def test_input_is_not_mutated():
    seq = ids("m a k t a b")
    before = list(seq)
    validate_sequence(seq)
    assert seq == before


def test_result_serializes_to_json():
    r = validate_sequence(ids("k t a b"))
    assert '"PT-02"' in r.model_dump_json()
