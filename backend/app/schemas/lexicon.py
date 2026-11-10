"""M6 Lexical Database and Data Model schemas.

Grounded in:
- Cavalli-Sforza & Soudi (2007), Chapter 6: 'Arabic Computational Morphology:
  A Trade-off Between Multiple Operations and Multiple Stems', pp. 89-114.
- Dichy & Farghaly (2007), Chapter 7: 'Grammar-Lexis Relations in the
  Computational Morphology of Arabic', pp. 115-140.

Conventions:
- StrictModel with extra="forbid"
- Full provenance tracking via app.schemas.provenance
- Arabic Unicode strings validated without destructive normalization
- Modern Standard Arabic (MSA) profile
"""

import re
from typing import Literal
from pydantic import Field, field_validator, model_validator

from app.schemas.arabic import is_arabic_letter, validate_arabic_text
from app.schemas.base import StrictModel
from app.schemas.profile import ProfileId
from app.schemas.provenance import Provenance

LEXICAL_SCHEMA_VERSION = "1"

# Identifier regex: lowercase slug with letters, digits, underscores and hyphens
LEXICAL_ID_REGEX = re.compile(r"^[a-z0-9_-]{3,64}$")


# ---------------------------------------------------------------------------
# Controlled Linguistic Literals / Enums
# ---------------------------------------------------------------------------

PartOfSpeech = Literal[
    "noun",
    "verb",
    "adjective",
    "proper_noun",
    "deverbal",
    "particle",
]

# Dichy (1984), Dichy & Farghaly (2007, pp. 124-125):
# Type 1: Stems representable by Root and Pattern (all verbs, deverbals, derived nouns/adjectives).
# Type 2: Stems NOT representable by Root and Pattern (strictly NOUNS: borrowings, proper names).
# Note: Particles are grammatical morphemes/particles, NOT Type 2 nouns.
StemCategory = Literal["type_1", "type_2"]

# Dichy & Farghaly (2007, pp. 132-134):
# Simple: Lemma coincides directly with lexical nucleus stem (e.g. maktab).
# Morphological Compound: Lexicalized combination of nucleus and extension formative
# undergoing lexical freezing (figement lexical, e.g. SuHufiyy, madrasah, maktabah).
EntryType = Literal["simple", "morphological_compound"]

# Stem status: distinguishes stored lexical stems from attested variants and computed forms
StemStatus = Literal["stored_stem", "attested_variant", "computed_variant"]

# Linguistic role of stored stems (Cavalli-Sforza & Soudi 2007, Dichy & Farghaly 2007)
StemRole = Literal[
    "base_nominal",         # default singular/dual nominal stem (e.g. kitaab, rajul)
    "broken_plural",        # broken plural allostem (BPSTEM, e.g. kutub, rijaal)
    "singulative_base",     # base stem for collective noun / ism al-jins (e.g. shajar)
    "feminine_stem",        # base feminine stem before inflection
    "verbal_perf_act",      # verbal perfective active stem (e.g. katab)
    "verbal_imperf_act",    # verbal imperfective active stem (e.g. ktub)
    "verbal_imper_act",     # verbal imperative active stem (e.g. ktub)
    "verbal_perf_pass",     # verbal perfective passive stem (e.g. kutib)
    "verbal_imperf_pass",   # verbal imperfective passive stem (e.g. ktab)
    "hollow_long_perf",     # hollow verb long perfective stem (e.g. zaar, naam, baa', haab)
    "hollow_short_perf",    # hollow verb short perfective stem (e.g. zur, nim, bi', hib)
    "hollow_long_imperf",   # hollow verb long imperfective stem (e.g. zuwr, naam, biy', haab)
    "hollow_short_imperf",  # hollow verb short imperfective stem (e.g. zur, nam, bi', hab)
]

# Nominal declension classes
NominalDeclension = Literal[
    "triptote",        # munSaraf: 3 cases (-u, -a, -i) with tanwin
    "diptote",         # mamnuu' min al-Sarf: 2 case endings (-u, -a), no tanwin
    "indeclinable",    # mabniy: fixed vowel or ending
    "defective_i",     # manquuS: e.g. qaadin / al-qaadiy
    "invariable_aa",   # maqSuur: e.g. maSfaa, 'aSaa
]

# Plural strategies
PluralStrategy = Literal[
    "sound_masculine",  # regular suffixation -uwna / -iyna
    "sound_feminine",   # regular suffixation -aatu / -aati
    "broken",           # internal apophonic / pattern broken plural
    "collective",       # collective sense with singulative in taa' marbuuTa
    "pluralia_tantum",  # only attested in plural
]

# Verbal transitivity classes (Dichy & Farghaly 2007, p. 132)
VerbalTransitivity = Literal[
    "intransitive",       # laazim: excludes complement object enclitics
    "transitive",         # muta'addin: admits complement object enclitics
    "doubly_transitive",  # muta'addin li-maf'uulayni: admits two object enclitics
]

# Form I imperfective stem vowel apophony (Cavalli-Sforza & Soudi 2007, pp. 94-95, Table 6.2)
Form1ApophonicVowel = Literal["u", "i", "a"]

# Four Hollow Verb classes (Cavalli-Sforza & Soudi 2007, p. 92)
# 1: CawaC (zawar -> zaara / yazuwru)
# 2: CawiC (nawim -> naama / yanaamu)
# 3: CayaC (baya' -> baa'a / yabiy'u)
# 4: CayiC (hayib -> haaba / yahaabu)
HollowClass = Literal[1, 2, 3, 4]

# Semantic relation types between lexical entries
LexicalRelationType = Literal[
    "deverbal_of",          # active/passive participle or masdar pointing to root/verb
    "nominalization_of",    # lexicalized noun derived from deverbal (e.g. saakin 'inhabitant' of saakin 'residing')
    "derived_from",         # general derivation link
    "etymological_cognate", # etymologically related entry
    "singulative_of",       # ism al-waHda pointing to collective ism al-jins
    "collective_of",        # collective noun pointing to singulative
]

# Word-Formatives Grammar logical operators (Dichy & Farghaly 2007, p. 130)
WFGOperator = Literal["entails", "excludes", "compatible_with"]


# ---------------------------------------------------------------------------
# Helper Validators
# ---------------------------------------------------------------------------

def _validate_id(value: str) -> str:
    if not LEXICAL_ID_REGEX.match(value):
        raise ValueError(
            f"Identifier '{value}' is invalid. Must be 3-64 characters matching [a-z0-9_-]."
        )
    return value


# ---------------------------------------------------------------------------
# StoredStem Schema
# ---------------------------------------------------------------------------

class StoredStem(StrictModel):
    """A concrete stem stored in or associated with a lexical entry."""

    stem_id: str
    form: str
    unvocalized_form: str
    stem_role: StemRole = "base_nominal"
    stem_status: StemStatus = "stored_stem"
    morphophonemic_class: str | None = None
    preference_rank: int | None = Field(default=None, ge=1, le=10)
    provenance: Provenance

    @field_validator("stem_id")
    @classmethod
    def _check_stem_id(cls, value: str) -> str:
        return _validate_id(value)

    @field_validator("form")
    @classmethod
    def _check_form(cls, value: str) -> str:
        return validate_arabic_text(value)

    @field_validator("unvocalized_form")
    @classmethod
    def _check_unvocalized(cls, value: str) -> str:
        return validate_arabic_text(value)

    @model_validator(mode="after")
    def _check_stem_consistency(self) -> "StoredStem":
        # Check that preference rank is only used when role justifies ranking
        # (e.g. multiple broken plurals or alternate variants)
        if self.preference_rank is not None:
            if self.stem_role not in ("broken_plural", "base_nominal") and self.stem_status == "stored_stem":
                # Stored verbal principal stems have distinct grammatical roles and should not use preference ranks
                if self.stem_role.startswith("verbal_") or self.stem_role.startswith("hollow_"):
                    raise ValueError(
                        f"Verbal principal stem '{self.stem_role}' should not carry a preference rank."
                    )
        return self


# ---------------------------------------------------------------------------
# CompoundInfo Schema
# ---------------------------------------------------------------------------

class CompoundInfo(StrictModel):
    """Structural information for morphological compound entries (figement lexical)."""

    base_stem_form: str
    frozen_extension_type: Literal[
        "nisba_suffix",         # yaa' al-nisba (+iy~) e.g. SuHufiyy
        "feminine_suffix",      # taa' marbuuTa (+ah) e.g. madrasah, maktabah
        "lexicalized_article",  # 'al- e.g. al-Kuwayt
        "locative_nominalizer", # compound noun of place/instrument
    ]
    frozen_morpheme: str
    free_stem_available: bool = True
    lexical_notes: str | None = None

    @field_validator("base_stem_form")
    @classmethod
    def _check_base_stem(cls, value: str) -> str:
        return validate_arabic_text(value)

    @field_validator("frozen_morpheme")
    @classmethod
    def _check_frozen_morpheme(cls, value: str) -> str:
        if not value.strip():
            raise ValueError("Frozen morpheme must not be empty.")
        return value


# ---------------------------------------------------------------------------
# Word-Specifiers (w-specifiers) Schemas
# ---------------------------------------------------------------------------

class NominalSpecifiers(StrictModel):
    """Grammar-lexis word-specifiers for nominal entries."""

    declension: NominalDeclension = "triptote"
    plural_strategy: PluralStrategy = "sound_masculine"
    has_broken_plural: bool = False
    is_animate: bool = False
    is_human: bool = False
    admits_sound_plural: bool = True
    admits_construct_state: bool = True
    requires_preposition: str | None = None


class VerbalSpecifiers(StrictModel):
    """Grammar-lexis word-specifiers for verbal entries."""

    transitivity: VerbalTransitivity = "transitive"
    form_1_vowel: Form1ApophonicVowel | None = None
    hollow_class: HollowClass | None = None
    admits_passive: bool = True
    admits_imperative: bool = True
    admits_human_object_only: bool = False
    admits_non_human_object_only: bool = False
    preposition_subcategorization: list[str] = Field(default_factory=list)


class GeneralSpecifiers(StrictModel):
    """General cross-categorical specifiers."""

    notes: str | None = None
    is_borrowing: bool = False


class WordSpecifiers(StrictModel):
    """Full bundle of morphosyntactic and grammar-lexis w-specifiers."""

    nominal: NominalSpecifiers | None = None
    verbal: VerbalSpecifiers | None = None
    general: GeneralSpecifiers = Field(default_factory=GeneralSpecifiers)


# ---------------------------------------------------------------------------
# Lexical Relations Schema
# ---------------------------------------------------------------------------

class LexicalRelation(StrictModel):
    """A semantic or derivational link connecting two lexical entries."""

    target_entry_id: str
    relation_type: LexicalRelationType
    notes: str | None = None
    provenance: Provenance

    @field_validator("target_entry_id")
    @classmethod
    def _check_target_id(cls, value: str) -> str:
        return _validate_id(value)


# ---------------------------------------------------------------------------
# Word-Formatives Grammar Rule Record (Data Structure only, not engine)
# ---------------------------------------------------------------------------

class WFGRuleRecord(StrictModel):
    """A declarative rule in the Word-Formatives Grammar (Dichy & Farghaly 2007)."""

    rule_id: str
    operator: WFGOperator
    source_context: str
    target_constraint: str
    description: str
    provenance: Provenance

    @field_validator("rule_id")
    @classmethod
    def _check_rule_id(cls, value: str) -> str:
        return _validate_id(value)


# ---------------------------------------------------------------------------
# Main LexicalEntry Schema
# ---------------------------------------------------------------------------

class LexicalEntry(StrictModel):
    """An autonomous lexical unit in the MIZAN lexicon."""

    entry_id: str
    lemma: str
    unvocalized_lemma: str
    pos: PartOfSpeech
    entry_type: EntryType = "simple"
    stem_category: StemCategory = "type_1"
    profile: ProfileId = "msa"
    gloss: str | None = None

    # Optional M5 root and measure linkages (strictly Type 1)
    root_letters: list[str] | None = None
    measure_id: str | None = None

    # Stored stems inventory (supports multiple stems, allostems, and variants)
    stems: list[StoredStem] = Field(default_factory=list)

    # Compound info (mandatory if entry_type is morphological_compound)
    compound_info: CompoundInfo | None = None

    # Grammar-lexis word-specifiers
    specifiers: WordSpecifiers = Field(default_factory=WordSpecifiers)

    # Relationships to other entries (e.g. nominalization, deverbal link)
    relations: list[LexicalRelation] = Field(default_factory=list)

    # Source provenance and verification
    provenance: Provenance

    @field_validator("entry_id")
    @classmethod
    def _check_entry_id(cls, value: str) -> str:
        return _validate_id(value)

    @field_validator("lemma")
    @classmethod
    def _check_lemma(cls, value: str) -> str:
        return validate_arabic_text(value)

    @field_validator("unvocalized_lemma")
    @classmethod
    def _check_unvocalized_lemma(cls, value: str) -> str:
        return validate_arabic_text(value)

    @field_validator("root_letters")
    @classmethod
    def _check_root_letters(cls, value: list[str] | None) -> list[str] | None:
        if value is None:
            return value
        if not 3 <= len(value) <= 4:
            raise ValueError("Root letters must consist of 3 or 4 radicals.")
        for r in value:
            if len(r) != 1 or not is_arabic_letter(r):
                raise ValueError(f"Each radical must be a single Arabic letter, got '{r}'.")
        return value

    @model_validator(mode="after")
    def _check_integrity(self) -> "LexicalEntry":
        # 1. Type 1 vs Type 2 rules (Dichy & Farghaly 2007, pp. 124-125):
        # Particles are grammatical morphemes, NEVER Type 2 nouns
        if self.pos == "particle" and self.stem_category == "type_2":
            raise ValueError("Particles cannot be classified as Type 2 stems.")

        # All verbs and deverbals are strictly Type 1
        if self.pos in ("verb", "deverbal") and self.stem_category != "type_1":
            raise ValueError(f"Part of speech '{self.pos}' must have stem_category='type_1'.")

        # Type 2 stems must NOT assert root letters or measures
        if self.stem_category == "type_2":
            if self.root_letters is not None:
                raise ValueError("Type 2 stems cannot assert root letters.")
            if self.measure_id is not None:
                raise ValueError("Type 2 stems cannot assert measure IDs.")
            # Type 2 stems are strictly nouns (borrowings, proper nouns)
            if self.pos not in ("noun", "proper_noun", "adjective"):
                raise ValueError(
                    f"Type 2 stems must be nominal ('noun', 'proper_noun', 'adjective'), got '{self.pos}'."
                )

        # 3. Morphological compound requirements
        if self.entry_type == "morphological_compound":
            if self.compound_info is None:
                raise ValueError("Morphological compound entries require compound_info.")
        elif self.entry_type == "simple":
            if self.compound_info is not None:
                raise ValueError("Simple lexical entries must not provide compound_info.")

        # 4. Word-specifiers consistency with POS
        if self.pos == "verb":
            if self.specifiers.verbal is None:
                raise ValueError("Verbal lexical entries must include verbal word-specifiers.")
        elif self.pos in ("noun", "proper_noun", "deverbal"):
            if self.specifiers.nominal is None:
                raise ValueError(f"Nominal lexical entry ({self.pos}) must include nominal word-specifiers.")

        # 5. Broken plural consistency
        if self.specifiers.nominal and self.specifiers.nominal.has_broken_plural:
            has_bp_stem = any(s.stem_role == "broken_plural" for s in self.stems)
            if not has_bp_stem and len(self.stems) > 0:
                raise ValueError(
                    "Entry marked has_broken_plural=True must include at least one stem with stem_role='broken_plural'."
                )

        # 6. Hollow verb class consistency
        if self.specifiers.verbal and self.specifiers.verbal.hollow_class is not None:
            # Stems with hollow roles should match hollow verb specifier
            hollow_stems = [s for s in self.stems if s.stem_role.startswith("hollow_")]
            if hollow_stems and self.specifiers.verbal.hollow_class is None:
                raise ValueError("Hollow stems present but verbal hollow_class is not set.")

        # 7. Unique stem IDs within entry
        stem_ids = [s.stem_id for s in self.stems]
        if len(stem_ids) != len(set(stem_ids)):
            raise ValueError("Duplicate stem_id found within lexical entry stems.")

        # 8. Unique target IDs in relations
        rel_ids = [r.target_entry_id for r in self.relations]
        if len(rel_ids) != len(set(rel_ids)):
            raise ValueError("Duplicate target_entry_id found in lexical relations.")

        return self


# ---------------------------------------------------------------------------
# StemPackage Schema (M6 to M7 handoff contract)
# ---------------------------------------------------------------------------

class StemPackage(StrictModel):
    """The data package delivered from M6 Lexicon to M7 Inflection."""

    entry_id: str
    lemma: str
    selected_stem: str
    stem_role: StemRole
    pos: PartOfSpeech
    declension: NominalDeclension | None = None
    plural_strategy: PluralStrategy | None = None
    transitivity: VerbalTransitivity | None = None
    admits_passive: bool = True
    admits_sound_plural: bool = True
    admits_enclitics: bool = True
    forbidden_enclitic_classes: list[str] = Field(default_factory=list)
    required_proclitic: str | None = None
