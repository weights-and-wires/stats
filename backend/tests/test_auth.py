"""Sign-in through a stand-in OIDC provider.

The provider is faked at the HTTP layer with `httpx.MockTransport`, and the
JWKS fetch is patched to hand back a key generated here, so the ID token is
signed and verified exactly as a real one would be.
"""

from __future__ import annotations

import base64
import hashlib
import time
from typing import Any
from urllib.parse import parse_qs, urlsplit

import httpx
import jwt
import pytest
from cryptography.hazmat.primitives.asymmetric import rsa
from fastapi.testclient import TestClient

from backend.app import auth, db
from backend.app.config import get_settings
from backend.app.main import app

from .conftest import HEADERS

ISSUER = "https://auth.example.test"
PUBLIC = "https://stats.example.test"
SECRET = "s3cret+/="


class Provider:
    """Just enough of an OpenID provider for the authorization code flow."""

    def __init__(self) -> None:
        self.key = rsa.generate_private_key(public_exponent=65537, key_size=2048)
        jwk = jwt.algorithms.RSAAlgorithm.to_jwk(self.key.public_key(), as_dict=True)
        self.jwks = {"keys": [{**jwk, "kid": "k1", "alg": "RS256", "use": "sig"}]}
        self.groups: list[str] = ["teachers"]
        self.claims: dict[str, Any] = {}
        self.challenge = ""
        self.nonce = ""
        self.forged_nonce = ""

    def id_token(self) -> str:
        now = int(time.time())
        claims = {
            "iss": ISSUER,
            "aud": "stats",
            "sub": "user-1",
            "iat": now,
            "exp": now + 300,
            "nonce": self.forged_nonce or self.nonce,
            **self.claims,
        }
        return jwt.encode(claims, self.key, algorithm="RS256", headers={"kid": "k1"})

    def handle(self, request: httpx.Request) -> httpx.Response:
        path = request.url.path
        if path == "/.well-known/openid-configuration":
            return httpx.Response(
                200,
                json={
                    "issuer": ISSUER,
                    "authorization_endpoint": f"{ISSUER}/api/oidc/authorization",
                    "token_endpoint": f"{ISSUER}/api/oidc/token",
                    "userinfo_endpoint": f"{ISSUER}/api/oidc/userinfo",
                    "jwks_uri": f"{ISSUER}/jwks.json",
                },
            )
        if path == "/api/oidc/token":
            # client_secret_basic, with both halves form-encoded first.
            expected = base64.b64encode(b"stats:s3cret%2B%2F%3D").decode()
            assert request.headers["authorization"] == f"Basic {expected}"
            form = parse_qs(request.content.decode())
            verifier = form["code_verifier"][0]
            digest = hashlib.sha256(verifier.encode()).digest()
            assert base64.urlsafe_b64encode(digest).rstrip(b"=").decode() == self.challenge
            assert form["redirect_uri"] == [f"{PUBLIC}/api/auth/callback"]
            return httpx.Response(
                200, json={"access_token": "at-1", "token_type": "Bearer", "id_token": self.id_token()}
            )
        if path == "/api/oidc/userinfo":
            assert request.headers["authorization"] == "Bearer at-1"
            return httpx.Response(
                200,
                json={
                    "sub": "user-1",
                    "preferred_username": "priya",
                    "name": "Priya Rao",
                    "email": "priya@example.test",
                    "groups": self.groups,
                },
            )
        return httpx.Response(404)


@pytest.fixture
def provider(monkeypatch: pytest.MonkeyPatch) -> Provider:
    fake = Provider()
    monkeypatch.setenv("STATS_OIDC_ISSUER", ISSUER)
    monkeypatch.setenv("STATS_OIDC_CLIENT_SECRET", SECRET)
    monkeypatch.setenv("STATS_PUBLIC_URL", PUBLIC)
    get_settings.cache_clear()
    monkeypatch.setattr(auth, "http_client", lambda: httpx.Client(transport=httpx.MockTransport(fake.handle)))
    monkeypatch.setattr(jwt.PyJWKClient, "fetch_data", lambda self: fake.jwks)
    return fake


def sign_in(provider: Provider, next_path: str = "/teach") -> tuple[TestClient, httpx.Response]:
    # The cookie is Secure, so the client must speak HTTPS to send it back.
    client = TestClient(app, base_url="https://testserver", headers={"X-Requested-With": "stats"})
    login = client.get("/api/auth/login", params={"next": next_path}, follow_redirects=False)
    assert login.status_code == 302
    location = urlsplit(login.headers["location"])
    assert f"{location.scheme}://{location.netloc}{location.path}" == f"{ISSUER}/api/oidc/authorization"
    query = {k: v[0] for k, v in parse_qs(location.query).items()}
    assert query["response_type"] == "code"
    assert query["scope"] == "openid profile email groups"
    assert query["code_challenge_method"] == "S256"
    provider.challenge = query["code_challenge"]
    provider.nonce = query["nonce"]
    callback = client.get(
        "/api/auth/callback", params={"code": "c-1", "state": query["state"]}, follow_redirects=False
    )
    return client, callback


@pytest.mark.parametrize(
    ("groups", "role", "is_admin"),
    [(["teachers"], "student", False), (["admins"], "teacher", True), (["students"], "student", False)],
)
def test_callback_maps_groups_to_roles(provider: Provider, groups: list[str], role: str, is_admin: bool) -> None:
    provider.groups = groups
    client, callback = sign_in(provider)
    assert callback.status_code == 302
    assert callback.headers["location"] == "/teach"
    cookie = callback.headers["set-cookie"]
    assert "stats_session=" in cookie and "HttpOnly" in cookie and "Secure" in cookie
    assert "samesite=lax" in cookie.lower()
    user = client.get("/api/auth/me").json()["user"]
    assert user["role"] == role and user["is_admin"] is is_admin
    assert user["email"] == "priya@example.test" and user["username"] == "priya"
    # Signing out is local: the provider's session is left alone.
    assert client.post("/api/auth/logout").json() == {"logout_url": None}
    assert client.get("/api/auth/me").json()["user"] is None


def test_role_is_recomputed_on_every_sign_in(provider: Provider) -> None:
    provider.groups = ["admins"]
    sign_in(provider)
    provider.groups = ["students"]
    client, _ = sign_in(provider)
    assert client.get("/api/auth/me").json()["user"]["role"] == "student"


def test_a_provider_student_reads_the_book_at_once(provider: Provider) -> None:
    provider.groups = ["students"]
    client, _ = sign_in(provider)
    assert client.get("/api/auth/me").json()["user"]["role"] == "student"
    assert client.get("/api/chapters").status_code == 200
    assert client.get("/api/chapters/03-correlation").status_code == 200


def test_callback_rejects_a_wrong_nonce(provider: Provider) -> None:
    provider.forged_nonce = "not-the-nonce"
    client, callback = sign_in(provider)
    assert callback.headers["location"] == "/signin?error=id_token"
    assert client.get("/api/auth/me").json()["user"] is None


def test_callback_rejects_a_wrong_audience(provider: Provider) -> None:
    provider.claims = {"aud": "someone-else"}
    _, callback = sign_in(provider)
    assert callback.headers["location"] == "/signin?error=id_token"


def start_login(client: TestClient, provider: Provider) -> str:
    """Begin a sign-in without a `next`, and return its state."""
    login = client.get("/api/auth/login", follow_redirects=False)
    query = {k: v[0] for k, v in parse_qs(urlsplit(login.headers["location"]).query).items()}
    provider.challenge, provider.nonce = query["code_challenge"], query["nonce"]
    return query["state"]


def test_replayed_callback_with_a_session_goes_to_the_dashboard(provider: Provider) -> None:
    client = TestClient(app, base_url="https://testserver")
    state = start_login(client, provider)
    first = client.get("/api/auth/callback", params={"code": "c", "state": state}, follow_redirects=False)
    # With no `next`, sign-in lands on the dashboard.
    assert first.headers["location"] == "/dashboard"
    again = client.get("/api/auth/callback", params={"code": "c", "state": state}, follow_redirects=False)
    assert again.headers["location"] == "/dashboard"
    assert client.get("/api/auth/me").json()["user"]["username"] == "priya"


def test_replayed_callback_without_a_session_fails(provider: Provider) -> None:
    client = TestClient(app, base_url="https://testserver")
    state = start_login(client, provider)
    client.get("/api/auth/callback", params={"code": "c", "state": state}, follow_redirects=False)
    stranger = TestClient(app, base_url="https://testserver")
    again = stranger.get("/api/auth/callback", params={"code": "c", "state": state}, follow_redirects=False)
    assert again.headers["location"] == "/signin?error=expired"


def test_pending_sign_in_lasts_thirty_minutes(provider: Provider) -> None:
    client = TestClient(app, base_url="https://testserver")
    state = start_login(client, provider)
    with db.connect(get_settings()) as conn:
        conn.execute("UPDATE auth_requests SET created_at = ?", (db.later(minutes=-29),))
    ok = client.get("/api/auth/callback", params={"code": "c", "state": state}, follow_redirects=False)
    assert ok.headers["location"] == "/dashboard"

    late = TestClient(app, base_url="https://testserver")
    state = start_login(late, provider)
    with db.connect(get_settings()) as conn:
        conn.execute("UPDATE auth_requests SET created_at = ?", (db.later(minutes=-31),))
    expired = late.get("/api/auth/callback", params={"code": "c", "state": state}, follow_redirects=False)
    assert expired.headers["location"] == "/signin?error=expired"


def test_discovery_and_jwks_retry_once(provider: Provider, monkeypatch: pytest.MonkeyPatch) -> None:
    calls = {"discovery": 0, "jwks": 0}

    def flaky(request: httpx.Request) -> httpx.Response:
        if request.url.path == "/.well-known/openid-configuration":
            calls["discovery"] += 1
            if calls["discovery"] == 1:
                raise httpx.ConnectError("refused", request=request)
        return provider.handle(request)

    def flaky_jwks(self: jwt.PyJWKClient) -> dict:
        calls["jwks"] += 1
        if calls["jwks"] == 1:
            raise jwt.PyJWKClientConnectionError("refused")
        return provider.jwks

    monkeypatch.setattr(auth, "http_client", lambda: httpx.Client(transport=httpx.MockTransport(flaky)))
    monkeypatch.setattr(jwt.PyJWKClient, "fetch_data", flaky_jwks)
    _, callback = sign_in(provider)
    assert callback.headers["location"] == "/teach"
    assert calls == {"discovery": 2, "jwks": 2}


def test_discovery_gives_up_after_two_failures(provider: Provider, monkeypatch: pytest.MonkeyPatch) -> None:
    def down(request: httpx.Request) -> httpx.Response:
        raise httpx.ConnectError("refused", request=request)

    monkeypatch.setattr(auth, "http_client", lambda: httpx.Client(transport=httpx.MockTransport(down)))
    response = TestClient(app).get("/api/auth/login", follow_redirects=False)
    assert response.headers["location"] == "/signin?error=provider"


def test_provider_errors_are_not_echoed(provider: Provider) -> None:
    client = TestClient(app, base_url="https://testserver")
    response = client.get(
        "/api/auth/callback",
        params={"error": "access_denied", "error_description": "<script>"},
        follow_redirects=False,
    )
    assert response.headers["location"] == "/signin?error=denied"


@pytest.mark.parametrize("target", ["//evil.example/x", "/\\evil.example", "https://evil.example", "/ok path"])
def test_next_must_be_a_local_path(provider: Provider, target: str) -> None:
    _, callback = sign_in(provider, target)
    assert callback.headers["location"] == "/"


def test_login_without_oidc_is_503() -> None:
    response = TestClient(app).get("/api/auth/login", follow_redirects=False)
    assert response.status_code == 503
    assert response.json() == {"detail": "Sign-in is not configured"}


def test_assistant_identity_names_the_signed_in_user(student: TestClient) -> None:
    response = student.get("/api/auth/assistant")
    assert response.status_code == 204
    assert response.headers["X-Assistant-User"] == "sam"
    assert response.headers["Cache-Control"] == "no-store"
    assert response.content == b""


def test_assistant_identity_refuses_anonymous() -> None:
    response = TestClient(app, headers=HEADERS).get("/api/auth/assistant")
    assert response.status_code == 401
    assert "X-Assistant-User" not in response.headers
    assert response.headers["Cache-Control"] == "no-store"
    assert "set-cookie" not in response.headers
