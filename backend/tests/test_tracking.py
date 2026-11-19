"""Active time and sections seen: the heartbeat's limits, who is counted, and what the teacher sees."""

from __future__ import annotations

import sqlite3
from collections.abc import Callable, Iterator
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import curriculum, solutions
from backend.app.config import get_settings
from backend.tests.conftest import user_id
from backend.tests.test_curriculum import DEEP, PRACTICE, install_content

CHAPTER = "03-correlation"
BEAT = f"/api/study/{CHAPTER}"
MCQ = "undergrad:practice:0"
NAT = "undergrad:practice:1"
PAPER = "undergrad:classwork:0"
FIRST = "s-what-you-already-know"


@pytest.fixture(autouse=True)
def content(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    yield install_content(tmp_path, monkeypatch, PRACTICE, DEEP)
    curriculum.reload_content()


class Clock:
    """A clock the test moves by hand."""

    def __init__(self) -> None:
        self.now = datetime(2026, 11, 19, 9, 0, tzinfo=timezone.utc)

    def __call__(self) -> datetime:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += timedelta(seconds=seconds)


@pytest.fixture(autouse=True)
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    found = Clock()
    monkeypatch.setattr(solutions, "clock", found)
    return found


@pytest.fixture
def school(client_for: Callable[..., TestClient]) -> tuple[TestClient, TestClient]:
    """Tara, and Sam in her lesson on the chapter, so she sees his work."""
    tara = client_for("tara")
    sam = client_for("sam", "student")
    lesson = tara.post("/api/lessons", json={"chapter_slug": CHAPTER, "tier": "undergrad"}).json()
    assert sam.post("/api/join", json={"code": lesson["share_code"]}).status_code == 200
    return tara, sam


def beat(client: TestClient, status: int = 200, **body: object) -> dict:
    response = client.post(BEAT, json={"tier": "undergrad", "day": "2026-11-19", **body})
    assert response.status_code == status, response.text
    return response.json()


def rows(sql: str) -> list[tuple]:
    conn = sqlite3.connect(get_settings().db_path)
    try:
        return conn.execute(sql).fetchall()
    finally:
        conn.close()


def test_a_beat_adds_no_more_than_the_time_that_has_passed(school: tuple, clock: Clock) -> None:
    _, sam = school
    # The first beat may add up to 30 seconds.
    assert beat(sam, reading=20)["counted"] == 20
    # A second tab, or a replay, at the same moment adds nothing.
    assert beat(sam, reading=15)["counted"] == 0
    # Ten seconds on, a beat claiming twenty is scaled to ten, spread over its items.
    clock.advance(10)
    assert beat(sam, reading=10, problems={MCQ: 10})["counted"] == 10
    # However long the gap, one beat adds at most 30 seconds.
    clock.advance(600)
    assert beat(sam, reading=600)["counted"] == 30
    assert rows("SELECT tier, item, day, seconds FROM study_time ORDER BY item") == [
        ("undergrad", "", "2026-11-19", 55.0),
        ("undergrad", "practice:0", "2026-11-19", 5.0),
    ]


def test_a_day_far_from_the_servers_is_ignored(school: tuple, clock: Clock) -> None:
    _, sam = school
    # The student's own day, a day ahead of the server's, is theirs to keep.
    beat(sam, reading=5, day="2026-11-20")
    clock.advance(5)
    beat(sam, reading=5, day="2030-01-01")
    assert rows("SELECT day FROM study_time ORDER BY day") == [("2026-11-19",), ("2026-11-20",)]


def test_sections_count_once_and_only_real_ones(school: tuple) -> None:
    _, sam = school
    found = beat(sam, seen=["opening", FIRST, "s-no-such-section", "d-a-zyzzyva-argument", FIRST])
    assert found == {"counted": 0, "seen": 3}
    assert beat(sam, seen=[FIRST])["seen"] == 0
    assert rows("SELECT section FROM sections_seen ORDER BY section") == [
        ("d-a-zyzzyva-argument",),
        ("opening",),
        (FIRST,),
    ]


def test_bad_beats_are_refused(school: tuple, client_for: Callable[..., TestClient]) -> None:
    _, sam = school
    assert sam.post("/api/study/nope", json={"tier": "undergrad"}).status_code == 404
    beat(sam, 422, tier="kindergarten")
    beat(sam, 422, problems={"undergrad:quiz:0": 5})
    beat(sam, 422, problems={MCQ: -1})
    beat(sam, 422, reading=99_999)
    assert client_for().post(BEAT, json={"tier": "undergrad"}).status_code == 401


def test_teachers_and_teachers_viewing_as_a_student_are_not_counted(school: tuple) -> None:
    tara, sam = school
    assert beat(tara, reading=20, problems={MCQ: 5}, seen=[FIRST]) == {"counted": 0, "seen": 0}
    assert tara.post(f"/api/students/{user_id(sam)}/impersonate").status_code == 200
    assert tara.post(BEAT, json={"tier": "undergrad", "reading": 20}).status_code == 403
    assert rows("SELECT * FROM study_time") == [] and rows("SELECT * FROM sections_seen") == []


def test_the_teacher_sees_time_sections_and_answers(school: tuple, clock: Clock) -> None:
    tara, sam = school
    sam_id = user_id(sam)
    beat(sam, reading=25, seen=["opening", FIRST, "d-a-zyzzyva-argument"])
    clock.advance(30)
    beat(sam, problems={MCQ: 20, PAPER: 10})
    clock.advance(1)
    sam.post(f"/api/problems/{CHAPTER}/check", json={"ref": MCQ, "answer": ["B"]})
    clock.advance(1)
    sam.post(f"/api/problems/{CHAPTER}/reveal", json={"ref": MCQ, "part": "hint"})
    clock.advance(1)
    sam.post(f"/api/problems/{CHAPTER}/check", json={"ref": MCQ, "answer": ["A"]})
    clock.advance(1)
    sam.post(f"/api/problems/{CHAPTER}/attempt", json={"ref": PAPER, "answer": "my working"})

    work = tara.get(f"/api/students/{sam_id}").json()["work"]
    core = 1 + len(curriculum.core_sections(curriculum.get_chapter(CHAPTER), "undergrad"))
    assert work["totals"] == {
        "reading_seconds": 25,
        "question_seconds": 30,
        "attempted": 2,
        "touched": 2,
        "solved": 1,
        "first_try": 0,
        "hints": 1,
        "answers": 0,
        "solutions": 0,
        "credit": 0.75,
        "active_days": 1,
        "last_active": "2026-11-19T09:00:34.000Z",
    }
    [row] = work["chapters"]
    assert (row["slug"], row["tiers"], row["sections_seen"], row["sections_total"]) == (CHAPTER, ["undergrad"], 2, core)
    assert (row["deep_seen"], row["deep_total"], row["percent"]) == (1, 2, round(200 / core))
    assert (row["reading_seconds"], row["question_seconds"], row["solved"], row["hints"]) == (25, 30, 1, 1)
    kinds = [event["kind"] for event in work["timeline"]]
    assert kinds == ["started", "solved", "revealed", "started", "worked", "read"]
    solved = work["timeline"][1]
    assert (solved["label"], solved["try"], solved["outcome"], solved["chapter_title"]) == (
        "Practice 1",
        2,
        "hint",
        curriculum.get_chapter(CHAPTER)["title"],
    )

    detail = tara.get(f"/api/students/{sam_id}/work/{CHAPTER}").json()
    [level] = detail["levels"]
    assert level["sections"][0] == {"id": "opening", "title": "Opening", "deep": False, "seen_at": "2026-11-19T09:00:00.000Z"}
    assert [p["ref"] for p in detail["problems"]] == [PAPER, MCQ]
    paper, mcq = detail["problems"]
    assert (paper["seconds"], paper["paper"], paper["answers"][0]["answer"]) == (10, True, "my working")
    assert (mcq["seconds"], mcq["record"]["credit"]) == (20, 0.75)
    assert [(a["n"], a["answer"], a["correct"]) for a in mcq["answers"]] == [(1, ["B"], False), (2, ["A"], True)]
    assert mcq["opened_at"] == "2026-11-19T09:00:10.000Z"
    assert detail["days"] == [{"day": "2026-11-19", "reading_seconds": 25, "question_seconds": 30}]

    # Only the student's own teachers see any of it.
    assert client_for_stranger(tara).get(f"/api/students/{sam_id}/work/{CHAPTER}").status_code == 404
    assert sam.get(f"/api/students/{sam_id}/work/{CHAPTER}").status_code == 403
    assert tara.get(f"/api/students/{sam_id}/work/nope").status_code == 404


def client_for_stranger(tara: TestClient) -> TestClient:
    """Tom, a teacher with no students."""
    tom = TestClient(tara.app, headers=dict(tara.headers))
    tom.cookies.clear()
    response = tom.post("/api/auth/dev-login", json={"username": "tom", "role": "teacher"})
    assert response.status_code == 200
    return tom


def test_the_teachers_dashboard_sums_up_each_students_week(school: tuple, clock: Clock) -> None:
    tara, sam = school
    beat(sam, reading=20, problems={MCQ: 10})
    for answer in ("B", "C", "D", "A"):
        clock.advance(1)
        sam.post(f"/api/problems/{CHAPTER}/check", json={"ref": NAT if answer == "A" else MCQ, "answer": answer})
    clock.advance(1)
    sam.post(f"/api/problems/{CHAPTER}/reveal", json={"ref": MCQ, "part": "solution"})
    [row] = tara.get("/api/dashboard").json()["week"]
    assert row["student"]["username"] == "sam"
    assert {key: row[key] for key in ("reading_seconds", "question_seconds", "answers", "solved", "solutions")} == {
        "reading_seconds": 20,
        "question_seconds": 10,
        "answers": 4,
        "solved": 0,
        "solutions": 1,
    }


def test_the_student_dashboard_counts_solutions_viewed(school: tuple, clock: Clock) -> None:
    _, sam = school
    for answer in ("B", "C", "D"):
        clock.advance(1)
        sam.post(f"/api/problems/{CHAPTER}/check", json={"ref": MCQ, "answer": answer})
    clock.advance(1)
    assert sam.post(f"/api/problems/{CHAPTER}/reveal", json={"ref": MCQ, "part": "solution"}).status_code == 200
    assert sam.get("/api/dashboard").json()["problems"]["solutions"] == 1
