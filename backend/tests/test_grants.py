"""Approval, chapter grants, and who may read what."""

from __future__ import annotations

from collections.abc import Callable

from fastapi.testclient import TestClient

from backend.app import auth, db, grants
from backend.app.config import get_settings
from backend.app.main import app
from backend.tests.conftest import HEADERS, admin, grant, user_id

CHAPTER = "03-correlation"
OTHER = "04-fitting-a-line"
PASSWORD = "correct horse"


def register(username: str = "rosa") -> TestClient:
    client = TestClient(app, headers=HEADERS)
    response = client.post("/api/auth/register", json={"username": username, "name": "Rosa", "password": PASSWORD})
    assert response.status_code == 200, response.text
    return client


def slugs(client: TestClient) -> list[str]:
    return [c["slug"] for part in client.get("/api/chapters").json()["parts"] for c in part["chapters"]]


CONTENT = (
    "/api/chapters",
    f"/api/chapters/{CHAPTER}",
    f"/api/chapters/{CHAPTER}/slides?tier=undergrad",
    "/api/search?q=correlation",
    "/api/lectures",
    f"/api/lectures/{CHAPTER}/undergrad",
    "/api/book",
)


def test_nobody_signed_out_reads_anything() -> None:
    client = TestClient(app)
    for path in CONTENT:
        assert client.get(path).status_code == 401, path
    assert client.get("/api/health").json()["ok"] is True


def test_a_new_account_waits_and_sees_nothing() -> None:
    rosa = register()
    assert rosa.get("/api/auth/me").json()["user"]["status"] == "pending"
    for path in (*CONTENT, "/api/dashboard", "/api/me/course", "/api/me/lessons"):
        response = rosa.get(path)
        assert response.status_code == 403, path
        assert response.json()["detail"] == auth.PENDING
    # It can still change its password and sign out.
    assert rosa.post("/api/auth/password", json={"current": PASSWORD, "new": "brand new pass"}).status_code == 204


def test_approval_then_grants_open_chapters(teacher: TestClient, client_for: Callable[..., TestClient]) -> None:
    rosa = register()
    rosa_id = user_id(rosa)
    ada = admin()
    # Every teacher sees the requests, and a student can't.
    requests = teacher.get("/api/approvals").json()
    assert [(r["id"], r["status"], r["local_account"]) for r in requests] == [(rosa_id, "pending", True)]
    assert rosa.get("/api/approvals").status_code == 403
    assert client_for("sam", "student").get("/api/approvals").status_code == 403
    # A pending student isn't on the roster, but an admin, the owner, can
    # open their page and choose their chapters before approving them. A
    # teacher they have nothing to do with can't.
    assert rosa_id not in {s["id"] for s in ada.get("/api/students").json()}
    assert ada.get(f"/api/students/{rosa_id}").status_code == 200
    assert ada.get(f"/api/students/{rosa_id}/grants").json() == {"granted": [], "from_lessons": []}
    assert teacher.get(f"/api/students/{rosa_id}/grants").status_code == 404
    assert rosa.get(f"/api/students/{rosa_id}").status_code == 403

    assert teacher.put(f"/api/approvals/{rosa_id}", json={"status": "approved"}).json()["status"] == "approved"
    assert teacher.get("/api/approvals").json() == []
    # Approving links the student to the teacher who approved them.
    assert rosa_id in {s["id"] for s in teacher.get("/api/students").json()}
    assert rosa_id in {s["id"] for s in ada.get("/api/students").json()}
    assert rosa_id not in {s["id"] for s in client_for("tom").get("/api/students").json()}

    # Approved with nothing granted: an empty book.
    assert rosa.get("/api/auth/me").json()["user"]["status"] == "approved"
    assert slugs(rosa) == []
    assert rosa.get(f"/api/chapters/{CHAPTER}").status_code == 404
    assert rosa.get("/api/search", params={"q": "correlation"}).json()["hits"] == []
    assert rosa.get("/api/lectures").json()["lectures"] == []

    granted = teacher.put(f"/api/students/{rosa_id}/grants", json={"chapters": [OTHER, CHAPTER, CHAPTER]})
    assert granted.status_code == 200
    assert granted.json() == {"granted": [CHAPTER, OTHER], "from_lessons": []}
    assert slugs(rosa) == [CHAPTER, OTHER]
    chapter = rosa.get(f"/api/chapters/{CHAPTER}").json()
    # Its neighbours are only what the student may read.
    assert chapter["prev"] is None and chapter["next"]["slug"] == OTHER
    assert chapter["nav"]["undergrad"]["prev"] is None
    assert chapter["nav"]["undergrad"]["next"]["slug"] == OTHER
    assert rosa.get(f"/api/chapters/{CHAPTER}/slides", params={"tier": "undergrad"}).status_code == 200
    assert {h["slug"] for h in rosa.get("/api/search", params={"q": "correlation"}).json()["hits"]} <= {CHAPTER, OTHER}
    assert {e["slug"] for e in rosa.get("/api/lectures").json()["lectures"]} == {CHAPTER}
    assert rosa.get(f"/api/lectures/{CHAPTER}/undergrad").status_code == 200
    # The PDFs are the whole book, so still not for a student.
    assert rosa.get("/api/book").status_code == 403

    # Taking a chapter away closes it again.
    teacher.put(f"/api/students/{rosa_id}/grants", json={"chapters": [OTHER]})
    assert slugs(rosa) == [OTHER]
    assert rosa.get(f"/api/chapters/{CHAPTER}").status_code == 404
    assert rosa.get(f"/api/lectures/{CHAPTER}/undergrad").status_code == 404

    # Rejecting takes everything away, and the student leaves the roster.
    teacher.put(f"/api/approvals/{rosa_id}", json={"status": "rejected"})
    assert rosa.get("/api/chapters").status_code == 403
    assert rosa.get("/api/auth/me").json()["user"]["status"] == "rejected"
    assert [r["status"] for r in teacher.get("/api/approvals").json()] == ["rejected"]
    assert rosa_id not in {s["id"] for s in teacher.get("/api/students").json()}


def test_grants_are_checked(teacher: TestClient, student: TestClient, client_for: Callable[..., TestClient]) -> None:
    sam_id = user_id(student)
    # Sam is approved but linked to nobody, so only an admin reaches him.
    assert teacher.get(f"/api/students/{sam_id}/grants").status_code == 404
    assert teacher.put(f"/api/approvals/{sam_id}", json={"status": "rejected"}).status_code == 404
    bad = admin().put(f"/api/students/{sam_id}/grants", json={"chapters": ["no-such-chapter"]})
    assert bad.status_code == 422
    assert student.put(f"/api/students/{sam_id}/grants", json={"chapters": [CHAPTER]}).status_code == 403
    assert client_for("tom").get(f"/api/students/{sam_id}/grants").status_code == 404
    assert teacher.get(f"/api/students/{user_id(teacher)}/grants").status_code == 404
    assert teacher.put("/api/approvals/9999", json={"status": "approved"}).status_code == 404
    assert teacher.put(f"/api/approvals/{user_id(teacher)}", json={"status": "rejected"}).status_code == 404
    assert teacher.put(f"/api/approvals/{sam_id}", json={"status": "maybe"}).status_code == 422


def test_a_visible_lesson_opens_its_chapter(teacher: TestClient, student: TestClient) -> None:
    assert slugs(student) == []
    draft = teacher.post("/api/lessons", json={"chapter_slug": OTHER, "status": "draft"}).json()
    student.post("/api/join", json={"code": draft["share_code"]})
    # A draft opens nothing.
    assert slugs(student) == []
    lesson = teacher.post("/api/lessons", json={"chapter_slug": CHAPTER}).json()
    student.post("/api/join", json={"code": lesson["share_code"]})
    assert slugs(student) == [CHAPTER]
    assert student.get(f"/api/chapters/{CHAPTER}").status_code == 200
    assert student.get(f"/api/chapters/{OTHER}").status_code == 404
    assert teacher.get(f"/api/students/{user_id(student)}/grants").json() == {"granted": [], "from_lessons": [CHAPTER]}
    # Publishing the draft opens its chapter too.
    teacher.patch(f"/api/lessons/{draft['id']}", json={"status": "planned"})
    assert slugs(student) == [CHAPTER, OTHER]


def test_may_read(teacher: TestClient, student: TestClient) -> None:
    with db.connect(get_settings()) as conn:
        def who(client: TestClient) -> auth.User:
            row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id(client),)).fetchone()
            return auth.User.from_row(row)

        tara, sam = who(teacher), who(student)
        assert grants.may_read(conn, tara, CHAPTER) and grants.readable(conn, tara) is None
        assert not grants.may_read(conn, None, CHAPTER) and grants.readable(conn, None) == set()
        assert not grants.may_read(conn, sam, CHAPTER)
        grant(student, CHAPTER)
        assert grants.may_read(conn, sam, CHAPTER) and grants.readable(conn, sam) == {CHAPTER}
        conn.execute("UPDATE users SET status = 'pending' WHERE id = ?", (sam.id,))
        assert not grants.may_read(conn, who(student), CHAPTER)


def test_a_pending_student_can_join_but_learns_nothing(teacher: TestClient) -> None:
    lesson = teacher.post("/api/lessons", json={"chapter_slug": CHAPTER}).json()
    rosa = register()
    joined = rosa.post("/api/join", json={"code": lesson["share_code"]})
    assert joined.status_code == 200
    assert joined.json() == {"kind": "lesson", "pending": True, "class": None, "lesson": None}
    assert rosa.get(f"/api/chapters/{CHAPTER}").status_code == 403
    # Once approved, the lesson they joined is there, and so is its chapter.
    teacher.put(f"/api/approvals/{user_id(rosa)}", json={"status": "approved"})
    assert slugs(rosa) == [CHAPTER]


def test_dev_login_can_make_a_pending_student(client_for: Callable[..., TestClient]) -> None:
    client = TestClient(app, headers=HEADERS)
    body = {"username": "pat", "role": "student", "status": "pending"}
    assert client.post("/api/auth/dev-login", json=body).json()["user"]["status"] == "pending"
    assert client.get("/api/chapters").status_code == 403
    # A teacher is approved whatever the form says.
    body = {"username": "tia", "role": "teacher", "status": "pending"}
    assert client.post("/api/auth/dev-login", json=body).json()["user"]["status"] == "approved"
