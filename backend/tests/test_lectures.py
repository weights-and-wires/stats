"""Lecture manifests, the lecture routes, both sets of a tier's slides, and a lesson's deck."""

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


def test_list_and_get_routes(teacher: TestClient) -> None:
    assert TestClient(app).get("/api/lectures").status_code == 401
    assert TestClient(app).get(f"/api/lectures/{CHAPTER}/undergrad").status_code == 401
    client = teacher
    body = client.get("/api/lectures").json()
    assert body["tiers"] == ["school", "undergrad", "postgrad"]
    assert [(e["slug"], e["tier"]) for e in body["lectures"]] == [(CHAPTER, "school"), (CHAPTER, "undergrad")]
    entry = body["lectures"][1]
    assert entry["duration"] == 120.0 and entry["sections"] == 4 and entry["chapter_title"] == "Correlation"
    assert entry["poster"] == BASE + "poster.webp"
    # Only the student slides are listed: the postgraduate tier has a deck
    # but no lecture, so it has no student slides.
    assert body["slides"] == [
        {"slug": CHAPTER, "tier": "school", "count": 3},
        {"slug": CHAPTER, "tier": "undergrad", "count": 4},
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
UNDERGRAD_LECTURE = ["lecture:title", "lecture:covariance", "lecture:bounds", "lecture:summary"]


def test_readers_of_the_chapter_get_the_student_slides(teacher: TestClient, student: TestClient) -> None:
    url = f"/api/chapters/{CHAPTER}/slides"
    assert TestClient(app).get(url, params={"tier": "undergrad"}).status_code == 401
    for client in (teacher, student):
        deck = client.get(f"/api/chapters/{CHAPTER}/slides", params={"tier": "undergrad"}).json()
        assert deck["set"] == "student"
        assert [s["id"] for s in deck["slides"]] == UNDERGRAD_LECTURE
        slide = deck["slides"][1]
        assert slide["kind"] == "lecture" and slide["image"] == BASE + "slides/02-covariance.webp"
        assert (slide["start"], slide["end"]) == (30.0, 60.0) and slide["notes"]
        assert slide["video"] == "covariance" and slide["section"] is None
        # Asking for the student set by name gives the same.
        named = client.get(f"/api/chapters/{CHAPTER}/slides", params={"tier": "undergrad", "set": "student"}).json()
        assert named["slides"] == deck["slides"]


def test_only_a_teacher_gets_the_teacher_slides(client_for: Callable[..., TestClient]) -> None:
    params = {"tier": "undergrad", "set": "teacher"}
    url = f"/api/chapters/{CHAPTER}/slides"
    assert TestClient(app).get(url, params=params).status_code == 401
    assert client_for("sam", "student").get(url, params=params).status_code == 403
    assert TestClient(app).get(f"/api/teach/chapters/{CHAPTER}/slides").status_code == 401
    assert client_for("sam", "student").get(f"/api/teach/chapters/{CHAPTER}/slides").status_code == 403
    assert TestClient(app).get(url, params={"tier": "undergrad", "set": "both"}).status_code == 422

    for teacher in (client_for("tara"), client_for("ada", "teacher", is_admin=True)):
        response = teacher.get(url, params=params)
        assert response.status_code == 200
        # No cache may keep a teacher's slides for anybody else.
        assert response.headers["cache-control"] == "private, no-store"
        assert response.json()["set"] == "teacher"
        assert [s["id"] for s in response.json()["slides"]] == UNDERGRAD_DECK
        # The teacher still gets the student set by default.
        student = teacher.get(url, params={"tier": "undergrad"}).json()
        assert [s["id"] for s in student["slides"]] == UNDERGRAD_LECTURE

        both = teacher.get(f"/api/teach/chapters/{CHAPTER}/slides")
        assert both.headers["cache-control"] == "private, no-store"
        assert {tier: [s["id"] for s in slides][:1] for tier, slides in both.json()["slides"].items()} == {
            "undergrad": ["deck:title"],
            "postgrad": ["deck:title"],
        }


def test_teacher_slide_counts_are_for_teachers(client_for: Callable[..., TestClient]) -> None:
    assert TestClient(app).get("/api/teach/slides").status_code == 401
    assert client_for("sam", "student").get("/api/teach/slides").status_code == 403
    response = client_for("tara").get("/api/teach/slides")
    assert response.headers["cache-control"] == "private, no-store"
    assert response.json()["slides"] == [
        {"slug": CHAPTER, "tier": "undergrad", "count": 9},
        {"slug": CHAPTER, "tier": "postgrad", "count": 3},
    ]


def test_teacher_slides_come_from_the_deck(teacher: TestClient) -> None:
    deck = teacher.get(f"/api/chapters/{CHAPTER}/slides", params={"tier": "undergrad", "set": "teacher"}).json()
    # The lecture still comes with the deck, so a slide can play its stretch.
    assert deck["lecture"]["version"] == "fixture0001"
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


def test_a_deck_without_a_lecture_has_no_student_slides(teacher: TestClient) -> None:
    url = f"/api/chapters/{CHAPTER}/slides"
    deck = teacher.get(url, params={"tier": "postgrad", "set": "teacher"}).json()
    assert deck["lecture"] is None
    assert [s["id"] for s in deck["slides"]] == ["deck:title", "deck:section-introduction", "deck:rho"]
    # With no subtitle, the title slide's body is the chapter's question.
    chapter = teacher.get(f"/api/chapters/{CHAPTER}").json()
    assert deck["slides"][0]["body"] == chapter["question"]
    assert all(s["start"] is None for s in deck["slides"])
    # The student set is the honest empty state.
    assert teacher.get(url, params={"tier": "postgrad"}).json()["slides"] == []


def test_a_lecture_without_a_deck_has_no_teacher_slides(teacher: TestClient) -> None:
    url = f"/api/chapters/{CHAPTER}/slides"
    assert teacher.get(url, params={"tier": "school", "set": "teacher"}).json()["slides"] == []
    assert [s["id"] for s in teacher.get(url, params={"tier": "school"}).json()["slides"]] == [
        "lecture:title", "lecture:scatter", "lecture:formula",
    ]

    # Research never has slides.
    empty = teacher.get(url, params={"tier": "research"}).json()
    assert empty["lecture"] is None and empty["slides"] == []
    assert teacher.get(url, params={"tier": "nope"}).status_code == 404
    assert teacher.get("/api/chapters/nope/slides").status_code == 404


def test_a_deck_that_does_not_parse_is_skipped(teacher: TestClient) -> None:
    # 04-fitting-a-line's fixture deck has no title, and the chapter has no lecture.
    deck = teacher.get("/api/chapters/04-fitting-a-line/slides", params={"tier": "undergrad", "set": "teacher"}).json()
    assert deck["slides"] == []


def test_chapter_payload_never_carries_teacher_slides(client_for: Callable[..., TestClient]) -> None:
    tara = client_for("tara")
    sam = client_for("sam", "student")
    payloads = [client.get(f"/api/chapters/{CHAPTER}").json() for client in (sam, tara)]
    # A student gets what a teacher gets, except
    # the problems, since a teacher gets their answers with the chapter.
    assert {**payloads[0], "tiers": None} == {**payloads[1], "tiers": None}
    chapter = payloads[0]
    assert set(chapter["slides"]) == {"school", "undergrad"}
    assert [s["id"] for s in chapter["slides"]["undergrad"]] == UNDERGRAD_LECTURE
    assert "deck:" not in str(chapter["slides"]) and "Divide out the units." not in str(chapter)


def test_overview_counts_both_sets(teacher: TestClient) -> None:
    overview = teacher.get("/api/teach/overview").json()
    tiers = next(c for c in overview["chapters"] if c["slug"] == CHAPTER)["tiers"]
    assert (tiers["school"]["slides"], tiers["undergrad"]["slides"], tiers["postgrad"]["slides"]) == (3, 4, 0)
    assert (
        tiers["school"]["teacher_slides"], tiers["undergrad"]["teacher_slides"], tiers["postgrad"]["teacher_slides"]
    ) == (0, 9, 3)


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



def test_custom_slides_sharing_an_anchor_go_in_server_order() -> None:
    # Each custom slide goes right after its anchor in the order built so
    # far, so the later of two with one anchor comes first, and a custom
    # slide can follow another. The editor's `deckOrder` copies this order.
    deck = lectures.lesson_deck(
        CHAPTER,
        "school",
        hidden=[],
        extra=[
            {"id": "custom-a", "title": "First", "after": "lecture:title"},
            {"id": "custom-b", "title": "Second", "after": "lecture:title"},
            {"id": "custom-c", "title": "After a", "after": "custom-a"},
        ],
    )
    assert [s["id"] for s in deck] == [
        "lecture:title", "custom-b", "custom-a", "custom-c", "lecture:scatter", "lecture:formula",
    ]

EXTRA = [
    # Teacher set: follows the last deck slide that plays the covariance section.
    {"id": "custom-a", "title": "Lecture anchor", "after": "lecture:covariance"},
    # Teacher set: no deck slide plays the title section or one before it, so
    # it goes at the end.
    {"id": "custom-b", "title": "Lost", "after": "lecture:title"},
    # Student set: the divider plays nothing, nor does any slide before it, so
    # it goes at the end.
    {"id": "custom-c", "title": "Divider anchor", "after": "deck:section-introduction"},
    # Student set: follows the lecture section the deck slide plays.
    {"id": "custom-d", "title": "Deck anchor", "after": "deck:bounds-slide"},
    # Student set: the summary divider plays nothing, so it follows the
    # section the nearest earlier deck slide plays, bounds.
    {"id": "custom-e", "title": "Late anchor", "after": "deck:section-summary"},
]
HIDDEN = ["lecture:covariance", "deck:why"]


def test_teacher_lesson_deck_reads_lecture_anchors_against_the_deck() -> None:
    deck = lectures.lesson_deck(CHAPTER, "undergrad", HIDDEN, EXTRA, lectures.TEACHER)
    # The `lecture:` hidden id hides nothing here; `deck:why` is hidden.
    assert [s["id"] for s in deck] == [
        "deck:title",
        "deck:section-introduction",
        "custom-c",
        "deck:section-measuring",
        "deck:covariance-first",
        "deck:scaling",
        "custom-a",
        "deck:bounds-slide",
        "custom-d",
        "deck:section-summary",
        "custom-e",
        "deck:remember",
        "custom-b",
    ]


def test_student_lesson_deck_reads_deck_anchors_against_the_lecture() -> None:
    deck = lectures.lesson_deck(CHAPTER, "undergrad", HIDDEN, EXTRA, lectures.STUDENT)
    # The `deck:` hidden id hides nothing here; `lecture:covariance` is hidden,
    # and the custom slide anchored to it keeps its place.
    assert [s["id"] for s in deck] == [
        "lecture:title",
        "custom-b",
        "custom-a",
        "lecture:bounds",
        "custom-e",
        "custom-d",
        "lecture:summary",
        "custom-c",
    ]


def test_lesson_slides_route_gives_each_role_its_set(client_for: Callable[..., TestClient]) -> None:
    tara = client_for("tara")
    sam = client_for("sam", "student")
    lesson = tara.post(
        "/api/lessons",
        json={"chapter_slug": CHAPTER, "tier": "undergrad", "teacher_notes": "Ask about outliers."},
    ).json()
    edited = tara.patch(
        f"/api/lessons/{lesson['id']}",
        json={
            "hidden_slides": ["deck:bounds-slide", "lecture:summary", "lecture:nothing"],
            "extra_slides": [{"title": "Quiz", "body": "$r$?", "notes": "Answer: 1", "after": "deck:title"}],
        },
    )
    assert edited.status_code == 200, edited.text
    # Ids that name no slide are stored as given, so a lesson always saves.
    assert edited.json()["hidden_slides"] == ["deck:bounds-slide", "lecture:summary", "lecture:nothing"]
    assert sam.post("/api/join", json={"code": lesson["share_code"]}).status_code == 200
    url = f"/api/lessons/{lesson['id']}/slides"

    # A teacher gets the teacher set by default.
    response = tara.get(url)
    assert response.headers["cache-control"] == "private, no-store"
    teacher_deck = response.json()
    assert teacher_deck["set"] == "teacher"
    assert [s["kind"] for s in teacher_deck["slides"]][:3] == ["title", "custom", "section"]
    assert "deck:bounds-slide" not in [s["id"] for s in teacher_deck["slides"]]
    assert len(teacher_deck["slides"]) == 9
    assert teacher_deck["slides"][1]["notes"] == "Answer: 1"
    assert teacher_deck["teacher_notes"] == "Ask about outliers."
    assert teacher_deck["lecture"]["tier"] == "undergrad"

    # And the student set when it asks. The deck's title slide plays no
    # lecture section, so the custom slide anchored to it goes at the end.
    as_student = tara.get(url, params={"set": "student"}).json()
    assert as_student["set"] == "student"
    assert [s["id"] for s in as_student["slides"]] == [
        "lecture:title", "lecture:covariance", "lecture:bounds", teacher_deck["slides"][1]["id"],
    ]

    # A student gets the student set, without notes, and never the teacher set.
    student_deck = sam.get(url).json()
    assert student_deck["set"] == "student"
    assert [s["id"] for s in student_deck["slides"]] == [s["id"] for s in as_student["slides"]]
    assert all(s["notes"] == "" for s in student_deck["slides"]) and student_deck["teacher_notes"] == ""
    assert sam.get(url, params={"set": "student"}).status_code == 200
    assert sam.get(url, params={"set": "teacher"}).status_code == 403

    # Progress counts the student set.
    progress = sam.get(f"/api/lessons/{lesson['id']}").json()["progress"]
    assert progress["slides_total"] == 4


def test_slide_ids_accept_lecture_ids_only_in_shape(teacher: TestClient) -> None:
    lesson = teacher.post("/api/lessons", json={"chapter_slug": CHAPTER, "tier": "undergrad"}).json()
    url = f"/api/lessons/{lesson['id']}"
    assert teacher.patch(url, json={"hidden_slides": ["lecture:title", "deck:why"]}).status_code == 200
    assert teacher.patch(url, json={"hidden_slides": ["lecture title"]}).status_code == 422


def test_reload_lectures_reloads_the_decks(monkeypatch, tmp_path) -> None:  # type: ignore[no-untyped-def]
    from backend.app import decks

    assert lectures.slide_ids(CHAPTER, "postgrad") == {"deck:title", "deck:section-introduction", "deck:rho"}
    # A tier's ids cover both sets.
    assert lectures.slide_ids(CHAPTER, "undergrad") == set(UNDERGRAD_DECK) | set(UNDERGRAD_LECTURE)
    (tmp_path / CHAPTER).mkdir()
    (tmp_path / CHAPTER / "postgrad.md").write_text("---\ntitle: New\n---\n", encoding="utf-8")
    monkeypatch.setattr(decks, "_slides_dir", lambda: tmp_path)
    assert "deck:rho" in lectures.slide_ids(CHAPTER, "postgrad")
    lectures.reload_lectures()
    assert lectures.slide_ids(CHAPTER, "postgrad") == {"deck:title"}


def test_an_extra_lecture_rides_beside_the_tier_lectures(client_for: Callable[..., TestClient]) -> None:
    extras = lectures.chapter_extras(CHAPTER)
    assert list(extras) == ["advanced"]
    assert extras["advanced"]["video"]["duration"] == 1800.0
    # It isn't a tier lecture, so it has no slides and stays out of the tier lists.
    assert lectures.get_lecture(CHAPTER, "advanced") is None
    assert "advanced" not in lectures.chapter_slides(CHAPTER)
    client = client_for("tara")
    listing = client.get("/api/lectures").json()
    assert "advanced" not in {entry["tier"] for entry in listing["lectures"]}
    assert [(entry["slug"], entry["tier"], entry["duration"]) for entry in listing["extras"]] == [
        (CHAPTER, "advanced", 1800.0)
    ]
    chapter = client.get(f"/api/chapters/{CHAPTER}").json()
    assert chapter["extra_lectures"]["advanced"]["sections"][1]["id"] == "recap"
    assert client.get(f"/api/lectures/{CHAPTER}/advanced").json()["tier"] == "advanced"


def test_media_url_moves_the_media_onto_the_site(monkeypatch) -> None:  # type: ignore[no-untyped-def]
    from backend.app.config import get_settings

    monkeypatch.setenv("STATS_MEDIA_URL", "/media/")
    get_settings.cache_clear()
    lectures.reload_lectures()
    lecture = lectures.parse_manifest(
        {"base_url": BASE, "video": {"src": "lecture.mp4", "poster": "https://elsewhere.test/p.webp"}, "captions": "c.vtt"},
        "03-correlation",
        "undergrad",
    )
    assert lecture is not None
    assert lecture["video"]["src"] == "/media/lectures/03-correlation/undergrad/fixture0001/lecture.mp4"
    assert lecture["captions"] == "/media/lectures/03-correlation/undergrad/fixture0001/c.vtt"
    assert lecture["video"]["poster"] == "https://elsewhere.test/p.webp"
