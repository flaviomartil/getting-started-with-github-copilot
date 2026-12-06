import copy

import pytest
from fastapi.testclient import TestClient

from src.app import app, activities

client = TestClient(app)


@pytest.fixture(autouse=True)
def reset_activities():
    original = copy.deepcopy(activities)
    yield
    activities.clear()
    activities.update(original)


def test_get_activities():
    # Arrange / Act
    response = client.get("/activities")
    # Assert
    assert response.status_code == 200
    assert "Chess Club" in response.json()


def test_signup_success():
    response = client.post("/activities/Chess Club/signup", params={"email": "new@mergington.edu"})
    assert response.status_code == 200
    assert "new@mergington.edu" in activities["Chess Club"]["participants"]


def test_signup_duplicate_rejected():
    client.post("/activities/Chess Club/signup", params={"email": "dup@mergington.edu"})
    response = client.post("/activities/Chess Club/signup", params={"email": "dup@mergington.edu"})
    assert response.status_code == 400


def test_signup_unknown_activity():
    response = client.post("/activities/Nope/signup", params={"email": "a@mergington.edu"})
    assert response.status_code == 404


def test_unregister_success():
    client.post("/activities/Chess Club/signup", params={"email": "bye@mergington.edu"})
    response = client.delete("/activities/Chess Club/unregister", params={"email": "bye@mergington.edu"})
    assert response.status_code == 200
    assert "bye@mergington.edu" not in activities["Chess Club"]["participants"]


def test_unregister_not_signed_up():
    response = client.delete("/activities/Chess Club/unregister", params={"email": "ghost@mergington.edu"})
    assert response.status_code == 400
