import itertools

import pytest

from app.schemas.stress import StressResult
from app.syllable.representation import build_word
from app.syllable.stress import (
    NOT_IMPLEMENTED,
    RULES,
    STRESS_MARK,
    get_rule,
    list_rules,
    stress_arabic,
    stress_ipa,
    stress_sound_ids,
    stress_word,
)

TOKENS = {
    "m": "msa-c-m", "k": "msa-c-k", "t": "msa-c-t", "b": "msa-c-b",
    "r": "msa-c-r", "s": "msa-c-s", "d": "msa-c-d", "y": "msa-c-y",
    "w": "msa-c-w", "z": "msa-c-z", "l": "msa-c-l", "n": "msa-c-n", "h": "msa-c-h",
    "a": "msa-v-a_short", "i": "msa-v-i_short", "u": "msa-v-u_short",
    "aa": "msa-v-a_long", "ii": "msa-v-i_long", "uu": "msa-v-u_long",
}


def ids(spec):
    return [TOKENS[t] for t in spec.split()]


def st(spec, form="full"):
    return stress_sound_ids(ids(spec), form)


MAKTAB = "\u0645\u064e\u0643\u0652\u062a\u064e\u0628\u0652"


# ---------- rules ----------

def test_rule_registry():
    assert [r.rule_id for r in RULES] == [f"ST-0{n}" for n in range(1, 7)]
    assert list_rules() == list(RULES)
    assert get_rule("ST-05").kind == "scope"
    assert {r.rule_id for r in RULES if r.inference} == {"ST-06"}
    for r in RULES:
        assert r.profile == "msa"
        assert r.provenance.verification == "unverified"
        if not r.inference:
            assert r.provenance.sources[0].author == "Karin C. Ryding"
        else:
            assert r.provenance.evidence_status == "generalization"


# ---------- full form ----------

def test_two_syllables_first_stressed_cvc_cvc():
    r = st("m a k t a b")
    assert r.status == "assigned" and r.stressed_index == 0 and r.rule_id == "ST-01"
    assert r.marked_ipa == STRESS_MARK + "mak.tab"


def test_two_syllables_final_cvv_not_stressed():
    r = st("m a k aa")
    assert r.stressed_index == 0 and r.rule_id == "ST-01"


def test_two_syllables_cv_cv():
    assert st("h i y a").stressed_index == 0


def test_strong_cvv_penult():
    r = st("k a t aa b a")
    assert r.stressed_index == 1 and r.rule_id == "ST-02"
    assert r.syllables[1].weight == "heavy"


def test_strong_cvc_penult_four_syllables_shape():
    r = st("y a k t u b n a")  # CVC-CVC-CV
    assert r.stressed_index == 1 and r.rule_id == "ST-02"


def test_long_word_strong_penult():
    r = st("d a r r a s uu h aa")  # CVC-CV-CVV-CVV
    assert r.stressed_index == 2 and r.rule_id == "ST-02"


def test_weak_penult_goes_to_antepenult():
    r = st("k a t a b a")
    assert r.stressed_index == 0 and r.rule_id == "ST-03"
    assert r.syllables[1].weight == "light"


def test_shape_cvc_cv_cv_cvc_provisional():
    # Shape CVC-CV-CV-CVC only; NOT a confirmed Ryding example (maktabatun stays provisional).
    r = st("m a k t a b a t u n")
    assert r.stressed_index == 1 and r.rule_id == "ST-03"


def test_weak_penult_after_cvc():
    r = st("k u l l u n aa")  # CVC-CV-CVV: penult CV
    assert r.stressed_index == 0 and r.rule_id == "ST-03"


def test_final_never_stressed_property():
    shapes = ["m a", "m aa", "m a k", "m aa k"]
    for combo in itertools.product(shapes, repeat=3):
        spec = " ".join(
            s.replace("m", c) for s, c in zip(combo, ["m", "k", "t"]))
        r = st(spec) if False else stress_sound_ids(ids(spec.replace("aa k", "aa").replace("m a k", "m a")), "full")
        if r.status == "assigned" and len(r.syllables) > 1:
            assert r.stressed_index != len(r.syllables) - 1


def test_exactly_one_stressed_syllable():
    for spec in ("m a k t a b", "k a t a b a", "k a t aa b a"):
        r = st(spec)
        assert sum(s.stressed for s in r.syllables) == 1


# ---------- monosyllables ----------

def test_monosyllable_full_no_rule():
    r = st("m aa")
    assert r.status == "no_rule_available"
    assert r.stressed_index is None and r.rule_id is None and r.marked_ipa is None
    assert any("Monosyllable" in n for n in r.notes)
    assert r.word is not None and not any(s.stressed for s in r.syllables)


def test_monosyllable_cvc_full_no_rule():
    assert st("r a s").status == "no_rule_available"


# ---------- pause form ----------

def test_pause_final_cvvc():
    r = st("w a z ii r", "pause")
    assert r.stressed_index == 1 and r.rule_id == "ST-04"
    assert r.syllables[1].weight == "superheavy"


def test_pause_monosyllable_cvcc_uses_st04():
    r = st("r a b t", "pause")
    assert r.status == "assigned" and r.stressed_index == 0 and r.rule_id == "ST-04"


def test_pause_without_superheavy_final_uses_full_rules():
    r = st("m a k t a b", "pause")
    assert r.stressed_index == 0 and r.rule_id == "ST-01"
    assert any(s.rule_id == "ST-04" for s in r.steps)


def test_pause_three_syllables_final_cvvc():
    r = st("k a t a b ii r".replace("b ii r", "b ii r"), "pause")
    assert r.stressed_index == 2 and r.rule_id == "ST-04"


def test_pause_nonfinal_superheavy_penult_uses_inference():
    r = st("k a m aa k t a", "pause")
    assert r.stressed_index == 1 and r.rule_id == "ST-02"
    assert r.syllables[1].weight == "superheavy"
    assert r.inference_rules_used == ["ST-06"]
    assert any("ST-06" in w for w in r.warnings)


def test_pause_nonfinal_superheavy_antepenult():
    r = st("m aa k t a b a", "pause")  # CVVC-CV-CV: penult light
    assert r.stressed_index == 0 and r.rule_id == "ST-03"
    assert r.inference_rules_used == []


def test_full_form_rejects_superheavy_syllable():
    r = st("w a z ii r", "full")
    assert r.status == "failed" and r.word is None
    assert [i.code for i in r.issues] == ["SY-04"]


# ---------- failures pass through ----------

def test_failed_initial_vowel():
    r = st("a m")
    assert r.status == "failed" and r.issues[0].code == "PT-01"
    assert r.stressed_index is None and r.syllables == []


def test_failed_empty_and_unknown():
    assert stress_sound_ids([]).issues[0].code == "INPUT-EMPTY"
    assert stress_sound_ids(["msa-c-zzz"]).issues[0].code == "INPUT-UNKNOWN-SOUND"


def test_invalid_form_raises():
    for fn, arg in ((stress_sound_ids, ids("m a")), (stress_ipa, "ma"),
                    (stress_arabic, MAKTAB)):
        with pytest.raises(ValueError):
            fn(arg, "quranic")


# ---------- readers ----------

def test_ipa_entry():
    r = stress_ipa("maktab")
    assert r.status == "assigned" and r.stressed_index == 0
    assert r.input_kind == "ipa" and r.input_text == "maktab"


def test_ipa_rejection_reports_failed():
    r = stress_ipa("mak tab")
    assert r.status == "failed" and r.issues[0].code == "INPUT-WHITESPACE"


def test_arabic_entry_preserves_input():
    r = stress_arabic(MAKTAB)
    assert r.status == "assigned" and r.stressed_index == 0
    assert r.input_text == MAKTAB and r.input_kind == "arabic"
    assert r.marked_ipa == STRESS_MARK + "mak.tab"


def test_arabic_missing_vowel_rejected():
    r = stress_arabic("\u0645\u0643\u064e")
    assert r.status == "failed" and r.issues[0].code == "INPUT-MISSING-DIACRITIC"


def test_stress_word_directly():
    w = build_word([(TOKENS["m"], TOKENS["a"], [TOKENS["k"]]),
                    (TOKENS["t"], TOKENS["a"], [TOKENS["b"]])])
    r = stress_word(w)
    assert r.status == "assigned" and r.stressed_index == 0


# ---------- explanation and honesty ----------

def test_explanation_content():
    r = st("k a t a b a")
    assert all(s.reason for s in r.syllables)
    assert "ST-03" in r.syllables[0].reason and "never stressed" in r.syllables[2].reason
    assert [s.weight for s in r.syllables] == ["light", "light", "light"]
    assert r.steps and all(s.verification == "unverified" for s in r.steps)


def test_everything_unverified_and_not_implemented_listed():
    r = st("m a k t a b")
    assert r.all_rules_unverified
    assert r.not_implemented == NOT_IMPLEMENTED
    assert "MSA read aloud" in r.notice


def test_no_dialect_or_other_variety_fields():
    dump = st("m a k t a b").model_dump_json().lower()
    for bad in ("cairene", "sanani", "mora", "foot"):
        assert bad not in dump


def test_round_trip_json():
    r = st("k a m aa k t a", "pause")
    assert StressResult.model_validate_json(r.model_dump_json()) == r

