"""Contrast API (M3.5). Read-only."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Query

from app.phonology.comparison import compare_sounds
from app.phonology.contrasts import NOTICE, STATUS_DEFINITIONS, search_contrasts
from app.phonology.queries import get_sound_by_id
from app.schemas.contrast import ContrastListResponse, ContrastStatus, ContrastView
from app.schemas.phonology_api import ProfileFilter
from app.schemas.sound import SOUND_ID_PATTERN

router = APIRouter(prefix="/phonology", tags=["phonology"])


@router.get("/contrasts", response_model=ContrastListResponse)
def list_contrasts(
    sound_id: Annotated[
        str | None, Query(max_length=64, pattern=SOUND_ID_PATTERN.pattern)
    ] = None,
    status: ContrastStatus | None = None,
    profile: ProfileFilter | None = None,
) -> ContrastListResponse:
    if sound_id is not None and get_sound_by_id(sound_id) is None:
        raise HTTPException(status_code=404, detail="Sound not found.")
    views = []
    for record in search_contrasts(sound_id=sound_id, status=status, profile=profile):
        sounds = [get_sound_by_id(record.sound_a_id), get_sound_by_id(record.sound_b_id)]
        comparison = compare_sounds(sounds)
        views.append(
            ContrastView(
                contrast=record,
                comparable=comparison.comparable,
                differing_features=[e.feature for e in comparison.differing],
                shared_features=[e.feature for e in comparison.shared],
            )
        )
    return ContrastListResponse(
        count=len(views),
        notice=NOTICE,
        statuses=list(STATUS_DEFINITIONS),
        contrasts=views,
    )