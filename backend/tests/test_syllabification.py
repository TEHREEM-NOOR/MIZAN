import pytest

from app.phonology.queries import get_sound_by_id
from app.schemas.syllabification import SyllabificationResult
from app.syllable.input_reader import MAX_INPUT_CHARS, read_arabic, read_ipa
from app.syllable.syllabifier import (
    RULES,
    list_rules,
    syllabify_arabic,
    syllabify_ipa,
    syllabify_sound_ids,
)

TOKENS = {
    "m": "msa-c-m", "k": "msa-c-k", "t": "msa-c-t", "b": "msa-c-b",
    "r": "msa-c-r", "s": "msa-c-s", "d": "msa-c-d", "w": "msa-c-w",
    "y": "msa-c-y", "l": "msa-c-l",
    "a": "msa-v-a_short", "i": "msa-v-i_short", "u": "msa-v-u_short",
    "aa": "msa-v-a_long", "ii": "msa-v-i_long", "uu": "msa-v-u_long",
}


def ids(spec: str) -> list[str]:
    return [TOKENS[t] for t in spec.split()]


def codes(result) -> list[str]:
    return [i.code for i in result.issues]


def sy(spec, form="full"):
    return syllabify_sound_ids(ids(spec), form)


# Arabic literals as escapes (mechanical reader tests, not Ryding examples)
MAKTAB = "\u0645\u064e\u0643\u0652\u062a\u064e\u0628\u0652"


def test_token_ids_exist():
    for sid in TOKENS.values():
        assert get_sound_by_id(sid) is not None


# ---------- rules ----------

def test_rule_registry():
    assert [r.rule_id for r in RULES] == [f"SY-0{n}" for n in range(1, 7)]
    assert list_rules() == list(RULES)
    inf = {r.rule_id for r in RULES if r.inference}
    assert inf == {"SY-05", "SY-06"}
    for r in RULES:
        assert r.provenance.verification == "unverified"
        if r.inference:
            assert r.provenance.evidence_status == "generalization"
        else:
            assert r.provenance.evidence_status == "source_supported"
            assert r.provenance.sources[0].author == "Karin C. Ryding"


# ---------- sound-id syllabification ----------

def test_maktab():
    r = sy("m a k t a b")
    assert r.success and r.input_kind == "sound_ids"
    assert r.patterns == ["CVC", "CVC"]
    assert r.ipa == "mak.tab"
    assert [s.position for s in r.word.syllables] == ["initial", "final"]
    assert r.word.syllables[0].coda == ["msa-c-k"]
    assert r.word.syllables[1].onset == ["msa-c-t"]
    assert "SY-05" in r.applied_rules and r.inference_rules_used == ["SY-05"]
    assert r.alternatives == []


def test_open_syllables():
    r = sy("m a k a")
    assert r.patterns == ["CV", "CV"] and r.ipa == "ma.ka"


def test_long_vowel_syllable():
    r = sy("m aa k a")
    assert r.patterns == ["CVV", "CV"]


def test_three_syllables():
    r = sy("k a t a b a")
    assert r.patterns == ["CV", "CV", "CV"]
    assert [s.position for s in r.word.syllables] == ["initial", "medial", "final"]


def test_geminate_split_uses_sy06():
    r = sy("d a r r a s a")
    assert r.success and r.ipa == "dar.ra.sa"
    assert r.patterns == ["CVC", "CV", "CV"]
    assert "SY-06" in r.applied_rules
    assert set(r.inference_rules_used) == {"SY-06"}


def test_glide_in_coda():
    r = sy("b a y t a")
    assert r.success and r.patterns == ["CVC", "CV"]
    assert r.word.syllables[0].coda == ["msa-c-y"]


def test_glide_as_onset():
    r = sy("w a l a")
    assert r.patterns == ["CV", "CV"]


def test_final_single_consonant_full_form():
    assert sy("m a k t a b", "full").success


# ---------- pause form ----------

def test_pause_final_cvcc():
    r = sy("r a b t", "pause")
    assert r.success and r.patterns == ["CVCC"]
    assert r.word.syllables[0].position == "only"


def test_pause_final_cvvc():
    r = sy("r ii m", "pause")
    assert r.success and r.patterns == ["CVVC"]
    assert "SY-04" in r.applied_rules


def test_full_form_rejects_cvvc():
    r = sy("r ii m", "full")
    assert not r.success and codes(r) == ["SY-04"] and r.word is None


def test_full_form_final_cluster_rejected_by_phonotactics():
    r = sy("r a b t", "full")
    assert not r.success and codes(r) == ["PT-03"] and r.steps == []


def test_cvvcc_has_no_pattern():
    r = sy("r ii m t", "pause")
    assert not r.success and codes(r) == ["SY-03"]


def test_pause_medial_cvvc_warns():
    r = sy("m aa k t a", "pause")
    assert r.success and r.patterns == ["CVVC", "CV"]
    assert len(r.warnings) == 1


def test_full_medial_cvvc_rejected():
    r = sy("m aa k t a", "full")
    assert not r.success and codes(r) == ["SY-04"]


# ---------- rejections ----------

def test_initial_vowel():
    r = sy("a m")
    assert not r.success and codes(r) == ["PT-01"] and r.word is None


def test_initial_cluster():
    r = sy("k t a b")
    assert not r.success and "PT-02" in codes(r)


def test_hiatus():
    r = sy("m a i")
    assert not r.success and codes(r) == ["SY-01"]
    assert r.issues[0].start == 2


def test_no_vowel():
    r = sy("m")
    assert not r.success and codes(r) == ["SY-02"]


def test_empty():
    r = syllabify_sound_ids([])
    assert not r.success and codes(r) == ["INPUT-EMPTY"]


def test_unknown_id():
    r = syllabify_sound_ids(["msa-c-m", "msa-c-zzz"])
    assert not r.success and codes(r) == ["INPUT-UNKNOWN-SOUND"]


def test_too_long():
    r = syllabify_sound_ids(["msa-c-m"] * 65)
    assert codes(r) == ["INPUT-TOO-LONG"]


def test_invalid_form_raises():
    for fn, arg in ((syllabify_sound_ids, ids("m a")),
                    (syllabify_ipa, "ma"), (syllabify_arabic, MAKTAB)):
        with pytest.raises(ValueError):
            fn(arg, "quranic")


def test_warning_passes_through_on_success():
    r = sy("b i w")
    assert r.success and any(i.code == "PT-04" for i in r.issues)


def test_steps_are_unverified_and_traceable():
    r = sy("m a k t a b")
    assert r.all_rules_unverified
    assert all(s.verification == "unverified" for s in r.steps)
    assert all(s.start is not None and s.end is not None for s in r.steps)
    assert {s.rule_id for s in r.steps} <= {x.rule_id for x in RULES}


def test_result_round_trip_json():
    r = sy("d a r r a s a")
    assert SyllabificationResult.model_validate_json(r.model_dump_json()) == r


def test_input_not_mutated():
    seq = ids("m a k t a b")
    before = list(seq)
    syllabify_sound_ids(seq)
    assert seq == before


# ---------- IPA reader ----------

def test_ipa_maktab():
    r = syllabify_ipa("maktab")
    assert r.success and r.ipa == "mak.tab" and r.input_kind == "ipa"
    assert r.input_text == "maktab" and len(r.tokens) == 6


def test_ipa_long_vowel_and_multichar_symbols():
    assert read_ipa("ma\u02d0ka").sound_ids == ids("m aa k a")
    assert read_ipa("d\u0292a").sound_ids == ["msa-c-j", "msa-v-a_short"]
    assert read_ipa("s\u02e4a").sound_ids == ["msa-c-s_emph", "msa-v-a_short"]
    assert read_ipa("\u0294am").sound_ids[0] == "msa-c-hamza"


@pytest.mark.parametrize("text,code", [
    ("", "INPUT-EMPTY"),
    ("ma ka", "INPUT-WHITESPACE"),
    ("/maka/", "INPUT-DELIMITERS"),
    ("[maka]", "INPUT-DELIMITERS"),
    ("mak.a", "INPUT-UNSUPPORTED-SYMBOL"),
    ("mekab", "INPUT-UNSUPPORTED-SYMBOL"),
    ("ma\u02c8ka", "INPUT-UNSUPPORTED-SYMBOL"),
    ("\u0645\u064e", "INPUT-UNSUPPORTED-SYMBOL"),
    ("m" * (MAX_INPUT_CHARS + 1), "INPUT-TOO-LONG"),
])
def test_ipa_rejections(text, code):
    r = syllabify_ipa(text)
    assert not r.success and codes(r) == [code] and r.word is None


# ---------- Arabic reader ----------

def test_arabic_maktab():
    r = syllabify_arabic(MAKTAB)
    assert r.success and r.input_kind == "arabic"
    assert r.sound_ids == ids("m a k t a b")
    assert r.ipa == "mak.tab" and r.patterns == ["CVC", "CVC"]
    assert r.input_text == MAKTAB  # preserved exactly


def test_arabic_long_vowels():
    assert read_arabic("\u0645\u064e\u0627").sound_ids == ids("m aa")
    assert read_arabic("\u0645\u0650\u064a").sound_ids == ids("m ii")
    assert read_arabic("\u0645\u064f\u0648").sound_ids == ids("m uu")


def test_arabic_glide_consonants():
    assert read_arabic("\u0648\u064e\u0644\u064e").sound_ids == ids("w a l a")
    assert read_arabic("\u0628\u064e\u064a\u0652\u062a\u064e").sound_ids == ids("b a y t a")


def test_arabic_shadda_both_orders():
    expected = ids("d a r r a s a")
    assert read_arabic("\u062f\u064e\u0631\u0651\u064e\u0633\u064e").sound_ids == expected
    assert read_arabic("\u062f\u064e\u0631\u064e\u0651\u0633\u064e").sound_ids == expected
    r = syllabify_arabic("\u062f\u064e\u0631\u0651\u064e\u0633\u064e")
    assert r.success and r.ipa == "dar.ra.sa"


def test_arabic_hamza_letter():
    r = read_arabic("\u0623\u064e\u0645\u0652")
    assert r.ok and r.sound_ids[0] == "msa-c-hamza"


def test_arabic_token_spans_cover_original():
    r = read_arabic(MAKTAB)
    assert r.tokens[0].start == 0 and r.tokens[-1].end == len(MAKTAB)


@pytest.mark.parametrize("text,code", [
    ("", "INPUT-EMPTY"),
    ("\u0645\u064e \u0643\u064e", "INPUT-WHITESPACE"),
    ("\u0645\u0643\u064e", "INPUT-MISSING-DIACRITIC"),
    ("\u0645\u0651", "INPUT-MISSING-DIACRITIC"),
    ("\u0645\u0651\u0652", "INPUT-INVALID-DIACRITICS"),
    ("\u0645\u064e\u064f", "INPUT-INVALID-DIACRITICS"),
    ("\u0645\u064e\u0643\u064b", "INPUT-UNSUPPORTED-DIACRITIC"),
    ("\u0645\u064e\u0670", "INPUT-UNSUPPORTED-DIACRITIC"),
    ("\u064e\u0645", "INPUT-STRAY-DIACRITIC"),
    ("\u0627\u064e\u0645\u0652", "INPUT-UNSUPPORTED-ALIF"),
    ("\u0645\u0652\u0627", "INPUT-AMBIGUOUS-ALIF"),
    ("\u0645\u064e\u0648", "INPUT-AMBIGUOUS-GLIDE"),
    ("\u0645\u064e\u0629\u064e", "INPUT-UNSUPPORTED-CHAR"),
    ("\u0645\u064e\u0649", "INPUT-UNSUPPORTED-CHAR"),
    ("\u0645\u0640\u064e", "INPUT-UNSUPPORTED-CHAR"),
    ("\u0645\u064e\u0622", "INPUT-UNSUPPORTED-CHAR"),
    ("m", "INPUT-UNSUPPORTED-CHAR"),
    ("\u0645" * (MAX_INPUT_CHARS + 1), "INPUT-TOO-LONG"),
])
def test_arabic_rejections(text, code):
    r = syllabify_arabic(text)
    assert not r.success and codes(r) == [code] and r.word is None
    assert r.sound_ids == []


def test_arabic_silent_alif_after_long_u_is_rejected():
    r = read_arabic("\u062f\u064e\u0631\u064e\u0633\u064f\u0648\u0627")
    assert not r.ok and r.issues[0].code == "INPUT-AMBIGUOUS-ALIF"


def test_arabic_initial_cluster_reaches_phonotactics():
    r = syllabify_arabic("\u0645\u0652\u0643\u064e")
    assert not r.success and "PT-02" in codes(r)
