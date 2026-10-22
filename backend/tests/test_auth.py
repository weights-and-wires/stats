"""Trusted-proxy authentication contract regressions."""

from __future__ import annotations

from fastapi.testclient import TestClient

from backend.app.main import app


def test_untrusted_or_unknown_proxy_identity_is_anonymous(client_for) -> None:
    assert client_for().get("/api/auth/me").json()["user"] is None

    missing_secret = TestClient(app, headers={"Remote-User": "tara"})
    assert missing_secret.get("/api/auth/me").json()["user"] is None

    bad_secret = TestClient(app, headers={"Remote-User": "tara", "X-SSO-Proxy": "wrong"})
    assert bad_secret.get("/api/auth/me").json()["user"] is None

    unknown = TestClient(app, headers={"Remote-User": "nobody", "X-SSO-Proxy": "test-proxy-secret"})
    assert unknown.get("/api/auth/me").json()["user"] is None


def test_preprovisioned_identity_uses_stored_role_and_admin(client_for) -> None:
    client = client_for("ada", "teacher", is_admin=True)
    user = client.get("/api/auth/me").json()["user"]
    assert user["username"] == "ada"
    assert user["role"] == "teacher" and user["is_admin"] is True

    student_identity = client_for("sam", "student")
    stored = student_identity.get("/api/auth/me").json()["user"]
    assert stored["role"] == "student" and stored["is_admin"] is False


def test_protected_endpoint_rejects_unverified_identity() -> None:
    anonymous = TestClient(app, headers={"Remote-User": "tara", "X-SSO-Proxy": "invalid"})
    assert anonymous.get("/api/teach/overview").status_code == 401
