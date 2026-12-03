import pytest

import app as backend


@pytest.fixture()
def client(monkeypatch):
    monkeypatch.setenv("DATABASE_URL", "sqlite:///:memory:")
    backend.app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///:memory:"
    with backend.app.app_context():
        backend.db.drop_all()
        backend.db.create_all()
    with backend.app.test_client() as client:
        yield client


def test_health(client):
    res = client.get("/api/health")
    assert res.status_code == 200
    assert res.get_json()["status"] == "ok"


def test_create_and_list_tasks(client):
    res = client.post("/api/tasks", json={"title": "Finish MIS2001 assignment"})
    assert res.status_code == 201
    res = client.get("/api/tasks")
    tasks = res.get_json()
    assert len(tasks) == 1
    assert tasks[0]["title"] == "Finish MIS2001 assignment"
    assert tasks[0]["done"] is False


def test_reject_empty_title(client):
    res = client.post("/api/tasks", json={"title": "  "})
    assert res.status_code == 400


def test_update_and_delete(client):
    task_id = client.post("/api/tasks", json={"title": "temp"}).get_json()["id"]
    res = client.put(f"/api/tasks/{task_id}", json={"done": True})
    assert res.get_json()["done"] is True
    res = client.delete(f"/api/tasks/{task_id}")
    assert res.status_code == 200
    assert client.get("/api/tasks").get_json() == []
