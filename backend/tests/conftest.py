"""Shared fixtures: a fresh data directory and dev sign-in for every test.

Settings are cached with `lru_cache`, the schema is brought up once per path,
and failed sign-ins are counted in memory, so all three are cleared around
each test. Otherwise one test's state would leak into the next.

Lectures come from `fixtures/lectures/`, not `content/lectures/`, so the tests
don't depend on which lectures the render pipeline has produced. The fixture
has the school and undergraduate lectures of 03-correlation, and no
postgraduate one.

Slide decks, the teacher slides, come from `fixtures/slides/` in the same
way. 03-correlation has an undergraduate deck beside that tier's lecture, so
the tier has both sets, and a postgraduate deck with no lecture behind it, so
that tier has teacher slides and no student slides. Its school tier has no
deck, so it has student slides only. 04-fitting-a-line has an undergraduate
deck that doesn't parse, so that tier has no slides of either set.
"""

from __future__ import annotations

from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import accounts, auth, db, decks, lectures
from backend.app.config import get_settings
from backend.app.main import app

HEADERS = {"X-Requested-With": "stats"}
FIXTURE_LECTURES = Path(__file__).parent / "fixtures" / "lectures"
FIXTURE_SLIDES = Path(__file__).parent / "fixtures" / "slides"


def _reset() -> None:
    get_settings.cache_clear()
    db.reset_ready()
    auth.reset_provider_cache()
    accounts.reset_rate_limits()


@pytest.fixture(autouse=True)
def environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    data = tmp_path / "data"
    monkeypatch.setenv("STATS_DATA_DIR", str(data))
    monkeypatch.setenv("STATS_DEV_LOGIN", "1")
    for name in ("STATS_OIDC_ISSUER", "STATS_OIDC_CLIENT_SECRET", "STATS_PUBLIC_URL", "STATS_REGISTRATION"):
        monkeypatch.delenv(name, raising=False)
    monkeypatch.setattr(lectures, "_lectures_dir", lambda: FIXTURE_LECTURES)
    monkeypatch.setattr(decks, "_slides_dir", lambda: FIXTURE_SLIDES)
    lectures.reload_lectures()
    _reset()
    yield data
    _reset()
    lectures.reload_lectures()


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


def user_id(client: TestClient) -> int:
    return client.get("/api/auth/me").json()["user"]["id"]


def admin() -> TestClient:
    """An admin, who is linked to every approved student."""
    client = TestClient(app, headers=HEADERS)
    response = client.post("/api/auth/dev-login", json={"username": "ada", "role": "teacher", "is_admin": True})
    assert response.status_code == 200, response.text
    return client


def grant(student: TestClient, *slugs: str) -> None:
    """Grant `slugs` to the student signed in on `student`, replacing what they had."""
    response = admin().put(f"/api/students/{user_id(student)}/grants", json={"chapters": list(slugs)})
    assert response.status_code == 200, response.text


@pytest.fixture
def teacher(client_for: Callable[..., TestClient]) -> TestClient:
    return client_for("tara", "teacher")


@pytest.fixture
def student(client_for: Callable[..., TestClient]) -> TestClient:
    return client_for("sam", "student")
