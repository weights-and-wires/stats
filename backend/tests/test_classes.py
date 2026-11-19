"""Classes, lessons, tailoring, progress, and who may do what."""

from __future__ import annotations

from collections.abc import Callable

from fastapi.testclient import TestClient

from backend.app import classes
from backend.app.main import app

CHAPTER = "03-correlation"


def new_class(client: TestClient, **body: object) -> dict:
    response = client.post("/api/classes", json={"name": "Stats 101", **body})
    assert response.status_code == 201, response.text
    return response.json()


def add_lesson(client: TestClient, class_id: int, **body: object) -> dict:
    response = client.post(f"/api/classes/{class_id}/lessons", json={"chapter_slug": CHAPTER, **body})
    assert response.status_code == 201, response.text
    return response.json()


def positions(client: TestClient, class_id: int) -> list[tuple[int, int]]:
    lessons = client.get(f"/api/classes/{class_id}").json()["lessons"]
    return [(lesson["id"], lesson["position"]) for lesson in lessons]


def test_reading_stays_public() -> None:
    client = TestClient(app)
    assert client.get("/api/chapters").status_code == 200
    assert client.get(f"/api/chapters/{CHAPTER}").status_code == 200
    assert client.get("/api/search", params={"q": "correlation"}).json()["hits"]
    assert client.get("/api/book").status_code == 200
    me = client.get("/api/auth/me").json()
    assert me == {"user": None, "auth": {"configured": False, "dev_login": True, "registration": "open"}}
    health = client.get("/api/health").json()
    assert health["auth"] == "dev" and health["db"] is True


def test_unknown_api_paths_are_json_404s(teacher: TestClient) -> None:
    for method in ("GET", "POST", "DELETE"):
        response = teacher.request(method, "/api/no/such/thing")
        assert response.status_code == 404
        assert response.json() == {"detail": "Not found"}


def test_writes_need_the_csrf_header(client_for: Callable[..., TestClient]) -> None:
    teacher = client_for("tara")
    bare = TestClient(app, cookies=teacher.cookies)
    response = bare.post("/api/classes", json={"name": "No header"})
    assert response.status_code == 403
    response = teacher.post("/api/classes", json={"name": "Wrong origin"}, headers={"Origin": "https://evil.example"})
    assert response.status_code == 403
    response = teacher.post(
        "/api/classes", json={"name": "Right origin"}, headers={"Origin": "http://localhost:5173"}
    )
    assert response.status_code == 201
    # A read needs no header.
    assert bare.get("/api/classes").status_code == 200
    # Nor does the header help an unsigned request.
    assert TestClient(app, headers={"X-Requested-With": "stats"}).post(
        "/api/classes", json={"name": "Anonymous"}
    ).status_code == 401


def test_dev_login_is_off_by_default(monkeypatch, client_for: Callable[..., TestClient]) -> None:
    from backend.app.config import get_settings

    monkeypatch.setenv("STATS_DEV_LOGIN", "0")
    get_settings.cache_clear()
    response = client_for().post("/api/auth/dev-login", json={"username": "x", "role": "teacher"})
    assert response.status_code == 404


def test_role_gating(client_for: Callable[..., TestClient]) -> None:
    tara = client_for("tara")
    tom = client_for("tom")
    sam = client_for("sam", "student")
    ada = client_for("ada", "teacher", is_admin=True)
    owned = new_class(tara)
    lesson = add_lesson(tara, owned["id"])

    assert sam.get("/api/teach/overview").status_code == 403
    assert sam.post("/api/classes", json={"name": "Mine"}).status_code == 403
    assert sam.patch(f"/api/lessons/{lesson['id']}", json={"title": "x"}).status_code == 403
    assert sam.get(f"/api/classes/{owned['id']}").status_code == 404

    # Another teacher cannot tell the class exists.
    assert tom.get(f"/api/classes/{owned['id']}").status_code == 404
    assert tom.patch(f"/api/classes/{owned['id']}", json={"name": "Taken"}).status_code == 404
    assert tom.get(f"/api/lessons/{lesson['id']}").status_code == 404
    assert tom.get(f"/api/lessons/{lesson['id']}/slides").status_code == 404
    assert tom.get("/api/classes").json() == []
    assert next(c for c in tom.get("/api/teach/overview").json()["chapters"] if c["slug"] == CHAPTER)["used_in"] == []

    # An admin sees and edits every class.
    assert ada.get(f"/api/classes/{owned['id']}").status_code == 200
    assert [c["id"] for c in ada.get("/api/classes").json()] == [owned["id"]]
    assert ada.patch(f"/api/classes/{owned['id']}", json={"name": "Renamed"}).json()["name"] == "Renamed"

    # Found by slug: a chapter slotted in with a lettered slug moves the index.
    used = next(c for c in tara.get("/api/teach/overview").json()["chapters"] if c["slug"] == CHAPTER)
    assert used["used_in"][0]["lesson_id"] == lesson["id"]


def test_lesson_defaults_and_validation(teacher: TestClient) -> None:
    cls = new_class(teacher, default_tier="postgrad")
    lesson = add_lesson(teacher, cls["id"])
    assert lesson["tier"] == "postgrad"
    assert lesson["title"] == "Correlation"
    assert lesson["status"] == "draft"
    assert lesson["duration_minutes"] == 19
    assert lesson["sections"] is None and lesson["problems"] is None

    url = f"/api/lessons/{lesson['id']}"
    assert teacher.patch(url, json={"sections": ["s-nope"]}).status_code == 422
    assert teacher.patch(url, json={"problems": ["postgrad:homework:99"]}).status_code == 422
    assert teacher.patch(url, json={"scheduled_on": "2026-02-30"}).status_code == 422
    assert teacher.patch(url, json={"scheduled_on": "tomorrow"}).status_code == 422
    assert teacher.patch(url, json={"title": "x" * 201}).status_code == 422
    assert teacher.post(f"/api/classes/{cls['id']}/lessons", json={"chapter_slug": "nope"}).status_code == 422

    sections = teacher.get(f"/api/chapters/{CHAPTER}").json()["tiers"]["postgrad"]["body"]
    assert "## What you already know" in sections
    edited = teacher.patch(
        url,
        json={
            "sections": ["s-what-you-already-know"],
            "problems": ["postgrad:classwork:0", "undergrad:homework:1"],
            "scheduled_on": "2026-10-05",
            "status": "planned",
            "extra_slides": [{"title": "Mine", "body": "$x$", "after": "lecture:title"}],
            "hidden_slides": ["lecture:title"],
        },
    ).json()
    assert edited["sections"] == ["s-what-you-already-know"]
    assert edited["scheduled_on"] == "2026-10-05"
    assert edited["hidden_slides"] == ["lecture:title"]
    extra = edited["extra_slides"][0]
    assert extra["id"].startswith("custom-")
    # The fixture's postgraduate tier has a deck and no lecture. In the
    # teacher set, `lecture:` ids hide nothing, and the custom slide anchored
    # to one goes at the end, because no deck slide plays that section.
    deck = teacher.get(f"{url}/slides").json()
    assert deck["lecture"] is None
    assert [(s["id"], s["kind"]) for s in deck["slides"]] == [
        ("deck:title", "title"),
        ("deck:section-introduction", "section"),
        ("deck:rho", "slide"),
        (extra["id"], "custom"),
    ]
    # With no lecture, the student set holds the custom slide alone.
    student_set = teacher.get(f"{url}/slides", params={"set": "student"}).json()
    assert [s["id"] for s in student_set["slides"]] == [extra["id"]]

    # Changing tier keeps the sections the new tier shares.
    assert teacher.patch(url, json={"tier": "undergrad"}).json()["sections"] == ["s-what-you-already-know"]
    assert teacher.patch(url, json={"tier": "school"}).json()["sections"] is None


def test_reorder_move_and_delete_compact(teacher: TestClient) -> None:
    first = new_class(teacher)
    second = new_class(teacher, name="Stats 102")
    a, b, c = (add_lesson(teacher, first["id"], title=t) for t in "abc")
    assert positions(teacher, first["id"]) == [(a["id"], 0), (b["id"], 1), (c["id"], 2)]

    inserted = add_lesson(teacher, first["id"], title="front", position=0)
    assert positions(teacher, first["id"])[0] == (inserted["id"], 0)
    assert teacher.delete(f"/api/lessons/{inserted['id']}").status_code == 204

    order = [c["id"], a["id"], b["id"]]
    reordered = teacher.post(f"/api/classes/{first['id']}/lessons/reorder", json={"order": order}).json()
    assert [(l["id"], l["position"]) for l in reordered] == [(order[i], i) for i in range(3)]
    bad = teacher.post(f"/api/classes/{first['id']}/lessons/reorder", json={"order": [a["id"], a["id"], b["id"]]})
    assert bad.status_code == 422

    add_lesson(teacher, second["id"], title="z")
    moved = teacher.patch(f"/api/lessons/{a['id']}", json={"class_id": second["id"]}).json()
    assert moved["class_id"] == second["id"] and moved["position"] == 1
    assert positions(teacher, first["id"]) == [(c["id"], 0), (b["id"], 1)]

    teacher.patch(f"/api/lessons/{b['id']}", json={"position": 0})
    assert positions(teacher, first["id"]) == [(b["id"], 0), (c["id"], 1)]

    assert teacher.delete(f"/api/lessons/{b['id']}").status_code == 204
    assert positions(teacher, first["id"]) == [(c["id"], 0)]

    copy = teacher.post(f"/api/lessons/{c['id']}/duplicate", json={"class_id": second["id"]})
    assert copy.status_code == 201
    assert copy.json()["status"] == "draft" and copy.json()["position"] == 2


def test_join_tailor_and_progress(client_for: Callable[..., TestClient]) -> None:
    tara = client_for("tara")
    sam = client_for("sam", "student")
    kim = client_for("kim", "student")
    cls = new_class(tara)
    code = cls["join_code"]
    assert len(code) == 6 and not set(code) & set("0O1IL")

    assert sam.post("/api/classes/join", json={"code": "ZZZZZZ"}).status_code == 404
    assert tara.post("/api/classes/join", json={"code": code}).status_code == 400
    joined = sam.post("/api/classes/join", json={"code": code.lower()})
    assert joined.status_code == 200
    assert "join_code" not in joined.json()
    kim.post("/api/classes/join", json={"code": code})
    assert [c["id"] for c in sam.get("/api/classes").json()] == [cls["id"]]

    draft = add_lesson(tara, cls["id"], tier="undergrad")
    planned = add_lesson(tara, cls["id"], tier="undergrad", status="planned")
    assert [l["id"] for l in sam.get("/api/me/lessons").json()] == [planned["id"]]
    assert sam.get(f"/api/lessons/{draft['id']}").status_code == 404

    students = {s["username"]: s["id"] for s in tara.get(f"/api/classes/{cls['id']}").json()["students"]}
    sam_id, kim_id = students["sam"], students["kim"]

    # A student's class default, then the lesson's tailoring, override the lesson's tier.
    updated = tara.patch(f"/api/classes/{cls['id']}/students/{sam_id}", json={"tier": "school", "note": "Go gently"})
    assert updated.json()["tier"] == "school"
    assert sam.get(f"/api/lessons/{planned['id']}").json()["tier"] == "school"
    tailored = tara.put(
        f"/api/lessons/{planned['id']}/tailoring/{sam_id}",
        json={"tier": "postgrad", "note": "Try this", "extra_problems": ["undergrad:homework:0"]},
    )
    assert tailored.status_code == 200 and tailored.json()["tier"] == "postgrad"
    mine = sam.get(f"/api/lessons/{planned['id']}").json()
    assert mine["tier"] == "postgrad" and mine["note"] == "Try this"
    assert mine["problems"][-1] == "undergrad:homework:0"
    assert "postgrad:classwork:0" in mine["problems"]
    assert sam.get(f"/api/lessons/{planned['id']}/slides").json()["tier"] == "postgrad"
    assert kim.get(f"/api/lessons/{planned['id']}").json()["tier"] == "undergrad"

    # Leaving one field out of a PUT keeps it.
    kept = tara.put(f"/api/lessons/{planned['id']}/tailoring/{sam_id}", json={"note": "Changed"}).json()
    assert kept["tier"] == "postgrad" and kept["note"] == "Changed"

    # Skipping hides the lesson from that student alone.
    tara.put(f"/api/lessons/{planned['id']}/tailoring/{kim_id}", json={"skip": True})
    assert kim.get("/api/me/lessons").json() == []
    assert kim.get(f"/api/lessons/{planned['id']}").status_code == 404

    done = sam.put(f"/api/lessons/{planned['id']}/progress", json={"done": True})
    assert done.status_code == 200 and done.json()["done"] is True
    assert kim.put(f"/api/lessons/{planned['id']}/progress", json={"done": True}).status_code == 404
    grid = tara.get(f"/api/classes/{cls['id']}/progress").json()
    assert grid["done"] == {str(draft["id"]): [], str(planned["id"]): [sam_id]}
    assert tara.get(f"/api/lessons/{planned['id']}").json()["done"] == 1
    assert sam.put(f"/api/lessons/{planned['id']}/progress", json={"done": False}).json()["done"] is False

    detail = sam.get(f"/api/classes/{cls['id']}").json()
    assert "join_code" not in detail and isinstance(detail["students"], int)
    assert [l["id"] for l in detail["lessons"]] == [planned["id"]]

    assert tara.delete(f"/api/classes/{cls['id']}/students/{sam_id}").status_code == 204
    assert sam.get("/api/me/lessons").json() == []

    rotated = tara.post(f"/api/classes/{cls['id']}/join-code").json()["join_code"]
    assert rotated != code
    assert sam.post("/api/classes/join", json={"code": code}).status_code == 404


def test_effective_tier_falls_back_when_the_chapter_lacks_it() -> None:
    chapter = {"tiers": {"undergrad": {}, "postgrad": {}}}
    assert classes.effective_tier(chapter, "undergrad", None, None) == "undergrad"
    assert classes.effective_tier(chapter, "undergrad", "postgrad", None) == "postgrad"
    assert classes.effective_tier(chapter, "undergrad", "postgrad", "school") == "undergrad"
    assert classes.effective_tier(chapter, "undergrad", "research", None) == "undergrad"


def test_logout_ends_the_session(teacher: TestClient) -> None:
    assert teacher.get("/api/auth/me").json()["user"]["role"] == "teacher"
    response = teacher.post("/api/auth/logout")
    assert response.json() == {"logout_url": None}
    assert teacher.get("/api/auth/me").json()["user"] is None


def test_dev_login_stays_off_over_https(monkeypatch, client_for: Callable[..., TestClient]) -> None:
    """A stray STATS_DEV_LOGIN on the real site must not open a back door."""
    from backend.app.config import get_settings

    monkeypatch.setenv("STATS_PUBLIC_URL", "https://stats.example.com")
    get_settings.cache_clear()
    client = client_for()
    assert client.get("/api/auth/me").json()["auth"]["dev_login"] is False
    response = client.post(
        "/api/auth/dev-login",
        json={"username": "eve", "role": "teacher", "is_admin": True},
        headers={"X-Requested-With": "stats", "Origin": "https://stats.example.com"},
    )
    assert response.status_code == 404


def test_due_date_cannot_come_before_the_scheduled_date(teacher: TestClient) -> None:
    cls = new_class(teacher)
    early = teacher.post(
        f"/api/classes/{cls['id']}/lessons",
        json={"chapter_slug": CHAPTER, "scheduled_on": "2026-10-10", "due_on": "2026-10-09"},
    )
    assert early.status_code == 422
    assert early.json()["detail"] == "The due date can't be before the scheduled date"

    lesson = add_lesson(teacher, cls["id"], scheduled_on="2026-10-10", due_on="2026-10-10")
    url = f"/api/lessons/{lesson['id']}"
    # Each date is checked against the other as stored, when only one is sent.
    assert teacher.patch(url, json={"due_on": "2026-10-09"}).status_code == 422
    assert teacher.patch(url, json={"scheduled_on": "2026-10-11"}).status_code == 422
    assert teacher.patch(url, json={"scheduled_on": "2026-10-11", "due_on": "2026-10-12"}).status_code == 200
    # Either date may be cleared, and then the other stands alone.
    assert teacher.patch(url, json={"scheduled_on": None}).status_code == 200
    saved = teacher.patch(url, json={"due_on": "2026-10-01"}).json()
    assert (saved["scheduled_on"], saved["due_on"]) == (None, "2026-10-01")
