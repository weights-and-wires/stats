"""Signing in from a forward-auth proxy's Remote-User headers (Authelia)."""

from __future__ import annotations

from collections.abc import Iterator

import pytest
from fastapi.testclient import TestClient

from backend.app.config import get_settings
from backend.app.main import app

from .conftest import HEADERS


@pytest.fixture
def trusting(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    monkeypatch.setenv("STATS_TRUST_REMOTE_USER", "true")
    monkeypatch.setenv("STATS_REMOTE_LOGOUT_URL", "https://auth.example/logout")
    get_settings.cache_clear()
    yield
    get_settings.cache_clear()


def test_admins_group_signs_in_as_teacher(trusting: None) -> None:
    client = TestClient(app, headers={**HEADERS, "Remote-User": "ifkash", "Remote-Groups": "admins,dev"})
    me = client.get("/api/auth/me").json()["user"]
    assert me["username"] == "ifkash" and me["role"] == "teacher" and me["is_admin"]
    assert client.cookies.get("stats_session")
    # The session cookie carries on; a second request is the same account.
    assert client.get("/api/auth/me").json()["user"]["id"] == me["id"]


def test_other_users_are_students_and_switching_user_switches_session(trusting: None) -> None:
    client = TestClient(app, headers={**HEADERS, "Remote-User": "sam"})
    sam = client.get("/api/auth/me").json()["user"]
    assert sam["role"] == "student"
    client.headers["Remote-User"] = "rosa"
    assert client.get("/api/auth/me").json()["user"]["username"] == "rosa"


def test_header_ignored_unless_trusted() -> None:
    client = TestClient(app, headers={**HEADERS, "Remote-User": "ifkash"})
    assert client.get("/api/auth/me").json()["user"] is None


def test_logout_points_at_the_proxy(trusting: None) -> None:
    client = TestClient(app, headers={**HEADERS, "Remote-User": "sam"})
    client.get("/api/auth/me")
    assert client.post("/api/auth/logout").json() == {"logout_url": "https://auth.example/logout"}
