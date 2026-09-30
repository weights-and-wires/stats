"""The teaching book, homework due dates, and what a change of tier does to a lesson."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import curriculum
from backend.tests.test_curriculum import DEEP, install_content
from backend.tests.test_practice import practice_yaml

CHAPTER = "03-correlation"
OTHER = "04-fitting-a-line"


@pytest.fixture(autouse=True)
def book_content(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    yield install_content(tmp_path, monkeypatch, practice_yaml(6), DEEP)
    curriculum.reload_content()


def core_ids(tier: str = "undergrad") -> list[str]:
    chapter = curriculum.get_chapter(CHAPTER)
    assert chapter is not None
    return [s["id"] for s in curriculum.core_sections(chapter, tier)]


def new_class(client: TestClient, name: str = "Year 12") -> dict:
    response = client.post("/api/classes", json={"name": name, "default_tier": "undergrad"})
    assert response.status_code == 201, response.text
    return response.json()


def test_book_through_a_class(teacher: TestClient) -> None:
    cls = new_class(teacher)
    empty = teacher.get(f"/api/teach/book?class_id={cls['id']}").json()
    assert empty["class"]["id"] == cls["id"]
    assert [c["slug"] for c in empty["chapters"]] == [CHAPTER, OTHER]
    assert empty["coverage"] == {"chapters": 2, "included": 0, "published": 0, "share": 0.0}

    # Including a chapter from the book makes a draft lesson in the class.
    half = core_ids()[: len(core_ids()) // 2]
    made = teacher.post(f"/api/classes/{cls['id']}/lessons", json={"chapter_slug": CHAPTER, "sections": half})
    assert made.status_code == 201 and made.json()["status"] == "draft"
    book = teacher.get(f"/api/teach/book?class_id={cls['id']}").json()
    entry = book["chapters"][0]
    assert [lesson["id"] for lesson in entry["lessons"]] == [made.json()["id"]]
    share = len(half) / len(core_ids())
    assert entry["coverage"] == {"share": round(share, 4), "published": False}
    assert book["coverage"]["included"] == 1 and book["coverage"]["published"] == 0
    assert book["coverage"]["share"] == round(share / 2, 4)

    # Publishing is explicit, and a second lesson with every section raises the share.
    teacher.patch(f"/api/lessons/{made.json()['id']}", json={"status": "planned"})
    teacher.post(f"/api/classes/{cls['id']}/lessons", json={"chapter_slug": CHAPTER})
    book = teacher.get(f"/api/teach/book?class_id={cls['id']}").json()
    assert len(book["chapters"][0]["lessons"]) == 2
    assert book["chapters"][0]["coverage"] == {"share": 1.0, "published": True}
    assert book["coverage"]["share"] == 0.5


def test_book_without_a_class_shows_own_standalone_lessons(client_for: Callable[..., TestClient]) -> None:
    tara, tom = client_for("tara"), client_for("tom")
    cls = new_class(tara)
    tara.post(f"/api/classes/{cls['id']}/lessons", json={"chapter_slug": CHAPTER})
    alone = tara.post("/api/lessons", json={"chapter_slug": OTHER, "status": "draft"}).json()
    tom.post("/api/lessons", json={"chapter_slug": OTHER})
    book = tara.get("/api/teach/book").json()
    assert book["class"] is None
    assert book["chapters"][0]["lessons"] == []
    assert [lesson["id"] for lesson in book["chapters"][1]["lessons"]] == [alone["id"]]
    # Another teacher's class is as good as missing.
    assert tom.get(f"/api/teach/book?class_id={cls['id']}").status_code == 404


def test_book_is_for_teachers(student: TestClient) -> None:
    assert student.get("/api/teach/book").status_code == 403


def test_homework_due_date(client_for: Callable[..., TestClient]) -> None:
    tara, sam = client_for("tara"), client_for("sam", "student")
    lesson = tara.post("/api/lessons", json={"chapter_slug": CHAPTER, "due_on": "2026-10-09"}).json()
    assert lesson["due_on"] == "2026-10-09"
    assert tara.patch(f"/api/lessons/{lesson['id']}", json={"due_on": "2026-10-9"}).status_code == 422
    sam.post("/api/join", json={"code": lesson["share_code"]})
    assert sam.get(f"/api/lessons/{lesson['id']}").json()["due_on"] == "2026-10-09"
    assert tara.get("/api/lessons").json()[0]["due_on"] == "2026-10-09"
    copy = tara.post(f"/api/lessons/{lesson['id']}/duplicate", json={}).json()
    assert copy["due_on"] == "2026-10-09" and copy["status"] == "draft"
    cleared = tara.patch(f"/api/lessons/{lesson['id']}", json={"due_on": ""}).json()
    assert cleared["due_on"] is None


def test_a_new_tier_drops_the_old_tiers_refs(teacher: TestClient) -> None:
    lesson = teacher.post(
        "/api/lessons",
        json={
            "chapter_slug": CHAPTER,
            "tier": "undergrad",
            "problems": ["undergrad:classwork:0", "school:homework:0"],
            "practice": ["undergrad:practice:2"],
            "hidden_slides": ["lecture:covariance", "lecture:title"],
        },
    ).json()
    moved = teacher.patch(f"/api/lessons/{lesson['id']}", json={"tier": "school"}).json()
    # The school ref stays because the teacher chose it on purpose; the pool
    # lost every ref, so it goes back to the whole pool.
    assert moved["problems"] == ["school:homework:0"]
    assert moved["practice"] is None
    school_slides = {s["id"] for s in teacher.get(f"/api/chapters/{CHAPTER}/slides?tier=school").json()["slides"]}
    assert set(moved["hidden_slides"]) == {"lecture:covariance", "lecture:title"} & school_slides

    # An empty pool stays empty, and a field the same edit sets wins.
    teacher.patch(f"/api/lessons/{lesson['id']}", json={"tier": "undergrad", "practice": []})
    back = teacher.patch(f"/api/lessons/{lesson['id']}", json={"tier": "school"}).json()
    assert back["practice"] == []
    again = teacher.patch(
        f"/api/lessons/{lesson['id']}", json={"tier": "undergrad", "problems": ["school:classwork:0"]}
    ).json()
    assert again["problems"] == ["school:classwork:0"]
