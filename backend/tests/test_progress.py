"""Progress item by item, the teacher's reports, and both dashboards."""

from __future__ import annotations

from collections.abc import Callable

from fastapi.testclient import TestClient

from backend.app import curriculum, db, progress
from backend.app.config import get_settings

CHAPTER = "03-correlation"


def me(client: TestClient) -> int:
    return client.get("/api/auth/me").json()["user"]["id"]


def chapter() -> dict:
    found = curriculum.get_chapter(CHAPTER)
    assert found is not None
    return found


def setup(client_for: Callable[..., TestClient]) -> tuple[TestClient, TestClient, TestClient, dict]:
    tara = client_for("tara")
    sam = client_for("sam", "student")
    kim = client_for("kim", "student")
    cls = tara.post("/api/classes", json={"name": "Stats 101"}).json()
    for student in (sam, kim):
        assert student.post("/api/join", json={"code": cls["join_code"]}).status_code == 200
    return tara, sam, kim, cls


def mark(client: TestClient, lesson_id: int, kind: str, item: str, status: str | None) -> dict:
    response = client.put(f"/api/lessons/{lesson_id}/items", json={"kind": kind, "item": item, "status": status})
    assert response.status_code == 200, response.text
    return response.json()


def test_rounding_is_half_up() -> None:
    assert progress.round_half_up(12.5) == 13
    assert progress.round_half_up(33.3) == 33
    assert progress.round_half_up(66.7) == 67
    assert progress.average([]) == 0


def test_percent_counts_the_items_the_student_sees(client_for: Callable[..., TestClient]) -> None:
    tara, sam, kim, cls = setup(client_for)
    sections = progress.section_ids(chapter(), "undergrad")[:2]
    problems = ["undergrad:classwork:0", "undergrad:homework:0"]
    lesson = tara.post(
        "/api/lessons",
        json={"chapter_slug": CHAPTER, "class_id": cls["id"], "tier": "undergrad", "sections": sections, "problems": problems, "practice": []},
    ).json()
    lid = lesson["id"]

    start = sam.get(f"/api/lessons/{lid}").json()["progress"]
    assert start["percent"] == 0 and start["state"] == "not_started"
    assert (start["sections_total"], start["problems_total"]) == (2, 2)
    assert start["slides_total"] > 0 and start["last_activity_at"] is None

    opened = sam.post(f"/api/lessons/{lid}/opened").json()
    assert opened["state"] == "in_progress" and opened["first_opened_at"] == opened["last_opened_at"]
    assert mark(sam, lid, "section", sections[0], "done")["percent"] == 25
    assert mark(sam, lid, "problem", problems[0], "solved")["percent"] == 50
    stuck = mark(sam, lid, "problem", problems[1], "stuck")
    assert stuck["percent"] == 50 and stuck["needs_help"] is True
    attempted = mark(sam, lid, "problem", problems[1], "attempted")
    assert attempted["percent"] == 75 and attempted["needs_help"] is False
    assert attempted["sections_done"] == [sections[0]]
    assert attempted["problems"] == {problems[0]: "solved", problems[1]: "attempted"}
    assert mark(sam, lid, "section", sections[0], None)["percent"] == 50

    # Only items the student sees can be marked, with the statuses their kind takes.
    assert sam.put(f"/api/lessons/{lid}/items", json={"kind": "section", "item": "s-nope", "status": "done"}).status_code == 422
    assert sam.put(f"/api/lessons/{lid}/items", json={"kind": "section", "item": sections[1], "status": "solved"}).status_code == 422
    assert sam.put(f"/api/lessons/{lid}/items", json={"kind": "problem", "item": problems[0], "status": "done"}).status_code == 422
    assert sam.put(
        f"/api/lessons/{lid}/items", json={"kind": "problem", "item": "undergrad:homework:1", "status": "solved"}
    ).status_code == 422

    # Narrowing the lesson drops the totals, and the mark on the dropped item.
    narrowed = tara.patch(f"/api/lessons/{lid}", json={"problems": [problems[1]], "sections": [sections[1]]}).json()
    assert narrowed["progress_summary"]["students"] == 2
    now = sam.get(f"/api/lessons/{lid}").json()["progress"]
    assert (now["sections_total"], now["problems_total"], now["percent"]) == (1, 1, 50)

    done = sam.put(f"/api/lessons/{lid}/progress", json={"done": True}).json()
    assert done["done"] is True and done["progress"]["percent"] == 100 and done["progress"]["state"] == "completed"
    assert done["progress"]["completed_at"] == done["progress"]["last_activity_at"]

    summary = tara.get(f"/api/lessons/{lid}").json()["progress_summary"]
    assert summary == {
        "students": 2, "not_started": 1, "in_progress": 0, "completed": 1, "needs_help": 0, "average_percent": 50,
    }


def test_an_empty_lesson_is_zero_or_one_hundred(client_for: Callable[..., TestClient]) -> None:
    tara, sam, _, cls = setup(client_for)
    lesson = tara.post(
        "/api/lessons", json={"chapter_slug": CHAPTER, "class_id": cls["id"], "problems": [], "sections": []}
    ).json()
    got = sam.post(f"/api/lessons/{lesson['id']}/opened").json()
    assert (got["sections_total"], got["problems_total"], got["percent"]) == (0, 0, 0)
    done = sam.put(f"/api/lessons/{lesson['id']}/progress", json={"done": True}).json()["progress"]
    assert done["percent"] == 100


def test_tailored_tier_changes_the_items(client_for: Callable[..., TestClient]) -> None:
    tara, sam, kim, cls = setup(client_for)
    lesson = tara.post("/api/lessons", json={"chapter_slug": CHAPTER, "class_id": cls["id"], "tier": "undergrad"}).json()
    lid = lesson["id"]
    tara.put(
        f"/api/lessons/{lid}/tailoring/{me(sam)}",
        json={"tier": "postgrad", "extra_problems": ["undergrad:homework:0"]},
    )
    theirs = sam.get(f"/api/lessons/{lid}").json()
    assert theirs["tier"] == "postgrad"
    assert theirs["progress"]["sections_total"] == len(progress.section_ids(chapter(), "postgrad"))
    assert theirs["progress"]["problems_total"] == len(curriculum.problem_refs(chapter(), "postgrad")) + 1
    assert kim.get(f"/api/lessons/{lid}").json()["progress"]["problems_total"] == len(
        curriculum.problem_refs(chapter(), "undergrad")
    )
    # The extra problem is sam's to mark, an undergraduate-only one isn't.
    assert mark(sam, lid, "problem", "undergrad:homework:0", "solved")["problems"] == {"undergrad:homework:0": "solved"}
    assert sam.put(
        f"/api/lessons/{lid}/items", json={"kind": "problem", "item": "undergrad:classwork:0", "status": "solved"}
    ).status_code == 422
    assert kim.put(
        f"/api/lessons/{lid}/items", json={"kind": "problem", "item": "undergrad:classwork:0", "status": "stuck"}
    ).status_code == 200

    report = tara.get(f"/api/lessons/{lid}/progress").json()
    assert report["lesson_id"] == lid
    assert [row["student"]["username"] for row in report["students"]] == ["kim", "sam"]
    assert report["students"][0]["progress"]["needs_help"] is True
    refs = [p["ref"] for p in report["items"]["problems"]]
    assert "undergrad:classwork:0" in refs and any(ref.startswith("postgrad:") for ref in refs)
    assert all(p["title"] for p in report["items"]["problems"])
    assert all(s["title"] and s["title"] != s["id"] for s in report["items"]["sections"])
    assert sam.get(f"/api/lessons/{lid}/progress").status_code == 403


def test_another_tier_drops_the_lesson_tiers_refs(client_for: Callable[..., TestClient]) -> None:
    tara, sam, kim, cls = setup(client_for)
    lesson = tara.post(
        "/api/lessons",
        json={
            "chapter_slug": CHAPTER,
            "class_id": cls["id"],
            "tier": "undergrad",
            "problems": ["undergrad:classwork:0", "undergrad:homework:1"],
            "practice": ["undergrad:practice:0", "undergrad:practice:1"],
            "duration_minutes": 50,
        },
    ).json()
    lid = lesson["id"]
    school_problems = curriculum.problem_refs(chapter(), "school")
    school_pool = curriculum.practice_refs(chapter(), "school")

    # One student through tailoring, the other through their default for the class.
    tara.put(f"/api/lessons/{lid}/tailoring/{me(sam)}", json={"tier": "school"})
    tara.patch(f"/api/classes/{cls['id']}/students/{me(kim)}", json={"tier": "school"})
    for student in (sam, kim):
        got = student.get(f"/api/lessons/{lid}").json()
        assert got["tier"] == "school"
        assert got["problems"] is None and got["progress"]["problems_total"] == len(school_problems)
        assert got["practice"] == school_pool
        assert got["duration_minutes"] == curriculum.tier_minutes(chapter(), "school")
        assert not any(ref.startswith("undergrad:") for ref in got["practice"])
        assert student.put(
            f"/api/lessons/{lid}/items", json={"kind": "problem", "item": "undergrad:classwork:0", "status": "solved"}
        ).status_code == 422
        assert mark(student, lid, "problem", school_problems[0], "solved")["problems"] == {school_problems[0]: "solved"}

    # Refs from any other tier stay, and an empty pool stays empty.
    tara.patch(f"/api/lessons/{lid}", json={"problems": ["undergrad:classwork:0", "postgrad:homework:0"], "practice": []})
    got = sam.get(f"/api/lessons/{lid}").json()
    assert got["problems"] == ["postgrad:homework:0"] and got["practice"] == []

    # A tailored extra joins the defaults left once the lesson's refs go.
    tara.patch(f"/api/lessons/{lid}", json={"problems": ["undergrad:classwork:0"], "practice": ["undergrad:practice:0"]})
    tara.put(
        f"/api/lessons/{lid}/tailoring/{me(sam)}",
        json={"tier": "school", "extra_problems": ["postgrad:homework:0", "postgrad:practice:0"]},
    )
    got = sam.get(f"/api/lessons/{lid}").json()
    assert got["problems"] == [*school_problems, "postgrad:homework:0"]
    assert got["practice"] == [*school_pool, "postgrad:practice:0"]

    # A student at the lesson's tier still gets the lesson as written.
    tara.patch(f"/api/classes/{cls['id']}/students/{me(kim)}", json={"tier": "undergrad"})
    got = kim.get(f"/api/lessons/{lid}").json()
    assert got["problems"] == ["undergrad:classwork:0"] and got["practice"] == ["undergrad:practice:0"]
    assert got["duration_minutes"] == 50


def test_slides_seen_keeps_the_furthest(client_for: Callable[..., TestClient]) -> None:
    tara, sam, _, cls = setup(client_for)
    lesson = tara.post("/api/lessons", json={"chapter_slug": CHAPTER, "class_id": cls["id"]}).json()
    url = f"/api/lessons/{lesson['id']}/slides"
    first = sam.put(url, json={"seen": 3}).json()
    assert first["slides_seen"] == 3 and first["state"] == "in_progress" and first["first_opened_at"]
    assert sam.put(url, json={"seen": 1}).json()["slides_seen"] == 3
    last = sam.put(url, json={"seen": 9999}).json()
    assert last["slides_seen"] == last["slides_total"]
    assert sam.put(url, json={"seen": -1}).status_code == 422


def test_students_cannot_touch_lessons_they_cannot_see(client_for: Callable[..., TestClient]) -> None:
    tara, sam, kim, cls = setup(client_for)
    draft = tara.post(f"/api/classes/{cls['id']}/lessons", json={"chapter_slug": CHAPTER}).json()
    only_kim = tara.post("/api/lessons", json={"chapter_slug": CHAPTER, "member_ids": [me(kim)]}).json()
    for lid in (draft["id"], only_kim["id"], 9999):
        assert sam.post(f"/api/lessons/{lid}/opened").status_code == 404
        assert sam.put(f"/api/lessons/{lid}/slides", json={"seen": 1}).status_code == 404
        assert sam.put(f"/api/lessons/{lid}/items", json={"kind": "section", "item": "x", "status": "done"}).status_code == 404
        assert sam.put(f"/api/lessons/{lid}/progress", json={"done": True}).status_code == 404
    # A teacher has no student progress of their own.
    assert tara.post(f"/api/lessons/{only_kim['id']}/opened").status_code == 404


def backdate(sql: str, *params: object) -> None:
    with db.connect(get_settings()) as conn:
        conn.execute(sql, params)


def test_teacher_dashboard(client_for: Callable[..., TestClient]) -> None:
    tara, sam, kim, cls = setup(client_for)
    quiet = client_for("quinn", "student")
    quiet.post("/api/join", json={"code": cls["join_code"]})
    live = tara.post(
        "/api/lessons", json={"chapter_slug": CHAPTER, "class_id": cls["id"], "scheduled_on": "2020-01-01"}
    ).json()
    later = tara.post("/api/lessons", json={"chapter_slug": CHAPTER, "class_id": cls["id"]}).json()
    tara.post(f"/api/classes/{cls['id']}/lessons", json={"chapter_slug": CHAPTER})
    sam.post(f"/api/lessons/{live['id']}/opened")
    mark(sam, live["id"], "problem", curriculum.problem_refs(chapter(), live["tier"])[0], "stuck")
    kim.put(f"/api/lessons/{later['id']}/progress", json={"done": True})
    backdate("UPDATE enrollments SET joined_at = ? WHERE user_id = ?", db.later(days=-3), me(quiet))

    board = tara.get("/api/dashboard").json()
    assert board["role"] == "teacher"
    assert set(board) == {"role", "counts", "needs_attention", "upcoming", "next_lesson", "activity", "classes", "coverage", "week"}
    assert board["counts"] == {
        "students": 3,
        "classes": 1,
        "lessons_live": 2,
        "lessons_draft": 1,
        "needs_help": 1,
        # Six live seats, and only kim's finished one counts: 100 / 6.
        "average_percent": 17,
    }
    kinds = [(item["kind"], item["student"]["username"]) for item in board["needs_attention"]]
    assert kinds[0] == ("stuck", "sam")
    assert ("inactive", "quinn") in kinds
    assert ("not_started", "kim") in kinds
    assert ("not_started", "quinn") not in kinds
    stuck = board["needs_attention"][0]
    assert stuck["lesson"] == {"id": live["id"], "title": live["title"]}
    assert stuck["detail"].startswith("Stuck on ") and stuck["since"]

    assert [lesson["id"] for lesson in board["upcoming"]] == [live["id"], later["id"]]
    assert set(board["upcoming"][0]) >= {"share_url", "progress_summary", "created_at"}
    feed = [(item["kind"], item["student"]["username"]) for item in board["activity"]]
    assert ("stuck", "sam") in feed and ("opened", "sam") in feed
    assert ("completed", "kim") in feed and ("joined", "quinn") in feed
    assert [item["at"] for item in board["activity"]] == sorted((item["at"] for item in board["activity"]), reverse=True)
    stuck_item = next(item for item in board["activity"] if item["kind"] == "stuck")
    assert stuck_item["detail"] and stuck_item["class"] == {"id": cls["id"], "name": "Stats 101"}
    assert board["classes"][0]["join_code"] == cls["join_code"]

    # A student who goes quiet for a week shows up too.
    backdate("UPDATE lesson_activity SET first_opened_at = ?, last_opened_at = ?", db.later(days=-9), db.later(days=-9))
    backdate("UPDATE item_progress SET updated_at = ?", db.later(days=-9))
    kinds = [(item["kind"], item["student"]["username"]) for item in tara.get("/api/dashboard").json()["needs_attention"]]
    assert ("inactive", "sam") in kinds


def test_students_list_and_detail(client_for: Callable[..., TestClient]) -> None:
    tara, sam, kim, cls = setup(client_for)
    ada = client_for("ada", "teacher", is_admin=True)
    lesson = tara.post("/api/lessons", json={"chapter_slug": CHAPTER, "class_id": cls["id"]}).json()
    solo = tara.post("/api/lessons", json={"chapter_slug": CHAPTER, "member_ids": [me(sam)]}).json()
    section = progress.section_ids(chapter(), lesson["tier"])[0]
    mark(sam, lesson["id"], "section", section, "done")
    sam.put(f"/api/lessons/{solo['id']}/progress", json={"done": True})

    listed = tara.get("/api/students").json()
    assert [s["username"] for s in listed] == ["kim", "sam"]
    sam_row = listed[1]
    assert set(sam_row) == {
        "id", "name", "username", "email", "local_account", "has_password", "status", "classes", "lessons_assigned", "lessons_completed",
        "lessons_in_progress", "average_percent", "needs_help", "last_activity_at", "joined_at",
    }
    assert sam_row["local_account"] is False
    assert sam_row["classes"] == [{"id": cls["id"], "name": "Stats 101"}]
    assert (sam_row["lessons_assigned"], sam_row["lessons_completed"], sam_row["lessons_in_progress"]) == (2, 1, 1)
    assert sam_row["last_activity_at"] is not None
    assert [s["username"] for s in ada.get("/api/students").json()] == ["kim", "sam"]

    detail = tara.get(f"/api/students/{me(sam)}").json()
    assert detail["id"] == me(sam) and len(detail["lessons"]) == 2
    entry = next(e for e in detail["lessons"] if e["lesson"]["id"] == lesson["id"])
    assert set(entry["lesson"]) == {"id", "title", "chapter_title", "status", "scheduled_on", "class_id", "class_name"}
    assert entry["tier"] == lesson["tier"] and entry["progress"]["sections_done"] == [section]
    assert entry["items"]["sections"][0]["id"] == section and entry["items"]["sections"][0]["title"]
    assert {item["kind"] for item in detail["activity"]} == {"joined", "section", "completed"}
    assert all(item["student"]["id"] == me(sam) for item in detail["activity"])

    assert tara.get(f"/api/students/{me(tara)}").status_code == 404
    assert tara.get("/api/students/9999").status_code == 404
    assert sam.get("/api/students").status_code == 403


def test_student_dashboard(client_for: Callable[..., TestClient]) -> None:
    tara, sam, _, cls = setup(client_for)
    soon = tara.post(
        "/api/lessons", json={"chapter_slug": CHAPTER, "class_id": cls["id"], "scheduled_on": "2030-01-01"}
    ).json()
    sooner = tara.post(
        "/api/lessons", json={"chapter_slug": CHAPTER, "class_id": cls["id"], "scheduled_on": "2029-01-01"}
    ).json()
    undated = tara.post("/api/lessons", json={"chapter_slug": CHAPTER, "member_ids": [me(sam)]}).json()

    board = sam.get("/api/dashboard").json()
    assert set(board) == {"role", "continue", "lessons", "classes", "due", "practice", "lectures", "course", "stats", "problems"}
    assert board["problems"]["solutions"] == 0 and board["problems"]["touched"] == 0
    assert board["role"] == "student"
    assert board["continue"]["id"] == sooner["id"]
    assert {lesson["id"] for lesson in board["lessons"]} == {soon["id"], sooner["id"], undated["id"]}
    assert board["classes"] == [{"id": cls["id"], "name": "Stats 101", "teacher_name": "tara"}]
    assert board["stats"] == {"assigned": 3, "completed": 0, "in_progress": 0, "average_percent": 0}

    sam.post(f"/api/lessons/{undated['id']}/opened")
    sam.put(f"/api/lessons/{soon['id']}/progress", json={"done": True})
    board = sam.get("/api/dashboard").json()
    assert board["continue"]["id"] == undated["id"]
    assert board["stats"] == {"assigned": 3, "completed": 1, "in_progress": 1, "average_percent": 33}


def test_another_tier_gets_that_tiers_default_sections(client_for: Callable[..., TestClient]) -> None:
    tara, sam, kim, cls = setup(client_for)
    # The two tiers share `s-a-worked-example`, and deep ids never carry.
    picked = ["s-the-idea", "s-a-worked-example", "d-why-the-formula-multiplies-deviations"]
    lesson = tara.post(
        "/api/lessons",
        json={"chapter_slug": CHAPTER, "class_id": cls["id"], "tier": "school", "sections": picked},
    ).json()
    lid = lesson["id"]
    tara.put(f"/api/lessons/{lid}/tailoring/{me(sam)}", json={"tier": "undergrad"})

    # A student at another tier gets every core section of their tier, not
    # just the few ids it happens to share with the lesson's.
    got = sam.get(f"/api/lessons/{lid}").json()
    assert got["tier"] == "undergrad" and got["sections"] is None
    undergrad = progress.section_ids(chapter(), "undergrad")
    assert got["progress"]["sections_total"] == len(undergrad)
    assert mark(sam, lid, "section", undergrad[0], "done")["sections_done"] == [undergrad[0]]

    # A student at the lesson's tier still gets the teacher's picks.
    got = kim.get(f"/api/lessons/{lid}").json()
    assert got["tier"] == "school" and got["sections"] == picked
    assert got["progress"]["sections_total"] == len(picked)

    # The teacher's report counts each student at their own tier.
    report = {row["student"]["username"]: row["progress"] for row in tara.get(f"/api/lessons/{lid}/progress").json()["students"]}
    assert report["sam"]["sections_total"] == len(undergrad)
    assert report["kim"]["sections_total"] == len(picked)


def test_another_tier_ignores_the_lessons_hidden_slides(client_for: Callable[..., TestClient]) -> None:
    tara, sam, kim, cls = setup(client_for)
    # `lecture:title` is in both tiers' lectures, `lecture:scatter` only in school's.
    lesson = tara.post(
        "/api/lessons",
        json={
            "chapter_slug": CHAPTER,
            "class_id": cls["id"],
            "tier": "school",
            "hidden_slides": ["lecture:title", "lecture:scatter"],
        },
    ).json()
    lid = lesson["id"]
    tara.put(f"/api/lessons/{lid}/tailoring/{me(sam)}", json={"tier": "undergrad"})

    student_set = [s["id"] for s in tara.get(f"/api/lessons/{lid}/slides", params={"set": "student"}).json()["slides"]]
    assert student_set == ["lecture:formula"]
    assert [s["id"] for s in kim.get(f"/api/lessons/{lid}/slides").json()["slides"]] == student_set
    assert kim.get(f"/api/lessons/{lid}").json()["progress"]["slides_total"] == 1

    # The undergraduate lecture comes whole.
    deck = sam.get(f"/api/lessons/{lid}/slides").json()
    assert deck["tier"] == "undergrad"
    ids = [s["id"] for s in deck["slides"]]
    assert ids[0] == "lecture:title" and len(ids) == 4
    assert sam.get(f"/api/lessons/{lid}").json()["progress"]["slides_total"] == 4
