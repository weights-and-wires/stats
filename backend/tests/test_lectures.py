"""Lecture manifests, the lecture routes, every tier's slides, and a lesson's deck."""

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
    assert body["slides"] == [
        {"slug": CHAPTER, "tier": "school", "count": 3, "deck": False},
        {"slug": CHAPTER, "tier": "undergrad", "count": 9, "deck": True},
        {"slug": CHAPTER, "tier": "postgrad", "count": 3, "deck": True},
    ]

    one = client.get(f"/api/lectures/{CHAPTER}/undergrad")
    assert one.status_code == 200 and len(one.json()["sections"]) == 4
    assert client.get(f"/api/lectures/{CHAPTER}/postgrad").status_code == 404
    assert client.get("/api/lectures/nope/school").status_code == 404


UNDERGRAD_DECK = [
    "deck:title",
    "deck:section-introduction",
    "deck:why",
    "deck:section-measuring",
    "deck:covariance-first",
    "deck:scaling",
    "deck:bounds-slide",
    "deck:section-summary",
    "deck:remember",
]


def test_chapter_slides_come_from_the_deck() -> None:
    client = TestClient(app)
    deck = client.get(f"/api/chapters/{CHAPTER}/slides", params={"tier": "undergrad"}).json()
    # The lecture still comes with the deck, so a slide can play its stretch.
    assert deck["lecture"]["version"] == "fixture0001"
    assert [s["id"] for s in deck["slides"]] == UNDERGRAD_DECK
    by_id = {s["id"]: s for s in deck["slides"]}

    title = by_id["deck:title"]
    assert title["kind"] == "title" and title["title"] == "Correlation"
    assert title["body"] == "One number for a straight-line pattern"
    assert title["notes"] == "Open with the scatter plot."

    divider = by_id["deck:section-measuring"]
    assert divider["kind"] == "section" and divider["section"] == "Measuring" and divider["subsection"] is None

    assert by_id["deck:why"]["book_section"] == "s-covariance-and-the-correlation-coefficient"
    assert by_id["deck:scaling"] == {
        "id": "deck:scaling",
        "kind": "slide",
        "title": "Scaling it",
        "body": "> [!QUESTION] Why divide by the standard deviations?\n> It removes the units.",
        "notes": "Divide out the units.",
        "image": None,
        "start": 30.0,
        "end": 60.0,
        "book_section": None,
        "section": "Measuring",
        "subsection": "From covariance",
        "video": "covariance",
    }
    assert (by_id["deck:bounds-slide"]["start"], by_id["deck:bounds-slide"]["end"]) == (60.0, 90.0)
    # A `video` that names no lecture section plays nothing.
    remember = by_id["deck:remember"]
    assert (remember["start"], remember["end"], remember["video"]) == (None, None, None)


def test_a_deck_needs_no_lecture() -> None:
    client = TestClient(app)
    deck = client.get(f"/api/chapters/{CHAPTER}/slides", params={"tier": "postgrad"}).json()
    assert deck["lecture"] is None
    assert [s["id"] for s in deck["slides"]] == ["deck:title", "deck:section-introduction", "deck:rho"]
    # With no subtitle, the title slide's body is the chapter's question.
    chapter = client.get(f"/api/chapters/{CHAPTER}").json()
    assert deck["slides"][0]["body"] == chapter["question"]
    assert all(s["start"] is None for s in deck["slides"])


def test_a_tier_without_a_deck_falls_back_to_the_lecture() -> None:
    client = TestClient(app)
    deck = client.get(f"/api/chapters/{CHAPTER}/slides", params={"tier": "school"}).json()
    assert [s["id"] for s in deck["slides"]] == ["lecture:title", "lecture:scatter", "lecture:formula"]
    slide = deck["slides"][1]
    assert slide["kind"] == "lecture" and slide["image"].endswith("slides/02-scatter.webp")
    assert (slide["start"], slide["end"]) == (30.0, 60.0) and slide["notes"]
    assert slide["video"] == "scatter" and slide["section"] is None

    # Research never has slides.
    empty = client.get(f"/api/chapters/{CHAPTER}/slides", params={"tier": "research"}).json()
    assert empty["lecture"] is None and empty["slides"] == []
    assert client.get(f"/api/chapters/{CHAPTER}/slides", params={"tier": "nope"}).status_code == 404
    assert client.get("/api/chapters/nope/slides").status_code == 404


def test_a_deck_that_does_not_parse_is_skipped() -> None:
    client = TestClient(app)
    # 04-fitting-a-line's fixture deck has no title, and the chapter has no lecture.
    deck = client.get("/api/chapters/04-fitting-a-line/slides", params={"tier": "undergrad"}).json()
    assert deck["slides"] == []


def test_chapter_payload_carries_every_tiers_slides() -> None:
    client = TestClient(app)
    chapter = client.get(f"/api/chapters/{CHAPTER}").json()
    assert set(chapter["slides"]) == {"school", "undergrad", "postgrad"}
    assert [s["id"] for s in chapter["slides"]["undergrad"]] == UNDERGRAD_DECK
    assert chapter["slides"]["school"][0]["kind"] == "lecture"


def test_overview_counts_deck_slides(teacher: TestClient) -> None:
    overview = teacher.get("/api/teach/overview").json()
    tiers = next(c for c in overview["chapters"] if c["slug"] == CHAPTER)["tiers"]
    assert (tiers["school"]["slides"], tiers["undergrad"]["slides"], tiers["postgrad"]["slides"]) == (3, 9, 3)
    assert (tiers["school"]["deck"], tiers["undergrad"]["deck"], tiers["postgrad"]["deck"]) == (False, True, True)


def test_lesson_deck_places_custom_slides_and_hides() -> None:
    deck = lectures.lesson_deck(
        CHAPTER,
        "school",
        hidden=["lecture:scatter"],
        extra=[
            {"id": "custom-a", "title": "Mine", "body": "$x$", "notes": "", "after": "lecture:scatter"},
            {"id": "custom-b", "title": "Last", "body": "Bye", "notes": "", "after": None},
            {"id": "custom-c", "title": "Lost", "body": "?", "notes": "", "after": "s-from-the-old-deck"},
        ],
    )
    # The custom slide anchored to a hidden slide keeps that slide's place.
    assert [s["id"] for s in deck] == [
        "lecture:title", "custom-a", "lecture:formula", "custom-b", "custom-c",
    ]
    only_custom = lectures.lesson_deck("04-fitting-a-line", "undergrad", [], [{"id": "custom-a", "title": "Mine"}])
    assert [s["kind"] for s in only_custom] == ["custom"]


def test_lesson_deck_reads_old_lecture_ids_against_the_deck() -> None:
    deck = lectures.lesson_deck(
        CHAPTER,
        "undergrad",
        # A lesson saved before the tier had a deck: its lecture ids hide nothing.
        hidden=["lecture:covariance", "deck:why"],
        extra=[
            # Follows the last deck slide that plays the covariance section.
            {"id": "custom-a", "title": "Old", "after": "lecture:covariance"},
            # No deck slide plays the title section, so it goes at the end.
            {"id": "custom-b", "title": "Lost", "after": "lecture:title"},
            {"id": "custom-c", "title": "New", "after": "deck:section-introduction"},
        ],
    )
    ids = [s["id"] for s in deck]
    assert ids == [
        "deck:title",
        "deck:section-introduction",
        "custom-c",
        "deck:section-measuring",
        "deck:covariance-first",
        "deck:scaling",
        "custom-a",
        "deck:bounds-slide",
        "deck:section-summary",
        "deck:remember",
        "custom-b",
    ]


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
            "hidden_slides": ["deck:bounds-slide", "lecture:summary"],
            "extra_slides": [{"title": "Quiz", "body": "$r$?", "notes": "Answer: 1", "after": "deck:title"}],
        },
    )
    assert edited.status_code == 200, edited.text
    # Ids that name no slide are stored as given, so a lesson always saves.
    assert edited.json()["hidden_slides"] == ["deck:bounds-slide", "lecture:summary"]
    assert sam.post("/api/join", json={"code": lesson["share_code"]}).status_code == 200

    teacher_deck = tara.get(f"/api/lessons/{lesson['id']}/slides").json()
    assert [s["kind"] for s in teacher_deck["slides"]][:3] == ["title", "custom", "section"]
    assert "deck:bounds-slide" not in [s["id"] for s in teacher_deck["slides"]]
    assert len(teacher_deck["slides"]) == 9
    assert teacher_deck["slides"][1]["notes"] == "Answer: 1"
    assert teacher_deck["teacher_notes"] == "Ask about outliers."
    assert teacher_deck["lecture"]["tier"] == "undergrad"

    student_deck = sam.get(f"/api/lessons/{lesson['id']}/slides").json()
    assert [s["id"] for s in student_deck["slides"]] == [s["id"] for s in teacher_deck["slides"]]
    assert all(s["notes"] == "" for s in student_deck["slides"]) and student_deck["teacher_notes"] == ""

    progress = sam.get(f"/api/lessons/{lesson['id']}").json()["progress"]
    assert progress["slides_total"] == 9


def test_slide_ids_accept_lecture_ids_only_in_shape(teacher: TestClient) -> None:
    lesson = teacher.post("/api/lessons", json={"chapter_slug": CHAPTER, "tier": "undergrad"}).json()
    url = f"/api/lessons/{lesson['id']}"
    assert teacher.patch(url, json={"hidden_slides": ["lecture:title", "deck:why"]}).status_code == 200
    assert teacher.patch(url, json={"hidden_slides": ["lecture title"]}).status_code == 422


def test_reload_lectures_reloads_the_decks(monkeypatch, tmp_path) -> None:  # type: ignore[no-untyped-def]
    from backend.app import decks

    assert lectures.slide_ids(CHAPTER, "postgrad") == {"deck:title", "deck:section-introduction", "deck:rho"}
    (tmp_path / CHAPTER).mkdir()
    (tmp_path / CHAPTER / "postgrad.md").write_text("---\ntitle: New\n---\n", encoding="utf-8")
    monkeypatch.setattr(decks, "_slides_dir", lambda: tmp_path)
    assert "deck:rho" in lectures.slide_ids(CHAPTER, "postgrad")
    lectures.reload_lectures()
    assert lectures.slide_ids(CHAPTER, "postgrad") == {"deck:title"}
