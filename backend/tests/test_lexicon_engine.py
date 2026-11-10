"""Comprehensive unit and integration tests for M6 Stem-Based Morphology Engine.

Covers:
- Normal cases (Type 1, Type 2, hollow classes 1-4, multiple broken plurals, Form I apophony)
- StemPackage synthesis and handoff contract
- Word-Formatives Grammar (WFG) rule evaluations (entails, excludes, compatible_with)
- Edge cases (computed variants vs stored stems, preference ranks, compound articles, deverbal relations)
- Invalid cases (unknown entries, missing stems, WFG violations, morphophonemic errors)
- Regression checks (M5 root pattern engine unaffected)
"""

import pytest

from app.lexicon.engine import StemEngine
from app.lexicon.errors import (
    LexicalEntryNotFoundError,
    MorphophonemicError,
    StemSelectionError,
    WFGEvaluationError,
)
from app.lexicon.hollow import (
    compute_hollow_stem_form,
    determine_hollow_stem_variety,
    resolve_hollow_role,
)
from app.lexicon.lookup import LexicalRepository
from app.lexicon.wfg import WFGEvaluator
from app.schemas.lexicon import LexicalEntry, StoredStem, WordSpecifiers
from app.schemas.lexicon_engine import StemSelectionRequest
from app.schemas.provenance import Provenance, SourceRef
from app.schemas.root_pattern import Root


# ---------------------------------------------------------------------------
# Fixtures
# ---------------------------------------------------------------------------

@pytest.fixture
def engine() -> StemEngine:
    return StemEngine()


@pytest.fixture
def repo() -> LexicalRepository:
    return LexicalRepository()


def prov() -> Provenance:
    return Provenance(
        evidence_status="source_supported",
        verification="source_checked",
        sources=[SourceRef(title="Test", locator="p. 1")],
    )


# ---------------------------------------------------------------------------
# 1. Normal Cases — Type 1, Type 2, Nominal & Verbal Stem Selection
# ---------------------------------------------------------------------------

def test_type_1_sound_verb_selection(engine: StemEngine):
    # kataba: perfective active
    req_perf = StemSelectionRequest(entry_id="lex_msa_kataba_v1", aspect="perfective", voice="active")
    res_perf = engine.resolve_stem(req_perf)
    assert res_perf.success is True
    assert res_perf.package is not None
    assert res_perf.package.selected_stem == "\u0643\u064e\u062a\u064e\u0628\u0652"  # كَتَبْ
    assert res_perf.package.stem_role == "verbal_perf_act"
    assert res_perf.package.transitivity == "transitive"

    # kataba: imperfective active
    req_imperf = StemSelectionRequest(entry_id="lex_msa_kataba_v1", aspect="imperfective", voice="active")
    res_imperf = engine.resolve_stem(req_imperf)
    assert res_imperf.success is True
    assert res_imperf.package.selected_stem == "\u0643\u0652\u062a\u064f\u0628\u0652"  # كْتُبْ
    assert res_imperf.package.stem_role == "verbal_imperf_act"


def test_type_2_loanword_selection_without_m5_root(engine: StemEngine):
    # fiiziyaa' (Type 2 noun, borrowing, no root, diptote)
    req = StemSelectionRequest(entry_id="lex_msa_fiiziyaa_n1")
    res = engine.resolve_stem(req)
    assert res.success is True
    assert res.package is not None
    assert res.package.selected_stem == "\u0641\u0650\u064a\u0632\u0652\u064a\u064e\u0627\u0621"  # فِيزْيَاء
    assert res.package.pos == "noun"
    assert res.package.declension == "diptote"
    assert res.selected_stem.stem_status == "stored_stem"


def test_type_2_proper_noun_selection(engine: StemEngine):
    # 'Ismaaeel (Type 2 proper noun, non-derived biblical name)
    req = StemSelectionRequest(entry_id="lex_msa_ismaaeel_prop1")
    res = engine.resolve_stem(req)
    assert res.success is True
    assert res.package.selected_stem == "\u0625\u0650\u0633\u0652\u0645\u064e\u0627\u0639\u0650\u064a\u0644"  # إِسْمَاعِيل
    assert res.package.pos == "proper_noun"


def test_nominal_singular_and_broken_plural_selection(engine: StemEngine):
    # kitaab: singular
    req_sg = StemSelectionRequest(entry_id="lex_msa_kitaab_n1", number="singular")
    res_sg = engine.resolve_stem(req_sg)
    assert res_sg.package.selected_stem == "\u0643\u0650\u062a\u064e\u0627\u0628"  # كِتَاب
    assert res_sg.package.stem_role == "base_nominal"

    # kitaab: plural -> selects broken plural kutub
    req_pl = StemSelectionRequest(entry_id="lex_msa_kitaab_n1", number="plural", prefer_broken_plural=True)
    res_pl = engine.resolve_stem(req_pl)
    assert res_pl.package.selected_stem == "\u0643\u064f\u062a\u064f\u0628"  # كُتُب
    assert res_pl.package.stem_role == "broken_plural"
    assert res_pl.package.admits_sound_plural is False  # WFG broken plural exclusion


def test_multiple_broken_plurals_with_preference_ranks(engine: StemEngine):
    # 'ayn has two broken plurals: uyuwn (rank 1) and a'yun (rank 2)
    # Default selection: rank 1
    req_default = StemSelectionRequest(entry_id="lex_msa_ayn_n1", number="plural")
    res_default = engine.resolve_stem(req_default)
    assert res_default.package.selected_stem == "\u0639\u064f\u064a\u064f\u0648\u0646"  # عُيُون
    assert res_default.operation_record.allomorph_alternatives == ["\u0623\u064e\u0639\u0652\u064a\u064f\u0646"]

    # Explicit selection of rank 2
    req_rank2 = StemSelectionRequest(entry_id="lex_msa_ayn_n1", number="plural", preference_rank=2)
    res_rank2 = engine.resolve_stem(req_rank2)
    assert res_rank2.package.selected_stem == "\u0623\u064e\u0639\u0652\u064a\u064f\u0646"  # أَعْيُن
    assert res_rank2.operation_record.allomorph_alternatives == ["\u0639\u064f\u064a\u064f\u0648\u0646"]


# ---------------------------------------------------------------------------
# 2. Hollow Verbs — Classes 1 through 4 & Syncretism
# ---------------------------------------------------------------------------

def test_hollow_verb_class_1_zaara(engine: StemEngine):
    # Class 1: CawaC (z-w-r)
    # 1st person perfective: short stem zur (zurtu)
    req_1sg = StemSelectionRequest(
        entry_id="lex_msa_zaara_v1", aspect="perfective", person="1", number="singular"
    )
    res_1sg = engine.resolve_stem(req_1sg)
    assert res_1sg.package.selected_stem == "\u0632\u064f\u0631\u0652"  # زُرْ
    assert res_1sg.package.stem_role == "hollow_short_perf"

    # 3rd person masc perfective: long stem zaar (zaara)
    req_3sg = StemSelectionRequest(
        entry_id="lex_msa_zaara_v1", aspect="perfective", person="3", number="singular", gender="masculine"
    )
    res_3sg = engine.resolve_stem(req_3sg)
    assert res_3sg.package.selected_stem == "\u0632\u064e\u0627\u0631\u0652"  # زَارْ
    assert res_3sg.package.stem_role == "hollow_long_perf"

    # 3rd person fem plural imperfective: short stem zur (yazurna)
    req_3fp = StemSelectionRequest(
        entry_id="lex_msa_zaara_v1", aspect="imperfective", person="3", number="plural", gender="feminine"
    )
    res_3fp = engine.resolve_stem(req_3fp)
    assert res_3fp.package.selected_stem == "\u0632\u064f\u0631\u0652"  # زُرْ
    assert res_3fp.package.stem_role == "hollow_short_imperf"

    # 3rd person masc sing imperfective: long stem zuwr (yazuwru)
    req_3sm = StemSelectionRequest(
        entry_id="lex_msa_zaara_v1", aspect="imperfective", person="3", number="singular", gender="masculine"
    )
    res_3sm = engine.resolve_stem(req_3sm)
    assert res_3sm.package.selected_stem == "\u0632\u064f\u0648\u0631\u0652"  # زُورْ
    assert res_3sm.package.stem_role == "hollow_long_imperf"


def test_hollow_verb_class_2_naama(engine: StemEngine):
    # Class 2: CawiC (n-w-m)
    # 1st person perfective: short stem nim (nimtu)
    req_1sg = StemSelectionRequest(
        entry_id="lex_msa_naama_v1", aspect="perfective", person="1", number="singular"
    )
    res_1sg = engine.resolve_stem(req_1sg)
    assert res_1sg.package.selected_stem == "\u0646\u0650\u0645\u0652"  # نِمْ
    assert res_1sg.package.stem_role == "hollow_short_perf"

    # 3rd person masc perfective: long stem naam (naama)
    req_3sg = StemSelectionRequest(
        entry_id="lex_msa_naama_v1", aspect="perfective", person="3", number="singular", gender="masculine"
    )
    res_3sg = engine.resolve_stem(req_3sg)
    assert res_3sg.package.selected_stem == "\u0646\u064e\u0627\u0645\u0652"  # نَامْ
    assert res_3sg.package.stem_role == "hollow_long_perf"


def test_hollow_verb_class_3_baa_a(engine: StemEngine):
    # Class 3: CayaC (b-y-')
    # 1st person perfective: short stem bi' (bi'tu)
    req_1sg = StemSelectionRequest(
        entry_id="lex_msa_baa_a_v1", aspect="perfective", person="1", number="singular"
    )
    res_1sg = engine.resolve_stem(req_1sg)
    assert res_1sg.package.selected_stem == "\u0628\u0650\u0639\u0652"  # بِعْ
    assert res_1sg.package.stem_role == "hollow_short_perf"

    # 3rd person imperfective: long stem biy' (yabiy'u)
    req_3sg = StemSelectionRequest(
        entry_id="lex_msa_baa_a_v1", aspect="imperfective", person="3", number="singular", gender="masculine"
    )
    res_3sg = engine.resolve_stem(req_3sg)
    assert res_3sg.package.selected_stem == "\u0628\u0650\u064a\u0639\u0652"  # بِيعْ
    assert res_3sg.package.stem_role == "hollow_long_imperf"


def test_hollow_verb_class_4_haaba(engine: StemEngine):
    # Class 4: CayiC (h-y-b)
    # 1st person perfective: short stem hib (hibtu)
    req_1sg = StemSelectionRequest(
        entry_id="lex_msa_haaba_v1", aspect="perfective", person="1", number="singular"
    )
    res_1sg = engine.resolve_stem(req_1sg)
    assert res_1sg.package.selected_stem == "\u0647\u0650\u0628\u0652"  # هِبْ
    assert res_1sg.package.stem_role == "hollow_short_perf"

    # 3rd person masc imperfective: long stem haab (yahaabu)
    req_3sg = StemSelectionRequest(
        entry_id="lex_msa_haaba_v1", aspect="imperfective", person="3", number="singular", gender="masculine"
    )
    res_3sg = engine.resolve_stem(req_3sg)
    assert res_3sg.package.selected_stem == "\u0647\u064e\u0627\u0628\u0652"  # هَابْ
    assert res_3sg.package.stem_role == "hollow_long_imperf"


def test_hollow_stem_computation_function():
    # Pure morphophonology unit tests
    # Class 1: z-w-r
    voc, unvoc = compute_hollow_stem_form(["\u0632", "\u0648", "\u0631"], 1, "perfective", "short")
    assert voc == "\u0632\u064f\u0631\u0652"  # زُرْ
    assert unvoc == "\u0632\u0631"

    voc, unvoc = compute_hollow_stem_form(["\u0632", "\u0648", "\u0631"], 1, "perfective", "long")
    assert voc == "\u0632\u064e\u0627\u0631\u0652"  # زَارْ
    assert unvoc == "\u0632\u0627\u0631"

    # Class 3: b-y-'
    voc, unvoc = compute_hollow_stem_form(["\u0628", "\u064a", "\u0639"], 3, "imperfective", "long")
    assert voc == "\u0628\u0650\u064a\u0639\u0652"  # بِيعْ
    assert unvoc == "\u0628\u064a\u0639"


# ---------------------------------------------------------------------------
# 3. Word-Formatives Grammar (WFG) Rule Evaluations
# ---------------------------------------------------------------------------

def test_wfg_prep_entails_noun_satisfied(engine: StemEngine):
    # Preposition with noun -> satisfied
    req = StemSelectionRequest(entry_id="lex_msa_kitaab_n1", proclitics=["bi"])
    res = engine.resolve_stem(req)
    assert res.success is True
    wfg_noun = next(r for r in res.wfg_results if r.rule_id == "wfg_prep_entails_noun")
    assert wfg_noun.status == "satisfied"
    assert wfg_noun.is_applicable is True


def test_wfg_prep_on_verb_violation(engine: StemEngine):
    # Preposition with verb -> violated
    req = StemSelectionRequest(entry_id="lex_msa_kataba_v1", proclitics=["bi"], strict_wfg=False)
    res = engine.resolve_stem(req)
    assert res.success is False
    assert any("wfg_prep_entails_noun" in iss for iss in res.issues)

    # In strict mode, raises WFGEvaluationError
    req_strict = StemSelectionRequest(entry_id="lex_msa_kataba_v1", proclitics=["bi"], strict_wfg=True)
    with pytest.raises(WFGEvaluationError, match="wfg_prep_entails_noun"):
        engine.resolve_stem(req_strict)


def test_wfg_intransitive_excludes_direct_object(engine: StemEngine):
    # naama is intransitive
    # Intransitive without enclitics -> satisfied
    req_clean = StemSelectionRequest(entry_id="lex_msa_naama_v1")
    res_clean = engine.resolve_stem(req_clean)
    assert res_clean.package.admits_enclitics is False
    assert "direct_object" in res_clean.package.forbidden_enclitic_classes

    # Intransitive with object enclitic 'hu' -> violated
    req_bad = StemSelectionRequest(entry_id="lex_msa_naama_v1", enclitics=["hu"], strict_wfg=False)
    res_bad = engine.resolve_stem(req_bad)
    assert res_bad.success is False
    assert any("wfg_intransitive_excludes_object_enclitic" in iss for iss in res_bad.issues)

    # Strict mode raises error
    req_bad_strict = StemSelectionRequest(entry_id="lex_msa_naama_v1", enclitics=["hu"], strict_wfg=True)
    with pytest.raises(WFGEvaluationError, match="wfg_intransitive_excludes_object_enclitic"):
        engine.resolve_stem(req_bad_strict)


def test_wfg_diptote_rule_evaluation(engine: StemEngine):
    # madrasah is a diptote compound
    req = StemSelectionRequest(entry_id="lex_msa_madrasah_n1")
    res = engine.resolve_stem(req)
    wfg_diptote = next(r for r in res.wfg_results if r.rule_id == "wfg_diptote_case_endings")
    assert wfg_diptote.status == "satisfied"
    assert res.package.declension == "diptote"


# ---------------------------------------------------------------------------
# 4. Edge Cases — Compounds, Deverbals, Computed Variants
# ---------------------------------------------------------------------------

def test_compound_entry_with_lexicalized_article(engine: StemEngine):
    # al-Kuwayt has frozen proclitic Al-
    req = StemSelectionRequest(entry_id="lex_msa_al_kuwayt_prop1")
    res = engine.resolve_stem(req)
    assert res.success is True
    assert res.package.required_proclitic == "Al-"
    assert res.package.pos == "proper_noun"


def test_morphological_compound_nisba(engine: StemEngine):
    # SuHufiyy (compound of SuHuf + yaa' al-nisba)
    req = StemSelectionRequest(entry_id="lex_msa_suhufiyy_n1")
    res = engine.resolve_stem(req)
    assert res.success is True
    assert res.package.selected_stem == "\u0635\u064f\u062d\u064f\u0641\u0650\u064a\u0651"  # صُحُفِيّ
    assert res.package.plural_strategy == "sound_masculine"


def test_deverbal_vs_nominalized_selection(engine: StemEngine):
    # Deverbal active participle saakin (takes sound masculine plural)
    req_dev = StemSelectionRequest(entry_id="lex_msa_saakin_deverbal_adj1", number="plural")
    res_dev = engine.resolve_stem(req_dev)
    assert res_dev.package.pos == "deverbal"
    assert res_dev.package.selected_stem == "\u0633\u064e\u0627\u0643\u0650\u0646"
    assert res_dev.package.plural_strategy == "sound_masculine"

    # Nominalized noun saakin (takes broken plural sukkaan)
    req_noun = StemSelectionRequest(entry_id="lex_msa_saakin_noun_n1", number="plural")
    res_noun = engine.resolve_stem(req_noun)
    assert res_noun.package.pos == "noun"
    assert res_noun.package.selected_stem == "\u0633\u064f\u0643\u0651\u064e\u0627\u0646"  # سُكَّان
    assert res_noun.package.plural_strategy == "broken"


def test_computed_variant_traceability(engine: StemEngine):
    # When requesting an explicit hollow role that is not stored but can be computed
    # Create an entry with only base stem
    entry = LexicalEntry(
        entry_id="lex_msa_dyn_hollow",
        lemma="\u0642\u064e\u0627\u0644\u064e",  # قَالَ
        unvocalized_lemma="\u0642\u0627\u0644",
        pos="verb",
        entry_type="simple",
        stem_category="type_1",
        root_letters=["\u0642", "\u0648", "\u0644"],
        measure_id="I",
        stems=[],  # No pre-stored stems
        specifiers=WordSpecifiers(verbal={"transitivity": "transitive", "hollow_class": 1}),  # type: ignore
        provenance=prov(),
    )
    repo = LexicalRepository([entry])
    dyn_engine = StemEngine(repository=repo)

    req = StemSelectionRequest(
        entry_id="lex_msa_dyn_hollow",
        aspect="perfective",
        person="1",
        number="singular",
        allow_computed_variant=True,
    )
    res = dyn_engine.resolve_stem(req)
    assert res.success is True
    assert res.package.selected_stem == "\u0642\u064f\u0644\u0652"  # قُلْ
    assert res.selected_stem.stem_status == "computed_variant"
    assert res.operation_record.is_stored is False
    assert res.operation_record.operation_type == "hollow_verb_computed_variant"


# ---------------------------------------------------------------------------
# 5. Invalid Cases — Error Handling
# ---------------------------------------------------------------------------

def test_unknown_lexical_entry_raises(engine: StemEngine):
    req = StemSelectionRequest(entry_id="lex_msa_nonexistent_entry_id")
    with pytest.raises(LexicalEntryNotFoundError, match="was not found in the repository"):
        engine.resolve_stem(req)


def test_missing_broken_plural_stem_raises(engine: StemEngine):
    # Entry flagged has_broken_plural=True, but has no broken plural stem and none can be derived
    entry = LexicalEntry(
        entry_id="lex_msa_broken_bp",
        lemma="\u0643\u0650\u062a\u064e\u0627\u0628",
        unvocalized_lemma="\u0643\u062a\u0627\u0628",
        pos="noun",
        entry_type="simple",
        stem_category="type_1",
        stems=[
            StoredStem(
                stem_id="stem_only_base",
                form="\u0643\u0650\u062a\u064e\u0627\u0628",
                unvocalized_form="\u0643\u062a\u0627\u0628",
                stem_role="base_nominal",
                provenance=prov(),
            )
        ],
        specifiers=WordSpecifiers(
            nominal={"declension": "triptote", "has_broken_plural": False}  # type: ignore
        ),
        provenance=prov(),
    )
    repo = LexicalRepository([entry])
    custom_engine = StemEngine(repository=repo)

    # Explicitly asking for broken_plural role when it doesn't exist
    req = StemSelectionRequest(entry_id="lex_msa_broken_bp", target_role="broken_plural")
    with pytest.raises(StemSelectionError, match="No stem with role 'broken_plural' found"):
        custom_engine.resolve_stem(req)


def test_invalid_hollow_class_computation():
    with pytest.raises(MorphophonemicError, match="Unsupported hollow verb class"):
        compute_hollow_stem_form(["\u0632", "\u0648", "\u0631"], 5, "perfective", "short")  # type: ignore


def test_invalid_hollow_radicals_arity():
    with pytest.raises(MorphophonemicError, match="requires exactly 3 radicals"):
        compute_hollow_stem_form(["\u0632", "\u0631"], 1, "perfective", "short")


# ---------------------------------------------------------------------------
# 6. Regression Check — M5 Root-and-Pattern Unaffected
# ---------------------------------------------------------------------------

def test_m5_regression_root_pattern_intact():
    root = Root(radicals=["\u0643", "\u062a", "\u0628"])
    assert root.arity == 3
    assert root.radicals == ["\u0643", "\u062a", "\u0628"]
