"""Integration tests: weight objectives progress from the calorie balance and recalculate on every log change."""

from datetime import date

import pytest

from .conftest import requires_db

pytestmark = requires_db

TODAY = date.today().isoformat()
NOW = f"{TODAY}T12:00:00"


@pytest.fixture(scope="module")
def plain_user_id(client):
    response = client.post(
        "/api/auth/signup",
        json={"username": "objnoweight", "email": "objnw@example.com", "password": "clave", "name": "N", "surname": "W"},
    )
    assert response.status_code == 201
    return response.json()["id"]


@pytest.fixture(scope="module")
def objective_user_id(client):
    response = client.post(
        "/api/auth/signup",
        json={"username": "objuser", "email": "obj@example.com", "password": "clave", "name": "O", "surname": "J"},
    )
    assert response.status_code == 201
    user_id = response.json()["id"]
    onboarding = client.post(
        f"/api/user-profile/{user_id}/onboarding",
        json={
            "sex": "Femenino",
            "birth_date": "1995-03-10",
            "weight": 80,
            "height": 175,
            "activity_level": "Moderado",
            "measured_on": TODAY,
        },
    )
    assert onboarding.status_code == 201
    return user_id


def test_objective_needs_a_weight_measurement_first(client, plain_user_id):
    response = client.post(
        f"/api/user-objectives/{plain_user_id}",
        json={"activity": "Perder peso", "target_weight": 75, "end_date": "2027-06-30"},
    )
    assert response.status_code == 400
    assert "peso" in response.json()["detail"]


def test_target_must_match_the_activity(client, objective_user_id):
    wrong_loss = client.post(
        f"/api/user-objectives/{objective_user_id}",
        json={"activity": "Perder peso", "target_weight": 85, "end_date": "2027-06-30"},
    )
    wrong_gain = client.post(
        f"/api/user-objectives/{objective_user_id}",
        json={"activity": "Ganar peso", "target_weight": 75, "end_date": "2027-06-30"},
    )
    assert wrong_loss.status_code == 400
    assert wrong_gain.status_code == 400


def test_new_objective_starts_at_zero_kg(client, objective_user_id):
    response = client.post(
        f"/api/user-objectives/{objective_user_id}",
        json={"activity": "Perder peso", "target_weight": 75, "end_date": "2027-06-30"},
    )
    assert response.status_code == 201

    [objective] = client.get(f"/api/user-objectives/{objective_user_id}").json()
    assert objective["start_weight"] == 80
    assert objective["target_weight"] == 75
    assert objective["goal_kg"] == 5
    assert objective["progress_kg"] == 0
    assert objective["progress_percentage"] == 0
    assert objective["baseline_available"] is True
    assert objective["end_date"].startswith("2027-06-30")


def test_logged_exercise_moves_progress_and_deleting_it_resets_it(client, objective_user_id):
    client.post(
        f"/api/user-exercises/{objective_user_id}",
        json={"exercise_name": "Correr", "exercise_category": "Cardio", "duration": 30, "calories": 1000, "date": NOW},
    )
    [objective] = client.get(f"/api/user-objectives/{objective_user_id}").json()
    assert objective["progress_kg"] > 0
    assert objective["progress_calories"] > 1000

    [exercise] = client.get(f"/api/user-exercises/{objective_user_id}").json()
    deleted = client.delete(f"/api/user-exercises/{objective_user_id}/exercises/{exercise['id']}")
    assert deleted.status_code == 204

    [objective] = client.get(f"/api/user-objectives/{objective_user_id}").json()
    assert objective["progress_kg"] == 0


def test_food_intake_counts_against_a_loss_objective(client, objective_user_id):
    # Eating well above maintenance makes a loss objective go backwards, not forwards.
    client.post(
        f"/api/user-foods/{objective_user_id}",
        json={"food_name": "Pizza", "food_category": "Grano", "calories": 6000, "date": NOW},
    )
    [objective] = client.get(f"/api/user-objectives/{objective_user_id}").json()
    assert objective["progress_kg"] == 0


def test_reaching_the_goal_moves_objective_to_history(client, objective_user_id):
    client.post(
        f"/api/user-exercises/{objective_user_id}",
        json={"exercise_name": "Maratón", "exercise_category": "Cardio", "duration": 600, "calories": 50000, "date": NOW},
    )

    assert client.get(f"/api/user-objectives/{objective_user_id}").json() == []
    history = client.get(f"/api/user-objectives/{objective_user_id}/history").json()
    assert history[0]["status"] == "completed"
    assert history[0]["objective"] == 75
