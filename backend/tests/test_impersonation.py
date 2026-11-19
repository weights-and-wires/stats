"""A password for every account, and a teacher viewing the site as a student."""

from __future__ import annotations

from collections.abc import Callable

import pytest
from fastapi.testclient import TestClient

from backend.app import accounts, auth, db
from backend.app.config import get_settings
from backend.app.main import app

HEADERS = {"X-Requested-With": "stats"}
PASSWORD = "correct horse"


def anonymous() -> TestClient:
    return TestClient(app, headers=HEADERS)


def me(client: TestClient) -> dict | None:
    return client.get("/api/auth/me").json()["user"]


def register(username: str) -> TestClient:
    client = anonymous()
    response = client.post("/api/auth/register", json={"username": username, "name": username.title(), "password": PASSWORD})
    assert response.status_code == 200, response.text
    return client


def sign_in(username: str, password: str = PASSWORD) -> tuple[int, TestClient]:
    client = anonymous()
    response = client.post("/api/auth/signin", json={"username": username, "password": password})
    return response.status_code, client


def age_sessions(minutes: int) -> None:
    with db.connect(get_settings()) as conn:
        conn.execute("UPDATE sessions SET created_at = ?", (db.later(minutes=-minutes),))


# A password for a provider account -------------------------------------------


def test_a_provider_account_sets_a_password_and_signs_in_with_it(client_for: Callable[..., TestClient]) -> None:
    sam = client_for("sam", "teacher")
    other_device = client_for("sam", "teacher")
    assert me(sam)["has_password"] is False
    assert sign_in("sam")[0] == 401

    assert sam.post("/api/auth/password", json={"new": PASSWORD}).status_code == 204
    assert me(sam)["has_password"] is True
    # Nothing a session knew changed, so no session ends.
    assert me(other_device)["username"] == "sam"
    status, client = sign_in("SAM")
    assert status == 200 and me(client)["username"] == "sam"

    # From now on, changing it needs the current one.
    assert sam.post("/api/auth/password", json={"new": "another pass"}).status_code == 403
    assert sam.post("/api/auth/password", json={"current": PASSWORD, "new": "another pass"}).status_code == 204
    assert sign_in("sam", "another pass")[0] == 200


def test_the_teacher_can_sign_in_with_a_password_when_the_provider_is_down(teacher: TestClient) -> None:
    assert teacher.post("/api/auth/password", json={"new": PASSWORD}).status_code == 204
    status, client = sign_in("tara")
    assert status == 200
    assert me(client)["role"] == "teacher"
    assert client.get("/api/students").status_code == 200


def test_a_first_password_needs_a_fresh_session(client_for: Callable[..., TestClient]) -> None:
    sam = client_for("sam", "teacher")
    age_sessions(accounts.FRESH_MINUTES + 1)
    response = sam.post("/api/auth/password", json={"new": PASSWORD})
    assert response.status_code == 403 and "sign in again" in response.json()["detail"]
    assert me(sam)["has_password"] is False


def test_a_wrong_password_for_a_provider_account_reads_like_any_other(client_for: Callable[..., TestClient]) -> None:
    client_for("sam", "teacher").post("/api/auth/password", json={"new": PASSWORD})
    wrong = anonymous().post("/api/auth/signin", json={"username": "sam", "password": "not it at all"})
    unknown = anonymous().post("/api/auth/signin", json={"username": "nobody", "password": "not it at all"})
    assert wrong.status_code == unknown.status_code == 401
    assert wrong.json() == unknown.json()


def test_registering_a_provider_accounts_username_is_refused(client_for: Callable[..., TestClient]) -> None:
    client_for("tara", "teacher")
    response = anonymous().post("/api/auth/register", json={"username": "TARA", "name": "T", "password": PASSWORD})
    assert response.status_code == 409


def test_a_provider_account_whose_name_a_local_account_holds_cannot_set_a_password(
    client_for: Callable[..., TestClient],
) -> None:
    register("rosa")
    impostor = client_for("Rosa", "teacher")
    response = impostor.post("/api/auth/password", json={"new": PASSWORD})
    assert response.status_code == 409 and "Another account" in response.json()["detail"]
    # The local account still signs in, and is the only one that does.
    status, client = sign_in("rosa")
    assert status == 200 and me(client)["id"] != me(impostor)["id"]


def test_a_provider_rename_onto_a_taken_name_keeps_the_old_one(client_for: Callable[..., TestClient]) -> None:
    sam = client_for("sam", "teacher")
    sam.post("/api/auth/password", json={"new": PASSWORD})
    register("kim")
    with db.connect(get_settings()) as conn:
        user_id = auth.upsert_user(
            conn, sub="dev:sam", username="KIM", name="Sam", email="", role="teacher", is_admin=False, groups=[]
        )
        assert conn.execute("SELECT username FROM users WHERE id = ?", (user_id,)).fetchone()[0] == "sam"
        # A rename onto a free name goes through.
        auth.upsert_user(
            conn, sub="dev:sam", username="samuel", name="Sam", email="", role="teacher", is_admin=False, groups=[]
        )
        assert conn.execute("SELECT username FROM users WHERE id = ?", (user_id,)).fetchone()[0] == "samuel"


def test_the_teacher_sets_a_provider_students_password(client_for: Callable[..., TestClient]) -> None:
    tara = client_for("tara")
    sam = client_for("sam", "student")
    cls = tara.post("/api/classes", json={"name": "Stats 101"}).json()
    sam.post("/api/join", json={"code": cls["join_code"]})
    sam_id = me(sam)["id"]
    assert tara.get(f"/api/students/{sam_id}").json()["has_password"] is False

    chosen = tara.post(f"/api/students/{sam_id}/reset-password", json={"password": "chosen by tara"})
    assert chosen.status_code == 200
    # No key is configured here, so the password comes back now and never again.
    assert chosen.json() == {"password": "chosen by tara", "username": "sam", "state": "no_key"}
    # A first password leaves the student signed in.
    assert me(sam)["username"] == "sam"
    assert sign_in("sam", "chosen by tara")[0] == 200
    assert tara.get(f"/api/students/{sam_id}").json()["has_password"] is True

    # Replacing it ends their sessions.
    random = tara.post(f"/api/students/{sam_id}/reset-password")
    assert random.status_code == 200 and len(random.json()["password"]) == accounts.RESET_LENGTH
    assert me(sam) is None
    assert sign_in("sam", "chosen by tara")[0] == 401
    assert sign_in("sam", random.json()["password"])[0] == 200

    assert tara.post(f"/api/students/{sam_id}/reset-password", json={"password": "short"}).status_code == 422


def test_the_teacher_cannot_give_a_clashing_student_a_password(client_for: Callable[..., TestClient]) -> None:
    tara = client_for("tara")
    cls = tara.post("/api/classes", json={"name": "Stats 101"}).json()
    register("rosa")
    impostor = client_for("ROSA", "student")
    impostor.post("/api/join", json={"code": cls["join_code"]})
    assert tara.post(f"/api/students/{me(impostor)['id']}/reset-password").status_code == 409


# Viewing as a student ----------------------------------------------------------


@pytest.fixture
def school(client_for: Callable[..., TestClient]) -> dict:
    """Tara teaches Sam and Rosa; Tom teaches nobody; Ada is an admin; Kit is in no class."""
    tara = client_for("tara")
    sam = client_for("sam", "student")
    rosa = register("rosa")
    cls = tara.post("/api/classes", json={"name": "Stats 101"}).json()
    for student in (sam, rosa):
        assert student.post("/api/join", json={"code": cls["join_code"]}).status_code == 200
    return {
        "tara": tara,
        "tom": client_for("tom"),
        "ada": client_for("ada", "teacher", is_admin=True),
        "sam": sam,
        "rosa": rosa,
        "kit": client_for("kit", "student"),
        "class": cls,
    }


def test_the_teacher_sees_exactly_what_the_student_sees(school: dict) -> None:
    tara, sam = school["tara"], school["sam"]
    tara_me, sam_me = me(tara), me(sam)
    response = tara.post(f"/api/students/{sam_me['id']}/impersonate")
    assert response.status_code == 200
    viewed = response.json()["user"]
    assert viewed["id"] == sam_me["id"] and viewed["role"] == "student"
    assert viewed["impersonator"] == {"id": tara_me["id"], "username": "tara", "name": "tara"}
    assert me(tara) == viewed
    assert tara.get("/api/dashboard").json() == sam.get("/api/dashboard").json()
    assert tara.get("/api/me/lessons").json() == sam.get("/api/me/lessons").json()
    # The teacher's own pages are closed while viewing as a student.
    assert tara.get("/api/students").status_code == 403
    # The student's own session is untouched.
    assert me(sam) == {**sam_me}


def test_viewing_as_a_student_is_read_only(school: dict) -> None:
    tara, sam, rosa = school["tara"], school["sam"], school["rosa"]
    sam_id = me(sam)["id"]
    tara.post(f"/api/students/{sam_id}/impersonate")
    for method, path, body in [
        ("POST", "/api/auth/password", {"current": "x", "new": "brand new pass"}),
        ("POST", "/api/join", {"code": school["class"]["join_code"]}),
        ("POST", "/api/classes", {"name": "Sneaky"}),
        ("POST", f"/api/students/{me(rosa)['id']}/impersonate", None),
        ("POST", f"/api/students/{sam_id}/reset-password", None),
    ]:
        response = tara.request(method, path, json=body)
        assert response.status_code == 403, path
        assert "read-only" in response.json()["detail"], path
    assert me(tara)["id"] == sam_id


def test_stop_returns_to_exactly_the_original_teacher(school: dict) -> None:
    tara = school["tara"]
    tara_me = me(tara)
    cookie = tara.cookies.get(auth.COOKIE)
    tara.post(f"/api/students/{me(school['sam'])['id']}/impersonate")
    stopped = tara.post("/api/auth/impersonate/stop")
    assert stopped.status_code == 200
    assert stopped.json()["user"] == tara_me
    assert me(tara) == tara_me
    assert tara.cookies.get(auth.COOKIE) == cookie
    assert tara.post("/api/classes", json={"name": "Writes again"}).status_code == 201
    # Stopping when not viewing as anyone changes nothing.
    assert tara.post("/api/auth/impersonate/stop").json()["user"] == tara_me
    assert anonymous().post("/api/auth/impersonate/stop").status_code == 401


def test_a_student_cannot_impersonate_anyone(school: dict) -> None:
    sam, rosa = school["sam"], school["rosa"]
    sam_me = me(sam)
    assert sam.post(f"/api/students/{me(rosa)['id']}/impersonate").status_code == 403
    assert sam.post(f"/api/students/{sam_me['id']}/impersonate").status_code == 403
    # Stop can't lift a student anywhere: it hands back the session's own user.
    assert sam.post("/api/auth/impersonate/stop").json()["user"] == sam_me
    # Nor can a student reach another student's data any other way.
    assert sam.get(f"/api/students/{me(rosa)['id']}").status_code == 403
    assert sam.get("/api/students").status_code == 403
    assert anonymous().post(f"/api/students/{sam_me['id']}/impersonate").status_code == 401


def test_only_linked_students_can_be_impersonated(school: dict) -> None:
    tara, tom, ada = school["tara"], school["tom"], school["ada"]
    sam_id = me(school["sam"])["id"]
    assert tom.post(f"/api/students/{sam_id}/impersonate").status_code == 404
    assert tara.post(f"/api/students/{me(school['kit'])['id']}/impersonate").status_code == 404
    assert tara.post(f"/api/students/{me(tom)['id']}/impersonate").status_code == 404
    assert tara.post(f"/api/students/{me(tara)['id']}/impersonate").status_code == 404
    assert tara.post("/api/students/99999/impersonate").status_code == 404
    assert me(tara)["impersonator"] is None
    # An admin is linked to every student who is linked to anyone.
    assert ada.post(f"/api/students/{sam_id}/impersonate").status_code == 200


def test_losing_the_link_drops_back_to_the_teacher(school: dict) -> None:
    tara, sam = school["tara"], school["sam"]
    tara_me = me(tara)
    tara.post(f"/api/students/{me(sam)['id']}/impersonate")
    with db.connect(get_settings()) as conn:
        conn.execute("DELETE FROM enrollments WHERE user_id = ?", (me(sam)["id"],))
    assert me(tara) == tara_me


def test_signing_out_while_viewing_ends_the_teachers_session(school: dict) -> None:
    tara = school["tara"]
    tara.post(f"/api/students/{me(school['sam'])['id']}/impersonate")
    assert tara.post("/api/auth/logout").status_code == 200
    assert me(tara) is None
    assert me(school["sam"])["username"] == "sam"
