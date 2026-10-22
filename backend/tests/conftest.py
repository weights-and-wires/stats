"""Shared fixtures: a fresh database and trusted-proxy identities for each test.

Settings are cached with `lru_cache`, and the schema is brought up once per path,
so both are cleared around each test. Otherwise one test's state could leak into
the next.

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

from backend.app import db, decks, lectures
from backend.app.config import get_settings
from backend.app.main import app

HEADERS = {"X-Requested-With": "stats"}
FIXTURE_LECTURES = Path(__file__).parent / "fixtures" / "lectures"
FIXTURE_SLIDES = Path(__file__).parent / "fixtures" / "slides"


def _reset() -> None:
    get_settings.cache_clear()
    db.reset_ready()

@pytest.fixture(autouse=True)
def environment(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    data = tmp_path / "data"
    monkeypatch.setenv("STATS_DATA_DIR", str(data))
    monkeypatch.setenv("STATS_SSO_PROXY_SECRET", "test-proxy-secret")
    monkeypatch.delenv("STATS_PUBLIC_URL", raising=False)
    monkeypatch.setattr(lectures, "_lectures_dir", lambda: FIXTURE_LECTURES)
    monkeypatch.setattr(decks, "_slides_dir", lambda: FIXTURE_SLIDES)
    _reset()
    lectures.reload_lectures()
    db.ensure_schema(get_settings())
    yield data
    _reset()
    lectures.reload_lectures()


@pytest.fixture
def client_for() -> Callable[..., TestClient]:
    """A client per person, since each holds its own session cookie."""

    def make(username: str | None = None, role: str = "teacher", is_admin: bool = False) -> TestClient:
        headers = {**HEADERS}
        if username is not None:
            now = "2026-01-05T09:00:00Z"
            with db.connect(get_settings()) as conn:
                conn.execute(
                    """
                    INSERT OR IGNORE INTO users (sub, username, name, email, role, is_admin, created_at, last_login_at)
                    VALUES (?, ?, ?, '', ?, ?, ?, ?)
                    """,
                    (f"test:{username}", username, username, role, int(is_admin), now, now),
                )
            headers.update({"Remote-User": username, "X-SSO-Proxy": "test-proxy-secret"})
        return TestClient(app, headers=headers)

    return make


@pytest.fixture
def teacher(client_for: Callable[..., TestClient]) -> TestClient:
    return client_for("tara", "teacher")


@pytest.fixture
def student(client_for: Callable[..., TestClient]) -> TestClient:
    return client_for("sam", "student")
