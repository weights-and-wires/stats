"""Who reads what: anyone reads the book's text, and only someone signed in gets the rest."""

from __future__ import annotations

from collections.abc import Callable

from fastapi.testclient import TestClient

from backend.app import curriculum, db
from backend.app.config import get_settings
from backend.app.main import app

HEADERS = {"X-Requested-With": "stats"}
PASSWORD = "correct horse"
LAST = "03-correlation"


def anonymous() -> TestClient:
    return TestClient(app, headers=HEADERS)


def every_slug() -> list[str]:
    return [chapter["slug"] for chapter in curriculum.load_chapters()]


def test_anyone_signed_out_reads_the_book() -> None:
    client = anonymous()
    assert client.get("/api/chapters").json()["parts"]
    chapter = client.get(f"/api/chapters/{LAST}").json()
    problems = [p for body in chapter["tiers"].values() for kind in body["problems"].values() for p in kind]
    assert problems and all(p["solution"] is None and p["answer"] is None for p in problems)
    assert client.get("/api/search?q=correlation").json()["hits"]


def test_nobody_signed_out_reads_the_rest() -> None:
    client = anonymous()
    assert client.post(f"/api/problems/{LAST}/reveal", json={"ref": "undergrad:practice:0", "part": "solution"}).status_code == 401
    for path in (
        "/api/lectures",
        f"/api/lectures/{LAST}/undergrad",
        f"/api/chapters/{LAST}/slides",
        "/api/book",
    ):
        assert client.get(path).status_code == 401, path


def test_a_freshly_registered_student_reads_every_chapter() -> None:
    client = anonymous()
    response = client.post("/api/auth/register", json={"username": "rosa", "name": "Rosa", "password": PASSWORD})
    assert response.status_code == 200, response.text
    contents = client.get("/api/chapters").json()
    assert [c["slug"] for part in contents["parts"] for c in part["chapters"]] == every_slug()
    for slug in every_slug():
        assert client.get(f"/api/chapters/{slug}").status_code == 200, slug
    assert client.get("/api/search?q=correlation").json()["hits"]
    assert client.get(f"/api/lectures/{LAST}/undergrad").status_code == 200
    assert client.get(f"/api/chapters/{LAST}/slides", params={"tier": "undergrad"}).status_code == 200
    # A chapter's neighbours are the book's own, not a shortened shelf.
    chapters = curriculum.load_chapters()
    second = client.get(f"/api/chapters/{chapters[1]['slug']}").json()
    assert second["prev"]["slug"] == chapters[0]["slug"]


def test_the_pdfs_stay_with_the_teacher(client_for: Callable[..., TestClient]) -> None:
    assert client_for("sam", "student").get("/api/book").status_code == 403
    assert client_for("tara", "teacher").get("/api/book").status_code == 200


def test_the_approval_and_grant_routes_are_gone(client_for: Callable[..., TestClient]) -> None:
    ada = client_for("ada", "teacher", is_admin=True)
    sam = client_for("sam", "student")
    sam_id = sam.get("/api/auth/me").json()["user"]["id"]
    assert ada.get("/api/approvals").status_code == 404
    assert ada.get(f"/api/students/{sam_id}/grants").status_code == 404


def test_a_new_account_is_written_approved(client_for: Callable[..., TestClient]) -> None:
    """For a build from before approval went away, which still reads the column."""
    client_for("sam", "student")
    anonymous().post("/api/auth/register", json={"username": "rosa", "name": "Rosa", "password": PASSWORD})
    with db.connect(get_settings()) as conn:
        assert {row[0] for row in conn.execute("SELECT status FROM users")} == {"approved"}
