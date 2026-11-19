"""Passwords the teacher knows: sealed beside the hash, read back by a teacher alone."""

from __future__ import annotations

import base64
import os
from collections.abc import Callable

import pytest
from cryptography.fernet import Fernet
from fastapi.testclient import TestClient

from backend.app import accounts, db
from backend.app.config import get_settings
from backend.app.main import app

HEADERS = {"X-Requested-With": "stats"}
PASSWORD = "correct horse"


def anonymous() -> TestClient:
    return TestClient(app, headers=HEADERS)


def me(client: TestClient) -> dict | None:
    return client.get("/api/auth/me").json()["user"]


def register(username: str, password: str = PASSWORD) -> TestClient:
    client = anonymous()
    response = client.post("/api/auth/register", json={"username": username, "name": username.title(), "password": password})
    assert response.status_code == 200, response.text
    return client


def set_key(monkeypatch: pytest.MonkeyPatch, key: str | None = None) -> str:
    key = key or Fernet.generate_key().decode()
    monkeypatch.setenv("STATS_PASSWORD_KEY", key)
    get_settings.cache_clear()
    return key


def sealed(user_id: int) -> str | None:
    with db.connect(get_settings()) as conn:
        return conn.execute("SELECT password_sealed FROM users WHERE id = ?", (user_id,)).fetchone()[0]


@pytest.fixture(autouse=True)
def no_key(monkeypatch: pytest.MonkeyPatch) -> None:
    monkeypatch.delenv("STATS_PASSWORD_KEY", raising=False)
    get_settings.cache_clear()


@pytest.fixture
def ada(client_for: Callable[..., TestClient]) -> TestClient:
    return client_for("ada", "teacher", is_admin=True)


def test_the_teacher_reads_a_registered_students_password(
    monkeypatch: pytest.MonkeyPatch, ada: TestClient, client_for: Callable[..., TestClient]
) -> None:
    set_key(monkeypatch)
    rosa = register("rosa")
    rosa_id = me(rosa)["id"]
    stored = sealed(rosa_id)
    assert stored and PASSWORD not in stored

    response = ada.get(f"/api/students/{rosa_id}/password")
    assert response.status_code == 200
    assert response.headers["cache-control"] == "no-store"
    assert response.json() == {"username": "rosa", "password": PASSWORD, "state": "kept"}

    # Nobody else reads it, and no list carries it.
    assert anonymous().get(f"/api/students/{rosa_id}/password").status_code == 401
    assert rosa.get(f"/api/students/{rosa_id}/password").status_code == 403
    assert client_for("tom").get(f"/api/students/{rosa_id}/password").status_code == 404
    assert PASSWORD not in ada.get("/api/students").text
    assert PASSWORD not in ada.get(f"/api/students/{rosa_id}").text
    assert PASSWORD not in ada.get("/api/dashboard").text


def test_viewing_as_the_student_doesnt_reveal_passwords(monkeypatch: pytest.MonkeyPatch, ada: TestClient) -> None:
    set_key(monkeypatch)
    rosa_id = me(register("rosa"))["id"]
    assert ada.post(f"/api/students/{rosa_id}/impersonate").status_code == 200
    assert ada.get(f"/api/students/{rosa_id}/password").status_code == 403


def test_every_password_set_is_sealed(monkeypatch: pytest.MonkeyPatch, ada: TestClient) -> None:
    set_key(monkeypatch)
    rosa_id = me(register("rosa"))["id"]

    chosen = ada.post(f"/api/students/{rosa_id}/reset-password", json={"password": "chosen by ada"})
    assert chosen.status_code == 200 and chosen.headers["cache-control"] == "no-store"
    assert chosen.json() == {"username": "rosa", "password": "chosen by ada", "state": "kept"}
    assert ada.get(f"/api/students/{rosa_id}/password").json()["password"] == "chosen by ada"

    random = ada.post(f"/api/students/{rosa_id}/reset-password").json()["password"]
    assert ada.get(f"/api/students/{rosa_id}/password").json()["password"] == random

    # The teacher's own password too.
    assert ada.post("/api/auth/password", json={"new": PASSWORD}).status_code == 204
    assert accounts.unseal(sealed(me(ada)["id"]), get_settings()) == PASSWORD


def test_without_a_key_passwords_work_but_stay_unreadable(ada: TestClient) -> None:
    rosa_id = me(register("rosa"))["id"]
    assert sealed(rosa_id) is None
    assert ada.get(f"/api/students/{rosa_id}/password").json() == {"username": "rosa", "password": None, "state": "no_key"}
    # A password just set still comes back once.
    reset = ada.post(f"/api/students/{rosa_id}/reset-password", json={"password": "chosen by ada"}).json()
    assert reset == {"username": "rosa", "password": "chosen by ada", "state": "no_key"}
    assert sealed(rosa_id) is None
    assert anonymous().post("/api/auth/signin", json={"username": "rosa", "password": "chosen by ada"}).status_code == 200


def test_a_password_from_before_asks_for_a_new_one(monkeypatch: pytest.MonkeyPatch, ada: TestClient) -> None:
    rosa_id = me(register("rosa"))["id"]
    set_key(monkeypatch)
    assert ada.get(f"/api/students/{rosa_id}/password").json()["state"] == "unkept"
    ada.post(f"/api/students/{rosa_id}/reset-password", json={"password": "a new one now"})
    assert ada.get(f"/api/students/{rosa_id}/password").json()["state"] == "kept"


def test_no_password_and_a_changed_key(monkeypatch: pytest.MonkeyPatch, ada: TestClient, client_for: Callable[..., TestClient]) -> None:
    set_key(monkeypatch)
    sam = client_for("sam", "student")
    sam_id = me(sam)["id"]
    assert ada.get(f"/api/students/{sam_id}/password").json() == {"username": "sam", "password": None, "state": "none"}
    rosa_id = me(register("rosa"))["id"]
    set_key(monkeypatch)
    assert ada.get(f"/api/students/{rosa_id}/password").json() == {"username": "rosa", "password": None, "state": "unreadable"}


def test_a_key_that_isnt_a_fernet_key_keeps_nothing(monkeypatch: pytest.MonkeyPatch, ada: TestClient) -> None:
    set_key(monkeypatch, base64.urlsafe_b64encode(os.urandom(16)).decode())
    rosa_id = me(register("rosa"))["id"]
    assert sealed(rosa_id) is None
    assert ada.get(f"/api/students/{rosa_id}/password").json()["state"] == "no_key"


def test_the_teacher_creates_a_student(monkeypatch: pytest.MonkeyPatch, ada: TestClient) -> None:
    set_key(monkeypatch)
    response = ada.post("/api/students", json={"name": " Kit Lee ", "username": "Kit", "password": PASSWORD})
    assert response.status_code == 201 and response.headers["cache-control"] == "no-store"
    created = response.json()
    assert created["username"] == "Kit" and created["password"] == PASSWORD and created["state"] == "kept"

    # They're on the teacher's list, and sign in with what the teacher chose.
    assert [s["name"] for s in ada.get("/api/students").json()] == ["Kit Lee"]
    kit = anonymous()
    assert kit.post("/api/auth/signin", json={"username": "kit", "password": PASSWORD}).status_code == 200
    assert me(kit)["role"] == "student" and me(kit)["id"] == created["id"]
    assert kit.get("/api/chapters/03-correlation").status_code == 200
    assert ada.get(f"/api/students/{created['id']}/password").json()["password"] == PASSWORD

    # A random password when none is given.
    other = ada.post("/api/students", json={"name": "Lou", "username": "lou"}).json()
    assert len(other["password"]) == accounts.RESET_LENGTH
    assert anonymous().post("/api/auth/signin", json={"username": "lou", "password": other["password"]}).status_code == 200


def test_creating_a_student_is_checked(ada: TestClient, client_for: Callable[..., TestClient]) -> None:
    register("rosa")
    body = {"name": "Rosa", "username": "ROSA", "password": PASSWORD}
    # Usernames are unique whatever the case, provider accounts' included.
    assert ada.post("/api/students", json=body).status_code == 409
    assert ada.post("/api/students", json={**body, "username": "ADA"}).status_code == 409
    assert ada.post("/api/students", json={**body, "username": "x"}).status_code == 422
    assert ada.post("/api/students", json={**body, "username": "new", "password": "short"}).status_code == 422
    assert ada.post("/api/students", json={**body, "username": "new", "name": "  "}).status_code == 422
    fresh = {**body, "username": "fresh"}
    assert anonymous().post("/api/students", json=fresh).status_code == 401
    assert client_for("sam", "student").post("/api/students", json=fresh).status_code == 403
    assert client_for("tara", "teacher").post("/api/students", json=fresh).status_code == 403
    assert ada.post("/api/students", json=fresh).status_code == 201
