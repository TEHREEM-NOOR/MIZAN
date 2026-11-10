
from fastapi import APIRouter

from app.api.v1 import (
    allophones,
    contrasts,
    engines,
    health,
    knowledge,
    lexicon,
    models,
    phonology,
    profiles,
    root_pattern,
    syllable,
    text_processing,
)

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(profiles.router)
api_router.include_router(models.router)
api_router.include_router(engines.router)
api_router.include_router(text_processing.router)
api_router.include_router(phonology.router)
api_router.include_router(allophones.router)
api_router.include_router(contrasts.router)
api_router.include_router(knowledge.router)
api_router.include_router(syllable.router)
api_router.include_router(root_pattern.router)
api_router.include_router(lexicon.router)
