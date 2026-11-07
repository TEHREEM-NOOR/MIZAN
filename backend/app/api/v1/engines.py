from fastapi import APIRouter, HTTPException

from app.engines.registry import get_engine, list_engines
from app.schemas.registry import Capability, EngineEntry

router = APIRouter(prefix="/engines", tags=["engines"])


@router.get("", response_model=list[EngineEntry])
def get_engines() -> list[EngineEntry]:
    return list_engines()


@router.get("/{engine_id}/capabilities", response_model=list[Capability])
def get_engine_capabilities(engine_id: str) -> list[Capability]:
    engine = get_engine(engine_id)
    if engine is None:
        raise HTTPException(status_code=404, detail=f"Unknown engine '{engine_id}'.")
    return engine.capabilities