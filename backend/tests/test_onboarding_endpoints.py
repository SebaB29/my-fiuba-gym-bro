"""Integration tests for the onboarding that every new user completes before using the app."""

import pytest

from .conftest import requires_db

pytestmark = requires_db

GOOD = {
    "sex": "Femenino",
    "birth_date": "1995-03-10",
    "weight": 62.5,
    "height": 165,
    "activity_level": "Moderado",
    "measured_on": "2026-12-20",
}


@pytest.fixture(scope="module")
def onboarding_user_id(client):
    response = client.post(
        "/api/auth/signup",
        json={"username": "onb", "email": "onb@example.com", "password": "clave", "name": "O", "surname": "B"},
    )
    assert response.status_code == 201
    return response.json()["id"]


def test_new_user_must_complete_everything(client, onboarding_user_id):
    status = client.get(f"/api/user-profile/{onboarding_user_id}/onboarding-status").json()
    assert status == {"complete": False, "missing": ["sex", "birth_date", "activity_level", "measurement"]}


@pytest.mark.parametrize(
    "overrides, expected_status",
    [
        ({"sex": "Otro"}, 422),
        ({"activity_level": "Volador"}, 422),
        ({"weight": 1000}, 422),
        ({"birth_date": "2099-01-01"}, 400),
        ({"birth_date": "2020-01-01"}, 400),
    ],
)
def test_invalid_onboarding_is_rejected_and_stores_nothing(client, onboarding_user_id, overrides, expected_status):
    response = client.post(f"/api/user-profile/{onboarding_user_id}/onboarding", json={**GOOD, **overrides})
    assert response.status_code == expected_status
    status = client.get(f"/api/user-profile/{onboarding_user_id}/onboarding-status").json()
    assert status["complete"] is False


def test_valid_onboarding_completes_profile_and_first_measurement(client, onboarding_user_id):
    response = client.post(f"/api/user-profile/{onboarding_user_id}/onboarding", json=GOOD)
    assert response.status_code == 201
    assert response.json() == {"complete": True, "missing": []}

    profile = client.get(f"/api/user-profile/{onboarding_user_id}").json()
    assert profile["sex"] == "Femenino"
    assert profile["birth_date"] == "1995-03-10"

    assert profile["activity_level"] == "Moderado"

    last = client.get(f"/api/user-health-data/{onboarding_user_id}/last").json()
    assert last["weight"] == 62.5
    assert "activity_level" not in last


def test_completed_onboarding_unlocks_calorie_recommendation(client, onboarding_user_id):
    response = client.post(
        f"/api/user-daily-calories-goal/{onboarding_user_id}/recommendation",
        json={"objective": "Mantenimiento", "date": "2026-12-20"},
    )
    assert response.status_code == 201


def test_latest_measurement_wins_even_when_recorded_on_the_same_day(client, onboarding_user_id):
    # Regression: two measurements with the same date used to tie, so "last" kept
    # returning the first one. The most recent insert must win.
    same_day = {"weight": 60.0, "height": 165, "date": "2026-12-20T00:00:00"}
    assert client.post(f"/api/user-health-data/{onboarding_user_id}", json=same_day).status_code == 201
    assert client.post(
        f"/api/user-health-data/{onboarding_user_id}", json={**same_day, "weight": 59.2}
    ).status_code == 201

    last = client.get(f"/api/user-health-data/{onboarding_user_id}/last").json()
    assert last["weight"] == 59.2
