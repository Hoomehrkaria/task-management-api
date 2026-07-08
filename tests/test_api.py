import os
import sys

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

from app.main import app
from app.database import Base, get_db

# Use a separate in-memory SQLite DB for tests
SQLALCHEMY_DATABASE_URL = "sqlite:///:memory:"
engine = create_engine(SQLALCHEMY_DATABASE_URL, connect_args={"check_same_thread": False})
TestingSessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def override_get_db():
    db = TestingSessionLocal()
    try:
        yield db
    finally:
        db.close()


app.dependency_overrides[get_db] = override_get_db


@pytest.fixture(autouse=True)
def setup_db():
    Base.metadata.create_all(bind=engine)
    yield
    Base.metadata.drop_all(bind=engine)


client = TestClient(app)


def get_auth_token(username="alice", password="secret123"):
    client.post("/auth/register", json={"username": username, "password": password})
    resp = client.post("/auth/login", json={"username": username, "password": password})
    return resp.json()["access_token"]


def test_root():
    resp = client.get("/")
    assert resp.status_code == 200
    assert resp.json()["status"] == "ok"


def test_register_and_login():
    resp = client.post("/auth/register", json={"username": "bob", "password": "pw12345"})
    assert resp.status_code == 200
    assert resp.json()["username"] == "bob"

    resp = client.post("/auth/login", json={"username": "bob", "password": "pw12345"})
    assert resp.status_code == 200
    assert "access_token" in resp.json()


def test_login_wrong_password():
    client.post("/auth/register", json={"username": "carol", "password": "rightpw"})
    resp = client.post("/auth/login", json={"username": "carol", "password": "wrongpw"})
    assert resp.status_code == 401


def test_create_and_list_tasks():
    token = get_auth_token()
    headers = {"Authorization": f"Bearer {token}"}

    resp = client.post(
        "/tasks", json={"title": "Write tests", "description": "Cover all endpoints"}, headers=headers
    )
    assert resp.status_code == 200
    task_id = resp.json()["id"]

    resp = client.get("/tasks", headers=headers)
    assert resp.status_code == 200
    assert len(resp.json()) == 1
    assert resp.json()[0]["id"] == task_id


def test_update_and_delete_task():
    token = get_auth_token()
    headers = {"Authorization": f"Bearer {token}"}

    resp = client.post("/tasks", json={"title": "Old title"}, headers=headers)
    task_id = resp.json()["id"]

    resp = client.put(
        "/tasks/{}".format(task_id), json={"title": "New title", "completed": True}, headers=headers
    )
    assert resp.status_code == 200
    assert resp.json()["title"] == "New title"
    assert resp.json()["completed"] is True

    resp = client.delete("/tasks/{}".format(task_id), headers=headers)
    assert resp.status_code == 204

    resp = client.get("/tasks/{}".format(task_id), headers=headers)
    assert resp.status_code == 404


def test_tasks_require_auth():
    resp = client.get("/tasks")
    assert resp.status_code == 401


def test_users_cannot_see_others_tasks():
    token_a = get_auth_token("dave", "pw1")
    token_b = get_auth_token("erin", "pw2")

    client.post("/tasks", json={"title": "Dave's task"}, headers={"Authorization": f"Bearer {token_a}"})

    resp = client.get("/tasks", headers={"Authorization": f"Bearer {token_b}"})
    assert resp.status_code == 200
    assert resp.json() == []
