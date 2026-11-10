"""Lexicon API (M6). Provides entry browsing, retrieval, stem resolution, and WFG rules.

Implemented using existing LexicalRepository and StemEngine, and the schemas defined in
`app.schemas.lexicon` and `app.schemas.lexicon_engine`.
"""

from fastapi import APIRouter, HTTPException, Query
from typing import List, Literal

from app.lexicon.engine import StemEngine
from app.lexicon.lookup import LexicalRepository
from app.schemas.lexicon import (
    LexicalEntry,
    StoredStem,
    WFGRuleRecord,
)
from app.schemas.lexicon_engine import (
    EngineStemResult,
    StemSelectionRequest,
)

router = APIRouter(prefix="/lexicon", tags=["lexicon"])

# Repository and engine are lightweight; we instantiate per‑request for simplicity.
_repository = LexicalRepository()
_engine = StemEngine(repository=_repository)

@router.get("/entries", response_model=List[LexicalEntry])
def list_entries(
    lemma: str | None = Query(default=None, description="Exact lemma match"),
    unvocalized_lemma: str | None = Query(default=None, description="Exact unvocalized lemma"),
    pos: Literal["noun", "verb", "adjective", "proper_noun", "deverbal", "particle"] | None = None,
    stem_category: Literal["type_1", "type_2"] | None = None,
) -> List[LexicalEntry]:
    """Return all lexical entries optionally filtered by the provided criteria.

    The repository already offers a ``search`` method that implements the same
    semantics.
    """
    return _repository.search(
        lemma=lemma,
        unvocalized_lemma=unvocalized_lemma,
        pos=pos,
        stem_category=stem_category,
    )

@router.get("/entries/{entry_id}", response_model=LexicalEntry)
def get_entry(entry_id: str) -> LexicalEntry:
    """Retrieve a single lexical entry by its identifier.

    Raises ``404`` when the entry is not present.
    """
    try:
        return _repository.get_entry(entry_id)
    except Exception as exc:
        raise HTTPException(status_code=404, detail="Lexical entry not found") from exc

@router.post("/stems/resolve", response_model=EngineStemResult)
def resolve_stem(request: StemSelectionRequest) -> EngineStemResult:
    """Resolve a stem according to the M6 stem‑selection engine.

    The engine validates the request, selects or computes a stem and evaluates the
    Word‑Formatives Grammar (WFG) rules.  Any validation or engine error is turned
    into a ``400`` response with a short message – the detailed error is retained
    in the ``issues`` field of the result.
    """
    try:
        return _engine.resolve_stem(request)
    except Exception as exc:
        # Convert any known validation errors to 400, everything else to 500.
        raise HTTPException(status_code=400, detail=str(exc)) from exc

@router.get("/wfg/rules", response_model=List[WFGRuleRecord])
def list_wfg_rules() -> List[WFGRuleRecord]:
    """Return the full set of Word‑Formatives Grammar rule records.

    The rule data lives in ``app.lexicon.reference.data`` as a list of
    ``WFGRuleRecord`` instances.
    """
    # Import lazily to avoid circular imports.
    from app.lexicon.reference.data import INITIAL_WFG_RULES

    return INITIAL_WFG_RULES
