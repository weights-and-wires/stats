"""Share codes, joining, standalone lessons, and who sees which lesson."""

from __future__ import annotations

from collections.abc import Callable

from fastapi.testclient import TestClient

from backend.app.main import app

CHAPTER = "03-correlation"

# The fields of `Lesson`, `StudentLesson`, and `LessonProgress` in frontend/src/lib/api.ts.
LESSON_FIELDS = {
    "id", "class_id", "class_name", "share_code", "share_url", "audience", "members", "progress_summary",
    "position", "title", "chapter_slug", "chapter_title", "tier", "scheduled_on", "due_on", "duration_minutes", "status",
    "objectives", "teacher_notes", "student_notes", "sections", "problems", "practice", "practice_visible",
    "practice_more", "hidden_slides", "extra_slides", "tailoring", "done",
}
STUDENT_LESSON_FIELDS = {
    "id", "class_id", "class_name", "teacher_name", "slides_url", "progress", "position", "title",
    "chapter_slug", "chapter_title", "tier", "scheduled_on", "due_on", "duration_minutes", "status", "objectives",
    "student_notes", "note", "sections", "problems", "practice", "practice_visible", "practice_more", "done",
}
PROGRESS_FIELDS = {
    "percent", "state", "needs_help", "sections_total", "problems_total", "practice_total", "practice_required",
    "practice_done", "sections_done", "problems",
    "slides_seen", "slides_total", "first_opened_at", "last_opened_at", "completed_at", "last_activity_at",
}
SUMMARY_FIELDS = {"students", "not_started", "in_progress", "completed", "needs_help", "average_percent"}


def me(client: TestClient) -> int:
    return client.get("/api/auth/me").json()["user"]["id"]


def new_class(client: TestClient, name: str = "Stats 101") -> dict:
    response = client.post("/api/classes", json={"name": name})
    assert response.status_code == 201, response.text
    return response.json()


def new_lesson(client: TestClient, **body: object) -> dict:
    response = client.post("/api/lessons", json={"chapter_slug": CHAPTER, **body})
    assert response.status_code == 201, response.text
    return response.json()


def visible(client: TestClient) -> list[int]:
    return [lesson["id"] for lesson in client.get("/api/me/lessons").json()]


def test_join_preview_is_public_and_minimal(teacher: TestClient) -> None:
    cls = new_class(teacher)
    lesson = new_lesson(teacher, class_id=cls["id"], title="Scatter plots", tier="postgrad")
    public = TestClient(app)
    code = lesson["share_code"]
    preview = public.get(f"/api/join/{code[:3].lower()}-{code[3:]}")
    assert preview.status_code == 200
    assert preview.json() == {
        "kind": "lesson",
        "code": code,
        "title": "Scatter plots",
        "teacher_name": "tara",
        "chapter_title": "Correlation",
        "tier": "postgrad",
        "class_name": "Stats 101",
    }
    klass = public.get(f"/api/join/{cls['join_code']}").json()
    assert klass == {
        "kind": "class",
        "code": cls["join_code"],
        "title": "Stats 101",
        "teacher_name": "tara",
        "chapter_title": None,
        "tier": None,
        "class_name": "Stats 101",
    }
    assert public.get("/api/join/ZZZZZZ").status_code == 404


def test_join_by_class_code(teacher: TestClient, student: TestClient) -> None:
    cls = new_class(teacher)
    planned = teacher.post(f"/api/classes/{cls['id']}/lessons", json={"chapter_slug": CHAPTER, "status": "planned"})
    result = student.post("/api/join", json={"code": f" {cls['join_code'].lower()} "})
    assert result.status_code == 200
    body = result.json()
    assert body["kind"] == "class" and body["pending"] is False and body["lesson"] is None
    assert body["class"]["id"] == cls["id"] and "join_code" not in body["class"]
    assert body["class"]["lessons"] == 1
    # Joining again changes nothing.
    assert student.post("/api/join", json={"code": cls["join_code"]}).json() == body
    assert visible(student) == [planned.json()["id"]]


def test_join_by_lesson_code(client_for: Callable[..., TestClient]) -> None:
    tara = client_for("tara")
    sam = client_for("sam", "student")
    cls = new_class(tara)
    lesson = new_lesson(tara, class_id=cls["id"], audience="selected")
    assert lesson["status"] == "planned" and lesson["audience"] == "selected"
    result = sam.post("/api/join", json={"code": lesson["share_code"]}).json()
    assert result["kind"] == "lesson" and result["pending"] is False and result["class"] is None
    assert result["lesson"]["id"] == lesson["id"]
    assert set(lesson) == LESSON_FIELDS and set(lesson["progress_summary"]) == SUMMARY_FIELDS
    assert set(result["lesson"]) == STUDENT_LESSON_FIELDS
    assert set(result["lesson"]["progress"]) == PROGRESS_FIELDS
    assert result["lesson"]["teacher_name"] == "tara"
    assert result["lesson"]["slides_url"] == f"/learn/lessons/{lesson['id']}/slides"
    assert sam.post("/api/join", json={"code": lesson["share_code"]}).json() == result
    # A lesson code never enrolls the student in the class.
    assert sam.get("/api/classes").json() == []
    assert sam.get(f"/api/classes/{cls['id']}").status_code == 404
    assert tara.get(f"/api/classes/{cls['id']}").json()["students"] == []
    assert [m["username"] for m in tara.get(f"/api/lessons/{lesson['id']}").json()["members"]] == ["sam"]
    assert visible(sam) == [lesson["id"]]


def test_joining_a_draft_is_pending(teacher: TestClient, student: TestClient) -> None:
    cls = new_class(teacher)
    draft = teacher.post(f"/api/classes/{cls['id']}/lessons", json={"chapter_slug": CHAPTER}).json()
    assert draft["status"] == "draft" and len(draft["share_code"]) == 6
    result = student.post("/api/join", json={"code": draft["share_code"]}).json()
    assert result == {"kind": "lesson", "pending": True, "class": None, "lesson": None}
    assert visible(student) == []
    assert student.get(f"/api/lessons/{draft['id']}").status_code == 404
    teacher.patch(f"/api/lessons/{draft['id']}", json={"status": "planned"})
    assert visible(student) == [draft["id"]]


def test_teachers_cannot_join(client_for: Callable[..., TestClient]) -> None:
    tara = client_for("tara")
    tom = client_for("tom")
    cls = new_class(tara)
    response = tom.post("/api/join", json={"code": cls["join_code"]})
    assert response.status_code == 403
    assert response.json() == {"detail": "Teachers can't join a class or lesson"}
    assert client_for("sam", "student").post("/api/join", json={"code": "ZZZZZZ"}).status_code == 404
    assert TestClient(app, headers={"X-Requested-With": "stats"}).post("/api/join", json={"code": "x"}).status_code == 401


def test_class_and_selected_audiences(client_for: Callable[..., TestClient]) -> None:
    tara = client_for("tara")
    sam = client_for("sam", "student")
    kim = client_for("kim", "student")
    cls = new_class(tara)
    for student in (sam, kim):
        student.post("/api/join", json={"code": cls["join_code"]})
    everyone = new_lesson(tara, class_id=cls["id"])
    assert everyone["audience"] == "class"
    chosen = new_lesson(tara, class_id=cls["id"], member_ids=[me(sam)])
    assert chosen["audience"] == "selected"
    assert [m["id"] for m in chosen["members"]] == [me(sam)]

    assert visible(sam) == [everyone["id"], chosen["id"]]
    assert visible(kim) == [everyone["id"]]
    assert kim.get(f"/api/lessons/{chosen['id']}").status_code == 404
    assert kim.get(f"/api/lessons/{chosen['id']}/slides").status_code == 404
    assert sam.get(f"/api/lessons/{chosen['id']}/slides").status_code == 200

    # Switching to the whole class reaches kim too, and back again hides it.
    tara.patch(f"/api/lessons/{chosen['id']}", json={"audience": "class"})
    assert visible(kim) == [everyone["id"], chosen["id"]]
    tara.patch(f"/api/lessons/{chosen['id']}", json={"audience": "selected"})
    assert visible(kim) == [everyone["id"]]

    # Replacing the members moves the lesson from sam to kim.
    updated = tara.put(f"/api/lessons/{chosen['id']}/members", json={"user_ids": [me(kim)]})
    assert [m["id"] for m in updated.json()["members"]] == [me(kim)]
    assert visible(sam) == [everyone["id"]]
    assert visible(kim) == [everyone["id"], chosen["id"]]

    # A skip hides even a lesson the student is a member of.
    tara.put(f"/api/lessons/{chosen['id']}/tailoring/{me(kim)}", json={"skip": True})
    assert visible(kim) == [everyone["id"]]


def test_standalone_lessons(client_for: Callable[..., TestClient]) -> None:
    tara = client_for("tara")
    sam = client_for("sam", "student")
    kim = client_for("kim", "student")
    cls = new_class(tara)
    sam.post("/api/join", json={"code": cls["join_code"]})
    kim.post("/api/join", json={"code": cls["join_code"]})

    solo = new_lesson(tara, member_ids=[me(sam)], title="Just for Sam", tier="school")
    assert solo["class_id"] is None and solo["class_name"] is None
    assert solo["audience"] == "selected" and solo["position"] == 0
    assert solo["share_url"] == f"http://localhost:5173/join/{solo['share_code']}"
    assert solo["progress_summary"]["students"] == 1
    assert tara.post("/api/lessons", json={"chapter_slug": CHAPTER, "audience": "class"}).status_code == 422

    mine = sam.get(f"/api/lessons/{solo['id']}").json()
    assert mine["class_id"] is None and mine["class_name"] is None and mine["tier"] == "school"
    assert visible(kim) == []
    assert sam.get(f"/api/lessons/{solo['id']}/slides").json()["tier"] == "school"

    # Tailoring, progress, duplicating, and deleting all work without a class.
    assert tara.put(f"/api/lessons/{solo['id']}/tailoring/{me(sam)}", json={"note": "Hi"}).status_code == 200
    assert tara.put(f"/api/lessons/{solo['id']}/tailoring/{me(kim)}", json={"note": "Hi"}).status_code == 404
    assert sam.get(f"/api/lessons/{solo['id']}").json()["note"] == "Hi"
    assert sam.put(f"/api/lessons/{solo['id']}/progress", json={"done": True}).json()["done"] is True
    assert tara.get(f"/api/lessons/{solo['id']}").json()["done"] == 1
    copy = tara.post(f"/api/lessons/{solo['id']}/duplicate", json={})
    assert copy.status_code == 201
    copied = copy.json()
    assert copied["class_id"] is None and copied["members"] == [] and copied["share_code"] != solo["share_code"]

    # Moving a class lesson out of its class keeps only its members' progress.
    shared = new_lesson(tara, class_id=cls["id"])
    for student in (sam, kim):
        student.put(f"/api/lessons/{shared['id']}/progress", json={"done": True})
    tara.put(f"/api/lessons/{shared['id']}/members", json={"user_ids": [me(sam)]})
    moved = tara.patch(f"/api/lessons/{shared['id']}", json={"class_id": None}).json()
    assert moved["class_id"] is None and moved["audience"] == "selected" and moved["done"] == 1
    assert shared["id"] not in [l["id"] for l in tara.get(f"/api/classes/{cls['id']}").json()["lessons"]]
    assert visible(kim) == []
    assert tara.patch(f"/api/lessons/{shared['id']}", json={"audience": "class"}).status_code == 422
    # And back into the class.
    back = tara.patch(f"/api/lessons/{shared['id']}", json={"class_id": cls["id"], "audience": "class"}).json()
    assert back["class_id"] == cls["id"] and back["class_name"] == "Stats 101"
    assert shared["id"] in visible(kim)

    assert tara.delete(f"/api/lessons/{solo['id']}").status_code == 204
    assert sam.get(f"/api/lessons/{solo['id']}").status_code == 404


def test_members_must_be_linked(client_for: Callable[..., TestClient]) -> None:
    tara = client_for("tara")
    tom = client_for("tom")
    sam = client_for("sam", "student")
    stranger = client_for("zed", "student")
    cls = new_class(tara)
    sam.post("/api/join", json={"code": cls["join_code"]})
    response = tara.post("/api/lessons", json={"chapter_slug": CHAPTER, "member_ids": [me(stranger)]})
    assert response.status_code == 422
    assert tara.post("/api/lessons", json={"chapter_slug": CHAPTER, "member_ids": [me(tom)]}).status_code == 422
    lesson = new_lesson(tara, member_ids=[me(sam), me(sam)])
    assert len(lesson["members"]) == 1
    assert tara.put(f"/api/lessons/{lesson['id']}/members", json={"user_ids": [me(stranger)]}).status_code == 422
    # A student who joined by link is linked, so they can be kept.
    stranger.post("/api/join", json={"code": lesson["share_code"]})
    kept = tara.put(f"/api/lessons/{lesson['id']}/members", json={"user_ids": [me(stranger)]})
    assert kept.status_code == 200 and [m["username"] for m in kept.json()["members"]] == ["zed"]
    assert tara.put(f"/api/lessons/{lesson['id']}/members", json={"user_ids": []}).json()["members"] == []


def test_create_lesson_in_a_class(teacher: TestClient) -> None:
    cls = teacher.post("/api/classes", json={"name": "Stats 101", "default_tier": "postgrad"}).json()
    lesson = new_lesson(
        teacher,
        class_id=cls["id"],
        title="  Scatter  ",
        scheduled_on="2026-10-05",
        objectives="Read a scatter plot",
        sections=["s-what-you-already-know"],
        status="draft",
    )
    assert lesson["tier"] == "postgrad" and lesson["status"] == "draft" and lesson["title"] == "Scatter"
    assert lesson["class_name"] == "Stats 101" and lesson["sections"] == ["s-what-you-already-know"]
    assert teacher.post("/api/lessons", json={"chapter_slug": "nope"}).status_code == 422
    assert teacher.post("/api/lessons", json={"chapter_slug": CHAPTER, "class_id": 999}).status_code == 404
    assert teacher.post("/api/lessons", json={"chapter_slug": CHAPTER, "sections": ["s-nope"]}).status_code == 422


def test_lesson_list_and_share_code(client_for: Callable[..., TestClient]) -> None:
    tara = client_for("tara")
    tom = client_for("tom")
    ada = client_for("ada", "teacher", is_admin=True)
    sam = client_for("sam", "student")
    cls = new_class(tara)
    first = tara.post(f"/api/classes/{cls['id']}/lessons", json={"chapter_slug": CHAPTER}).json()
    second = new_lesson(tara)
    listed = tara.get("/api/lessons").json()
    assert [l["id"] for l in listed] == [second["id"], first["id"]]
    assert set(listed[0]) == {
        "id", "title", "chapter_slug", "chapter_title", "tier", "status", "scheduled_on", "due_on", "class_id",
        "class_name", "audience", "share_code", "share_url", "members", "progress_summary",
        "created_at", "updated_at",
    }
    assert listed[1]["class_name"] == "Stats 101"
    assert tom.get("/api/lessons").json() == []
    assert len(ada.get("/api/lessons").json()) == 2
    assert sam.get("/api/lessons").status_code == 403

    codes = {cls["join_code"], first["share_code"], second["share_code"]}
    assert len(codes) == 3
    rotated = tara.post(f"/api/lessons/{second['id']}/share-code").json()["share_code"]
    assert rotated != second["share_code"]
    assert TestClient(app).get(f"/api/join/{second['share_code']}").status_code == 404
    assert sam.post("/api/join", json={"code": rotated}).json()["lesson"]["id"] == second["id"]


def test_other_teachers_get_404(client_for: Callable[..., TestClient]) -> None:
    tara = client_for("tara")
    tom = client_for("tom")
    sam = client_for("sam", "student")
    lesson = new_lesson(tara)
    sam.post("/api/join", json={"code": lesson["share_code"]})
    lid = lesson["id"]
    assert tom.get(f"/api/lessons/{lid}").status_code == 404
    assert tom.put(f"/api/lessons/{lid}/members", json={"user_ids": []}).status_code == 404
    assert tom.post(f"/api/lessons/{lid}/share-code").status_code == 404
    assert tom.get(f"/api/lessons/{lid}/progress").status_code == 404
    assert tom.patch(f"/api/lessons/{lid}", json={"title": "Mine"}).status_code == 404
    assert tom.get(f"/api/students/{me(sam)}").status_code == 404
    assert tom.get("/api/students").json() == []
    assert sam.put(f"/api/lessons/{lid}/members", json={"user_ids": []}).status_code == 403
