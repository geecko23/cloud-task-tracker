
import pytest
from app import app


@pytest.fixture
def client():
    app.config["TESTING"] = True

    with app.test_client() as client:
        yield client


def test_health_endpoint(client):
    response = client.get("/health")

    assert response.status_code == 200
    assert response.get_json() == {"status": "ok"}


def test_create_task_without_json_content_type(client):
    response = client.post("/tasks", data="title=Test")

    assert response.status_code == 400


def test_create_task_with_invalid_json(client):
    response = client.post(
        "/tasks",
        data="{invalid json}",
        content_type="application/json"
    )

    assert response.status_code == 400


def test_create_task_with_non_object_json(client):
    response = client.post(
        "/tasks",
        json=["not", "an", "object"]
    )

    assert response.status_code == 400


def test_create_task_without_title(client):
    response = client.post("/tasks", json={})

    assert response.status_code == 400


def test_create_task_with_empty_title(client):
    response = client.post("/tasks", json={"title": "   "})

    assert response.status_code == 400


def test_create_task_with_non_string_title(client):
    response = client.post("/tasks", json={"title": 123})

    assert response.status_code == 400


def test_create_task_with_non_string_description(client):
    response = client.post(
        "/tasks",
        json={"title": "Test task", "description": 123}
    )

    assert response.status_code == 400
