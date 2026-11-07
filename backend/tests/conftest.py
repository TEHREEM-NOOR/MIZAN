"""Pytest setup: run all tests against a separate database, never the dev one.

The environment variable must be changed BEFORE any `app` module is imported,
because app.db.session builds its engine from it at import time. Pytest loads
this file before it imports the test modules, so doing it at the top of this
file is early enough.
"""
import os
import re
from pathlib import Path

import pytest
from alembic import command
from alembic.config import Config
from sqlalchemy import create_engine, text
from sqlalchemy.engine import make_url

_ORIGINAL_URL = os.environ.get("MIZAN_DATABASE_URL")
if not _ORIGINAL_URL:
    raise RuntimeError(
        "MIZAN_DATABASE_URL is not set. Run the tests inside the backend "
        "container: docker compose exec mizan-backend pytest"
    )

_dev_url = make_url(_ORIGINAL_URL)
_dev_name = _dev_url.database or "mizan"
TEST_DB_NAME = _dev_name if _dev_name.endswith("_test") else f"{_dev_name}_test"
_test_url = _dev_url.set(database=TEST_DB_NAME)

os.environ["MIZAN_DATABASE_URL"] = _test_url.render_as_string(hide_password=False)


def _ensure_database_exists() -> None:
    if not re.fullmatch(r"[A-Za-z0-9_]+", TEST_DB_NAME):
        raise RuntimeError(f"Unsafe test database name: {TEST_DB_NAME!r}")
    # Connect to the original (dev) database only to create the test one.
    admin_engine = create_engine(_dev_url, isolation_level="AUTOCOMMIT")
    try:
        with admin_engine.connect() as connection:
            exists = connection.execute(
                text("SELECT 1 FROM pg_database WHERE datname = :name"),
                {"name": TEST_DB_NAME},
            ).scalar()
            if not exists:
                connection.execute(text(f'CREATE DATABASE "{TEST_DB_NAME}"'))
    finally:
        admin_engine.dispose()


@pytest.fixture(scope="session", autouse=True)
def _prepare_test_database():
    _ensure_database_exists()
    backend_dir = Path(__file__).resolve().parents[1]
    config = Config(str(backend_dir / "alembic.ini"))
    config.set_main_option("script_location", str(backend_dir / "migrations"))
    command.upgrade(config, "head")
    yield