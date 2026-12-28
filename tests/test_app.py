import pytest
from fastapi.testclient import TestClient

from src import app as app_module


@pytest.fixture
def client(monkeypatch):
    monkeypatch.setattr(
        app_module,
        "activities",
        {
            "Chess Club": {
                "participants": [
                    "student@mergington.edu",
                    "student@mergington.edu",
                    "other@mergington.edu",
                ]
            }
        },
    )
    return TestClient(app_module.app)


def test_unregister_removes_student_from_activity(client):
    response = client.delete(
        "/activities/Chess%20Club/signup?email=student%40mergington.edu"
    )

    assert response.status_code == 200
    assert response.json() == {
        "message": "Unregistered student@mergington.edu from Chess Club"
    }
    assert client.get("/activities").json()["Chess Club"]["participants"] == [
        "other@mergington.edu"
    ]


@pytest.mark.parametrize(
    ("activity_name", "email", "detail"),
    [
        ("Unknown Club", "student@mergington.edu", "Activity not found"),
        (
            "Chess Club",
            "absent@mergington.edu",
            "Student is not signed up for this activity",
        ),
    ],
)
def test_unregister_reports_missing_activity_or_student(
    client, activity_name, email, detail
):
    response = client.delete(
        f"/activities/{activity_name.replace(' ', '%20')}/signup?email={email.replace('@', '%40')}"
    )

    assert response.status_code == 404
    assert response.json()["detail"] == detail
