from fastapi import APIRouter

from app.api.v1 import health, profiles

api_router = APIRouter()
api_router.include_router(health.router)
api_router.include_router(profiles.router)