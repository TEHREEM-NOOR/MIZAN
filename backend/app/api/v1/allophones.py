"""Allophone API (M3.4). Read-only."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from app.phonology.allophones import (
    NOTICE,
    STATUS_DEFINITIONS,
    search_allophones,
)
from app.phonology.queries import get_sound_by_id
from app.schemas.allophone import AllophoneListResponse, AllophoneStatus
from app.schemas.phonology_api import ProfileFilter
from app.schemas.sound import SOUND_ID_PATTERN

router = APIRouter(prefix="/phonology", tags=["phonology"])


@router.get("/allophones", response_model=AllophoneListResponse)
def list_allophones(
    phoneme_id: Annotated[
        str | None, Query(max_length=64, pattern=SOUND_ID_PATTERN.pattern)
    ] = None,
    status: AllophoneStatus | None = None,
    profile: ProfileFilter | None = None,
) -> AllophoneListResponse:
    if phoneme_id is not None and get_sound_by_id(phoneme_id) is None:
        raise HTTPException(status_code=404, detail="Phoneme not found.")
    records = search_allophones(phoneme_id=phoneme_id, status=status, profile=profile)
    return AllophoneListResponse(
        count=len(records),
        notice=NOTICE,
        statuses=list(STATUS_DEFINITIONS),
        allophones=records,
    )