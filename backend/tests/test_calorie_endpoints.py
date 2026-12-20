"""Integration tests for the calorie goal flow against a real PostgreSQL database.

Set TEST_DB_URL to an EMPTY, disposable database, for example:

    TEST_DB_URL=postgresql+psycopg2://postgres:secret@localhost:5432/myfiubagymbro_test \
        python -m pytest tests/test_calorie_endpoints.py

The tests are skipped when TEST_DB_URL is not set. The schema is created with
the Alembic migrations and dropped again at the end.
"""

import os

import pytest
import sqlalchemy as sa

TEST_DB_URL = os.getenv("TEST_DB_URL")

pytestmark = pytest.mark.skipif(not TEST_DB_URL, reason="TEST_DB_URL no está definido")


@pytest.fixture(scope="module")
def client():
    # DB_URL must be set before src.config.env is imported.
    os.environ["DB_URL"] = TEST_DB_URL or ""

    from fastapi.testclient import TestClient
    from src.config.migrations import run_migrations
    from src.main import app
    from src.repositories.models.base_model import Base

    run_migrations()
    with TestClient(app) as test_client:
        yield test_client

    engine = sa.create_engine(TEST_DB_URL)
    Base.metadata.drop_all(engine)
    with engine.begin() as conn:
        conn.execute(sa.text("DROP TABLE IF EXISTS alembic_version"))
    engine.dispose()


@pytest.fixture(scope="module")
def user_id(client):
    response = client.post(
        "/api/auth/signup",
        json={"username": "tester", "email": "tester@example.com", "password": "clave", "name": "T", "surname": "E"},
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_recommendation_needs_health_data_first(client, user_id):
    response = client.post(
        f"/api/user-daily-calories-goal/{user_id}/recommendation",
        json={"objective": "Mantenimiento", "date": "2026-12-20"},
    )
    assert response.status_code == 400
    assert "peso y altura" in response.json()["detail"]


def test_recommendation_uses_stored_profile_and_measurement(client, user_id):
    assert client.put(
        f"/api/user-profile/{user_id}", json={"sex": "Masculino", "birth_date": "1990-06-15"}
    ).status_code == 200
    assert client.post(
        f"/api/user-health-data/{user_id}",
        json={"weight": 80, "height": 180, "date": "2026-12-19T09:00:00", "activity_level": "Moderado"},
    ).status_code == 201

    response = client.post(
        f"/api/user-daily-calories-goal/{user_id}/recommendation",
        json={"objective": "Pérdida de peso", "date": "2026-12-20"},
    )
    assert response.status_code == 201
    # Male, 36 years, 80 kg, 180 cm, moderate activity: BMR 1750 -> 2712.5 -> minus 500.
    assert response.json()["amount_of_calories"] == 2212
    assert response.json()["objective"] == "Pérdida de peso"


def test_summary_compares_goal_with_consumed_calories(client, user_id):
    for name, category, calories, when in [
        ("Tostada", "Grano", 350, "2026-12-20T08:00:00"),
        ("Pollo", "Proteína", 600, "2026-12-20T13:00:00"),
    ]:
        assert client.post(
            f"/api/user-foods/{user_id}",
            json={"food_name": name, "food_category": category, "calories": calories, "date": when},
        ).status_code == 201

    summary = client.get(
        f"/api/user-daily-calories-goal/{user_id}/summary", params={"day": "2026-12-20"}
    ).json()
    assert summary["goal"] == 2212
    assert summary["consumed"] == 950
    assert summary["remaining"] == 1262


def test_day_without_goal_reports_no_goal(client, user_id):
    summary = client.get(
        f"/api/user-daily-calories-goal/{user_id}/summary", params={"day": "2026-12-01"}
    ).json()
    assert summary["goal"] is None
    assert summary["remaining"] is None
    assert summary["consumed"] == 0


def test_last_goal_is_the_most_recent_by_date(client, user_id):
    last = client.get(f"/api/user-daily-calories-goal/{user_id}/last").json()
    assert last["date"].startswith("2026-12-20")
