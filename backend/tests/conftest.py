"""Shared fixtures for the integration tests.

The integration tests need a real PostgreSQL database. Set TEST_DB_URL to an
EMPTY, disposable database, for example:

    TEST_DB_URL=postgresql+psycopg2://postgres:secret@localhost:5432/myfiubagymbro_test \
        python -m pytest

Without TEST_DB_URL those tests are skipped. The schema is created with the Alembic
migrations and dropped again when the module finishes.
"""

import os

import pytest
import sqlalchemy as sa

TEST_DB_URL = os.getenv("TEST_DB_URL")

requires_db = pytest.mark.skipif(not TEST_DB_URL, reason="TEST_DB_URL no está definido")


@pytest.fixture(scope="module")
def client():
    # DB_URL must be set before src.config.env is imported.
    os.environ["DB_URL"] = TEST_DB_URL or ""

    from fastapi.testclient import TestClient
    from src.config.migrations import run_migrations
    from src.main import app
    from src.repositories.models.base_model import Base

    if not TEST_DB_URL:
        pytest.skip("TEST_DB_URL no está definido")

    run_migrations()
    with TestClient(app) as test_client:
        yield test_client

    engine = sa.create_engine(TEST_DB_URL)
    Base.metadata.drop_all(engine)
    with engine.begin() as conn:
        conn.execute(sa.text("DROP TABLE IF EXISTS alembic_version"))
    engine.dispose()


@pytest.fixture(scope="module")
def new_user_id(client):
    response = client.post(
        "/api/auth/signup",
        json={"username": "tester", "email": "tester@example.com", "password": "clave", "name": "T", "surname": "E"},
    )
    assert response.status_code == 201
    return response.json()["id"]
