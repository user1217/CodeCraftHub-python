import pytest

from app import create_app


@pytest.fixture
def client(tmp_path):
    data_file = tmp_path / "courses.json"
    data_file.write_text("[]", encoding="utf-8")

    app = create_app(str(data_file))
    app.config["TESTING"] = True

    with app.test_client() as test_client:
        yield test_client


def test_list_courses_returns_empty_list(client):
    response = client.get("/courses")

    assert response.status_code == 200
    assert response.get_json() == []


def test_create_and_retrieve_course(client):
    payload = {
        "course_name": "Flask Basics",
        "description": "Learn the fundamentals of Flask routes and templates.",
        "target_completion_date": "2026-08-15",
        "status": "Not Started",
    }

    response = client.post("/courses", json=payload)

    assert response.status_code == 201
    created_course = response.get_json()
    assert created_course["course_name"] == payload["course_name"]
    assert created_course["status"] == payload["status"]

    get_response = client.get(f"/courses/{created_course['id']}")
    assert get_response.status_code == 200
    assert get_response.get_json()["course_name"] == payload["course_name"]


def test_update_and_delete_course(client):
    create_response = client.post(
        "/courses",
        json={
            "course_name": "REST APIs",
            "description": "Explore building REST endpoints.",
            "target_completion_date": "2026-09-01",
            "status": "In Progress",
        },
    )

    course_id = create_response.get_json()["id"]

    update_response = client.put(
        f"/courses/{course_id}",
        json={"status": "Completed"},
    )
    assert update_response.status_code == 200
    assert update_response.get_json()["status"] == "Completed"

    delete_response = client.delete(f"/courses/{course_id}")
    assert delete_response.status_code == 200
    assert delete_response.get_json()["message"] == "Course deleted successfully"
