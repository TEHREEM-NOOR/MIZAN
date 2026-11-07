from fastapi import APIRouter
from pydantic import BaseModel

from app.core.config import settings
from app.db.session import check_database

router = APIRouter(tags=["health"])


class HealthResponse(BaseModel):
    status: str
    application: str
    version: str
    database: str


@router.get("/health", response_model=HealthResponse)
def get_health() -> HealthResponse:
    database_ok = check_database()
    return HealthResponse(
        status="healthy" if database_ok else "degraded",
        application=settings.app_name,
        version=settings.app_version,
        database="ok" if database_ok else "unavailable",
    )