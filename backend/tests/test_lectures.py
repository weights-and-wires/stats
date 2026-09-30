"""Lecture manifests, the lecture routes, and a lesson's deck built from a lecture."""

from __future__ import annotations

from collections.abc import Callable

from fastapi.testclient import TestClient

from backend.app import lectures
from backend.app.main import app

CHAPTER = "03-correlation"
BASE = "https://stats-media.ifkash.dev/lectures/03-correlation/undergrad/fixture0001/"


def test_manifest_paths_resolve_against_the_base_url() -> None:
    lecture = lectures.get_lecture(CHAPTER, "undergrad")
    assert lecture is not None
    assert lecture["video"]["src"] == BASE + "lecture.mp4"
    assert lecture["video"]["poster"] == BASE + "poster.webp"
    assert lecture["captions"] == BASE + "captions.vtt"
    first = lecture["sections"][0]
    assert first == {
        "id": "title",
        "title": "Correlation",
        "start": 0.0,
        "end": 30.0,
        "image": BASE + "slides/01-title.webp",
        "notes": "Narration for correlation.",
        "book_section": None,
    }
    assert lectures.get_lecture(CHAPTER, "postgrad") is None


def test_parse_manifest_is_defensive() -> None:
    assert lectures.parse_manifest([], "x", "school") is None
    assert lectures.parse_manifest({"video": {"src": "a.mp4"}}, "x", "school") is None
    parsed = lectures.parse_manifest(
        {
            "slug": "somewhere-else",
            "base_url": "https://media.example/x",
            "video": {"src": "a.mp4", "duration": 50},
            "sections": [
                {"id": "a", "title": "A", "start": 10, "end": 5},
                {"id": "a", "title": "Repeat"},
                {"title": "No id"},
                {"id": "b", "title": "B", "start": 40, "end": 90, "book_section": "s-x"},
            ],
        },
        "01-real",
        "school",
    )
    assert parsed is not None
    # The directory decides the slug, and a base without a slash gets one.
    assert parsed["slug"] == "01-real" and parsed["video"]["src"] == "https://media.example/x/a.mp4"
    assert [(s["id"], s["start"], s["end"]) for s in parsed["sections"]] == [("a", 10.0, 10.0), ("b", 40.0, 50.0)]
    assert parsed["sections"][1]["book_section"] == "s-x"


def test_list_and_get_routes() -> None:
    client = TestClient(app)
    body = client.get("/api/lectures").json()
    assert body["tiers"] == ["school", "undergrad", "postgrad"]
    assert [(e["slug"], e["tier"]) for e in body["lectures"]] == [(CHAPTER, "school"), (CHAPTER, "undergrad")]
    entry = body["lectures"][1]
    assert entry["duration"] == 120.0 and entry["sections"] == 4 and entry["chapter_title"] == "Correlation"
    assert entry["poster"] == BASE + "poster.webp"

    one = client.get(f"/api/lectures/{CHAPTER}/undergrad")
    assert one.status_code == 200 and len(one.json()["sections"]) == 4
    assert client.get(f"/api/lectures/{CHAPTER}/postgrad").status_code == 404
    assert client.get("/api/lectures/nope/school").status_code == 404


def test_chapter_slides_are_the_lecture_sections() -> None:
    client = TestClient(app)
    deck = client.get(f"/api/chapters/{CHAPTER}/slides", params={"tier": "undergrad"}).json()
    assert deck["lecture"]["version"] == "fixture0001"
    assert [s["id"] for s in deck["slides"]] == ["lecture:title", "lecture:covariance", "lecture:bounds", "lecture:summary"]
    slide = deck["slides"][1]
    assert slide["kind"] == "lecture" and slide["image"].endswith("slides/02-covariance.webp")
    assert (slide["start"], slide["end"]) == (30.0, 60.0) and slide["notes"]

    # A tier with no lecture has an honest empty deck, and research never has one.
    for tier in ("postgrad", "research"):
        empty = client.get(f"/api/chapters/{CHAPTER}/slides", params={"tier": tier}).json()
        assert empty["lecture"] is None and empty["slides"] == []
    assert client.get(f"/api/chapters/{CHAPTER}/slides", params={"tier": "nope"}).status_code == 404
    assert client.get("/api/chapters/nope/slides").status_code == 404


def test_lesson_deck_places_custom_slides_and_hides() -> None:
    deck = lectures.lesson_deck(
        CHAPTER,
        "undergrad",
        hidden=["lecture:covariance"],
        extra=[
            {"id": "custom-a", "title": "Mine", "body": "$x$", "notes": "", "after": "lecture:covariance"},
            {"id": "custom-b", "title": "Last", "body": "Bye", "notes": "", "after": None},
            {"id": "custom-c", "title": "Lost", "body": "?", "notes": "", "after": "s-from-the-old-deck"},
        ],
    )
    # The custom slide anchored to a hidden slide keeps that slide's place.
    assert [s["id"] for s in deck] == [
        "lecture:title", "custom-a", "lecture:bounds", "lecture:summary", "custom-b", "custom-c",
    ]
    only_custom = lectures.lesson_deck(CHAPTER, "postgrad", [], [{"id": "custom-a", "title": "Mine"}])
    assert [s["kind"] for s in only_custom] == ["custom"]


def test_lesson_slides_route_hides_notes_from_students(client_for: Callable[..., TestClient]) -> None:
    tara = client_for("tara")
    sam = client_for("sam", "student")
    lesson = tara.post(
        "/api/lessons",
        json={"chapter_slug": CHAPTER, "tier": "undergrad", "teacher_notes": "Ask about outliers."},
    ).json()
    edited = tara.patch(
        f"/api/lessons/{lesson['id']}",
        json={
            "hidden_slides": ["lecture:bounds"],
            "extra_slides": [{"title": "Quiz", "body": "$r$?", "notes": "Answer: 1", "after": "lecture:title"}],
        },
    )
    assert edited.status_code == 200, edited.text
    assert sam.post("/api/join", json={"code": lesson["share_code"]}).status_code == 200

    teacher_deck = tara.get(f"/api/lessons/{lesson['id']}/slides").json()
    assert [s["kind"] for s in teacher_deck["slides"]] == ["lecture", "custom", "lecture", "lecture"]
    assert teacher_deck["slides"][1]["notes"] == "Answer: 1"
    assert teacher_deck["teacher_notes"] == "Ask about outliers."
    assert teacher_deck["lecture"]["tier"] == "undergrad"

    student_deck = sam.get(f"/api/lessons/{lesson['id']}/slides").json()
    assert [s["id"] for s in student_deck["slides"]] == [s["id"] for s in teacher_deck["slides"]]
    assert all(s["notes"] == "" for s in student_deck["slides"]) and student_deck["teacher_notes"] == ""

    progress = sam.get(f"/api/lessons/{lesson['id']}").json()["progress"]
    assert progress["slides_total"] == 4


def test_slide_ids_accept_lecture_ids_only_in_shape(teacher: TestClient) -> None:
    lesson = teacher.post("/api/lessons", json={"chapter_slug": CHAPTER, "tier": "undergrad"}).json()
    url = f"/api/lessons/{lesson['id']}"
    assert teacher.patch(url, json={"hidden_slides": ["lecture:title"]}).status_code == 200
    assert teacher.patch(url, json={"hidden_slides": ["lecture title"]}).status_code == 422
