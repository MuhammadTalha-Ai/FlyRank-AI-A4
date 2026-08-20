import os
import pytest
from fastapi.testclient import TestClient
import database
from main import app

client = TestClient(app)

def reset_db():
    """Helper to drop table and re-initialize with seed data."""
    try:
        conn = database.get_db_connection()
        with conn:
            with conn.cursor() as cur:
                cur.execute("DROP TABLE IF EXISTS tasks;")
        conn.close()
    except Exception:
        pass
    database.init_db()

@pytest.fixture(autouse=True)
def setup_fresh_db():
    """Ensure a clean database with initial seed data for each test session."""
    reset_db()
    yield

def test_get_tasks_returns_seeds():
    response = client.get("/tasks")
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 3
    assert data[0]["title"] == "Learn FastAPI"
    assert data[0]["done"] is False
    assert data[2]["done"] is True

def test_get_task_by_id_success():
    response = client.get("/tasks/1")
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Learn FastAPI"

def test_get_task_by_id_not_found():
    response = client.get("/tasks/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

def test_post_task_valid():
    response = client.post("/tasks", json={"title": "Learn PostgreSQL"})
    assert response.status_code == 201
    data = response.json()
    assert data["title"] == "Learn PostgreSQL"
    assert data["done"] is False

    # Verify task is in DB
    all_tasks = client.get("/tasks").json()
    assert len(all_tasks) == 4

def test_post_task_invalid_empty_title():
    response = client.post("/tasks", json={"title": "   "})
    assert response.status_code == 400
    assert response.json()["detail"] == "Title cannot be empty"

def test_put_task_success():
    response = client.put("/tasks/1", json={"title": "Learn FastAPI & PostgreSQL", "done": True})
    assert response.status_code == 200
    data = response.json()
    assert data["id"] == 1
    assert data["title"] == "Learn FastAPI & PostgreSQL"
    assert data["done"] is True

    # Verify update in GET
    get_res = client.get("/tasks/1").json()
    assert get_res["title"] == "Learn FastAPI & PostgreSQL"
    assert get_res["done"] is True

def test_put_task_not_found():
    response = client.put("/tasks/999", json={"title": "Non-existent", "done": True})
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

def test_put_task_invalid_empty_title():
    response = client.put("/tasks/1", json={"title": "", "done": True})
    assert response.status_code == 400
    assert response.json()["detail"] == "Title cannot be empty"

def test_delete_task_success():
    response = client.delete("/tasks/1")
    assert response.status_code == 204
    assert response.content == b""

    # Verify deleted
    get_res = client.get("/tasks/1")
    assert get_res.status_code == 404

def test_delete_task_not_found():
    response = client.delete("/tasks/999")
    assert response.status_code == 404
    assert response.json()["detail"] == "Task not found"

def test_persistence_across_restart():
    # 1. Create new task
    client.post("/tasks", json={"title": "Persistent Task 1"})
    client.post("/tasks", json={"title": "Persistent Task 2"})
    
    tasks_before = client.get("/tasks").json()
    assert len(tasks_before) == 5

    # 2. Simulate server restart by calling init_db (should NOT re-seed)
    database.init_db()

    # 3. GET /tasks and verify data is retained
    tasks_after = client.get("/tasks").json()
    assert len(tasks_after) == 5
    titles = [t["title"] for t in tasks_after]
    assert "Persistent Task 1" in titles
    assert "Persistent Task 2" in titles

def test_seed_idempotency():
    reset_db()
    
    # First init -> 3 tasks
    database.init_db()
    all_tasks_1 = database.get_all_tasks()
    assert len(all_tasks_1) == 3

    # Second init -> still 3 tasks
    database.init_db()
    all_tasks_2 = database.get_all_tasks()
    assert len(all_tasks_2) == 3

def test_search_and_filter():
    # Test search query
    res = client.get("/tasks?search=FastAPI")
    assert res.status_code == 200
    assert len(res.json()) == 1
    assert res.json()[0]["title"] == "Learn FastAPI"

    # Test done filter
    res_done = client.get("/tasks?done=true")
    assert res_done.status_code == 200
    assert len(res_done.json()) == 1
    assert res_done.json()[0]["title"] == "Push to GitHub"

def test_stats_endpoint():
    res = client.get("/stats")
    assert res.status_code == 200
    data = res.json()
    assert data["total"] == 3
    assert data["completed"] == 1
    assert data["pending"] == 2
