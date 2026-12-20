"""Integration tests for weight-based objectives (target weight in kg)."""

import pytest

from .conftest import requires_db

pytestmark = requires_db


@pytest.fixture(scope="module")
def objective_user_id(client):
    response = client.post(
        "/api/auth/signup",
        json={"username": "objuser", "email": "obj@example.com", "password": "clave", "name": "O", "surname": "J"},
    )
    assert response.status_code == 201
    return response.json()["id"]


def _measure(client, user_id, weight, day):
    response = client.post(
        f"/api/user-health-data/{user_id}", json={"weight": weight, "height": 175, "date": day}
    )
    assert response.status_code == 201


def test_objective_needs_a_weight_measurement_first(client, objective_user_id):
    response = client.post(
        f"/api/user-objectives/{objective_user_id}",
        json={"activity": "Perder peso", "target_weight": 75, "end_date": "2027-06-30"},
    )
    assert response.status_code == 400
    assert "peso" in response.json()["detail"]


def test_target_must_match_the_activity(client, objective_user_id):
    _measure(client, objective_user_id, 80, "2026-12-01")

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


def test_unknown_activity_is_rejected(client, objective_user_id):
    response = client.post(
        f"/api/user-objectives/{objective_user_id}",
        json={"activity": "Correr", "target_weight": 75, "end_date": "2027-06-30"},
    )
    assert response.status_code == 422


def test_objective_tracks_progress_from_latest_measurement(client, objective_user_id):
    response = client.post(
        f"/api/user-objectives/{objective_user_id}",
        json={"activity": "Perder peso", "target_weight": 75, "end_date": "2027-06-30"},
    )
    assert response.status_code == 201

    [objective] = client.get(f"/api/user-objectives/{objective_user_id}").json()
    assert objective["start_weight"] == 80
    assert objective["target_weight"] == 75
    assert objective["unit_of_measurement"] == "kg"
    assert objective["progress_percentage"] == 0
    assert objective["end_date"].startswith("2027-06-30")

    _measure(client, objective_user_id, 77.5, "2026-12-10")
    [objective] = client.get(f"/api/user-objectives/{objective_user_id}").json()
    assert objective["current_weight"] == 77.5
    assert objective["progress_percentage"] == pytest.approx(50)


def test_reaching_the_target_moves_objective_to_history(client, objective_user_id):
    _measure(client, objective_user_id, 74.5, "2026-12-15")

    assert client.get(f"/api/user-objectives/{objective_user_id}").json() == []
    history = client.get(f"/api/user-objectives/{objective_user_id}/history").json()
    assert history[0]["status"] == "completed"
    assert history[0]["objective"] == 75
