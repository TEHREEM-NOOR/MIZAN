from fastapi.testclient import TestClient
from sqlalchemy import inspect

from app.api.v1 import health
from app.db import session
from app.db.base import Base
from app.db import models  # noqa: F401
from app.main import app

client = TestClient(app, raise_server_exceptions=False)


def test_foundational_tables_are_declared():
    assert set(Base.metadata.tables) == {
        "linguistic_profiles",
        "models",
        "engine_capabilities",
    }


def test_database_is_reachable():
    assert session.check_database() is True


def test_migration_created_the_tables():
    names = set(inspect(session.engine).get_table_names())
    assert {"linguistic_profiles", "models", "engine_capabilities"} <= names
    assert "alembic_version" in names


def test_health_reports_database_ok():
    body = client.get("/api/v1/health").json()
    assert body["status"] == "healthy"
    assert body["database"] == "ok"


def test_health_degrades_when_database_is_down(monkeypatch):
    monkeypatch.setattr(health, "check_database", lambda: False)
    response = client.get("/api/v1/health")
    assert response.status_code == 200
    body = response.json()
    assert body["status"] == "degraded"
    assert body["database"] == "unavailable"


def test_registries_still_work_when_database_is_down(monkeypatch):
    monkeypatch.setattr(health, "check_database", lambda: False)
    assert client.get("/api/v1/models").status_code == 200
    assert client.get("/api/v1/profiles").status_code == 200