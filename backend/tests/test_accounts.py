"""Accounts on this site: registering, signing in, passwords, and resets."""

from __future__ import annotations

from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient

from backend.app import accounts, db
from backend.app.config import get_settings
from backend.app.main import app

HEADERS = {"X-Requested-With": "stats"}
PASSWORD = "correct horse"


def anonymous() -> TestClient:
    return TestClient(app, headers=HEADERS)


def register(client: TestClient, username: str = "Rosa", **body: object) -> TestClient:
    response = client.post(
        "/api/auth/register", json={"username": username, "name": "Rosa Díaz", "password": PASSWORD, **body}
    )
    assert response.status_code == 200, response.text
    return client


def set_registration(monkeypatch: pytest.MonkeyPatch, value: str) -> None:
    monkeypatch.setenv("STATS_REGISTRATION", value)
    get_settings.cache_clear()


def test_password_hash_format_and_check() -> None:
    stored = accounts.hash_password(PASSWORD)
    scheme, n, r, p, salt, digest = stored.split("$")
    assert (scheme, n, r, p) == ("scrypt", "16384", "8", "1")
    assert accounts.verify_password(PASSWORD, stored)
    assert not accounts.verify_password("wrong password", stored)
    assert not accounts.verify_password(PASSWORD, "not a hash")
    assert accounts.hash_password(PASSWORD) != stored


def test_register_signs_in_as_a_student() -> None:
    client = anonymous()
    response = client.post(
        "/api/auth/register", json={"username": "Rosa", "name": "  Rosa Díaz ", "password": PASSWORD}
    )
    assert response.status_code == 200
    body = response.json()
    assert body["joined"] is None
    assert body["auth"]["registration"] == "open"
    assert body["user"]["role"] == "student" and body["user"]["is_admin"] is False
    assert body["user"]["status"] == "pending"
    assert body["user"]["name"] == "Rosa Díaz" and body["user"]["username"] == "Rosa"
    assert client.get("/api/auth/me").json()["user"]["username"] == "Rosa"
    with db.connect(get_settings()) as conn:
        row = conn.execute("SELECT sub, password_hash FROM users").fetchone()
    assert row["sub"] == "local:rosa" and row["password_hash"].startswith("scrypt$")
    assert PASSWORD not in row["password_hash"]


def test_register_ignores_a_requested_role() -> None:
    client = anonymous()
    register(client, role="teacher", is_admin=True)
    assert client.get("/api/auth/me").json()["user"]["role"] == "student"


@pytest.mark.parametrize(
    "body",
    [
        {"username": "ab"},
        {"username": "x" * 33},
        {"username": "no spaces"},
        {"username": "émile"},
        {"password": "short"},
        {"password": "x" * 129},
        {"name": ""},
        {"name": "   "},
        {"name": "x" * 121},
    ],
)
def test_register_validates(body: dict) -> None:
    response = anonymous().post(
        "/api/auth/register", json={"username": "valid", "name": "Valid", "password": PASSWORD, **body}
    )
    assert response.status_code == 422


def test_duplicate_username_is_409_whatever_the_case() -> None:
    register(anonymous(), "Rosa")
    again = anonymous().post("/api/auth/register", json={"username": "rOSA", "name": "Other", "password": PASSWORD})
    assert again.status_code == 409


def test_sign_in_and_wrong_password() -> None:
    register(anonymous(), "Rosa")
    client = anonymous()
    wrong = client.post("/api/auth/signin", json={"username": "rosa", "password": "wrong password"})
    unknown = client.post("/api/auth/signin", json={"username": "nobody", "password": PASSWORD})
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json() == {"detail": "Wrong username or password."}
    assert client.get("/api/auth/me").json()["user"] is None
    ok = client.post("/api/auth/signin", json={"username": "ROSA", "password": PASSWORD})
    assert ok.status_code == 200 and ok.json()["user"]["username"] == "Rosa"
    assert "stats_session=" in ok.headers["set-cookie"]


def test_unknown_user_still_runs_scrypt(monkeypatch: pytest.MonkeyPatch) -> None:
    calls: list[str] = []
    real = accounts.verify_password
    monkeypatch.setattr(accounts, "verify_password", lambda pw, stored: calls.append(stored) or real(pw, stored))
    anonymous().post("/api/auth/signin", json={"username": "nobody", "password": PASSWORD})
    assert calls == [accounts._decoy_hash()]


def test_dev_and_provider_accounts_cannot_sign_in_with_a_password(client_for: Callable[..., TestClient]) -> None:
    client_for("sam", "student")
    response = anonymous().post("/api/auth/signin", json={"username": "sam", "password": PASSWORD})
    assert response.status_code == 401


def test_sign_in_is_rate_limited() -> None:
    register(anonymous(), "Rosa")
    client = anonymous()
    for _ in range(accounts.RATE_LIMIT):
        assert client.post("/api/auth/signin", json={"username": "rosa", "password": "wrong!!!"}).status_code == 401
    limited = client.post("/api/auth/signin", json={"username": "rosa", "password": PASSWORD})
    assert limited.status_code == 429
    assert limited.json()["detail"] == "Too many attempts. Wait a few minutes and try again."
    # The address is limited for other usernames too.
    assert client.post("/api/auth/signin", json={"username": "other", "password": PASSWORD}).status_code == 429
    accounts.reset_rate_limits()
    assert client.post("/api/auth/signin", json={"username": "rosa", "password": PASSWORD}).status_code == 200


def test_rate_limit_counts_per_username(monkeypatch: pytest.MonkeyPatch) -> None:
    register(anonymous(), "Rosa")
    hosts = iter(f"192.0.2.{i}" for i in range(100))
    real = accounts._keys
    monkeypatch.setattr(accounts, "_keys", lambda request, username: [f"ip:{next(hosts)}", *real(request, username)[1:]])
    for _ in range(accounts.RATE_LIMIT):
        anonymous().post("/api/auth/signin", json={"username": "rosa", "password": "wrong!!!"})
    assert anonymous().post("/api/auth/signin", json={"username": "rosa", "password": PASSWORD}).status_code == 429


def test_register_is_rate_limited() -> None:
    register(anonymous(), "Rosa")
    client = anonymous()
    for _ in range(accounts.RATE_LIMIT):
        taken = client.post("/api/auth/register", json={"username": "rosa", "name": "R", "password": PASSWORD})
        assert taken.status_code == 409
    fresh = client.post("/api/auth/register", json={"username": "fresh", "name": "F", "password": PASSWORD})
    assert fresh.status_code == 429


def test_registration_off(monkeypatch: pytest.MonkeyPatch) -> None:
    set_registration(monkeypatch, "off")
    client = anonymous()
    assert client.get("/api/auth/me").json()["auth"]["registration"] == "off"
    response = client.post("/api/auth/register", json={"username": "rosa", "name": "R", "password": PASSWORD})
    assert response.status_code == 403


def test_registration_by_invite(monkeypatch: pytest.MonkeyPatch, teacher: TestClient) -> None:
    set_registration(monkeypatch, "INVITE")
    cls = teacher.post("/api/classes", json={"name": "Stats 101"}).json()
    client = anonymous()
    assert client.get("/api/auth/me").json()["auth"]["registration"] == "invite"
    body = {"username": "rosa", "name": "R", "password": PASSWORD}
    assert client.post("/api/auth/register", json=body).status_code == 403
    assert client.post("/api/auth/register", json={**body, "code": "ZZZZZZ"}).status_code == 403
    joined = client.post("/api/auth/register", json={**body, "code": cls["join_code"].lower()})
    assert joined.status_code == 200
    # The new account waits for approval, so the answer says no more than
    # that it joined a class, though the enrollment is kept.
    assert joined.json()["joined"] == {"kind": "class", "pending": True, "class": None, "lesson": None}
    assert [s["username"] for s in teacher.get(f"/api/classes/{cls['id']}").json()["students"]] == ["rosa"]


def test_open_registration_with_a_bad_code_is_404() -> None:
    body = {"username": "rosa", "name": "R", "password": PASSWORD, "code": "ZZZZZZ"}
    assert anonymous().post("/api/auth/register", json=body).status_code == 404


def test_change_password(client_for: Callable[..., TestClient]) -> None:
    client = register(anonymous(), "Rosa")
    other_device = anonymous()
    other_device.post("/api/auth/signin", json={"username": "rosa", "password": PASSWORD})
    wrong = client.post("/api/auth/password", json={"current": "not it", "new": "brand new pass"})
    assert wrong.status_code == 403
    assert client.post("/api/auth/password", json={"current": PASSWORD, "new": "short"}).status_code == 422
    changed = client.post("/api/auth/password", json={"current": PASSWORD, "new": "brand new pass"})
    assert changed.status_code == 204
    # This session stays, and the other one ends.
    assert client.get("/api/auth/me").json()["user"]["username"] == "Rosa"
    assert other_device.get("/api/auth/me").json()["user"] is None
    assert anonymous().post("/api/auth/signin", json={"username": "rosa", "password": PASSWORD}).status_code == 401
    assert anonymous().post("/api/auth/signin", json={"username": "rosa", "password": "brand new pass"}).status_code == 200

    dev = client_for("sam", "student")
    assert dev.post("/api/auth/password", json={"current": "x", "new": "brand new pass"}).status_code == 400
    assert anonymous().post("/api/auth/password", json={"current": "x", "new": "brand new pass"}).status_code == 401


def user_id(client: TestClient) -> int:
    return client.get("/api/auth/me").json()["user"]["id"]


def test_reset_password_permissions(client_for: Callable[..., TestClient]) -> None:
    tara = client_for("tara")
    tom = client_for("tom")
    ada = client_for("ada", "teacher", is_admin=True)
    sam = client_for("sam", "student")
    cls = tara.post("/api/classes", json={"name": "Stats 101"}).json()
    rosa = register(anonymous(), "Rosa")
    rosa_id = user_id(rosa)

    # Pending, so linked to nobody, and then approved by someone else.
    assert tara.post(f"/api/students/{rosa_id}/reset-password").status_code == 404
    assert ada.put(f"/api/approvals/{rosa_id}", json={"status": "approved"}).status_code == 200
    assert tara.post(f"/api/students/{rosa_id}/reset-password").status_code == 404
    rosa.post("/api/join", json={"code": cls["join_code"]})
    sam.post("/api/join", json={"code": cls["join_code"]})

    assert sam.post(f"/api/students/{rosa_id}/reset-password").status_code == 403
    assert tom.post(f"/api/students/{rosa_id}/reset-password").status_code == 404
    assert tara.post(f"/api/students/{user_id(sam)}/reset-password").status_code == 400
    assert tara.post(f"/api/students/{user_id(tara)}/reset-password").status_code == 404

    reset = tara.post(f"/api/students/{rosa_id}/reset-password")
    assert reset.status_code == 200
    password = reset.json()["password"]
    assert len(password) == 12 and set(password) <= set(db.JOIN_ALPHABET.lower())
    # Every session the student had ends.
    assert rosa.get("/api/auth/me").json()["user"] is None
    assert anonymous().post("/api/auth/signin", json={"username": "rosa", "password": PASSWORD}).status_code == 401
    assert anonymous().post("/api/auth/signin", json={"username": "rosa", "password": password}).status_code == 200

    # An admin can reset any linked student.
    assert ada.post(f"/api/students/{rosa_id}/reset-password").status_code == 200


def test_reset_password_for_a_lesson_member(teacher: TestClient) -> None:
    lesson = teacher.post("/api/lessons", json={"chapter_slug": "03-correlation"}).json()
    rosa = register(anonymous(), "Rosa")
    rosa.post("/api/join", json={"code": lesson["share_code"]})
    assert teacher.post(f"/api/students/{user_id(rosa)}/reset-password").status_code == 404
    teacher.put(f"/api/approvals/{user_id(rosa)}", json={"status": "approved"})
    assert teacher.post(f"/api/students/{user_id(rosa)}/reset-password").status_code == 200


def test_registering_a_taken_name_doesnt_lock_its_owner_out() -> None:
    register(anonymous(), "victim")
    for _ in range(accounts.RATE_LIMIT + 2):
        response = anonymous().post(
            "/api/auth/register", json={"username": "victim", "name": "Not them", "password": PASSWORD}
        )
        assert response.status_code in (409, 429)
    accounts.reset_rate_limits_for_ip("testclient")
    response = anonymous().post("/api/auth/signin", json={"username": "victim", "password": PASSWORD})
    assert response.status_code == 200, response.text


def test_a_successful_sign_in_doesnt_count_against_the_limit() -> None:
    register(anonymous(), "steady")
    for _ in range(accounts.RATE_LIMIT + 5):
        response = anonymous().post("/api/auth/signin", json={"username": "steady", "password": PASSWORD})
        assert response.status_code == 200


def test_guessing_codes_is_turned_away(student: TestClient) -> None:
    for _ in range(30):
        assert anonymous().get("/api/join/ZZZZZZ").status_code == 404
    assert anonymous().get("/api/join/ZZZZZZ").status_code == 429
    assert student.post("/api/join", json={"code": "ZZZZZZ"}).status_code == 429
    assert student.post("/api/classes/join", json={"code": "ZZZZZZ"}).status_code == 429
