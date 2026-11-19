"""The answer ladder: what a chapter ships, each rung, the record, the credit, and the migration of old records."""

from __future__ import annotations

import sqlite3
from collections.abc import Callable, Iterator
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import curriculum, db, solutions
from backend.app.config import get_settings
from backend.app.main import app
from backend.tests.conftest import HEADERS, grant
from backend.tests.test_curriculum import DEEP, PRACTICE, install_content

CHAPTER = "03-correlation"
URL = f"/api/problems/{CHAPTER}"
# The fixture pool: a choice problem with a hint, and a numerical one without.
MCQ = "undergrad:practice:0"
NAT = "undergrad:practice:1"
# From the book: a choice problem with a hint, written classwork without a
# hint, and written homework with one.
HOMEWORK_MCQ = "undergrad:homework:0"
PAPER = "undergrad:classwork:0"
PAPER_HINT = "undergrad:homework:2"


@pytest.fixture(autouse=True)
def content(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    yield install_content(tmp_path, monkeypatch, PRACTICE, DEEP)
    curriculum.reload_content()


class Clock:
    """A clock that moves on a second each time it is read, so every answer and reveal comes in order."""

    def __init__(self) -> None:
        self.now = datetime(2026, 11, 19, 9, 0, tzinfo=timezone.utc)

    def __call__(self) -> datetime:
        self.now += timedelta(seconds=1)
        return self.now


@pytest.fixture(autouse=True)
def clock(monkeypatch: pytest.MonkeyPatch) -> Clock:
    found = Clock()
    monkeypatch.setattr(solutions, "clock", found)
    return found


def reveal(client: TestClient, ref: str, part: str, status: int = 200) -> dict:
    response = client.post(f"{URL}/reveal", json={"ref": ref, "part": part})
    assert response.status_code == status, response.text
    return response.json()


def check(client: TestClient, ref: str, answer: str | list[str]) -> dict:
    response = client.post(f"{URL}/check", json={"ref": ref, "answer": answer})
    assert response.status_code == 200, response.text
    return response.json()


def write(client: TestClient, ref: str, answer: str) -> dict:
    response = client.post(f"{URL}/attempt", json={"ref": ref, "answer": answer})
    assert response.status_code == 200, response.text
    return response.json()


def mark(client: TestClient, ref: str, right: bool, status: int = 200) -> dict:
    response = client.post(f"{URL}/mark", json={"ref": ref, "right": right})
    assert response.status_code == status, response.text
    return response.json()


def problems(body: dict, kind: str = "practice") -> list[dict]:
    return body["tiers"]["undergrad"]["problems"][kind]


@pytest.fixture
def student(client_for: Callable[..., TestClient]) -> TestClient:
    """A student who may read the chapter the problems are in."""
    client = client_for("sam", "student")
    grant(client, CHAPTER)
    return client


def test_only_a_teacher_gets_the_parts_with_the_chapter(student: TestClient, teacher: TestClient) -> None:
    mcq, nat = problems(student.get(f"/api/chapters/{CHAPTER}").json())
    for problem in (mcq, nat):
        assert (problem["hint"], problem["answer"], problem["solution"]) == (None, None, None)
        assert problem["correct"] == [] and problem["numeric"] is None
    assert (mcq["has_hint"], mcq["checkable"], mcq["choices"][0]) == (True, True, "$|r| \\le 1$")
    assert (nat["has_hint"], nat["checkable"], nat["tolerance"]) == (False, True, 0.005)
    paper = problems(student.get(f"/api/chapters/{CHAPTER}").json(), "classwork")[0]
    assert paper["checkable"] is False and paper["solution"] is None
    mcq, nat = problems(teacher.get(f"/api/chapters/{CHAPTER}").json())
    assert (mcq["hint"], mcq["answer"], mcq["correct"]) == ("Cauchy-Schwarz.", "A.", ["A"])
    assert nat["numeric"] == {"value": 0.44, "tolerance": 0.005} and mcq["has_hint"] is True
    # The cached chapter itself keeps every part.
    assert curriculum.get_chapter(CHAPTER)["tiers"]["undergrad"]["problems"]["practice"][0]["answer"] == "A."


def test_a_checked_problem_climbs_hint_answer_solution(student: TestClient) -> None:
    assert reveal(student, MCQ, "hint", 409)["detail"] == "Check an answer first to unlock the hint."
    assert reveal(student, MCQ, "answer", 409)["detail"] == "Answer twice to unlock the answer."
    assert reveal(student, MCQ, "solution", 409)["detail"] == "The solution unlocks after the answer."

    first = check(student, MCQ, ["B"])
    assert first["correct"] is False
    assert (first["record"]["tries"], first["record"]["outcome"]) == (1, "tried")
    assert first["record"]["locked"] == {
        "answer": "Answer once more to unlock the answer.",
        "solution": "The solution unlocks after the answer.",
    }
    assert reveal(student, MCQ, "hint")["text"] == "Cauchy-Schwarz."
    reveal(student, MCQ, "answer", 409)

    second = check(student, MCQ, "C")["record"]
    assert second["locked"] == {"solution": "Answer once more to unlock the solution."}
    reveal(student, MCQ, "solution", 409)
    answer = reveal(student, MCQ, "answer")
    assert (answer["text"], answer["correct"]) == ("A.", ["A"])

    third = check(student, MCQ, "D")["record"]
    assert third["locked"] == {}
    solution = reveal(student, MCQ, "solution")
    assert solution["text"].startswith("By Cauchy-Schwarz") and "correct" not in solution
    # A right answer after the solution earns nothing.
    right = check(student, MCQ, "A")
    assert right["correct"] is True
    record = right["record"]
    assert (record["outcome"], record["credit"], record["solved_try"], record["tries"]) == ("solution", 0.0, 4, 4)


def test_without_a_hint_the_first_wrong_answer_opens_nothing(student: TestClient) -> None:
    assert reveal(student, NAT, "hint", 404)["detail"] == "This problem has no hint"
    first = check(student, NAT, "0.5")["record"]
    assert first["locked"] == {
        "answer": "Answer once more to unlock the answer.",
        "solution": "The solution unlocks after the answer.",
    }
    assert "answer" not in check(student, NAT, "0.6")["record"]["locked"]
    reveal(student, NAT, "answer")
    # Once the answer is out, the solution needs one more wrong answer.
    reveal(student, NAT, "solution", 409)
    check(student, NAT, "0.7")
    reveal(student, NAT, "solution")


def test_credit_depends_on_what_was_open_before_solving(student: TestClient) -> None:
    # On your own, first time: a solution read after solving costs nothing,
    # and needs no climbing.
    own = check(student, NAT, "0.44")["record"]
    assert (own["outcome"], own["credit"], own["solved_try"], own["locked"]) == ("own", 1.0, 1, {})
    assert reveal(student, NAT, "solution")["record"]["credit"] == 1.0
    # With the hint: three quarters.
    check(student, MCQ, "B")
    reveal(student, MCQ, "hint")
    hint = check(student, MCQ, "A")["record"]
    assert (hint["outcome"], hint["credit"], hint["solved_try"]) == ("hint", 0.75, 2)
    # After the answer: a quarter.
    check(student, HOMEWORK_MCQ, "A")
    check(student, HOMEWORK_MCQ, "B")
    reveal(student, HOMEWORK_MCQ, "answer")
    assert check(student, HOMEWORK_MCQ, "C")["record"]["credit"] == 0.25
    # A number checks as typed, fractions and commas included.
    assert check(student, NAT, "11/25")["correct"] is True
    assert check(student, NAT, "0,4")["correct"] is False
    body = student.get(URL).json()
    assert body["recorded"] is True and set(body["problems"]) == {MCQ, NAT, HOMEWORK_MCQ}
    assert body["tally"] == {
        "own": 1,
        "hint": 1,
        "answer": 1,
        "solution": 0,
        "tried": 0,
        "touched": 3,
        "solved": 3,
        "first_try": 1,
        "hints": 1,
        "answers": 1,
        "solutions": 0,
        "credit": 2.0,
    }


def test_a_written_problem_is_submitted_compared_and_marked(student: TestClient) -> None:
    assert reveal(student, PAPER_HINT, "hint", 409)["detail"] == "Submit an answer first to unlock the hint."
    assert student.post(f"{URL}/check", json={"ref": PAPER_HINT, "answer": "x"}).status_code == 422
    assert student.post(f"{URL}/attempt", json={"ref": MCQ, "answer": "A"}).status_code == 422
    assert student.post(f"{URL}/attempt", json={"ref": PAPER_HINT, "answer": "   "}).status_code == 422

    first = write(student, PAPER_HINT, "  r shrinks by the reliabilities  ")["record"]
    assert first["last_answer"] == "r shrinks by the reliabilities"
    assert first["locked"]["answer"] == "Submit once more to unlock the answer."
    assert mark(student, PAPER_HINT, True, 409)["detail"] == "Open the answer and compare it with yours first"
    reveal(student, PAPER_HINT, "hint")
    second = write(student, PAPER_HINT, "r times the root of both reliabilities")["record"]
    assert second["locked"] == {
        "solution": "Compare with the answer first. The solution unlocks if you got it wrong."
    }
    reveal(student, PAPER_HINT, "answer")
    assert reveal(student, PAPER_HINT, "solution", 409)["detail"].startswith("Mark yourself against the answer")
    wrong = mark(student, PAPER_HINT, False)["record"]
    assert (wrong["self_mark"], wrong["locked"], wrong["solved_at"]) == ("wrong", {}, None)
    assert mark(student, PAPER_HINT, True, 409)["detail"] == "You've already marked this one"
    reveal(student, PAPER_HINT, "solution")
    record = student.get(URL).json()["problems"][PAPER_HINT]
    assert (record["outcome"], record["credit"], record["tries"]) == ("solution", 0.0, 2)

    # Without a hint, and marked right: the answer is how it was checked, so full credit.
    write(student, PAPER, "0.5")
    write(student, PAPER, "1/2")
    reveal(student, PAPER, "answer")
    right = mark(student, PAPER, True)["record"]
    assert (right["outcome"], right["credit"], right["solved_try"], right["self_mark"]) == ("own", 1.0, 2, "right")
    reveal(student, PAPER, "solution")
    assert student.get(URL).json()["problems"][PAPER]["credit"] == 1.0


def test_every_answer_is_kept_in_order(student: TestClient, client_for: Callable[..., TestClient]) -> None:
    check(student, MCQ, ["B"])
    check(student, MCQ, ["A"])
    write(student, PAPER, "first go")
    write(student, PAPER, "second go")
    reveal(student, PAPER, "answer")
    mark(student, PAPER, False)
    conn = sqlite3.connect(get_settings().db_path)
    rows = conn.execute(
        "SELECT problem, n, answer, correct, self_mark FROM problem_answers ORDER BY problem, n"
    ).fetchall()
    assert rows == [
        ("classwork:0", 1, '"first go"', None, None),
        ("classwork:0", 2, '"second go"', None, "wrong"),
        ("practice:0", 1, '["B"]', 0, None),
        ("practice:0", 2, '["A"]', 1, None),
    ]


def test_teachers_are_not_recorded(teacher: TestClient, client_for: Callable[..., TestClient]) -> None:
    # A teacher opens anything at once.
    assert reveal(teacher, PAPER, "solution")["record"] is None
    assert check(teacher, MCQ, "A") == {"ref": MCQ, "correct": True, "record": None}
    assert write(teacher, PAPER, "x") == {"ref": PAPER, "record": None}
    assert mark(teacher, PAPER, True) == {"ref": PAPER, "record": None}
    body = teacher.get(URL).json()
    assert body["recorded"] is False and body["problems"] == {} and body["tally"]["touched"] == 0
    assert TestClient(app).get(URL).status_code == 401
    assert TestClient(app, headers=HEADERS).post(f"{URL}/attempt", json={"ref": PAPER, "answer": "x"}).status_code == 401
    # Writes need the forgery header, like every other write.
    bare = client_for("sam", "student")
    bare.headers.pop("X-Requested-With")
    assert bare.post(f"{URL}/check", json={"ref": MCQ, "answer": "A"}).status_code == 403


def test_bad_refs_and_answers_are_refused(student: TestClient) -> None:
    assert student.post("/api/problems/nope/reveal", json={"ref": MCQ, "part": "hint"}).status_code == 404
    for ref in ("undergrad:practice:9", "undergrad:quiz:0", "research:homework:0", "nonsense"):
        assert student.post(f"{URL}/reveal", json={"ref": ref, "part": "hint"}).status_code == 404
    assert student.post(f"{URL}/reveal", json={"ref": MCQ, "part": "all"}).status_code == 422
    assert student.post(f"{URL}/check", json={"ref": MCQ, "answer": ["AB"]}).status_code == 422
    assert student.post(f"{URL}/attempt", json={"ref": PAPER, "answer": "x" * 20_001}).status_code == 422


def test_parse_number_reads_like_the_page() -> None:
    assert solutions.parse_number(" 3/8 ") == 0.375
    assert solutions.parse_number("+1,5") == 1.5
    assert solutions.parse_number("1e-2") == 0.01
    for bad in ("", "1/0", "abc", "1..2"):
        assert solutions.parse_number(bad) is None


def lesson_for(client_for: Callable[..., TestClient]) -> tuple[TestClient, TestClient, int]:
    tara = client_for("tara")
    sam = client_for("sam", "student")
    lesson = tara.post("/api/lessons", json={"chapter_slug": CHAPTER, "tier": "undergrad"})
    assert lesson.status_code == 201, lesson.text
    assert sam.post("/api/join", json={"code": lesson.json()["share_code"]}).status_code == 200
    return tara, sam, lesson.json()["id"]


def lesson_mark(client: TestClient, lesson_id: int, ref: str, status: str) -> str:
    response = client.put(f"/api/lessons/{lesson_id}/items", json={"kind": "problem", "item": ref, "status": status})
    assert response.status_code == 200, response.text
    return response.json()["problems"][ref]


def test_a_lesson_mark_cannot_hide_a_seen_solution(client_for: Callable[..., TestClient]) -> None:
    _, sam, lid = lesson_for(client_for)
    # A lesson's mark leaves the record alone.
    assert lesson_mark(sam, lid, PAPER, "stuck") == "stuck"
    assert PAPER not in sam.get(URL).json()["problems"]
    write(sam, PAPER, "a")
    write(sam, PAPER, "b")
    reveal(sam, PAPER, "answer")
    mark(sam, PAPER, False)
    reveal(sam, PAPER, "solution")
    assert lesson_mark(sam, lid, PAPER, "solved") == "attempted"
    check(sam, HOMEWORK_MCQ, "C")
    assert lesson_mark(sam, lid, HOMEWORK_MCQ, "solved") == "solved"


def test_old_records_move_to_the_ladder(tmp_path: Path) -> None:
    """Step 9 keeps each old attempt's last answer as its one answer, and which try solved it."""
    path = tmp_path / "old.db"
    conn = sqlite3.connect(path, isolation_level=None)
    conn.row_factory = sqlite3.Row
    steps = db.MIGRATIONS
    try:
        db.MIGRATIONS = steps[:8]
        db.migrate(conn)
    finally:
        db.MIGRATIONS = steps
    conn.execute("INSERT INTO users (id, sub, username, role, created_at, last_login_at) VALUES (1, 'dev:sam', 'sam', 'student', 'x', 'x')")
    conn.execute(
        """
        INSERT INTO problem_attempts (user_id, chapter_slug, tier, problem, tries, tried_at, solved_at,
                                      last_answer, last_correct, updated_at)
        VALUES (1, 'c', 'undergrad', 'practice:0', 3, 'a', 'b', '["A"]', 1, '2026-11-01T00:00:00.000Z'),
               (1, 'c', 'undergrad', 'classwork:0', 0, 'a', NULL, NULL, NULL, '2026-11-01T00:00:00.000Z')
        """
    )
    db.migrate(conn)
    assert [tuple(row) for row in conn.execute("SELECT problem, solved_try FROM problem_attempts ORDER BY problem")] == [
        ("classwork:0", None),
        ("practice:0", 3),
    ]
    assert [tuple(row) for row in conn.execute("SELECT problem, n, answer, correct FROM problem_answers")] == [
        ("practice:0", 3, '["A"]', 1)
    ]
