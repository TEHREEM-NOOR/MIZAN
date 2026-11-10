"""M6 Stem Engine Schemas (Contracts for Selection and Operations).

Conforms to:
- Cavalli-Sforza & Soudi (2007), Chapter 6: LBM, stem-level operations, MFH
- Dichy & Farghaly (2007), Chapter 7: Word-Formatives Grammar relations
"""

from typing import Literal
from pydantic import Field, field_validator

from app.schemas.base import StrictModel
from app.schemas.lexicon import (
    NominalDeclension,
    PartOfSpeech,
    PluralStrategy,
    StemPackage,
    StemRole,
    StoredStem,
    VerbalTransitivity,
    WFGOperator,
)

GrammaticalNumber = Literal["singular", "dual", "plural"]
GrammaticalPerson = Literal["1", "2", "3"]
GrammaticalGender = Literal["masculine", "feminine"]
GrammaticalAspect = Literal["perfective", "imperfective", "imperative"]
GrammaticalVoice = Literal["active", "passive"]


class StemSelectionRequest(StrictModel):
    """Input request parameters to select or compute a stem from a lexical entry."""

    entry_id: str
    target_role: StemRole | None = None

    # Grammatical parameters (verbal)
    aspect: GrammaticalAspect | None = None
    voice: GrammaticalVoice = "active"
    person: GrammaticalPerson | None = None
    number: GrammaticalNumber | None = None
    gender: GrammaticalGender | None = None

    # Grammatical parameters (nominal)
    prefer_broken_plural: bool = True
    preference_rank: int | None = Field(default=None, ge=1, le=10)

    # Optional syntactic/morphotactic context for WFG evaluation
    proclitics: list[str] = Field(default_factory=list)
    enclitics: list[str] = Field(default_factory=list)

    # Policy flags
    allow_computed_variant: bool = True
    strict_wfg: bool = False  # If True, WFG violations raise WFGEvaluationError


class StemOperationRecord(StrictModel):
    """Traceable audit record of the stem operation performed."""

    operation_type: Literal[
        "stored_stem_retrieval",
        "broken_plural_selection",
        "hollow_verb_stem_selection",
        "hollow_verb_computed_variant",
        "form_1_apophonic_generation",
        "default_base_selection",
    ]
    is_stored: bool
    source_stem_form: str
    output_stem_form: str
    applied_rule: str
    allomorph_alternatives: list[str] = Field(default_factory=list)
    citation: str | None = None


class WFGEvaluationResult(StrictModel):
    """Outcome of evaluating one Word-Formatives Grammar rule."""

    rule_id: str
    operator: WFGOperator
    is_applicable: bool
    status: Literal["satisfied", "violated", "not_applicable"]
    rationale: str
    citation: str | None = None


class EngineStemResult(StrictModel):
    """Top-level result emitted by the M6 Stem Engine."""

    success: bool
    package: StemPackage | None = None
    selected_stem: StoredStem | None = None
    operation_record: StemOperationRecord | None = None
    wfg_results: list[WFGEvaluationResult] = Field(default_factory=list)
    issues: list[str] = Field(default_factory=list)
