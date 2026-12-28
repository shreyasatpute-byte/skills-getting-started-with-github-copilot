import pytest
from fastapi.testclient import TestClient

from src import app as app_module


@pytest.fixture
def activities(monkeypatch):
    test_activities = {
        "Chess Club": {
            "description": "Learn strategies and compete in chess tournaments",
            "schedule": "Fridays, 3:30 PM - 5:00 PM",
            "max_participants": 12,
            "participants": ["student@mergington.edu", "other@mergington.edu"],
        }
    }
    monkeypatch.setattr(
        app_module,
        "activities",
        test_activities,
    )
    return test_activities


@pytest.fixture
def client():
    return TestClient(app_module.app, follow_redirects=False)


def test_signup_adds_student_to_activity(client, activities):
    # Arrange
    email = "newstudent@mergington.edu"

    # Act
    response = client.post("/activities/Chess Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Signed up {email} for Chess Club"
    }
    assert activities["Chess Club"]["participants"] == [
        "student@mergington.edu",
        "other@mergington.edu",
        email,
    ]


def test_signup_rejects_duplicate_student(client, activities):
    # Arrange
    original_participants = activities["Chess Club"]["participants"].copy()
    email = "student@mergington.edu"

    # Act
    response = client.post("/activities/Chess Club/signup", params={"email": email})

    # Assert
    assert response.status_code == 400
    assert response.json() == {
        "detail": "Student is already signed up for this activity"
    }
    assert activities["Chess Club"]["participants"] == original_participants


def test_signup_rejects_unknown_activity(client, activities):
    # Arrange
    original_activities = activities.copy()

    # Act
    response = client.post(
        "/activities/Unknown Club/signup",
        params={"email": "student@mergington.edu"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
    assert activities == original_activities


def test_unregister_removes_student_from_activity(client, activities):
    # Arrange
    email = "student@mergington.edu"

    # Act
    response = client.delete(
        "/activities/Chess Club/signup", params={"email": email}
    )

    # Assert
    assert response.status_code == 200
    assert response.json() == {
        "message": f"Unregistered {email} from Chess Club"
    }
    assert activities["Chess Club"]["participants"] == ["other@mergington.edu"]


def test_unregister_rejects_unknown_activity(client, activities):
    # Arrange
    original_activities = activities.copy()

    # Act
    response = client.delete(
        "/activities/Unknown Club/signup",
        params={"email": "student@mergington.edu"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {"detail": "Activity not found"}
    assert activities == original_activities


def test_unregister_rejects_missing_student(client, activities):
    # Arrange
    original_participants = activities["Chess Club"]["participants"].copy()

    # Act
    response = client.delete(
        "/activities/Chess Club/signup",
        params={"email": "absent@mergington.edu"},
    )

    # Assert
    assert response.status_code == 404
    assert response.json() == {
        "detail": "Student is not signed up for this activity"
    }
    assert activities["Chess Club"]["participants"] == original_participants


def test_get_activities_returns_current_activities(client, activities):
    # Arrange
    expected_activities = {
        name: {**activity, "participants": activity["participants"].copy()}
        for name, activity in activities.items()
    }

    # Act
    response = client.get("/activities")

    # Assert
    assert response.status_code == 200
    assert response.json() == expected_activities
    assert activities == expected_activities


def test_root_redirects_to_static_index(client, activities):
    # Arrange
    original_activities = activities.copy()

    # Act
    response = client.get("/")

    # Assert
    assert response.status_code == 307
    assert response.headers["location"] == "/static/index.html"
    assert response.content == b""
    assert activities == original_activities
