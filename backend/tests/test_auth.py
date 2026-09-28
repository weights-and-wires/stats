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

from backend.app import auth
from backend.app.config import get_settings
from backend.app.main import app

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
    [(["teachers"], "teacher", False), (["admins"], "teacher", True), (["students"], "student", False)],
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
    assert client.post("/api/auth/logout").json() == {"logout_url": f"{ISSUER}/logout"}


def test_role_is_recomputed_on_every_sign_in(provider: Provider) -> None:
    provider.groups = ["admins"]
    sign_in(provider)
    provider.groups = ["students"]
    client, _ = sign_in(provider)
    assert client.get("/api/auth/me").json()["user"]["role"] == "student"


def test_callback_rejects_a_wrong_nonce(provider: Provider) -> None:
    provider.forged_nonce = "not-the-nonce"
    client, callback = sign_in(provider)
    assert callback.headers["location"] == "/?signin_error=id_token"
    assert client.get("/api/auth/me").json()["user"] is None


def test_callback_rejects_a_wrong_audience(provider: Provider) -> None:
    provider.claims = {"aud": "someone-else"}
    _, callback = sign_in(provider)
    assert callback.headers["location"] == "/?signin_error=id_token"


def test_callback_rejects_a_replayed_state(provider: Provider) -> None:
    client = TestClient(app, base_url="https://testserver")
    login = client.get("/api/auth/login", follow_redirects=False)
    query = {k: v[0] for k, v in parse_qs(urlsplit(login.headers["location"]).query).items()}
    provider.challenge, provider.nonce = query["code_challenge"], query["nonce"]
    first = client.get("/api/auth/callback", params={"code": "c", "state": query["state"]}, follow_redirects=False)
    assert first.headers["location"] == "/"
    again = client.get("/api/auth/callback", params={"code": "c", "state": query["state"]}, follow_redirects=False)
    assert again.headers["location"] == "/?signin_error=expired"


def test_provider_errors_are_not_echoed(provider: Provider) -> None:
    client = TestClient(app, base_url="https://testserver")
    response = client.get(
        "/api/auth/callback",
        params={"error": "access_denied", "error_description": "<script>"},
        follow_redirects=False,
    )
    assert response.headers["location"] == "/?signin_error=denied"


@pytest.mark.parametrize("target", ["//evil.example/x", "/\\evil.example", "https://evil.example", "/ok path"])
def test_next_must_be_a_local_path(provider: Provider, target: str) -> None:
    _, callback = sign_in(provider, target)
    assert callback.headers["location"] == "/"


def test_login_without_oidc_is_503() -> None:
    response = TestClient(app).get("/api/auth/login", follow_redirects=False)
    assert response.status_code == 503
    assert response.json() == {"detail": "Sign-in is not configured"}
