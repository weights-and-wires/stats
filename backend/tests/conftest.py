"""Shared fixtures: a fresh data directory and dev sign-in for every test.

Settings are cached with `lru_cache`, and the schema is brought up once per
path, so both caches are cleared around each test. Otherwise one test's data
directory would leak into the next.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import auth, db
from backend.app.config import get_settings
from backend.app.main import app

HEADERS = {"X-Requested-With": "stats"}


def _reset() -> None:
    get_settings.cache_clear()
    db.reset_ready()
    auth.reset_provider_cache()


@pytest.fixture(autouse=True)
def environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    data = tmp_path / "data"
    monkeypatch.setenv("STATS_DATA_DIR", str(data))
    monkeypatch.setenv("STATS_DEV_LOGIN", "1")
    for name in ("STATS_OIDC_ISSUER", "STATS_OIDC_CLIENT_SECRET", "STATS_PUBLIC_URL"):
        monkeypatch.delenv(name, raising=False)
    _reset()
    yield data
    _reset()


@pytest.fixture
def client_for() -> Callable[..., TestClient]:
    """A client per person, since each holds its own session cookie."""

    def make(username: str | None = None, role: str = "teacher", is_admin: bool = False) -> TestClient:
        client = TestClient(app, headers=HEADERS)
        if username is not None:
            response = client.post(
                "/api/auth/dev-login",
                json={"username": username, "role": role, "is_admin": is_admin},
            )
            assert response.status_code == 200, response.text
        return client

    return make


@pytest.fixture
def teacher(client_for: Callable[..., TestClient]) -> TestClient:
    return client_for("tara", "teacher")


@pytest.fixture
def student(client_for: Callable[..., TestClient]) -> TestClient:
    return client_for("sam", "student")
