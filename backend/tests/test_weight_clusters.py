import pytest
from pydantic import ValidationError

from app.schemas.weight_clusters import ClusterAnalysis, WordWeight
from app.syllable.clusters import analyze_clusters
from app.syllable.representation import build_syllable, build_word
from app.syllable.syllabifier import syllabify_sound_ids
from app.syllable.weight import (
    RULES,
    list_rules,
    rule_for_pattern,
    weigh_syllable,
    weigh_syllabification,
    weigh_word,
)

TOKENS = {
    "m": "msa-c-m", "k": "msa-c-k", "t": "msa-c-t", "b": "msa-c-b",
    "r": "msa-c-r", "s": "msa-c-s", "d": "msa-c-d", "y": "msa-c-y",
    "a": "msa-v-a_short", "i": "msa-v-i_short", "u": "msa-v-u_short",
    "aa": "msa-v-a_long", "ii": "msa-v-i_long", "uu": "msa-v-u_long",
}


def ids(spec):
    return [TOKENS[t] for t in spec.split()]


def cl(spec, form="full"):
    return analyze_clusters(ids(spec), form)


# ---------- weight rules ----------

def test_weight_rule_registry():
    assert [r.rule_id for r in RULES] == ["WT-01", "WT-02", "WT-03"]
    assert list_rules() == list(RULES)
    assert [r.weight for r in RULES] == ["light", "heavy", "superheavy"]
    for r in RULES:
        assert r.profile == "msa"
        assert r.provenance.evidence_status == "source_supported"
        assert r.provenance.verification == "unverified"
        assert r.provenance.sources[0].author == "Karin C. Ryding"


def test_every_pattern_has_exactly_one_rule():
    for p in ("CV", "CVV", "CVC", "CVVC", "CVCC"):
        assert rule_for_pattern(p) is not None
    assert rule_for_pattern("CVVCC") is None
    all_patterns = [p for r in RULES for p in r.patterns]
    assert len(all_patterns) == len(set(all_patterns)) == 5


# ---------- weight classification ----------

@pytest.mark.parametrize("onset,nuc,coda,pattern,weight,rule,nlen,csize", [
    ("m", "a", [], "CV", "light", "WT-01", "short", 0),
    ("m", "aa", [], "CVV", "heavy", "WT-02", "long", 0),
    ("r", "a", ["t"], "CVC", "heavy", "WT-02", "short", 1),
    ("r", "ii", ["m"], "CVVC", "superheavy", "WT-03", "long", 1),
    ("r", "a", ["b", "t"], "CVCC", "superheavy", "WT-03", "short", 2),
])
def test_weigh_each_pattern(onset, nuc, coda, pattern, weight, rule, nlen, csize):
    syl = build_syllable(TOKENS[onset], TOKENS[nuc], [TOKENS[c] for c in coda])
    w = weigh_syllable(syl)
    assert (w.pattern, w.weight, w.rule_id) == (pattern, weight, rule)
    assert (w.nucleus_length, w.coda_size) == (nlen, csize)
    assert w.evidence_status == "source_supported"
    assert w.verification == "unverified"
    assert pattern in w.explanation and weight in w.explanation


def test_glide_coda_counts_as_coda():
    w = weigh_syllable(build_syllable(TOKENS["b"], TOKENS["a"], [TOKENS["y"]]))
    assert w.weight == "heavy" and w.coda_size == 1


def test_weigh_word_maktab():
    word = build_word([(TOKENS["m"], TOKENS["a"], [TOKENS["k"]]),
                       (TOKENS["t"], TOKENS["a"], [TOKENS["b"]])])
    ww = weigh_word(word)
    assert ww.weights == ["heavy", "heavy"]
    assert [s.position for s in ww.syllables] == ["initial", "final"]
    assert ww.all_rules_unverified and ww.form == "full"


def test_weight_not_from_spelling_length():
    short = weigh_word(build_word([(TOKENS["m"], TOKENS["aa"], [])]))
    longer = weigh_word(build_word([(TOKENS["m"], TOKENS["a"], []),
                                    (TOKENS["k"], TOKENS["a"], [])]))
    assert short.weights == ["heavy"] and longer.weights == ["light", "light"]


def test_weigh_syllabification_pause_form():
    r = syllabify_sound_ids(ids("r a b t"), "pause")
    assert weigh_syllabification(r).weights == ["superheavy"]


def test_weigh_failed_syllabification_raises():
    r = syllabify_sound_ids(ids("a m"))
    with pytest.raises(ValueError):
        weigh_syllabification(r)


def test_no_mora_fields():
    fields = set(WordWeight.model_fields) | set(weigh_syllable(
        build_syllable(TOKENS["m"], TOKENS["a"])).model_dump())
    assert not any("mora" in f for f in fields)


def test_weight_round_trip():
    ww = weigh_word(build_word([(TOKENS["m"], TOKENS["a"], [TOKENS["k"]]),
                                (TOKENS["t"], TOKENS["a"], [TOKENS["b"]])]))
    assert WordWeight.model_validate_json(ww.model_dump_json()) == ww


# ---------- clusters ----------

def test_no_clusters():
    r = cl("m a k a")
    assert r.ok and r.clusters == [] and r.cluster_count == 0


def test_single_final_consonant_is_not_a_cluster():
    assert cl("m a k t a b").cluster_count == 1  # only the medial k-t


def test_medial_two_permitted_with_inference():
    r = cl("m a k t a b")
    c = r.clusters[0]
    assert (c.position, c.role, c.status) == ("medial", "heterosyllabic", "permitted")
    assert c.rule_ids == ["PT-03", "SY-05"]
    assert c.inference and c.evidence_status == "generalization"
    assert (c.start, c.end, c.boundary_index) == (2, 4, 3)
    assert c.ipa == "kt" and not c.geminate


def test_geminate_medial_uses_sy06():
    c = cl("d a r r a s a").clusters[0]
    assert c.geminate and c.status == "permitted" and c.rule_ids == ["PT-03", "SY-06"]


def test_medial_three_prohibited():
    c = cl("m a k t r a").clusters[0]
    assert c.status == "prohibited" and c.rule_ids == ["PT-03"]
    assert not c.inference and c.evidence_status == "source_supported"


def test_initial_cluster_prohibited():
    r = cl("k t a b")
    c = r.clusters[0]
    assert (c.position, c.role, c.status, c.rule_ids) == (
        "initial", "onset_cluster", "prohibited", ["PT-02"])
    assert r.prohibited_count == 1


def test_initial_three_reported_once():
    r = cl("k t r a")
    assert r.cluster_count == 1 and r.clusters[0].length == 3


def test_final_two_pause_permitted():
    c = cl("r a b t", "pause").clusters[0]
    assert (c.position, c.role, c.status) == ("final", "coda_cluster", "permitted")
    assert not c.inference


def test_final_two_full_prohibited():
    c = cl("r a b t", "full").clusters[0]
    assert c.status == "prohibited" and "full form" in c.explanation


def test_final_three_always_prohibited():
    for form in ("full", "pause"):
        assert cl("r a b t s", form).clusters[0].status == "prohibited"


def test_multiple_clusters_in_one_word():
    r = cl("k t a b r a s t", "pause")
    assert [c.position for c in r.clusters] == ["initial", "medial", "final"] \
        or r.cluster_count >= 2


def test_every_cluster_has_a_rule_and_is_unverified():
    r = cl("k t a b a r r a b t", "pause")
    assert r.cluster_count >= 3
    for c in r.clusters:
        assert c.rule_ids and c.verification == "unverified"
    assert r.all_rules_unverified


def test_no_pair_specific_rule_is_applied():
    a = cl("m a k t a")
    b = cl("m a s d a")
    assert a.clusters[0].status == b.clusters[0].status == "permitted"
    assert any("pair" in n for n in a.notes)


def test_cluster_input_errors():
    assert analyze_clusters([]).issues[0].code == "INPUT-EMPTY"
    r = analyze_clusters(["msa-c-m", "msa-c-zzz"])
    assert not r.ok and r.issues[0].code == "INPUT-UNKNOWN-SOUND"
    assert analyze_clusters(["msa-c-m"] * 65).issues[0].code == "INPUT-TOO-LONG"
    assert analyze_clusters(["\u0645"]).issues[0].code == "INPUT-UNKNOWN-SOUND"


def test_cluster_invalid_form_raises():
    with pytest.raises(ValueError):
        analyze_clusters(ids("m a"), "quranic")


def test_cluster_result_round_trip_and_consistency():
    r = cl("k t a b")
    assert ClusterAnalysis.model_validate_json(r.model_dump_json()) == r
    with pytest.raises(ValidationError):
        ClusterAnalysis(ok=True, form="full", sound_ids=[], notice="x",
                        issues=[{"code": "X", "severity": "error", "message": "m"}])


def test_clusters_agree_with_syllabification_boundaries():
    seq = ids("m a k t a b")
    r = analyze_clusters(seq)
    syl = syllabify_sound_ids(seq)
    first_coda_end = 2 + len(syl.word.syllables[0].coda)
    assert r.clusters[0].boundary_index == first_coda_end
