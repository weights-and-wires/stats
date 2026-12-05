"""The forward_auth check that lets the M.Stat app under /mstat/ share sign-in."""

from __future__ import annotations

from collections.abc import Callable

from fastapi.testclient import TestClient


def test_signed_in_gets_remote_user(student: TestClient) -> None:
    response = student.get("/api/auth/forward", headers={"X-Forwarded-Uri": "/mstat/"})
    assert response.status_code == 204
    assert response.headers["remote-user"] == "sam"


def test_signed_out_page_goes_to_sign_in(client_for: Callable[..., TestClient]) -> None:
    client = client_for()
    response = client.get(
        "/api/auth/forward", headers={"X-Forwarded-Uri": "/mstat/practice?x=1"}, follow_redirects=False
    )
    assert response.status_code == 302
    assert response.headers["location"] == "/signin?next=%2Fmstat%2Fpractice%3Fx%3D1"
    assert "remote-user" not in response.headers


def test_signed_out_api_is_401(client_for: Callable[..., TestClient]) -> None:
    client = client_for()
    response = client.get("/api/auth/forward", headers={"X-Forwarded-Uri": "/mstat/api/me"})
    assert response.status_code == 401


def test_next_cannot_leave_the_site(client_for: Callable[..., TestClient]) -> None:
    client = client_for()
    response = client.get("/api/auth/forward", headers={"X-Forwarded-Uri": "//evil.example"}, follow_redirects=False)
    assert response.headers["location"] == "/signin?next=%2F"
