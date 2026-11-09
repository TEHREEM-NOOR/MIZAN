"""Root-and-pattern API (M5). MSA only. All output is unverified."""

from fastapi import APIRouter, HTTPException

from app.root_pattern.classification import classify_root, list_rules
from app.root_pattern.combination import NOTICE
from app.root_pattern.derivation import generate_measure
from app.root_pattern.measures import get_measure, list_measures, template_notation
from app.root_pattern.recognition import analyze
from app.schemas.root_classification import ClassificationRule, RootClassification
from app.schemas.root_pattern import Root
from app.schemas.root_pattern_analysis import AnalysisResult, GenerationReport
from app.schemas.root_pattern_api import (
    AnalyzeRequest,
    GenerateRequest,
    MeasureSummary,
    MeasuresResponse,
    RootRequest,
    SurfaceOperationSummary,
)

router = APIRouter(prefix="/root-pattern", tags=["root-pattern"])


def _summary(entry) -> MeasureSummary:
    d = entry.definition
    return MeasureSummary(
        measure_id=d.measure_id,
        arity=d.arity,
        variety=entry.variety,
        msa_status=entry.msa_status,
        engine_enabled=entry.engine_enabled,
        generation_available=bool(d.templates) and entry.msa_status != "not_established",
        stem_types=list(d.templates),
        notations={k: template_notation(t) for k, t in d.templates.items()},
        surface_operations=[
            SurfaceOperationSummary(
                operation=o.operation, stem_types=list(o.stem_types),
                evidence_status=o.provenance.evidence_status, description=o.description)
            for o in entry.surface_operations],
        unresolved=list(entry.unresolved),
        notes=list(entry.notes),
        evidence_status=d.provenance.evidence_status,
        verification=d.provenance.verification,
    )


@router.get("/measures", response_model=MeasuresResponse)
def get_measures() -> MeasuresResponse:
    return MeasuresResponse(measures=[_summary(e) for e in list_measures()], notice=NOTICE)


@router.get("/classification-rules", response_model=list[ClassificationRule])
def get_classification_rules() -> list[ClassificationRule]:
    return list_rules()


@router.post("/classify", response_model=RootClassification)
def classify(request: RootRequest) -> RootClassification:
    return classify_root(Root(radicals=request.radicals))


@router.post("/generate", response_model=GenerationReport)
def generate(request: GenerateRequest) -> GenerationReport:
    if get_measure(request.measure_id) is None:
        raise HTTPException(status_code=404, detail=f"Unknown measure: {request.measure_id!r}.")
    return generate_measure(
        Root(radicals=request.radicals), request.measure_id,
        lexical_vowel=request.lexical_vowel,
        acknowledge_unverified=request.acknowledge_unverified)


@router.post("/analyze", response_model=AnalysisResult)
def analyze_form(request: AnalyzeRequest) -> AnalysisResult:
    return analyze(request.text, acknowledge_unverified=request.acknowledge_unverified)