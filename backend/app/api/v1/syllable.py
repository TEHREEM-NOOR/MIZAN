"""Phonotactics, syllable and stress API (M4). MSA only."""

from fastapi import APIRouter

from app.schemas.provenance import Provenance
from app.schemas.syllable_api import (
    AnalysisResponse,
    AnalyzeRequest,
    RuleSummary,
    RulesResponse,
)
from app.syllable import phonotactics as pt_mod
from app.syllable import stress as st_mod
from app.syllable import syllabifier as sy_mod
from app.syllable import weight as wt_mod
from app.syllable.analysis import NOTICE, analyze
from app.syllable.representation import PATTERNS

router = APIRouter(prefix="/syllable", tags=["syllable"])


def _locator(p: Provenance) -> str | None:
    return p.sources[0].locator if p.sources else None


def _evidence(p: Provenance) -> str:
    return "source_supported" if p.evidence_status == "source_supported" else "inference"


def _notes(p: Provenance) -> list[str]:
    return [p.notes] if p.notes else []


def _summaries() -> list[RuleSummary]:
    out: list[RuleSummary] = []
    for r in pt_mod.list_rules():
        out.append(RuleSummary(
            group="phonotactics", rule_id=r.rule_id, title=r.title,
            description=r.description, evidence_type=_evidence(r.provenance),
            implemented=r.implemented, verification=r.provenance.verification,
            locator=_locator(r.provenance), notes=_notes(r.provenance)))
    for r in sy_mod.list_rules():
        out.append(RuleSummary(
            group="syllabification", rule_id=r.rule_id, title=r.title,
            description=r.description, evidence_type=_evidence(r.provenance),
            verification=r.provenance.verification, locator=_locator(r.provenance),
            notes=_notes(r.provenance)))
    for r in wt_mod.list_rules():
        out.append(RuleSummary(
            group="weight", rule_id=r.rule_id,
            title=f"{r.weight.capitalize()} ({', '.join(r.patterns)})",
            description=r.description, evidence_type=_evidence(r.provenance),
            verification=r.provenance.verification, locator=_locator(r.provenance),
            notes=[f"Ryding's term: {r.source_term}"]))
    for r in st_mod.list_rules():
        out.append(RuleSummary(
            group="stress", rule_id=r.rule_id, title=r.title,
            description=r.description, evidence_type=r.evidence_type,
            verification=r.provenance.verification, locator=_locator(r.provenance),
            context=r.context, action=r.action, source_wording=r.source_wording,
            inference_reasoning=r.inference_reasoning, can_disable=r.can_disable,
            limitations=r.limitations, notes=_notes(r.provenance)))
    return out


@router.get("/rules", response_model=RulesResponse)
def list_rules() -> RulesResponse:
    return RulesResponse(
        rules=_summaries(), patterns=list(PATTERNS.values()),
        default_use_inference=st_mod.DEFAULT_USE_INFERENCE, notice=NOTICE)


@router.post("/analyze", response_model=AnalysisResponse)
def analyze_input(request: AnalyzeRequest) -> AnalysisResponse:
    return analyze(request.input_kind, request.text, request.sound_ids,
                   request.form, request.use_inference)
