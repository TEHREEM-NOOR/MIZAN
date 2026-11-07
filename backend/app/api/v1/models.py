from fastapi import APIRouter

from app.adapters.registry import list_models
from app.schemas.registry import ModelEntry

router = APIRouter(prefix="/models", tags=["models"])


@router.get("", response_model=list[ModelEntry])
def get_models() -> list[ModelEntry]:
    return list_models()