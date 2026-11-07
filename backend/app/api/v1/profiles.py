from fastapi import APIRouter, HTTPException

from app.profiles.registry import get_profile, list_profiles
from app.schemas.profile import ProfileDefinition

router = APIRouter(prefix="/profiles", tags=["profiles"])


@router.get("", response_model=list[ProfileDefinition])
def get_profiles() -> list[ProfileDefinition]:
    return list_profiles()


@router.get("/{profile_id}", response_model=ProfileDefinition)
def get_profile_by_id(profile_id: str) -> ProfileDefinition:
    profile = get_profile(profile_id)
    if profile is None:
        raise HTTPException(status_code=404, detail=f"Unknown profile '{profile_id}'.")
    return profile