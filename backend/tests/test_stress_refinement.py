import pytest

from app.syllable.stress import (
    DEFAULT_USE_INFERENCE,
    MONO_NOTE,
    RULES,
    STRESS_MARK,
    get_rule,
    stress_arabic,
    stress_ipa,
    stress_sound_ids,
)

TOKENS = {
    "m": "msa-c-m", "k": "msa-c-k", "t": "msa-c-t", "b": "msa-c-b",
    "r": "msa-c-r", "d": "msa-c-d", "w": "msa-c-w", "z": "msa-c-z",
    "a": "msa-v-a_short", "i": "msa-v-i_short",
    "aa": "msa-v-a_long", "ii": "msa-v-i_long",
}


def ids(spec):
    return [TOKENS[t] for t in spec.split()]


def st(spec, form="full", **kw):
    return stress_sound_ids(ids(spec), form, **kw)


NONFINAL_SUPERHEAVY = "k a m aa k t a"  # ka.maak.ta, pause form


# ---------- rule metadata ----------

def test_evidence_types():
    kinds = {r.rule_id: r.evidence_type for r in RULES}
    assert kinds["ST-06"] == "inference"
    assert all(v == "source_supported" for k, v in kinds.items() if k != "ST-06")


def test_source_wording_fragments_are_short_and_flagged():
    for r in RULES:
        if r.inference:
            assert r.source_wording is None and r.inference_reasoning
            continue
        assert r.wording_note and "verify" in r.wording_note
        for frag in r.source_wording.split(" / "):
            assert 0 < len(frag.split()) < 15


def test_inference_rule_is_disableable_and_not_described_as_ryding():
    r = get_rule("ST-06")
    assert r.can_disable and "NOT stated by Ryding" in r.description
    assert not r.provenance.sources
    assert "stated by Ryding" in r.provenance.notes


def test_every_rule_has_table_fields():
    for r in RULES:
        assert r.condition and r.action and r.context in ("full", "pause", "both")
        assert r.provenance.verification == "unverified"


def test_st05_never_assigns_stress():
    for spec, form in [("m a k t a b", "full"), ("k a t a b a", "full"),
                       ("m aa", "full"), ("w a z ii r", "pause"), (NONFINAL_SUPERHEAVY, "pause")]:
        r = st(spec, form)
        assert r.rule_id != "ST-05"
        assert all(s.rule_id != "ST-05" for s in r.steps)


# ---------- inference switch ----------

def test_default_inference_is_on_and_flagged():
    assert DEFAULT_USE_INFERENCE is True
    r = st(NONFINAL_SUPERHEAVY, "pause")
    assert r.status == "assigned" and r.stressed_index == 1
    assert r.decided_by_inference and r.inference_rules_used == ["ST-06"]
    assert r.inference_enabled
    assert any("ST-06" in w for w in r.warnings)
    assert any(s.rule_id == "ST-06" and s.inference for s in r.steps)
    assert "INFERENCE" in [s for s in r.steps if s.rule_id == "ST-06"][0].message


def test_inference_disabled_gives_no_rule_available():
    r = st(NONFINAL_SUPERHEAVY, "pause", use_inference=False)
    assert r.status == "no_rule_available" and r.word is not None
    assert r.stressed_index is None and r.rule_id is None and r.marked_ipa is None
    assert not r.inference_enabled and not r.decided_by_inference
    assert r.inference_rules_used == []
    assert any("disabled" in w for w in r.warnings)
    assert not any(s.stressed for s in r.syllables)


@pytest.mark.parametrize("spec,form", [
    ("m a k t a b", "full"), ("k a t a b a", "full"), ("k a t aa b a", "full"),
    ("w a z ii r", "pause"), ("m aa k t a b a", "pause"),
])
def test_inference_flag_does_not_change_non_dependent_results(spec, form):
    a = st(spec, form, use_inference=True)
    b = st(spec, form, use_inference=False)
    assert (a.status, a.stressed_index, a.rule_id) == (b.status, b.stressed_index, b.rule_id)
    assert not a.decided_by_inference


def test_inference_flag_on_every_entry_point():
    for fn, arg in ((stress_ipa, "kama\u02d0kta"),):
        assert fn(arg, "pause", use_inference=False).status == "no_rule_available"


# ---------- monosyllables and exclusions ----------

def test_monosyllable_note_is_a_coverage_statement():
    r = st("m aa")
    assert r.status == "no_rule_available"
    assert MONO_NOTE in r.notes
    assert "does not claim" in MONO_NOTE


def test_pause_monosyllable_superheavy_uses_st04():
    r = st("r a b t", "pause")
    assert r.status == "assigned" and r.rule_id == "ST-04" and r.stressed_index == 0


def test_exclusions_stated_in_results():
    full = st("m a k t a b")
    pause = st("m a k t a b", "pause")
    for r in (full, pause):
        assert any("nisba" in x for x in r.not_implemented)
        assert any("marbuuTa" in x for x in r.not_implemented)
    assert not any("pause-form nisba" in n and "may be stressed" in n for n in full.notes)
    assert any("may be stressed differently" in n for n in pause.notes)


# ---------- failed stage ----------

@pytest.mark.parametrize("spec,stage", [
    ("a m", "phonotactics"),
    ("m a i", "syllabification"),
    ("m", "syllabification"),
])
def test_failed_stage_for_sound_ids(spec, stage):
    r = st(spec)
    assert r.status == "failed" and r.failed_stage == stage
    assert r.word is None and r.stressed_index is None and r.syllables == []
    assert any(stage in n for n in r.notes)


def test_failed_stage_input():
    assert stress_sound_ids(["msa-c-zzz"]).failed_stage == "input"
    assert stress_sound_ids([]).failed_stage == "input"
    assert stress_ipa("mak tab").failed_stage == "input"
    assert stress_arabic("\u0645\u0643\u064e").failed_stage == "input"


def test_successful_results_have_no_failed_stage():
    assert st("m a k t a b").failed_stage is None


def test_full_form_superheavy_fails_at_syllabification():
    r = st("w a z ii r", "full")
    assert r.status == "failed" and r.failed_stage == "syllabification"


# ---------- IPA is display only ----------

def test_marked_ipa_does_not_change_sounds():
    seq = ids("m a k t a b")
    r = stress_sound_ids(seq)
    assert r.sound_ids == seq and r.word.sound_ids == seq
    assert r.marked_ipa.startswith(STRESS_MARK)
    assert STRESS_MARK not in "".join(r.sound_ids)

