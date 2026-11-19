"""The home page's data: the dashboards' newer parts, the student's course, and the PDF path."""

from __future__ import annotations

import json
from collections.abc import Callable
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import curriculum
from backend.app.config import get_settings

CHAPTER = "03-correlation"
OTHER = "01-what-statistics-answers"


def me(client: TestClient) -> int:
    return client.get("/api/auth/me").json()["user"]["id"]


def lesson(teacher: TestClient, **body: object) -> dict:
    response = teacher.post("/api/lessons", json={"chapter_slug": CHAPTER, **body})
    assert response.status_code == 201, response.text
    return response.json()


def test_course_groups_lessons_by_class_in_teaching_order(client_for: Callable[..., TestClient]) -> None:
    tara = client_for("tara")
    sam = client_for("sam", "student")
    alpha = tara.post("/api/classes", json={"name": "Alpha"}).json()
    beta = tara.post("/api/classes", json={"name": "Beta"}).json()
    for cls in (alpha, beta):
        sam.post("/api/join", json={"code": cls["join_code"]})
    second = lesson(tara, class_id=alpha["id"])
    first = lesson(tara, class_id=alpha["id"], chapter_slug=OTHER)
    tara.post(f"/api/classes/{alpha['id']}/lessons/reorder", json={"order": [first["id"], second["id"]]})
    in_beta = lesson(tara, class_id=beta["id"])
    solo = lesson(tara, member_ids=[me(sam)], chapter_slug=OTHER)
    draft = lesson(tara, class_id=beta["id"], status="draft")

    course = sam.get("/api/me/course").json()
    assert [group["class"] and group["class"]["name"] for group in course["groups"]] == ["Alpha", "Beta", None]
    assert course["groups"][0]["class"] == {"id": alpha["id"], "name": "Alpha", "teacher_name": "tara"}
    assert [[entry["id"] for entry in group["lessons"]] for group in course["groups"]] == [
        [first["id"], second["id"]],
        [in_beta["id"]],
        [solo["id"]],
    ]
    assert draft["id"] not in {entry["id"] for group in course["groups"] for entry in group["lessons"]}
    # Each chapter once, at its first lesson, with every lesson that covers it.
    assert course["chapters"] == [
        {"slug": OTHER, "title": curriculum.get_chapter(OTHER)["title"], "index": 1, "lessons": [first["id"], solo["id"]]},
        {"slug": CHAPTER, "title": curriculum.get_chapter(CHAPTER)["title"], "index": curriculum.get_chapter(CHAPTER)["index"], "lessons": [second["id"], in_beta["id"]]},
    ]

    assert tara.get("/api/me/course").status_code == 403
    assert client_for().get("/api/me/course").status_code == 401


def test_teacher_dashboard_coverage_and_next_lesson(client_for: Callable[..., TestClient]) -> None:
    tara = client_for("tara")
    cls = tara.post("/api/classes", json={"name": "Stats 101"}).json()
    past = lesson(tara, class_id=cls["id"], scheduled_on="2000-01-01")
    upcoming = lesson(tara, class_id=cls["id"], scheduled_on="2999-01-01", chapter_slug=OTHER)
    lesson(tara, class_id=cls["id"], status="draft", chapter_slug="05-probability-as-measure")
    lesson(tara, chapter_slug=OTHER)

    board = tara.get("/api/dashboard").json()
    assert board["next_lesson"]["id"] == upcoming["id"]
    assert [entry["id"] for entry in board["upcoming"]][0] == past["id"]
    total = len(curriculum.load_chapters())
    assert board["coverage"] == [
        {
            "class_id": cls["id"],
            "name": "Stats 101",
            "chapters": [
                {"slug": OTHER, "status": "live"},
                {"slug": CHAPTER, "status": "live"},
                {"slug": "05-probability-as-measure", "status": "draft"},
            ],
            "live": 2,
            "total": total,
        },
        {
            "class_id": None,
            "name": "Standalone lessons",
            "chapters": [{"slug": OTHER, "status": "live"}],
            "live": 1,
            "total": total,
        },
    ]


def test_student_dashboard_due_practice_and_lectures(client_for: Callable[..., TestClient]) -> None:
    tara = client_for("tara")
    sam = client_for("sam", "student")
    cls = tara.post("/api/classes", json={"name": "Stats 101"}).json()
    sam.post("/api/join", json={"code": cls["join_code"]})
    school = lesson(tara, class_id=cls["id"], tier="school", scheduled_on="2000-01-01")
    pool = [f"undergrad:practice:{i}" for i in range(3)]
    undergrad = lesson(
        tara,
        class_id=cls["id"],
        tier="undergrad",
        scheduled_on="2999-01-01",
        practice=pool,
        practice_visible=2,
    )
    tara.patch(f"/api/lessons/{undergrad['id']}", json={"due_on": "2999-01-08"})
    lesson(tara, class_id=cls["id"], tier="postgrad")

    board = sam.get("/api/dashboard").json()
    due = [(item["kind"], item["lesson_id"], item["overdue"]) for item in board["due"]]
    assert due == [("lesson", school["id"], True), ("lesson", undergrad["id"], False), ("homework", undergrad["id"], False)]
    assert board["course"] == {"lessons": 3, "chapters": 1}
    # The fixture has school and undergraduate lectures for the chapter, and no postgraduate one.
    assert sorted(entry["tier"] for entry in board["lectures"]) == ["school", "undergrad"]
    assert set(board["lectures"][0]) >= {"slug", "tier", "poster", "duration", "chapter_title", "lesson_id"}

    # The school and postgraduate lessons ask for five each from their whole pools, the undergraduate one for two of three.
    assert board["practice"] == {"required": 12, "done": 0, "beyond": 0}
    for ref in pool:
        sam.put(f"/api/lessons/{undergrad['id']}/items", json={"kind": "problem", "item": ref, "status": "solved"})
    assert sam.get("/api/dashboard").json()["practice"] == {"required": 12, "done": 2, "beyond": 1}

    # A finished lesson drops out of what's due, and its lecture goes last.
    sam.put(f"/api/lessons/{school['id']}/progress", json={"done": True})
    sam.post(f"/api/lessons/{undergrad['id']}/opened")
    board = sam.get("/api/dashboard").json()
    assert school["id"] not in {item["lesson_id"] for item in board["due"]}
    assert [entry["tier"] for entry in board["lectures"]] == ["undergrad", "school"]


@pytest.fixture
def pdfs(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Path:
    book = tmp_path / "book"
    book.mkdir()
    (book / "stats.pdf").write_bytes(b"%PDF-1.4 test")
    (book / "manifest.json").write_text(
        json.dumps({"built": "2026-01-01", "editions": [{"edition": "complete", "title": "All", "file": "stats.pdf"}]})
    )
    monkeypatch.setenv("STATS_BOOK_DIR", str(book))
    get_settings.cache_clear()
    return book


def test_pdf_editions_live_under_api(pdfs: Path, client_for: Callable[..., TestClient]) -> None:
    # The PDFs hold the whole book, so only a teacher gets them.
    for other in (client_for(), client_for("sam", "student")):
        assert other.get("/api/book").status_code in (401, 403)
        assert other.get("/api/book/stats.pdf").status_code in (401, 403)
    client = client_for("tara")
    editions = client.get("/api/book").json()["editions"]
    assert [edition["url"] for edition in editions] == ["/api/book/stats.pdf"]
    response = client.get("/api/book/stats.pdf")
    assert response.status_code == 200 and response.content.startswith(b"%PDF")
    assert client.get("/api/book/manifest.json").status_code == 404
    assert client.get("/api/book/nope.pdf").status_code == 404
