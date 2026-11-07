"""Phonology API (M3 Task 5). Read-only."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query

from app.phonology.consonants import get_consonant
from app.phonology.feature_definitions import (
    PHARYNGEALIZED,
    allowed_values,
    get_definition,
)
from app.phonology.queries import search_sounds
from app.schemas.phonology import Manner, Place, Voicing
from app.schemas.phonology_api import (
    FeatureOut,
    FeaturesResponse,
    ProfileFilter,
    SoundKind,
    SoundListResponse,
)
from app.schemas.sound import SOUND_ID_PATTERN, Consonant

router = APIRouter(prefix="/phonology", tags=["phonology"])

NOTICE = (
    "Provisional inventory. Check each record's provenance before treating "
    "it as established linguistic fact."
)


@router.get("/sounds", response_model=SoundListResponse)
def list_sounds(
    kind: SoundKind | None = None,
    profile: ProfileFilter | None = None,
    place: Place | None = None,
    manner: Manner | None = None,
    voicing: Voicing | None = None,
    pharyngealized: bool | None = None,
    q: Annotated[
        str | None, Query(min_length=1, max_length=32, pattern=r"^\S+$")
    ] = None,
    include_realizations: bool = False,
) -> SoundListResponse:
    sounds = search_sounds(
        kind=kind,
        profile=profile,
        place=place,
        manner=manner,
        voicing=voicing,
        pharyngealized=pharyngealized,
        q=q,
        include_realizations=include_realizations,
    )
    warnings: list[str] = []
    if kind == "vowel":
        warnings.append("The vowel inventory is not implemented yet.")
    return SoundListResponse(
        count=len(sounds),
        unverified_count=sum(
            1 for s in sounds if s.provenance.verification == "unverified"
        ),
        notice=NOTICE,
        warnings=warnings,
        sounds=sounds,
    )


@router.get("/sounds/{sound_id}", response_model=Consonant)
def get_sound(
    sound_id: Annotated[
        str, Path(max_length=64, pattern=SOUND_ID_PATTERN.pattern)
    ],
) -> Consonant:
    sound = get_consonant(sound_id)
    if sound is None:
        raise HTTPException(status_code=404, detail="Sound not found.")
    return sound


@router.get("/features", response_model=FeaturesResponse)
def list_features() -> FeaturesResponse:
    features = [
        FeatureOut(
            feature=name,
            kind="categorical",
            values=[get_definition(name, v) for v in allowed_values(name)],
        )
        for name in ("place", "manner", "voicing")
    ]
    features.append(
        FeatureOut(feature="pharyngealized", kind="boolean", values=[PHARYNGEALIZED])
    )
    return FeaturesResponse(features=features)