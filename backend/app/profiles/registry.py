from app.profiles.msa import MSA_PROFILE
from app.profiles.quranic import QURANIC_PROFILE
from app.schemas.profile import ProfileDefinition

_PROFILES: dict[str, ProfileDefinition] = {
    p.id: p for p in (MSA_PROFILE, QURANIC_PROFILE)
}


def list_profiles() -> list[ProfileDefinition]:
    return list(_PROFILES.values())


def get_profile(profile_id: str) -> ProfileDefinition | None:
    return _PROFILES.get(profile_id)