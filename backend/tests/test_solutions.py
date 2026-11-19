"""Solutions as a last resort: what a chapter ships, the ladder, the record, the credit, and the teacher's view."""

from __future__ import annotations

from collections.abc import Callable, Iterator
from datetime import datetime, timedelta, timezone
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import curriculum, solutions
from backend.app.main import app
from backend.tests.conftest import HEADERS, grant
from backend.tests.test_curriculum import DEEP, PRACTICE, install_content

CHAPTER = "03-correlation"
URL = f"/api/problems/{CHAPTER}"
# The fixture pool: a choice problem with a hint, and a numerical one without.
MCQ = "undergrad:practice:0"
NAT = "undergrad:practice:1"
# From the book: classwork worked on paper, and homework worked on paper with a hint.
PAPER = "undergrad:classwork:0"
PAPER_HINT = "undergrad:homework:2"


@pytest.fixture(autouse=True)
def content(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    yield install_content(tmp_path, monkeypatch, PRACTICE, DEEP)
    curriculum.reload_content()


class Clock:
    """A clock the test moves by hand, so the hint's wait takes no time."""

    def __init__(self) -> None:
        self.now = datetime(2026, 11, 19, 9, 0, tzinfo=timezone.utc)

    def __call__(self) -> datetime:
        return self.now

    def advance(self, seconds: float) -> None:
        self.now += timedelta(seconds=seconds)


@pytest.fixture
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


def tried(client: TestClient, ref: str, solved: bool = False) -> dict:
    response = client.post(f"{URL}/attempt", json={"ref": ref, "solved": solved})
    assert response.status_code == 200, response.text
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
    for client in (student,):
        mcq, nat = problems(client.get(f"/api/chapters/{CHAPTER}").json())
        for problem in (mcq, nat):
            assert (problem["hint"], problem["answer"], problem["solution"]) == (None, None, None)
            assert problem["correct"] == [] and problem["numeric"] is None
        assert (mcq["has_hint"], mcq["checkable"], mcq["choices"][0]) == (True, True, "$|r| \\le 1$")
        assert (nat["has_hint"], nat["checkable"], nat["tolerance"]) == (False, True, 0.005)
        paper = problems(client.get(f"/api/chapters/{CHAPTER}").json(), "classwork")[0]
        assert paper["checkable"] is False and paper["solution"] is None
    mcq, nat = problems(teacher.get(f"/api/chapters/{CHAPTER}").json())
    assert (mcq["hint"], mcq["answer"], mcq["correct"]) == ("Cauchy-Schwarz.", "A.", ["A"])
    assert nat["numeric"] == {"value": 0.44, "tolerance": 0.005} and mcq["has_hint"] is True
    # The cached chapter itself keeps every part.
    assert curriculum.get_chapter(CHAPTER)["tiers"]["undergrad"]["problems"]["practice"][0]["answer"] == "A."


def test_the_answer_waits_for_a_checked_answer(student: TestClient, clock: Clock) -> None:
    del clock
    refused = reveal(student, MCQ, "solution", 409)
    assert "Have a go first" in refused["detail"]
    reveal(student, MCQ, "answer", 409)
    wrong = check(student, MCQ, ["B"])
    assert wrong["correct"] is False
    assert (wrong["record"]["tries"], wrong["record"]["unlocked"], wrong["record"]["outcome"]) == (1, True, "tried")
    answer = reveal(student, MCQ, "answer")
    assert (answer["text"], answer["correct"]) == ("A.", ["A"])
    # A right answer after the answer was shown earns nothing.
    right = check(student, MCQ, ["A"])
    assert right["correct"] is True
    assert (right["record"]["outcome"], right["record"]["credit"]) == ("viewed", 0.0)


def test_the_hint_unlocks_after_a_minute(student: TestClient, clock: Clock) -> None:
    hint = reveal(student, MCQ, "hint")
    assert hint["text"] == "Cauchy-Schwarz."
    assert hint["record"]["unlocked"] is False and hint["record"]["unlocks_at"] == "2026-11-19T09:01:00.000Z"
    clock.advance(59)
    reveal(student, MCQ, "solution", 409)
    clock.advance(1)
    solution = reveal(student, MCQ, "solution")
    assert solution["text"].startswith("By Cauchy-Schwarz") and "correct" not in solution
    assert solution["record"]["outcome"] == "viewed"
    # Once the solution is open, so is the answer.
    reveal(student, MCQ, "answer")


def test_credit_depends_on_what_was_open_before_solving(student: TestClient, clock: Clock) -> None:
    # On your own: a solution read after solving costs nothing.
    assert check(student, NAT, "0.44")["record"]["outcome"] == "own"
    clock.advance(1)
    assert reveal(student, NAT, "solution")["record"]["credit"] == 1.0
    # With the hint: half.
    reveal(student, MCQ, "hint")
    clock.advance(5)
    record = check(student, MCQ, "A")["record"]
    assert (record["outcome"], record["credit"]) == ("hint", 0.5)
    # A number checks as typed, fractions and commas included.
    assert check(student, NAT, "11/25")["correct"] is True
    assert check(student, NAT, "0,4")["correct"] is False
    body = student.get(URL).json()
    assert body["recorded"] is True and set(body["problems"]) == {MCQ, NAT}
    assert body["tally"] == {"own": 1, "hint": 1, "viewed": 0, "tried": 0, "touched": 2, "credit": 1.5}


def test_a_paper_problem_opens_once_the_student_has_had_a_go(student: TestClient, clock: Clock) -> None:
    reveal(student, PAPER, "answer", 409)
    assert reveal(student, PAPER, "hint", 404)["detail"] == "This problem has no hint"
    assert student.post(f"{URL}/check", json={"ref": PAPER, "answer": "x"}).status_code == 422
    assert student.post(f"{URL}/attempt", json={"ref": MCQ}).status_code == 422
    record = tried(student, PAPER)["record"]
    assert (record["paper"], record["unlocked"], record["outcome"]) == (True, True, "tried")
    clock.advance(1)
    # The answer is how a paper problem is checked, so it costs nothing.
    reveal(student, PAPER, "answer")
    clock.advance(1)
    record = tried(student, PAPER, solved=True)["record"]
    assert (record["outcome"], record["credit"]) == ("own", 1.0)
    # Its solution before solving costs everything.
    tried(student, PAPER_HINT)
    clock.advance(1)
    reveal(student, PAPER_HINT, "solution")
    clock.advance(1)
    assert tried(student, PAPER_HINT, solved=True)["record"]["outcome"] == "viewed"


def test_teachers_are_not_recorded(
    teacher: TestClient, client_for: Callable[..., TestClient], clock: Clock
) -> None:
    del clock
    assert reveal(teacher, PAPER, "solution")["record"] is None
    assert check(teacher, MCQ, "A") == {"ref": MCQ, "correct": True, "record": None}
    assert teacher.get(URL).json() == {
        "recorded": False,
        "problems": {},
        "tally": {"own": 0, "hint": 0, "viewed": 0, "tried": 0, "touched": 0, "credit": 0.0},
    }
    assert TestClient(app).get(URL).status_code == 401
    assert TestClient(app, headers=HEADERS).post(f"{URL}/attempt", json={"ref": PAPER}).status_code == 401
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


def mark(client: TestClient, lesson_id: int, ref: str, status: str) -> str:
    response = client.put(f"/api/lessons/{lesson_id}/items", json={"kind": "problem", "item": ref, "status": status})
    assert response.status_code == 200, response.text
    return response.json()["problems"][ref]


def test_a_lesson_mark_counts_and_cannot_hide_a_seen_solution(
    client_for: Callable[..., TestClient], clock: Clock
) -> None:
    _, sam, lid = lesson_for(client_for)
    # Marking a paper problem in a lesson is having a go at it.
    assert mark(sam, lid, PAPER, "stuck") == "stuck"
    clock.advance(1)
    reveal(sam, PAPER, "solution")
    clock.advance(1)
    assert mark(sam, lid, PAPER, "solved") == "attempted"
    # An auto-checked problem is solved by a checked answer, not a mark.
    check(sam, "undergrad:homework:0", "C")
    assert mark(sam, lid, "undergrad:homework:0", "solved") == "solved"
    assert mark(sam, lid, "undergrad:homework:1", "solved") == "solved"
    record = sam.get(URL).json()["problems"]
    assert record[PAPER]["outcome"] == "viewed"
    assert record["undergrad:homework:0"]["outcome"] == "own"
    assert "undergrad:homework:1" not in record


def test_the_teacher_sees_what_a_student_opened(client_for: Callable[..., TestClient], clock: Clock) -> None:
    tara, sam, _ = lesson_for(client_for)
    check(sam, MCQ, "B")
    clock.advance(30)
    reveal(sam, MCQ, "answer")
    check(sam, NAT, "0.44")
    sam_id = sam.get("/api/auth/me").json()["user"]["id"]
    report = tara.get(f"/api/students/{sam_id}").json()["solutions"]
    assert report["chapters"] == [
        {
            "slug": CHAPTER,
            "title": curriculum.get_chapter(CHAPTER)["title"],
            "own": 1,
            "hint": 0,
            "viewed": 1,
            "tried": 0,
            "touched": 2,
            "credit": 1.0,
        }
    ]
    [opened] = report["opened"]
    assert (opened["ref"], opened["title"], opened["parts"], opened["outcome"]) == (MCQ, "Pick the bound", ["answer"], "viewed")
    assert opened["tried_at"] == "2026-11-19T09:00:00.000Z" and opened["at"] == "2026-11-19T09:00:30.000Z"
    # Another student's record is not theirs to see.
    assert client_for("tom").get(f"/api/students/{sam_id}").status_code == 404


def test_no_part_for_someone_who_may_not_read_the_chapter(client_for: Callable[..., TestClient]) -> None:
    anonymous = TestClient(app, headers=HEADERS)
    assert anonymous.post(f"{URL}/reveal", json={"ref": MCQ, "part": "hint"}).status_code == 401
    assert anonymous.post(f"{URL}/check", json={"ref": MCQ, "answer": ["A"]}).status_code == 401
    ungranted = client_for("una", "student")
    assert ungranted.post(f"{URL}/reveal", json={"ref": MCQ, "part": "hint"}).status_code == 404
    assert ungranted.get(URL).status_code == 404
