"""Integration tests for the calorie goal flow against a real PostgreSQL database.

See conftest.py for how to set TEST_DB_URL.
"""

import pytest

from .conftest import requires_db

pytestmark = requires_db



def test_recommendation_needs_health_data_first(client, new_user_id):
    response = client.post(
        f"/api/user-daily-calories-goal/{new_user_id}/recommendation",
        json={"objective": "Mantenimiento", "date": "2026-12-20"},
    )
    assert response.status_code == 400
    assert "peso y altura" in response.json()["detail"]


def test_recommendation_uses_stored_profile_and_measurement(client, new_user_id):
    assert client.put(
        f"/api/user-profile/{new_user_id}",
        json={"sex": "Masculino", "birth_date": "1990-06-15", "activity_level": "Moderado"},
    ).status_code == 200
    assert client.post(
        f"/api/user-health-data/{new_user_id}",
        json={"weight": 80, "height": 180, "date": "2026-12-19T09:00:00"},
    ).status_code == 201

    response = client.post(
        f"/api/user-daily-calories-goal/{new_user_id}/recommendation",
        json={"objective": "Pérdida de peso", "date": "2026-12-20"},
    )
    assert response.status_code == 201
    # Male, 36 years, 80 kg, 180 cm, moderate activity: BMR 1750 -> 2712.5 -> minus 500.
    assert response.json()["amount_of_calories"] == 2212
    assert response.json()["objective"] == "Pérdida de peso"


def test_summary_compares_goal_with_consumed_calories(client, new_user_id):
    for name, category, calories, when in [
        ("Tostada", "Grano", 350, "2026-12-20T08:00:00"),
        ("Pollo", "Proteína", 600, "2026-12-20T13:00:00"),
    ]:
        assert client.post(
            f"/api/user-foods/{new_user_id}",
            json={"food_name": name, "food_category": category, "calories": calories, "date": when},
        ).status_code == 201

    summary = client.get(
        f"/api/user-daily-calories-goal/{new_user_id}/summary", params={"day": "2026-12-20"}
    ).json()
    assert summary["goal"] == 2212
    assert summary["consumed"] == 950
    assert summary["remaining"] == 1262


def test_day_without_goal_reports_no_goal(client, new_user_id):
    summary = client.get(
        f"/api/user-daily-calories-goal/{new_user_id}/summary", params={"day": "2026-12-01"}
    ).json()
    assert summary["goal"] is None
    assert summary["remaining"] is None
    assert summary["consumed"] == 0


def test_last_goal_is_the_most_recent_by_date(client, new_user_id):
    last = client.get(f"/api/user-daily-calories-goal/{new_user_id}/last").json()
    assert last["date"].startswith("2026-12-20")
