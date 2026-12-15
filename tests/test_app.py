from copy import deepcopy

import pytest
from fastapi.testclient import TestClient

from src.app import app, activities


ACTIVITY_NAME = "Chess Club"
ACTIVITY_PATH = "/activities/Chess%20Club"


@pytest.fixture(autouse=True)
def restore_activities():
    original_activities = deepcopy(activities)
    yield
    activities.clear()
    activities.update(original_activities)


@pytest.fixture
def client():
    with TestClient(app) as test_client:
        yield test_client


def test_root_redirects_to_static_index(client):
    # Arrange
    path = "/"

    # Act
    response = client.get(path, follow_redirects=False)

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"


def test_get_activities_returns_activity_data(client):
    # Arrange
    path = "/activities"

    # Act
    response = client.get(path)

    # Assert
    assert response.status_code == 200
    assert response.json() == activities


def test_signup_adds_participant(client):
    # Arrange
    email = "new-student@mergington.edu"

    # Act
    response = client.post(f"{ACTIVITY_PATH}/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {"message": f"Signed up {email} for {ACTIVITY_NAME}"}
    assert email in client.get("/activities").json()[ACTIVITY_NAME]["participants"]


def test_signup_returns_not_found_for_unknown_activity(client):
    # Arrange
    path = "/activities/Unknown%20Club/signup"
    email = "new-student@mergington.edu"

    # Act
    response = client.post(
        path,
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_signup_rejects_duplicate_participant(client):
    # Arrange
    email = activities[ACTIVITY_NAME]["participants"][0]

    # Act
    response = client.post(f"{ACTIVITY_PATH}/signup", params={"email": email})

    # Assert
    assert response.status_code == 400
    assert response.json() == {"detail": "Student is already signed up"}


def test_unregister_removes_participant(client):
    # Arrange
    email = activities[ACTIVITY_NAME]["participants"][0]

    # Act
    response = client.delete(f"{ACTIVITY_PATH}/unregister", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from {ACTIVITY_NAME}"
    }
    assert email not in client.get("/activities").json()[ACTIVITY_NAME]["participants"]


def test_unregister_returns_not_found_for_unknown_activity(client):
    # Arrange
    path = "/activities/Unknown%20Club/unregister"
    email = "student@mergington.edu"

    # Act
    response = client.delete(
        path,
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}


def test_unregister_returns_not_found_for_missing_participant(client):
    # Arrange
    email = "missing-student@mergington.edu"

    # Act
    response = client.delete(
        f"{ACTIVITY_PATH}/unregister",
        params={"email": email},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Participant not found"}
