"""Comprehensive contract and validation tests for M6 Lexical Schemas.

Covers:
- Normal cases (simple, compound, Type 1, Type 2, hollow classes, deverbal/nominalized)
- Edge cases (multiple stems, allostem preference ranks, diacritics, Unicode serialization)
- Invalid cases (malformed IDs, type mismatches, missing provenance, illegal Type 2 roots)
- Reference dataset verification (INITIAL_LEXICAL_ENTRIES and INITIAL_WFG_RULES)
- Regression checks (M5 root pattern schemas unaffected)
"""

import pytest
from pydantic import ValidationError

from app.lexicon.reference.data import INITIAL_LEXICAL_ENTRIES, INITIAL_WFG_RULES
from app.schemas.lexicon import (
    CompoundInfo,
    GeneralSpecifiers,
    LexicalEntry,
    LexicalRelation,
    NominalSpecifiers,
    StemPackage,
    StoredStem,
    VerbalSpecifiers,
    WFGRuleRecord,
    WordSpecifiers,
)
from app.schemas.provenance import Provenance, SourceRef
from app.schemas.root_pattern import Root


# ---------------------------------------------------------------------------
# Test Helpers & Fixtures
# ---------------------------------------------------------------------------

def valid_prov(locator: str = "p. 100") -> Provenance:
    return Provenance(
        evidence_status="source_supported",
        verification="source_checked",
        sources=[
            SourceRef(
                title="Arabic Computational Morphology",
                author="Soudi et al.",
                year=2007,
                locator=locator,
            )
        ],
    )


def nominal_entry(
    entry_id: str = "lex_msa_test_noun1",
    lemma: str = "\u0643\u0650\u062a\u064e\u0627\u0628",  # كِتَاب
    unvocalized: str = "\u0643\u062a\u0627\u0628",
    entry_type: str = "simple",
    stem_category: str = "type_1",
    has_broken_plural: bool = False,
    stems: list[StoredStem] | None = None,
    compound_info: CompoundInfo | None = None,
    relations: list[LexicalRelation] | None = None,
) -> LexicalEntry:
    if stems is None:
        stems = [
            StoredStem(
                stem_id=f"{entry_id}_stem1",
                form=lemma,
                unvocalized_form=unvocalized,
                stem_role="base_nominal",
                provenance=valid_prov(),
            )
        ]
    return LexicalEntry(
        entry_id=entry_id,
        lemma=lemma,
        unvocalized_lemma=unvocalized,
        pos="noun",
        entry_type=entry_type,  # type: ignore
        stem_category=stem_category,  # type: ignore
        stems=stems,
        compound_info=compound_info,
        specifiers=WordSpecifiers(
            nominal=NominalSpecifiers(
                declension="triptote",
                plural_strategy="broken" if has_broken_plural else "sound_masculine",
                has_broken_plural=has_broken_plural,
            )
        ),
        relations=relations or [],
        provenance=valid_prov(),
    )


# ---------------------------------------------------------------------------
# 1. Normal Cases
# ---------------------------------------------------------------------------

def test_valid_simple_type_1_noun():
    entry = nominal_entry()
    assert entry.entry_id == "lex_msa_test_noun1"
    assert entry.stem_category == "type_1"
    assert entry.entry_type == "simple"
    assert len(entry.stems) == 1
    assert entry.stems[0].stem_role == "base_nominal"


def test_valid_type_2_entry_without_m5_root():
    entry = LexicalEntry(
        entry_id="lex_msa_tilifuwn_n1",
        lemma="\u062a\u0650\u0644\u0650\u064a\u0641\u064f\u0648\u0646",  # تِلِيفُون
        unvocalized_lemma="\u062a\u0644\u064a\u0641\u0648\u0646",
        pos="noun",
        entry_type="simple",
        stem_category="type_2",
        gloss="telephone",
        root_letters=None,  # Type 2 has NO root
        measure_id=None,    # Type 2 has NO measure
        stems=[
            StoredStem(
                stem_id="stem_tilifuwn_base",
                form="\u062a\u0650\u0644\u0650\u064a\u0641\u064f\u0648\u0646",
                unvocalized_form="\u062a\u0644\u064a\u0641\u0648\u0646",
                stem_role="base_nominal",
                provenance=valid_prov("p. 125"),
            )
        ],
        specifiers=WordSpecifiers(
            nominal=NominalSpecifiers(declension="triptote", plural_strategy="sound_masculine"),
            general=GeneralSpecifiers(is_borrowing=True),
        ),
        provenance=valid_prov("p. 125"),
    )
    assert entry.stem_category == "type_2"
    assert entry.root_letters is None
    assert entry.measure_id is None
    assert entry.specifiers.general.is_borrowing is True


def test_valid_morphological_compound_entry():
    compound = CompoundInfo(
        base_stem_form="\u0635\u064f\u062d\u064f\u0641",  # صُحُف
        frozen_extension_type="nisba_suffix",
        frozen_morpheme="+iy~",
        free_stem_available=True,
        lexical_notes="Lexicalized profession",
    )
    entry = nominal_entry(
        entry_id="lex_msa_suhufiyy_test",
        lemma="\u0635\u064f\u062d\u064f\u0641\u0650\u064a\u0651",  # صُحُفِيّ
        unvocalized="\u0635\u062d\u0641\u064a",
        entry_type="morphological_compound",
        compound_info=compound,
    )
    assert entry.entry_type == "morphological_compound"
    assert entry.compound_info is not None
    assert entry.compound_info.frozen_extension_type == "nisba_suffix"
    assert entry.compound_info.free_stem_available is True


def test_valid_multiple_broken_plurals_with_ranks():
    stems = [
        StoredStem(
            stem_id="stem_ayn_base",
            form="\u0639\u064e\u064a\u0652\u0646",  # عَيْن
            unvocalized_form="\u0639\u064a\u0646",
            stem_role="base_nominal",
            provenance=valid_prov(),
        ),
        StoredStem(
            stem_id="stem_uyuwn_bp1",
            form="\u0639\u064f\u064a\u064f\u0648\u0646",  # عُيُون
            unvocalized_form="\u0639\u064a\u0648\u0646",
            stem_role="broken_plural",
            preference_rank=1,
            provenance=valid_prov(),
        ),
        StoredStem(
            stem_id="stem_a_yun_bp2",
            form="\u0623\u064e\u0639\u0652\u064a\u064f\u0646",  # أَعْيُن
            unvocalized_form="\u0623\u0639\u064a\u0646",
            stem_role="broken_plural",
            preference_rank=2,
            provenance=valid_prov(),
        ),
    ]
    entry = nominal_entry(
        entry_id="lex_msa_ayn_test",
        lemma="\u0639\u064e\u064a\u0652\u0646",
        unvocalized="\u0639\u064a\u0646",
        has_broken_plural=True,
        stems=stems,
    )
    assert len(entry.stems) == 3
    bp_stems = [s for s in entry.stems if s.stem_role == "broken_plural"]
    assert len(bp_stems) == 2
    assert bp_stems[0].preference_rank == 1
    assert bp_stems[1].preference_rank == 2


def test_valid_four_hollow_classes_metadata():
    for h_class in (1, 2, 3, 4):
        entry = LexicalEntry(
            entry_id=f"lex_msa_hollow_c{h_class}",
            lemma="\u0642\u064e\u0627\u0644\u064e",  # قَالَ
            unvocalized_lemma="\u0642\u0627\u0644",
            pos="verb",
            entry_type="simple",
            stem_category="type_1",
            root_letters=["\u0642", "\u0648", "\u0644"],
            measure_id="I",
            stems=[
                StoredStem(
                    stem_id=f"stem_hollow_c{h_class}_long",
                    form="\u0642\u064e\u0627\u0644\u0652",
                    unvocalized_form="\u0642\u0627\u0644",
                    stem_role="hollow_long_perf",
                    morphophonemic_class=f"hollow_class_{h_class}",
                    provenance=valid_prov(),
                ),
                StoredStem(
                    stem_id=f"stem_hollow_c{h_class}_short",
                    form="\u0642\u064f\u0644\u0652",
                    unvocalized_form="\u0642\u0644",
                    stem_role="hollow_short_perf",
                    morphophonemic_class=f"hollow_class_{h_class}",
                    provenance=valid_prov(),
                ),
            ],
            specifiers=WordSpecifiers(
                verbal=VerbalSpecifiers(
                    transitivity="transitive",
                    hollow_class=h_class,  # type: ignore
                )
            ),
            provenance=valid_prov(),
        )
        assert entry.specifiers.verbal.hollow_class == h_class


def test_valid_separate_deverbal_and_nominalized_relationship():
    deverbal = LexicalEntry(
        entry_id="lex_msa_saakin_part",
        lemma="\u0633\u064e\u0627\u0643\u0650\u0646",  # سَاكِن
        unvocalized_lemma="\u0633\u0627\u0643\u0646",
        pos="deverbal",
        entry_type="simple",
        stem_category="type_1",
        gloss="residing (active participle)",
        root_letters=["\u0633", "\u0643", "\u0646"],
        stems=[
            StoredStem(
                stem_id="stem_saakin_part",
                form="\u0633\u064e\u0627\u0643\u0650\u0646",
                unvocalized_form="\u0633\u0627\u0643\u0646",
                stem_role="base_nominal",
                provenance=valid_prov(),
            )
        ],
        specifiers=WordSpecifiers(
            nominal=NominalSpecifiers(declension="triptote", plural_strategy="sound_masculine")
        ),
        relations=[
            LexicalRelation(
                target_entry_id="lex_msa_saakin_noun",
                relation_type="nominalization_of",
                notes="Nominalized entry taking broken plural sukkaan",
                provenance=valid_prov(),
            )
        ],
        provenance=valid_prov(),
    )

    noun = LexicalEntry(
        entry_id="lex_msa_saakin_noun",
        lemma="\u0633\u064e\u0627\u0643\u0650\u0646",  # سَاكِن
        unvocalized_lemma="\u0633\u0627\u0643\u0646",
        pos="noun",
        entry_type="simple",
        stem_category="type_1",
        gloss="inhabitant",
        root_letters=["\u0633", "\u0643", "\u0646"],
        stems=[
            StoredStem(
                stem_id="stem_saakin_noun_base",
                form="\u0633\u064e\u0627\u0643\u0650\u0646",
                unvocalized_form="\u0633\u0627\u0643\u0646",
                stem_role="base_nominal",
                provenance=valid_prov(),
            ),
            StoredStem(
                stem_id="stem_sukkaan_bp",
                form="\u0633\u064f\u0643\u0651\u064e\u0627\u0646",
                unvocalized_form="\u0633\u0643\u0627\u0646",
                stem_role="broken_plural",
                preference_rank=1,
                provenance=valid_prov(),
            ),
        ],
        specifiers=WordSpecifiers(
            nominal=NominalSpecifiers(
                declension="triptote",
                plural_strategy="broken",
                has_broken_plural=True,
            )
        ),
        relations=[
            LexicalRelation(
                target_entry_id="lex_msa_saakin_part",
                relation_type="derived_from",
                notes="Derived by nominalization from active participle",
                provenance=valid_prov(),
            )
        ],
        provenance=valid_prov(),
    )
    assert deverbal.pos == "deverbal"
    assert noun.pos == "noun"
    assert deverbal.relations[0].target_entry_id == "lex_msa_saakin_noun"
    assert noun.relations[0].target_entry_id == "lex_msa_saakin_part"


def test_stem_package_contract():
    pkg = StemPackage(
        entry_id="lex_msa_zaara_v1",
        lemma="\u0632\u064e\u0627\u0631\u064e",
        selected_stem="\u0632\u064f\u0631\u0652",
        stem_role="hollow_short_perf",
        pos="verb",
        transitivity="transitive",
        admits_passive=True,
        admits_enclitics=True,
    )
    assert pkg.entry_id == "lex_msa_zaara_v1"
    assert pkg.selected_stem == "\u0632\u064f\u0631\u0652"


# ---------------------------------------------------------------------------
# 2. Edge Cases
# ---------------------------------------------------------------------------

def test_entry_with_no_stems_is_allowed():
    entry = LexicalEntry(
        entry_id="lex_msa_empty_stems",
        lemma="\u0641\u0650\u0639\u0652\u0644",
        unvocalized_lemma="\u0641\u0639\u0644",
        pos="noun",
        entry_type="simple",
        stem_category="type_1",
        stems=[],  # Empty stems permitted as draft
        specifiers=WordSpecifiers(
            nominal=NominalSpecifiers(declension="triptote", has_broken_plural=False)
        ),
        provenance=valid_prov(),
    )
    assert len(entry.stems) == 0


def test_attested_variant_stem_status():
    stem = StoredStem(
        stem_id="stem_variant_1",
        form="\u0645\u064e\u0643\u0652\u062a\u064e\u0628",
        unvocalized_form="\u0645\u0643\u062a\u0628",
        stem_role="base_nominal",
        stem_status="attested_variant",
        provenance=valid_prov(),
    )
    assert stem.stem_status == "attested_variant"


def test_arabic_diacritics_preserved_exactly():
    text_with_marks = "\u0643\u064f\u062a\u064f\u0628\u064c"  # كُتُبٌ (damma + damma + tanwin damma)
    entry = nominal_entry(lemma=text_with_marks)
    assert entry.lemma == text_with_marks


def test_unicode_serialization_roundtrip():
    entry = nominal_entry()
    dumped = entry.model_dump()
    reconstructed = LexicalEntry.model_validate(dumped)
    assert reconstructed.lemma == entry.lemma
    assert reconstructed.entry_id == entry.entry_id
    assert reconstructed == entry


# ---------------------------------------------------------------------------
# 3. Invalid Cases
# ---------------------------------------------------------------------------

def test_invalid_entry_id_rejected():
    with pytest.raises(ValidationError):
        nominal_entry(entry_id="")  # Empty
    with pytest.raises(ValidationError):
        nominal_entry(entry_id="INVALID ID")  # Uppercase + space
    with pytest.raises(ValidationError):
        nominal_entry(entry_id="x")  # Too short


def test_invalid_pos_rejected():
    with pytest.raises(ValidationError):
        LexicalEntry(
            entry_id="lex_test_pos",
            lemma="\u0643\u062a\u0627\u0628",
            unvocalized_lemma="\u0643\u062a\u0627\u0628",
            pos="interjection",  # type: ignore
            provenance=valid_prov(),
        )


def test_particle_cannot_be_type_2_noun():
    with pytest.raises(ValidationError, match="Particles cannot be classified as Type 2 stems"):
        LexicalEntry(
            entry_id="lex_test_particle",
            lemma="\u0641\u0650\u064a",  # فِي
            unvocalized_lemma="\u0641\u064a",
            pos="particle",
            entry_type="simple",
            stem_category="type_2",  # Contradiction: particles are NOT Type 2 nouns
            provenance=valid_prov(),
        )


def test_type_2_cannot_assert_roots_or_measures():
    with pytest.raises(ValidationError, match="Type 2 stems cannot assert root letters"):
        LexicalEntry(
            entry_id="lex_test_t2_root",
            lemma="\u0641\u0650\u064a\u0632\u0652\u064a\u064e\u0627\u0621",
            unvocalized_lemma="\u0641\u064a\u0632\u064a\u0627\u0621",
            pos="noun",
            stem_category="type_2",
            root_letters=["\u0641", "\u0632", "\u064a"],  # Illegal for Type 2
            specifiers=WordSpecifiers(nominal=NominalSpecifiers()),
            provenance=valid_prov(),
        )

    with pytest.raises(ValidationError, match="Type 2 stems cannot assert measure IDs"):
        LexicalEntry(
            entry_id="lex_test_t2_measure",
            lemma="\u0641\u0650\u064a\u0632\u0652\u064a\u064e\u0627\u0621",
            unvocalized_lemma="\u0641\u064a\u0632\u064a\u0627\u0621",
            pos="noun",
            stem_category="type_2",
            measure_id="I",  # Illegal for Type 2
            specifiers=WordSpecifiers(nominal=NominalSpecifiers()),
            provenance=valid_prov(),
        )


def test_verb_must_be_type_1():
    with pytest.raises(ValidationError, match="Part of speech 'verb' must have stem_category='type_1'"):
        LexicalEntry(
            entry_id="lex_test_verb_t2",
            lemma="\u0643\u064e\u062a\u064e\u0628\u064e",
            unvocalized_lemma="\u0643\u062a\u0628",
            pos="verb",
            stem_category="type_2",  # Dichy 1984: all verbs are Type 1
            specifiers=WordSpecifiers(verbal=VerbalSpecifiers()),
            provenance=valid_prov(),
        )


def test_compound_entry_requires_compound_info():
    with pytest.raises(ValidationError, match="Morphological compound entries require compound_info"):
        nominal_entry(
            entry_id="lex_test_compound_missing_info",
            entry_type="morphological_compound",
            compound_info=None,
        )


def test_simple_entry_cannot_have_compound_info():
    with pytest.raises(ValidationError, match="Simple lexical entries must not provide compound_info"):
        compound = CompoundInfo(
            base_stem_form="\u0635\u064f\u062d\u064f\u0641",
            frozen_extension_type="nisba_suffix",
            frozen_morpheme="+iy~",
        )
        nominal_entry(
            entry_id="lex_test_simple_with_compound_info",
            entry_type="simple",
            compound_info=compound,
        )


def test_missing_broken_plural_stem_when_flagged():
    with pytest.raises(ValidationError, match="must include at least one stem with stem_role='broken_plural'"):
        nominal_entry(
            entry_id="lex_test_bp_missing_stem",
            has_broken_plural=True,
            stems=[
                StoredStem(
                    stem_id="stem_only_base",
                    form="\u0643\u0650\u062a\u064e\u0627\u0628",
                    unvocalized_form="\u0643\u062a\u0627\u0628",
                    stem_role="base_nominal",
                    provenance=valid_prov(),
                )
            ],
        )


def test_duplicate_stem_ids_rejected():
    with pytest.raises(ValidationError, match="Duplicate stem_id found"):
        nominal_entry(
            entry_id="lex_test_dup_stems",
            stems=[
                StoredStem(
                    stem_id="dup_stem",
                    form="\u0643\u0650\u062a\u064e\u0627\u0628",
                    unvocalized_form="\u0643\u062a\u0627\u0628",
                    stem_role="base_nominal",
                    provenance=valid_prov(),
                ),
                StoredStem(
                    stem_id="dup_stem",  # Duplicate ID
                    form="\u0643\u064f\u062a\u064f\u0628",
                    unvocalized_form="\u0643\u062a\u0628",
                    stem_role="broken_plural",
                    provenance=valid_prov(),
                ),
            ],
        )


def test_duplicate_relation_targets_rejected():
    with pytest.raises(ValidationError, match="Duplicate target_entry_id found"):
        nominal_entry(
            entry_id="lex_test_dup_relations",
            relations=[
                LexicalRelation(
                    target_entry_id="target_entry_1",
                    relation_type="derived_from",
                    provenance=valid_prov(),
                ),
                LexicalRelation(
                    target_entry_id="target_entry_1",  # Duplicate target
                    relation_type="etymological_cognate",
                    provenance=valid_prov(),
                ),
            ],
        )


def test_invalid_preference_rank_rejected():
    with pytest.raises(ValidationError):
        StoredStem(
            stem_id="stem_bad_rank",
            form="\u0643\u064f\u062a\u064f\u0628",
            unvocalized_form="\u0643\u062a\u0628",
            stem_role="broken_plural",
            preference_rank=0,  # Invalid: ge=1
            provenance=valid_prov(),
        )


def test_preference_rank_on_verbal_principal_stem_rejected():
    with pytest.raises(ValidationError, match="should not carry a preference rank"):
        StoredStem(
            stem_id="stem_bad_verb_rank",
            form="\u0643\u064e\u062a\u064e\u0628\u0652",
            unvocalized_form="\u0643\u062a\u0628",
            stem_role="verbal_perf_act",
            preference_rank=1,  # Verbal principal stems are grammatical slots, not alternative preferences
            provenance=valid_prov(),
        )


def test_missing_provenance_rejected():
    with pytest.raises(ValidationError):
        LexicalEntry(
            entry_id="lex_test_no_prov",
            lemma="\u0643\u0650\u062a\u064e\u0627\u0628",
            unvocalized_lemma="\u0643\u062a\u0627\u0628",
            pos="noun",
            # provenance omitted
        )


# ---------------------------------------------------------------------------
# 4. Reference Dataset Verification
# ---------------------------------------------------------------------------

def test_initial_reference_dataset_all_valid():
    assert len(INITIAL_LEXICAL_ENTRIES) >= 16
    entry_ids = [e.entry_id for e in INITIAL_LEXICAL_ENTRIES]
    assert len(entry_ids) == len(set(entry_ids)), "Reference entry IDs must be globally unique"

    for entry in INITIAL_LEXICAL_ENTRIES:
        assert entry.provenance.verification == "source_checked"
        assert len(entry.provenance.sources) > 0
        assert entry.provenance.sources[0].locator is not None


def test_initial_reference_hollow_classes_present():
    hollow_classes = set()
    for entry in INITIAL_LEXICAL_ENTRIES:
        if entry.specifiers.verbal and entry.specifiers.verbal.hollow_class is not None:
            hollow_classes.add(entry.specifiers.verbal.hollow_class)
    assert hollow_classes == {1, 2, 3, 4}, "All four hollow verb classes must be represented"


def test_initial_reference_type_2_entries():
    type_2_entries = [e for e in INITIAL_LEXICAL_ENTRIES if e.stem_category == "type_2"]
    assert len(type_2_entries) >= 2
    for e in type_2_entries:
        assert e.root_letters is None
        assert e.measure_id is None
        assert e.pos in ("noun", "proper_noun")


def test_initial_wfg_rules_valid():
    assert len(INITIAL_WFG_RULES) >= 5
    for rule in INITIAL_WFG_RULES:
        assert rule.provenance.verification == "source_checked"
        assert rule.operator in ("entails", "excludes", "compatible_with")


# ---------------------------------------------------------------------------
# 5. Regression Check with M5
# ---------------------------------------------------------------------------

def test_m5_root_schema_regression_unaffected():
    # Verify that importing and instantiating M5 Root works as before
    root = Root(radicals=["\u0643", "\u062a", "\u0628"])
    assert root.arity == 3
    assert root.radicals == ["\u0643", "\u062a", "\u0628"]
