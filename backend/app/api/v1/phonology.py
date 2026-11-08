"""Phonology API (M3). Read-only."""

from typing import Annotated

from fastapi import APIRouter, HTTPException, Path, Query
from fastapi.exceptions import RequestValidationError

from app.phonology.comparison import compare_sounds
from app.phonology.feature_definitions import (
    PHARYNGEALIZED,
    allowed_values,
    get_definition,
)
from app.phonology.queries import get_sound_by_id, search_sounds
from app.schemas.phonology import Manner, Place, Voicing, VowelLength, VowelQuality
from app.schemas.phonology_api import (
    ComparisonResponse,
    FeatureOut,
    FeaturesResponse,
    ProfileFilter,
    SoundKind,
    SoundListResponse,
)
from app.schemas.sound import SOUND_ID_PATTERN, Sound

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
    quality: VowelQuality | None = None,
    length: VowelLength | None = None,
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
        quality=quality,
        length=length,
        q=q,
        include_realizations=include_realizations,
    )
    return SoundListResponse(
        count=len(sounds),
        unverified_count=sum(
            1 for s in sounds if s.provenance.verification == "unverified"
        ),
        notice=NOTICE,
        warnings=[],
        sounds=sounds,
    )


@router.get("/sounds/{sound_id}", response_model=Sound)
def get_sound(
    sound_id: Annotated[
        str, Path(max_length=64, pattern=SOUND_ID_PATTERN.pattern)
    ],
):
    sound = get_sound_by_id(sound_id)
    if sound is None:
        raise HTTPException(status_code=404, detail="Sound not found.")
    return sound


@router.get("/features", response_model=FeaturesResponse)
def list_features(kind: SoundKind = "consonant") -> FeaturesResponse:
    if kind == "vowel":
        names = ("quality", "length", "height", "backness")
        features = [
            FeatureOut(
                feature=name,
                kind="categorical",
                values=[get_definition(name, v) for v in allowed_values(name)],
            )
            for name in names
        ]
        return FeaturesResponse(features=features)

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


def _bad_ids(message: str) -> RequestValidationError:
    return RequestValidationError(
        [{"loc": ("query", "ids"), "msg": message, "type": "value_error"}]
    )


@router.get("/compare", response_model=ComparisonResponse)
def compare(ids: Annotated[list[str], Query(min_length=2, max_length=4)]):
    for sid in ids:
        if len(sid) > 64 or not SOUND_ID_PATTERN.match(sid):
            raise _bad_ids(f"Invalid sound id: {sid!r}.")
    if len(set(ids)) != len(ids):
        raise _bad_ids("Sound ids must not contain duplicates.")

    sounds = []
    for sid in ids:
        sound = get_sound_by_id(sid)
        if sound is None:
            raise HTTPException(status_code=404, detail=f"Sound not found: {sid}.")
        sounds.append(sound)
    return compare_sounds(sounds)