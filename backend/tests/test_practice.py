"""The practice pool in lessons: choosing it, what a student sees, and how it counts."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import curriculum
from backend.tests.test_curriculum import DEEP, install_content

CHAPTER = "03-correlation"
POOL = 7


def practice_yaml(n: int) -> str:
    items = "\n".join(
        f"""    - title: "Pool problem {i}"
      type: short
      difficulty: {1 + i % 3}
      style: jam
      topics: [correlation]
      problem: |
        Problem {i}.
      answer: "Answer {i}."
      solution: |
        Solution {i}."""
        for i in range(n)
    )
    return f"practice:\n{items}\n"


@pytest.fixture(autouse=True)
def pool_content(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    yield install_content(tmp_path, monkeypatch, practice_yaml(POOL), DEEP)
    curriculum.reload_content()


def pool(i: int) -> str:
    return f"undergrad:practice:{i}"


def setup(client_for: Callable[..., TestClient], **fields: object) -> tuple[TestClient, TestClient, dict]:
    tara = client_for("tara")
    sam = client_for("sam", "student")
    lesson = tara.post("/api/lessons", json={"chapter_slug": CHAPTER, "tier": "undergrad", **fields})
    assert lesson.status_code == 201, lesson.text
    assert sam.post("/api/join", json={"code": lesson.json()["share_code"]}).status_code == 200
    return tara, sam, lesson.json()


def mark(client: TestClient, lesson_id: int, kind: str, item: str, status: str | None) -> dict:
    response = client.put(f"/api/lessons/{lesson_id}/items", json={"kind": kind, "item": item, "status": status})
    assert response.status_code == 200, response.text
    return response.json()


def test_lesson_defaults_to_the_whole_pool(client_for: Callable[..., TestClient]) -> None:
    _, sam, lesson = setup(client_for, sections=[], problems=[])
    assert (lesson["practice"], lesson["practice_visible"], lesson["practice_more"]) == (None, 5, True)
    seen = sam.get(f"/api/lessons/{lesson['id']}").json()
    assert seen["practice"] == [pool(i) for i in range(POOL)]
    assert (seen["practice_visible"], seen["practice_more"]) == (5, True)
    progress = seen["progress"]
    assert (progress["practice_total"], progress["practice_required"], progress["practice_done"]) == (POOL, 5, 0)


def test_practice_counts_up_to_what_shows_first(client_for: Callable[..., TestClient]) -> None:
    _, sam, lesson = setup(client_for, sections=[], problems=["undergrad:classwork:0"], practice_visible=2)
    lid = lesson["id"]
    # One classwork problem and two required from the pool: three items.
    first = mark(sam, lid, "problem", pool(6), "solved")
    assert first["percent"] == 33 and first["practice_done"] == 1
    second = mark(sam, lid, "problem", pool(0), "attempted")
    assert second["percent"] == 67
    # A third pool problem is welcome but doesn't count past the two.
    third = mark(sam, lid, "problem", pool(3), "solved")
    assert third["percent"] == 67 and third["practice_done"] == 3
    assert mark(sam, lid, "problem", "undergrad:classwork:0", "solved")["percent"] == 100
    stuck = mark(sam, lid, "problem", pool(4), "stuck")
    assert stuck["needs_help"] is True and stuck["percent"] == 100


def test_chosen_pool_and_no_more(client_for: Callable[..., TestClient]) -> None:
    tara, sam, lesson = setup(
        client_for, sections=[], problems=[], practice=[pool(5), pool(1), pool(3)], practice_visible=2, practice_more=False
    )
    lid = lesson["id"]
    assert lesson["practice"] == [pool(5), pool(1), pool(3)] and lesson["practice_more"] is False
    seen = sam.get(f"/api/lessons/{lid}").json()
    # Without "Solve more" the student gets only what shows first.
    assert seen["practice"] == [pool(5), pool(1)]
    assert sam.put(f"/api/lessons/{lid}/items", json={"kind": "problem", "item": pool(3), "status": "solved"}).status_code == 422
    assert mark(sam, lid, "problem", pool(1), "solved")["percent"] == 50

    # The teacher's report names every pool problem the student can mark.
    report = tara.get(f"/api/lessons/{lid}/progress").json()
    assert [p["ref"] for p in report["items"]["problems"]] == [pool(5), pool(1)]
    assert report["items"]["problems"][0]["title"] == "Pool problem 5"


def test_practice_refs_are_checked(teacher: TestClient) -> None:
    lesson = teacher.post("/api/lessons", json={"chapter_slug": CHAPTER, "tier": "undergrad"}).json()
    url = f"/api/lessons/{lesson['id']}"
    assert teacher.patch(url, json={"practice": [pool(99)]}).status_code == 422
    # Classwork goes in problems and pool problems go in practice.
    assert teacher.patch(url, json={"practice": ["undergrad:classwork:0"]}).status_code == 422
    assert teacher.patch(url, json={"problems": [pool(0)]}).status_code == 422
    assert teacher.patch(url, json={"practice_visible": 0}).status_code == 422
    done = teacher.patch(url, json={"practice": [pool(2), pool(2), pool(0)], "practice_visible": 3}).json()
    assert done["practice"] == [pool(2), pool(0)] and done["practice_visible"] == 3
    # Null goes back to the whole pool and the default count.
    reset = teacher.patch(url, json={"practice": None, "practice_visible": None}).json()
    assert (reset["practice"], reset["practice_visible"]) == (None, 5)
    # A copy keeps the pool settings.
    copy = teacher.post(f"{url}/duplicate", json={}).json()
    assert (copy["practice"], copy["practice_visible"], copy["practice_more"]) == (None, 5, True)


def test_tailored_extra_practice_joins_the_pool(client_for: Callable[..., TestClient]) -> None:
    tara, sam, lesson = setup(client_for, sections=[], problems=[], practice=[pool(0)])
    sam_id = sam.get("/api/auth/me").json()["user"]["id"]
    response = tara.put(
        f"/api/lessons/{lesson['id']}/tailoring/{sam_id}",
        json={"extra_problems": [pool(4), "undergrad:homework:0"]},
    )
    assert response.status_code == 200, response.text
    seen = sam.get(f"/api/lessons/{lesson['id']}").json()
    assert seen["practice"] == [pool(0), pool(4)]
    assert seen["problems"] == ["undergrad:homework:0"]


def test_deep_sections_are_opt_in(client_for: Callable[..., TestClient]) -> None:
    tara, sam, lesson = setup(client_for, problems=[], practice=[])
    lid = lesson["id"]
    core = sam.get(f"/api/lessons/{lid}").json()["progress"]["sections_total"]
    # A lesson that names no sections teaches the core ones alone.
    assert core == len(curriculum.core_sections(curriculum.get_chapter(CHAPTER), "undergrad"))  # type: ignore[arg-type]
    edited = tara.patch(f"/api/lessons/{lid}", json={"sections": ["s-what-you-already-know", "d-a-zyzzyva-argument"]})
    assert edited.status_code == 200, edited.text
    progress = mark(sam, lid, "section", "d-a-zyzzyva-argument", "done")
    assert progress["sections_total"] == 2 and progress["percent"] == 50
    assert tara.patch(f"/api/lessons/{lid}", json={"sections": ["d-nope"]}).status_code == 422
    titles = tara.get(f"/api/lessons/{lid}/progress").json()["items"]["sections"]
    assert titles[1] == {"id": "d-a-zyzzyva-argument", "title": "A zyzzyva argument"}
