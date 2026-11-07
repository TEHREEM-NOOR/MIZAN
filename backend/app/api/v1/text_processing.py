"""Text processing endpoints (M2.6)."""

from fastapi import APIRouter

from app.schemas.text_processing import (
    PoliciesResponse,
    PolicyOut,
    TextProcessRequest,
    TextProcessResponse,
)
from app.text_processing.normalization.policies import DEFAULT_POLICY, POLICY_INFO
from app.text_processing.processor import ArabicTextProcessor

router = APIRouter(prefix="/text", tags=["text-processing"])


@router.post("/process", response_model=TextProcessResponse)
def process_text(request: TextProcessRequest) -> TextProcessResponse:
    """Inspect, classify, tokenize and (optionally) normalize Arabic text.

    The original text is returned unchanged. Normalization is applied only
    when a policy other than "none" is requested. No morphological analysis
    is performed.
    """
    processor = ArabicTextProcessor(request.profile, request.normalization_policy)
    return processor.process(request.text)


@router.get("/policies", response_model=PoliciesResponse)
def list_policies() -> PoliciesResponse:
    """List the supported normalization policies and their documentation."""
    return PoliciesResponse(
        default_policy=DEFAULT_POLICY.value,
        policies=[
            PolicyOut(
                policy=info.policy.value,
                kind=info.kind,
                description=info.description,
                changes=info.changes,
                preserves=info.preserves,
                reason=info.reason,
                limitations=info.limitations,
                suitable_for_msa=info.suitable_for_msa,
                suitable_for_quranic=info.suitable_for_quranic,
            )
            for info in POLICY_INFO.values()
        ],
    )