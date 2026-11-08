"""Knowledge Base API (M3 seed). Read-only."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query

from app.knowledge.concepts import NOTICE, get_concept, search_concepts
from app.schemas.knowledge import CONCEPT_ID_PATTERN, Concept, ConceptListResponse

router = APIRouter(prefix="/knowledge", tags=["knowledge"])


@router.get("/concepts", response_model=ConceptListResponse)
def list_concepts(
    q: Annotated[str | None, Query(min_length=1, max_length=64)] = None,
) -> ConceptListResponse:
    concepts = search_concepts(q)
    return ConceptListResponse(count=len(concepts), notice=NOTICE, concepts=concepts)


@router.get("/concepts/{concept_id}", response_model=Concept)
def get_concept_by_id(
    concept_id: Annotated[
        str, Path(max_length=64, pattern=CONCEPT_ID_PATTERN.pattern)
    ],
) -> Concept:
    concept = get_concept(concept_id)
    if concept is None:
        raise HTTPException(status_code=404, detail="Concept not found.")
    return concept