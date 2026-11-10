"""M6 Initial Modern Standard Arabic (MSA) Reference Dataset.

Every record in this dataset is directly traceable to:
- Cavalli-Sforza & Soudi (2007), Chapter 6: 'Arabic Computational Morphology:
  A Trade-off Between Multiple Operations and Multiple Stems', pp. 89-114.
- Dichy & Farghaly (2007), Chapter 7: 'Grammar-Lexis Relations in the
  Computational Morphology of Arabic', pp. 115-140.

Status:
- evidence_status: 'source_supported'
- verification: 'source_checked'
- All page locators verified against the printed/scanned volume.
"""

from app.schemas.lexicon import (
    CompoundInfo,
    GeneralSpecifiers,
    LexicalEntry,
    LexicalRelation,
    NominalSpecifiers,
    StoredStem,
    VerbalSpecifiers,
    WFGRuleRecord,
    WordSpecifiers,
)
from app.schemas.provenance import Provenance, SourceRef

# Common source references
SRC_CH6 = SourceRef(
    title="Arabic Computational Morphology: A Trade-off Between Multiple Operations and Multiple Stems",
    author="Violetta Cavalli-Sforza and Abdelhadi Soudi",
    year=2007,
    locator="Chapter 6",
    identifier="ISBN 978-1-4020-6045-8",
)

SRC_CH7 = SourceRef(
    title="Grammar-Lexis Relations in the Computational Morphology of Arabic",
    author="Joseph Dichy and Ali Farghaly",
    year=2007,
    locator="Chapter 7",
    identifier="ISBN 978-1-4020-6045-8",
)


def _prov_ch6(locator: str, notes: str | None = None) -> Provenance:
    return Provenance(
        evidence_status="source_supported",
        verification="source_checked",
        sources=[
            SourceRef(
                title=SRC_CH6.title,
                author=SRC_CH6.author,
                year=SRC_CH6.year,
                locator=locator,
                identifier=SRC_CH6.identifier,
            )
        ],
        notes=notes,
    )


def _prov_ch7(locator: str, notes: str | None = None) -> Provenance:
    return Provenance(
        evidence_status="source_supported",
        verification="source_checked",
        sources=[
            SourceRef(
                title=SRC_CH7.title,
                author=SRC_CH7.author,
                year=SRC_CH7.year,
                locator=locator,
                identifier=SRC_CH7.identifier,
            )
        ],
        notes=notes,
    )


# ---------------------------------------------------------------------------
# Initial Reference Lexical Entries
# ---------------------------------------------------------------------------

INITIAL_LEXICAL_ENTRIES: list[LexicalEntry] = [
    # 1. kataba (Form I sound verb with idiosyncratic imperfective vowel u)
    LexicalEntry(
        entry_id="lex_msa_kataba_v1",
        lemma="\u0643\u064e\u062a\u064e\u0628\u064e",  # كَتَبَ
        unvocalized_lemma="\u0643\u062a\u0628",        # كتب
        pos="verb",
        entry_type="simple",
        stem_category="type_1",
        gloss="to write",
        root_letters=["\u0643", "\u062a", "\u0628"],
        measure_id="I",
        stems=[
            StoredStem(
                stem_id="stem_katab_perf_act",
                form="\u0643\u064e\u062a\u064e\u0628\u0652",  # كَتَبْ
                unvocalized_form="\u0643\u062a\u0628",
                stem_role="verbal_perf_act",
                stem_status="stored_stem",
                provenance=_prov_ch6("Table 6.1 (p. 93), Table 6.2 (p. 95)"),
            ),
            StoredStem(
                stem_id="stem_ktub_imperf_act",
                form="\u0643\u0652\u062a\u064f\u0628\u0652",  # كْتُبْ
                unvocalized_form="\u0643\u062a\u0628",
                stem_role="verbal_imperf_act",
                stem_status="stored_stem",
                provenance=_prov_ch6("Table 6.2 (p. 95)"),
            ),
            StoredStem(
                stem_id="stem_kutib_perf_pass",
                form="\u0643\u064f\u062a\u0650\u0628\u0652",  # كُتِبْ
                unvocalized_form="\u0643\u062a\u0628",
                stem_role="verbal_perf_pass",
                stem_status="stored_stem",
                provenance=_prov_ch6("p. 91, verbal voice paradigms"),
            ),
        ],
        specifiers=WordSpecifiers(
            verbal=VerbalSpecifiers(
                transitivity="transitive",
                form_1_vowel="u",
                hollow_class=None,
                admits_passive=True,
                admits_imperative=True,
            ),
        ),
        provenance=_prov_ch6("Table 6.1 (p. 93), Table 6.2 (p. 95)"),
    ),

    # 2. zaara (Hollow verb Class 1: CawaC)
    LexicalEntry(
        entry_id="lex_msa_zaara_v1",
        lemma="\u0632\u064e\u0627\u0631\u064e",  # زَارَ
        unvocalized_lemma="\u0632\u0627\u0631",  # زار
        pos="verb",
        entry_type="simple",
        stem_category="type_1",
        gloss="to visit",
        root_letters=["\u0632", "\u0648", "\u0631"],
        measure_id="I",
        stems=[
            StoredStem(
                stem_id="stem_zaar_long_perf",
                form="\u0632\u064e\u0627\u0631\u0652",  # زَارْ
                unvocalized_form="\u0632\u0627\u0631",
                stem_role="hollow_long_perf",
                stem_status="stored_stem",
                morphophonemic_class="hollow_class_1",
                provenance=_prov_ch6("p. 92, Hollow Verb Classes (1)"),
            ),
            StoredStem(
                stem_id="stem_zur_short_perf",
                form="\u0632\u064f\u0631\u0652",  # زُرْ
                unvocalized_form="\u0632\u0631",
                stem_role="hollow_short_perf",
                stem_status="stored_stem",
                morphophonemic_class="hollow_class_1",
                provenance=_prov_ch6("p. 92, Table 6.1 (p. 93)"),
            ),
            StoredStem(
                stem_id="stem_zuwr_long_imperf",
                form="\u0632\u064f\u0648\u0631\u0652",  # زُورْ
                unvocalized_form="\u0632\u0648\u0631",
                stem_role="hollow_long_imperf",
                stem_status="stored_stem",
                morphophonemic_class="hollow_class_1",
                provenance=_prov_ch6("p. 92, Hollow Verb Classes (1)"),
            ),
            StoredStem(
                stem_id="stem_zur_short_imperf",
                form="\u0632\u064f\u0631\u0652",  # زُرْ
                unvocalized_form="\u0632\u0631",
                stem_role="hollow_short_imperf",
                stem_status="stored_stem",
                morphophonemic_class="hollow_class_1",
                provenance=_prov_ch6("p. 92, Hollow Verb Classes (1)"),
            ),
        ],
        specifiers=WordSpecifiers(
            verbal=VerbalSpecifiers(
                transitivity="transitive",
                hollow_class=1,
                admits_passive=True,
                admits_imperative=True,
            ),
        ),
        provenance=_prov_ch6("p. 92, Section 6.3.1"),
    ),

    # 3. naama (Hollow verb Class 2: CawiC)
    LexicalEntry(
        entry_id="lex_msa_naama_v1",
        lemma="\u0646\u064e\u0627\u0645\u064e",  # نَامَ
        unvocalized_lemma="\u0646\u0627\u0645",  # نام
        pos="verb",
        entry_type="simple",
        stem_category="type_1",
        gloss="to sleep",
        root_letters=["\u0646", "\u0648", "\u0645"],
        measure_id="I",
        stems=[
            StoredStem(
                stem_id="stem_naam_long_perf",
                form="\u0646\u064e\u0627\u0645\u0652",  # نَامْ
                unvocalized_form="\u0646\u0627\u0645",
                stem_role="hollow_long_perf",
                stem_status="stored_stem",
                morphophonemic_class="hollow_class_2",
                provenance=_prov_ch6("p. 92, Hollow Verb Classes (2)"),
            ),
            StoredStem(
                stem_id="stem_nim_short_perf",
                form="\u0646\u0650\u0645\u0652",  # نِمْ
                unvocalized_form="\u0646\u0645",
                stem_role="hollow_short_perf",
                stem_status="stored_stem",
                morphophonemic_class="hollow_class_2",
                provenance=_prov_ch6("p. 92, Hollow Verb Classes (2)"),
            ),
            StoredStem(
                stem_id="stem_naam_long_imperf",
                form="\u0646\u064e\u0627\u0645\u0652",  # نَامْ
                unvocalized_form="\u0646\u0627\u0645",
                stem_role="hollow_long_imperf",
                stem_status="stored_stem",
                morphophonemic_class="hollow_class_2",
                provenance=_prov_ch6("p. 92, Hollow Verb Classes (2)"),
            ),
            StoredStem(
                stem_id="stem_nam_short_imperf",
                form="\u0646\u064e\u0645\u0652",  # نَمْ
                unvocalized_form="\u0646\u0645",
                stem_role="hollow_short_imperf",
                stem_status="stored_stem",
                morphophonemic_class="hollow_class_2",
                provenance=_prov_ch6("p. 92, Hollow Verb Classes (2)"),
            ),
        ],
        specifiers=WordSpecifiers(
            verbal=VerbalSpecifiers(
                transitivity="intransitive",
                hollow_class=2,
                admits_passive=False,
                admits_imperative=True,
            ),
        ),
        provenance=_prov_ch6("p. 92, Section 6.3.1"),
    ),

    # 4. baa'a (Hollow verb Class 3: CayaC)
    LexicalEntry(
        entry_id="lex_msa_baa_a_v1",
        lemma="\u0628\u064e\u0627\u0639\u064e",  # بَاعَ
        unvocalized_lemma="\u0628\u0627\u0639",  # باع
        pos="verb",
        entry_type="simple",
        stem_category="type_1",
        gloss="to sell",
        root_letters=["\u0628", "\u064a", "\u0639"],
        measure_id="I",
        stems=[
            StoredStem(
                stem_id="stem_baa_long_perf",
                form="\u0628\u064e\u0627\u0639\u0652",  # بَاعْ
                unvocalized_form="\u0628\u0627\u0639",
                stem_role="hollow_long_perf",
                stem_status="stored_stem",
                morphophonemic_class="hollow_class_3",
                provenance=_prov_ch6("p. 92, Hollow Verb Classes (3)"),
            ),
            StoredStem(
                stem_id="stem_bi_short_perf",
                form="\u0628\u0650\u0639\u0652",  # بِعْ
                unvocalized_form="\u0628\u0639",
                stem_role="hollow_short_perf",
                stem_status="stored_stem",
                morphophonemic_class="hollow_class_3",
                provenance=_prov_ch6("p. 92, Hollow Verb Classes (3)"),
            ),
            StoredStem(
                stem_id="stem_biy_long_imperf",
                form="\u0628\u0650\u064a\u0639\u0652",  # بِيعْ
                unvocalized_form="\u0628\u064a\u0639",
                stem_role="hollow_long_imperf",
                stem_status="stored_stem",
                morphophonemic_class="hollow_class_3",
                provenance=_prov_ch6("p. 92, Hollow Verb Classes (3)"),
            ),
            StoredStem(
                stem_id="stem_bi_short_imperf",
                form="\u0628\u0650\u0639\u0652",  # بِعْ
                unvocalized_form="\u0628\u0639",
                stem_role="hollow_short_imperf",
                stem_status="stored_stem",
                morphophonemic_class="hollow_class_3",
                provenance=_prov_ch6("p. 92, Hollow Verb Classes (3)"),
            ),
        ],
        specifiers=WordSpecifiers(
            verbal=VerbalSpecifiers(
                transitivity="transitive",
                hollow_class=3,
                admits_passive=True,
                admits_imperative=True,
            ),
        ),
        provenance=_prov_ch6("p. 92, Section 6.3.1"),
    ),

    # 5. haaba (Hollow verb Class 4: CayiC)
    LexicalEntry(
        entry_id="lex_msa_haaba_v1",
        lemma="\u0647\u064e\u0627\u0628\u064e",  # هَابَ
        unvocalized_lemma="\u0647\u0627\u0628",  # هاب
        pos="verb",
        entry_type="simple",
        stem_category="type_1",
        gloss="to fear",
        root_letters=["\u0647", "\u064a", "\u0628"],
        measure_id="I",
        stems=[
            StoredStem(
                stem_id="stem_haab_long_perf",
                form="\u0647\u064e\u0627\u0628\u0652",  # هَابْ
                unvocalized_form="\u0647\u0627\u0628",
                stem_role="hollow_long_perf",
                stem_status="stored_stem",
                morphophonemic_class="hollow_class_4",
                provenance=_prov_ch6("p. 92, Hollow Verb Classes (4)"),
            ),
            StoredStem(
                stem_id="stem_hib_short_perf",
                form="\u0647\u0650\u0628\u0652",  # هِبْ
                unvocalized_form="\u0647\u0628",
                stem_role="hollow_short_perf",
                stem_status="stored_stem",
                morphophonemic_class="hollow_class_4",
                provenance=_prov_ch6("p. 92, Hollow Verb Classes (4)"),
            ),
            StoredStem(
                stem_id="stem_haab_long_imperf",
                form="\u0647\u064e\u0627\u0628\u0652",  # هَابْ
                unvocalized_form="\u0647\u0627\u0628",
                stem_role="hollow_long_imperf",
                stem_status="stored_stem",
                morphophonemic_class="hollow_class_4",
                provenance=_prov_ch6("p. 92, Hollow Verb Classes (4)"),
            ),
            StoredStem(
                stem_id="stem_hab_short_imperf",
                form="\u0647\u064e\u0628\u0652",  # هَبْ
                unvocalized_form="\u0647\u0628",
                stem_role="hollow_short_imperf",
                stem_status="stored_stem",
                morphophonemic_class="hollow_class_4",
                provenance=_prov_ch6("p. 92, Hollow Verb Classes (4)"),
            ),
        ],
        specifiers=WordSpecifiers(
            verbal=VerbalSpecifiers(
                transitivity="transitive",
                hollow_class=4,
                admits_passive=True,
                admits_imperative=True,
            ),
        ),
        provenance=_prov_ch6("p. 92, Section 6.3.1"),
    ),

    # 6. kitaab (Type 1 noun with broken plural kutub)
    LexicalEntry(
        entry_id="lex_msa_kitaab_n1",
        lemma="\u0643\u0650\u062a\u064e\u0627\u0628",  # كِتَاب
        unvocalized_lemma="\u0643\u062a\u0627\u0628",
        pos="noun",
        entry_type="simple",
        stem_category="type_1",
        gloss="book",
        root_letters=["\u0643", "\u062a", "\u0628"],
        stems=[
            StoredStem(
                stem_id="stem_kitaab_base",
                form="\u0643\u0650\u062a\u064e\u0627\u0628",  # كِتَاب
                unvocalized_form="\u0643\u062a\u0627\u0628",
                stem_role="base_nominal",
                stem_status="stored_stem",
                provenance=_prov_ch7("p. 131, §7.3.4.2[c]"),
            ),
            StoredStem(
                stem_id="stem_kutub_bp",
                form="\u0643\u064f\u062a\u064f\u0628",        # كُتُب
                unvocalized_form="\u0643\u062a\u0628",
                stem_role="broken_plural",
                stem_status="stored_stem",
                preference_rank=1,
                provenance=_prov_ch7("p. 131, §7.3.4.2[c]"),
            ),
        ],
        specifiers=WordSpecifiers(
            nominal=NominalSpecifiers(
                declension="triptote",
                plural_strategy="broken",
                has_broken_plural=True,
                is_animate=False,
                is_human=False,
                admits_sound_plural=False,
            ),
        ),
        provenance=_prov_ch7("p. 131, §7.3.4.2[c]"),
    ),

    # 7. rajul (Type 1 noun with broken plural rijaal)
    LexicalEntry(
        entry_id="lex_msa_rajul_n1",
        lemma="\u0631\u064e\u062c\u064f\u0644",  # رَجُل
        unvocalized_lemma="\u0631\u062c\u0644",
        pos="noun",
        entry_type="simple",
        stem_category="type_1",
        gloss="man",
        root_letters=["\u0631", "\u062c", "\u0644"],
        stems=[
            StoredStem(
                stem_id="stem_rajul_base",
                form="\u0631\u064e\u062c\u064f\u0644",  # رَجُل
                unvocalized_form="\u0631\u062c\u0644",
                stem_role="base_nominal",
                stem_status="stored_stem",
                provenance=_prov_ch6("p. 105, Table 6.6"),
            ),
            StoredStem(
                stem_id="stem_rijaal_bp",
                form="\u0631\u0650\u062c\u064e\u0627\u0644",  # رِجَال
                unvocalized_form="\u0631\u062c\u0627\u0644",
                stem_role="broken_plural",
                stem_status="stored_stem",
                preference_rank=1,
                provenance=_prov_ch6("p. 105, Table 6.6 & p. 108"),
            ),
        ],
        specifiers=WordSpecifiers(
            nominal=NominalSpecifiers(
                declension="triptote",
                plural_strategy="broken",
                has_broken_plural=True,
                is_animate=True,
                is_human=True,
                admits_sound_plural=False,
            ),
        ),
        provenance=_prov_ch6("p. 105, Table 6.6"),
    ),

    # 8. 'ayn (Type 1 noun with multiple broken plurals: 'uyuwn and a'yun)
    LexicalEntry(
        entry_id="lex_msa_ayn_n1",
        lemma="\u0639\u064e\u064a\u0652\u0646",  # عَيْن
        unvocalized_lemma="\u0639\u064a\u0646",
        pos="noun",
        entry_type="simple",
        stem_category="type_1",
        gloss="eye",
        root_letters=["\u0639", "\u064a", "\u0646"],
        stems=[
            StoredStem(
                stem_id="stem_ayn_base",
                form="\u0639\u064e\u064a\u0652\u0646",  # عَيْن
                unvocalized_form="\u0639\u064a\u0646",
                stem_role="base_nominal",
                stem_status="stored_stem",
                provenance=_prov_ch6("p. 102, example (6.13)"),
            ),
            StoredStem(
                stem_id="stem_uyuwn_bp1",
                form="\u0639\u064f\u064a\u064f\u0648\u0646",  # عُيُون
                unvocalized_form="\u0639\u064a\u0648\u0646",
                stem_role="broken_plural",
                stem_status="stored_stem",
                preference_rank=1,
                provenance=_prov_ch6("p. 102, example (6.13)"),
            ),
            StoredStem(
                stem_id="stem_a_yun_bp2",
                form="\u0623\u064e\u0639\u0652\u064a\u064f\u0646",  # أَعْيُن
                unvocalized_form="\u0623\u0639\u064a\u0646",
                stem_role="broken_plural",
                stem_status="stored_stem",
                preference_rank=2,
                provenance=_prov_ch6("p. 102, example (6.13)"),
            ),
        ],
        specifiers=WordSpecifiers(
            nominal=NominalSpecifiers(
                declension="triptote",
                plural_strategy="broken",
                has_broken_plural=True,
                is_animate=False,
                is_human=False,
                admits_sound_plural=False,
            ),
        ),
        provenance=_prov_ch6("p. 102, example (6.13)"),
    ),

    # 9. SuHufiyy (Type 1 morphological compound: SuHuf + yaa' al-nisba)
    LexicalEntry(
        entry_id="lex_msa_suhufiyy_n1",
        lemma="\u0635\u064f\u062d\u064f\u0641\u0650\u064a\u0651",  # صُحُفِيّ
        unvocalized_lemma="\u0635\u062d\u0641\u064a",
        pos="noun",
        entry_type="morphological_compound",
        stem_category="type_1",
        gloss="journalist",
        root_letters=["\u0635", "\u062d", "\u0641"],
        compound_info=CompoundInfo(
            base_stem_form="\u0635\u064f\u062d\u064f\u0641",  # صُحُف
            frozen_extension_type="nisba_suffix",
            frozen_morpheme="+iy~",
            free_stem_available=True,
            lexical_notes="Lexicalized compound of plural stem SuHuf (sheets) + nisba suffix.",
        ),
        stems=[
            StoredStem(
                stem_id="stem_suhufiyy_base",
                form="\u0635\u064f\u062d\u064f\u0641\u0650\u064a\u0651",  # صُحُفِيّ
                unvocalized_form="\u0635\u062d\u0641\u064a",
                stem_role="base_nominal",
                stem_status="stored_stem",
                provenance=_prov_ch7("p. 133, §7.3.5.1[b][2]"),
            ),
        ],
        specifiers=WordSpecifiers(
            nominal=NominalSpecifiers(
                declension="triptote",
                plural_strategy="sound_masculine",
                has_broken_plural=False,
                is_animate=True,
                is_human=True,
                admits_sound_plural=True,
            ),
        ),
        provenance=_prov_ch7("p. 133, §7.3.5.1[b][2]"),
    ),

    # 10. madrasah (Type 1 morphological compound: madras + feminine suffix)
    LexicalEntry(
        entry_id="lex_msa_madrasah_n1",
        lemma="\u0645\u064e\u062f\u0652\u0631\u064e\u0633\u064e\u0629",  # مَدْرَسَة
        unvocalized_lemma="\u0645\u062f\u0631\u0633\u0629",
        pos="noun",
        entry_type="morphological_compound",
        stem_category="type_1",
        gloss="school",
        root_letters=["\u062f", "\u0631", "\u0633"],
        compound_info=CompoundInfo(
            base_stem_form="\u0645\u064e\u062f\u0652\u0631\u064e\u0633",  # مَدْرَس
            frozen_extension_type="feminine_suffix",
            frozen_morpheme="+ah",
            free_stem_available=False,
            lexical_notes="Morphological compound taking broken plural madaaris.",
        ),
        stems=[
            StoredStem(
                stem_id="stem_madrasah_base",
                form="\u0645\u064e\u062f\u0652\u0631\u064e\u0633\u064e\u0629",  # مَدْرَسَة
                unvocalized_form="\u0645\u062f\u0631\u0633\u0629",
                stem_role="base_nominal",
                stem_status="stored_stem",
                provenance=_prov_ch7("p. 134, §7.3.5.3"),
            ),
            StoredStem(
                stem_id="stem_madaaris_bp",
                form="\u0645\u064e\u062f\u064e\u0627\u0631\u0650\u0633",        # مَدَارِس
                unvocalized_form="\u0645\u062f\u0627\u0631\u0633",
                stem_role="broken_plural",
                stem_status="stored_stem",
                preference_rank=1,
                provenance=_prov_ch7("p. 134, §7.3.5.3"),
            ),
        ],
        specifiers=WordSpecifiers(
            nominal=NominalSpecifiers(
                declension="diptote",
                plural_strategy="broken",
                has_broken_plural=True,
                is_animate=False,
                is_human=False,
                admits_sound_plural=False,
            ),
        ),
        provenance=_prov_ch7("p. 134, §7.3.5.3"),
    ),

    # 11. maktabah (Type 1 morphological compound: maktab + feminine suffix, taking sound plural)
    LexicalEntry(
        entry_id="lex_msa_maktabah_n1",
        lemma="\u0645\u064e\u0643\u0652\u062a\u064e\u0628\u064e\u0629",  # مَكْتَبَة
        unvocalized_lemma="\u0645\u0643\u062a\u0628\u0629",
        pos="noun",
        entry_type="morphological_compound",
        stem_category="type_1",
        gloss="library",
        root_letters=["\u0643", "\u062a", "\u0628"],
        compound_info=CompoundInfo(
            base_stem_form="\u0645\u064e\u0643\u0652\u062a\u064e\u0628",  # مَكْتَب
            frozen_extension_type="feminine_suffix",
            frozen_morpheme="+ah",
            free_stem_available=True,
            lexical_notes="Takes sound feminine plural maktabaat because makaatib is pre-empted by maktab.",
        ),
        stems=[
            StoredStem(
                stem_id="stem_maktabah_base",
                form="\u0645\u064e\u0643\u0652\u062a\u064e\u0628\u064e\u0629",  # مَكْتَبَة
                unvocalized_form="\u0645\u0643\u062a\u0628\u0629",
                stem_role="base_nominal",
                stem_status="stored_stem",
                provenance=_prov_ch7("pp. 134-135, §7.3.5.3"),
            ),
        ],
        specifiers=WordSpecifiers(
            nominal=NominalSpecifiers(
                declension="triptote",
                plural_strategy="sound_feminine",
                has_broken_plural=False,
                is_animate=False,
                is_human=False,
                admits_sound_plural=True,
            ),
        ),
        provenance=_prov_ch7("pp. 134-135, §7.3.5.3"),
    ),

    # 12. saakin (Deverbal active participle: "residing")
    LexicalEntry(
        entry_id="lex_msa_saakin_deverbal_adj1",
        lemma="\u0633\u064e\u0627\u0643\u0650\u0646",  # سَاكِن
        unvocalized_lemma="\u0633\u0627\u0643\u0646",
        pos="deverbal",
        entry_type="simple",
        stem_category="type_1",
        gloss="residing / living (active participle)",
        root_letters=["\u0633", "\u0643", "\u0646"],
        stems=[
            StoredStem(
                stem_id="stem_saakin_part_base",
                form="\u0633\u064e\u0627\u0643\u0650\u0646",  # سَاكِن
                unvocalized_form="\u0633\u0627\u0643\u0646",
                stem_role="base_nominal",
                stem_status="stored_stem",
                provenance=_prov_ch7("p. 125, footnote 8"),
            ),
        ],
        specifiers=WordSpecifiers(
            nominal=NominalSpecifiers(
                declension="triptote",
                plural_strategy="sound_masculine",
                has_broken_plural=False,
                is_animate=True,
                is_human=True,
                admits_sound_plural=True,
            ),
        ),
        relations=[
            LexicalRelation(
                target_entry_id="lex_msa_saakin_noun_n1",
                relation_type="nominalization_of",
                notes="Nominalized entry saakin ('inhabitant') taking broken plural sukkaan.",
                provenance=_prov_ch7("p. 125, footnote 8"),
            ),
        ],
        provenance=_prov_ch7("p. 125, footnote 8"),
    ),

    # 13. saakin (Nominalized noun: "inhabitant", plural sukkaan)
    LexicalEntry(
        entry_id="lex_msa_saakin_noun_n1",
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
                form="\u0633\u064e\u0627\u0643\u0650\u0646",  # سَاكِن
                unvocalized_form="\u0633\u0627\u0643\u0646",
                stem_role="base_nominal",
                stem_status="stored_stem",
                provenance=_prov_ch7("p. 125, footnote 8"),
            ),
            StoredStem(
                stem_id="stem_sukkaan_bp",
                form="\u0633\u064f\u0643\u0651\u064e\u0627\u0646",  # سُكَّان
                unvocalized_form="\u0633\u0643\u0627\u0646",
                stem_role="broken_plural",
                stem_status="stored_stem",
                preference_rank=1,
                provenance=_prov_ch7("p. 125, footnote 8"),
            ),
        ],
        specifiers=WordSpecifiers(
            nominal=NominalSpecifiers(
                declension="triptote",
                plural_strategy="broken",
                has_broken_plural=True,
                is_animate=True,
                is_human=True,
                admits_sound_plural=False,
            ),
        ),
        relations=[
            LexicalRelation(
                target_entry_id="lex_msa_saakin_deverbal_adj1",
                relation_type="derived_from",
                notes="Derived by nominalization from active participle saakin ('residing').",
                provenance=_prov_ch7("p. 125, footnote 8"),
            ),
        ],
        provenance=_prov_ch7("p. 125, footnote 8"),
    ),

    # 14. fiiziyaa' (Type 2 noun: borrowing, no root, no measure)
    LexicalEntry(
        entry_id="lex_msa_fiiziyaa_n1",
        lemma="\u0641\u0650\u064a\u0632\u0652\u064a\u064e\u0627\u0621",  # فِيزْيَاء
        unvocalized_lemma="\u0641\u064a\u0632\u064a\u0627\u0621",
        pos="noun",
        entry_type="simple",
        stem_category="type_2",
        gloss="physics",
        root_letters=None,
        measure_id=None,
        stems=[
            StoredStem(
                stem_id="stem_fiiziyaa_base",
                form="\u0641\u0650\u064a\u0632\u0652\u064a\u064e\u0627\u0621",  # فِيزْيَاء
                unvocalized_form="\u0641\u064a\u0632\u064a\u0627\u0621",
                stem_role="base_nominal",
                stem_status="stored_stem",
                provenance=_prov_ch7("p. 125, Type 2 stems"),
            ),
        ],
        specifiers=WordSpecifiers(
            nominal=NominalSpecifiers(
                declension="diptote",
                plural_strategy="pluralia_tantum",
                has_broken_plural=False,
                is_animate=False,
                is_human=False,
                admits_sound_plural=False,
            ),
            general=GeneralSpecifiers(
                is_borrowing=True,
                notes="Greek loanword; cannot be represented in terms of root and pattern.",
            ),
        ),
        provenance=_prov_ch7("p. 125, Type 2 stems"),
    ),

    # 15. 'Ismaaeel (Type 2 proper noun: non-derived name, no root)
    LexicalEntry(
        entry_id="lex_msa_ismaaeel_prop1",
        lemma="\u0625\u0650\u0633\u0652\u0645\u064e\u0627\u0639\u0650\u064a\u0644",  # إِسْمَاعِيل
        unvocalized_lemma="\u0625\u0633\u0645\u0627\u0639\u064a\u0644",
        pos="proper_noun",
        entry_type="simple",
        stem_category="type_2",
        gloss="Ishmael",
        root_letters=None,
        measure_id=None,
        stems=[
            StoredStem(
                stem_id="stem_ismaaeel_base",
                form="\u0625\u0650\u0633\u0652\u0645\u064e\u0627\u0639\u0650\u064a\u0644",  # إِسْمَاعِيل
                unvocalized_form="\u0625\u0633\u0645\u0627\u0639\u064a\u0644",
                stem_role="base_nominal",
                stem_status="stored_stem",
                provenance=_prov_ch7("p. 125, Type 2 stems"),
            ),
        ],
        specifiers=WordSpecifiers(
            nominal=NominalSpecifiers(
                declension="diptote",
                plural_strategy="sound_masculine",
                has_broken_plural=False,
                is_animate=True,
                is_human=True,
            ),
            general=GeneralSpecifiers(
                is_borrowing=True,
                notes="Biblical/ancient proper name without root-pattern decomposition.",
            ),
        ),
        provenance=_prov_ch7("p. 125, Type 2 stems"),
    ),

    # 16. al-Kuwayt (Proper noun compound with frozen proclitic article)
    LexicalEntry(
        entry_id="lex_msa_al_kuwayt_prop1",
        lemma="\u0627\u0644\u0652\u0643\u064f\u0648\u064e\u064a\u0652\u062a",  # الكُوَيْت
        unvocalized_lemma="\u0627\u0644\u0643\u0648\u064a\u062a",
        pos="proper_noun",
        entry_type="morphological_compound",
        stem_category="type_1",
        gloss="Kuwait",
        root_letters=["\u0643", "\u0648", "\u062a"],
        compound_info=CompoundInfo(
            base_stem_form="\u0643\u064f\u0648\u064e\u064a\u0652\u062a",  # كُوَيْت
            frozen_extension_type="lexicalized_article",
            frozen_morpheme="Al-",
            free_stem_available=False,
            lexical_notes="Proper name with frozen proclitic article Al- (Dichy & Farghaly 2007, p. 134).",
        ),
        stems=[
            StoredStem(
                stem_id="stem_al_kuwayt_base",
                form="\u0627\u0644\u0652\u0643\u064f\u0648\u064e\u064a\u0652\u062a",  # الكُوَيْت
                unvocalized_form="\u0627\u0644\u0643\u0648\u064a\u062a",
                stem_role="base_nominal",
                stem_status="stored_stem",
                provenance=_prov_ch7("p. 134, §7.3.5.1[b]"),
            ),
        ],
        specifiers=WordSpecifiers(
            nominal=NominalSpecifiers(
                declension="diptote",
                plural_strategy="pluralia_tantum",
                has_broken_plural=False,
                is_animate=False,
                is_human=False,
            ),
        ),
        provenance=_prov_ch7("p. 134, §7.3.5.1[b]"),
    ),
]


# ---------------------------------------------------------------------------
# Initial Reference Word-Formatives Grammar (WFG) Rule Records
# ---------------------------------------------------------------------------

INITIAL_WFG_RULES: list[WFGRuleRecord] = [
    WFGRuleRecord(
        rule_id="wfg_prep_entails_noun",
        operator="entails",
        source_context="PCL in {prepositions}",
        target_constraint="NF.pos == 'noun'",
        description="A preposition proclitic entails that the lexical nucleus is a noun.",
        provenance=_prov_ch7("p. 131, §7.3.4.2[b]"),
    ),
    WFGRuleRecord(
        rule_id="wfg_prep_entails_genitive_case",
        operator="entails",
        source_context="PCL in {bi#, li#}",
        target_constraint="SUF in {+i, +in, +a, +n, +iyna, +iy, +ayni, +ay}",
        description="A preposition proclitic entails that the case-ending suffix is in the genitive set.",
        provenance=_prov_ch7("p. 131, §7.3.4.2[a]"),
    ),
    WFGRuleRecord(
        rule_id="wfg_diptote_case_endings",
        operator="entails",
        source_context="NF.declension == 'diptote'",
        target_constraint="SUF in {u, a, i} (no tanwin; /i/ restricted to construct state or definite)",
        description="A diptote stem restricts case endings to {u, a, i} and excludes nunation.",
        provenance=_prov_ch7("p. 132, §7.3.5.1[a]"),
    ),
    WFGRuleRecord(
        rule_id="wfg_broken_plural_excludes_sound_masc",
        operator="excludes",
        source_context="NF.has_broken_plural == True",
        target_constraint="SUF in {+uwna, +iyna}",
        description="Nouns with broken plurals generally exclude sound masculine plural suffixation.",
        provenance=_prov_ch7("p. 132, §7.3.5.1[a]"),
    ),
    WFGRuleRecord(
        rule_id="wfg_intransitive_excludes_object_enclitic",
        operator="excludes",
        source_context="NF.transitivity == 'intransitive'",
        target_constraint="ECL in {direct_object_pronouns}",
        description="Intransitive verbs exclude complement direct object enclitics.",
        provenance=_prov_ch7("p. 132, §7.3.5.1[a]"),
    ),
]
