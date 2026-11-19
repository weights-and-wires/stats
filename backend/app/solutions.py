"""The answer ladder: each problem's hint, answer, and working, served one at a time as the student earns them.

A student's chapter comes without any problem's hint, answer, solution,
correct letters, or checked value. Every problem has an answer box. An
auto-checked problem, a choice problem with its letters or a numerical one
with its value, is answered with `POST /api/problems/{slug}/check`; a written
one, any other, with `POST /api/problems/{slug}/attempt`, which keeps the text.
Each part comes from `POST /api/problems/{slug}/reveal` once the ladder has
reached it, and is recorded the first time the student opens it. Every answer
is kept, in order, with when it came and whether it was right. A teacher gets
every part inline, and nothing a teacher does is recorded.

The ladder, while the problem is unsolved:

- An auto-checked problem: one wrong answer opens the hint, two open the
  answer, and three open the solution, as does one more wrong answer after
  the answer was shown. A problem without a hint opens nothing on the first.
- A written problem: one answer submitted opens the hint and two open the
  answer, to compare with. The student then marks themselves with
  `POST /api/problems/{slug}/mark`, right or wrong, once. Only "wrong" opens
  the solution.

A part already opened stays open. A right answer, or "I got it right", solves
the problem, and from then on every part is open and costs nothing. A route
asked for a part the ladder hasn't reached answers 409, with what opens it.

Scoring. Each problem a student has touched has one outcome, from what was
open before it was solved:

- `own`: solved with nothing open. Full credit.
- `hint`: solved with the hint open. Three quarters.
- `answer`: an auto-checked problem solved after its answer was shown. A
  quarter. A written problem's answer is how the student checks their work,
  so it never counts against them.
- `solution`: the solution was open before the problem was solved. Nothing,
  solved or not.
- `tried`: answered, or a part opened, and not solved yet. Nothing yet.

Rows are per chapter and ref, not per lesson, so a solution seen in the open
book counts in every lesson that sets the problem. A lesson's "solved" mark
on a problem whose outcome is `solution` is kept as "attempted".
"""

from __future__ import annotations

import copy
import math
import re
import sqlite3
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from datetime import datetime, timezone
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field

from . import classes, curriculum, db, grants
from .auth import User, require_user

router = APIRouter(prefix="/api/problems")

PARTS = ("hint", "answer", "solution")
# How many answers an unsolved problem needs before each part opens.
HINT_AFTER = 1
ANSWER_AFTER = 2
SOLUTION_AFTER = 3
CREDIT = {"own": 1.0, "hint": 0.75, "answer": 0.25}
OUTCOMES = ("own", "hint", "answer", "solution", "tried")
# The longest written answer kept, in characters.
WRITTEN_MAX = 20_000


def clock() -> datetime:
    """The current time. Tests replace it to put answers, reveals, and heartbeats in order."""
    return datetime.now(timezone.utc)


def stamp(moment: datetime | None = None) -> str:
    """A UTC time to the millisecond, in a form that sorts as it compares."""
    moment = moment or clock()
    return moment.strftime("%Y-%m-%dT%H:%M:%S.") + f"{moment.microsecond // 1000:03d}Z"


def parse_stamp(value: str) -> datetime:
    """A time from `stamp`, or from `db.now`, which has no milliseconds."""
    if "." not in value:
        value = value.replace("Z", ".000Z")
    return datetime.strptime(value.replace("Z", "+0000"), "%Y-%m-%dT%H:%M:%S.%f%z")


# The problems --------------------------------------------------------------


def checkable(problem: Mapping[str, Any]) -> bool:
    """Whether an answer is checked on the page: a choice problem with its letters, or a number."""
    if problem.get("type") in ("mcq", "msq") and problem.get("correct") and problem.get("choices"):
        return True
    return problem.get("type") == "nat" and problem.get("numeric") is not None


def reader_chapter(chapter: dict[str, Any], user: User | None) -> dict[str, Any]:
    """A chapter as `user` may read it.

    Every problem gains `has_hint` and `checkable`, and a numerical one
    `tolerance`, so the page can lay out what it can't yet show. A teacher
    keeps every part. Anyone else gets the problems without them.
    """
    teacher = user is not None and user.is_teacher
    tiers: dict[str, Any] = {}
    for tier, body in chapter["tiers"].items():
        sets: dict[str, list[dict[str, Any]]] = {}
        for kind, problems in body["problems"].items():
            out = []
            for problem in problems:
                shown = copy.copy(problem)
                shown["has_hint"] = bool(problem.get("hint"))
                shown["checkable"] = checkable(problem)
                numeric = problem.get("numeric")
                shown["tolerance"] = numeric["tolerance"] if numeric else None
                if not teacher:
                    shown.update(hint=None, answer=None, solution=None, correct=[], numeric=None)
                out.append(shown)
            sets[kind] = out
        tiers[tier] = {**body, "problems": sets}
    return {**chapter, "tiers": tiers}


def locate(slug: str, ref: str) -> tuple[dict[str, Any], str, str, dict[str, Any]] | None:
    """The chapter, tier, `kind:index`, and problem a ref names, or None."""
    chapter = curriculum.get_chapter(slug)
    if chapter is None:
        return None
    tier, kind, index = (ref.split(":") + ["", ""])[:3]
    body = chapter["tiers"].get(tier)
    if body is None or kind not in curriculum.PROBLEM_KINDS or not index.isdigit():
        return None
    problems = body["problems"][kind]
    if int(index) >= len(problems):
        return None
    return chapter, tier, f"{kind}:{int(index)}", problems[int(index)]


def _found(slug: str, ref: str) -> tuple[dict[str, Any], str, str, dict[str, Any]]:
    found = locate(slug, ref)
    if found is None:
        if curriculum.get_chapter(slug) is None:
            raise HTTPException(status_code=404, detail="No such chapter")
        raise HTTPException(status_code=404, detail="No such problem")
    return found


def parse_number(text: str) -> float | None:
    """A typed number, allowing a fraction such as `3/8`, a leading `+`, and a comma for the decimal point.

    The page's `parseNumber` reads the same way.
    """
    cleaned = re.sub(r"\s+", "", text).replace(",", ".")
    if cleaned.startswith("+"):
        cleaned = cleaned[1:]
    if not cleaned:
        return None
    fraction = re.fullmatch(r"(-?\d+(?:\.\d+)?)/(-?\d+(?:\.\d+)?)", cleaned)
    if fraction:
        bottom = float(fraction[2])
        return None if bottom == 0 else float(fraction[1]) / bottom
    if not re.fullmatch(r"-?(\d+\.?\d*|\.\d+)(e-?\d+)?", cleaned, re.IGNORECASE):
        return None
    value = float(cleaned)
    return value if math.isfinite(value) else None


def is_correct(problem: Mapping[str, Any], answer: str | list[str]) -> bool:
    numeric = problem.get("numeric")
    if problem.get("type") == "nat" and numeric:
        value = parse_number(answer) if isinstance(answer, str) else None
        # A hair of slack so a value typed at the tolerance's edge isn't lost to rounding.
        return value is not None and abs(value - numeric["value"]) <= numeric["tolerance"] + 1e-9
    picked = sorted(a for a in ([answer] if isinstance(answer, str) else answer) if a)
    return picked == sorted(problem.get("correct") or [])


# Records -------------------------------------------------------------------


@dataclass
class Touched:
    """What one student has done with one problem: its attempt row, when each part opened, and every answer."""

    attempt: sqlite3.Row | None = None
    reveals: dict[str, str] = field(default_factory=dict)
    answers: list[sqlite3.Row] = field(default_factory=list)


def outcome(paper: bool, touched: Touched) -> str | None:
    """A problem's outcome, one of `OUTCOMES`, or None when it is untouched."""
    attempt, reveals = touched.attempt, touched.reveals
    solved = attempt["solved_at"] if attempt else None

    def before(part: str) -> bool:
        at = reveals.get(part)
        # A reveal in the same millisecond as the solve counts as before it.
        return at is not None and (solved is None or at <= solved)

    if before("solution"):
        return "solution"
    if solved:
        if not paper and before("answer"):
            return "answer"
        return "hint" if before("hint") else "own"
    if attempt or reveals:
        return "tried"
    return None


def locked(problem: Mapping[str, Any], touched: Touched) -> dict[str, str]:
    """The parts the ladder hasn't reached yet, each with what opens it. Empty once solved."""
    attempt, reveals = touched.attempt, touched.reveals
    if attempt and attempt["solved_at"]:
        return {}
    paper = not checkable(problem)
    tries = attempt["tries"] if attempt else 0
    out: dict[str, str] = {}
    if problem.get("hint") and "hint" not in reveals and tries < HINT_AFTER:
        out["hint"] = f"{'Submit' if paper else 'Check'} an answer first to unlock the hint."
    if "answer" not in reveals and tries < ANSWER_AFTER:
        out["answer"] = f"{'Submit' if paper else 'Answer'} {'twice' if tries == 0 else 'once more'} to unlock the answer."
    if "solution" in reveals:
        return out
    if paper:
        if not attempt or attempt["self_mark"] != "wrong":
            out["solution"] = (
                "Mark yourself against the answer first. The solution unlocks if you got it wrong."
                if "answer" in reveals
                else "Compare with the answer first. The solution unlocks if you got it wrong."
            )
    else:
        # Answers before the migration have one row each at most, so a wrong
        # answer since the answer opened also counts, not only the third.
        shown = reveals.get("answer")
        wrong_since = shown is not None and any(row["correct"] == 0 and row["created_at"] > shown for row in touched.answers)
        if tries < SOLUTION_AFTER and not wrong_since:
            out["solution"] = (
                "Answer once more to unlock the solution."
                if tries >= ANSWER_AFTER or shown
                else "The solution unlocks after the answer."
            )
    return out


def record(ref: str, problem: Mapping[str, Any], touched: Touched) -> dict[str, Any]:
    """A `ProblemRecord`: what one student has done with one problem, what it earned, and what is still shut."""
    paper = not checkable(problem)
    attempt = touched.attempt
    result = outcome(paper, touched)
    return {
        "ref": ref,
        "paper": paper,
        "revealed": dict(touched.reveals),
        "tries": attempt["tries"] if attempt else 0,
        "tried_at": attempt["tried_at"] if attempt else None,
        "solved_at": attempt["solved_at"] if attempt else None,
        "solved_try": attempt["solved_try"] if attempt else None,
        "self_mark": attempt["self_mark"] if attempt else None,
        "last_answer": db.loads(attempt["last_answer"]) if attempt else None,
        "last_correct": None if not attempt or attempt["last_correct"] is None else bool(attempt["last_correct"]),
        "outcome": result,
        "credit": CREDIT.get(result or "", 0.0),
        "locked": locked(problem, touched),
    }


def touched_problems(conn: sqlite3.Connection, user_id: int, slug: str | None = None) -> dict[tuple[str, str], Touched]:
    """Each touched problem's rows, by (slug, ref), with its answers in order."""
    where, params = ("user_id = ?", [user_id]) if slug is None else ("user_id = ? AND chapter_slug = ?", [user_id, slug])
    out: dict[tuple[str, str], Touched] = {}

    def key(row: sqlite3.Row) -> tuple[str, str]:
        return (row["chapter_slug"], f"{row['tier']}:{row['problem']}")

    for row in conn.execute(f"SELECT * FROM problem_attempts WHERE {where}", params):
        out.setdefault(key(row), Touched()).attempt = row
    for row in conn.execute(f"SELECT * FROM problem_reveals WHERE {where}", params):
        out.setdefault(key(row), Touched()).reveals[row["part"]] = row["revealed_at"]
    for row in conn.execute(f"SELECT * FROM problem_answers WHERE {where} ORDER BY n, id", params):
        out.setdefault(key(row), Touched()).answers.append(row)
    return out


def _records(conn: sqlite3.Connection, user_id: int, slug: str) -> dict[str, dict[str, Any]]:
    out = {}
    for (_, ref), touched in touched_problems(conn, user_id, slug).items():
        found = locate(slug, ref)
        if found is not None:
            out[ref] = record(ref, found[3], touched)
    return out


_WHERE = "user_id = ? AND chapter_slug = ? AND tier = ? AND problem = ?"


def _one(conn: sqlite3.Connection, user_id: int, slug: str, ref: str) -> dict[str, Any]:
    _, tier, problem_id, problem = _found(slug, ref)
    key = (user_id, slug, tier, problem_id)
    touched = Touched(
        attempt=conn.execute(f"SELECT * FROM problem_attempts WHERE {_WHERE}", key).fetchone(),
        reveals={
            row["part"]: row["revealed_at"]
            for row in conn.execute(f"SELECT part, revealed_at FROM problem_reveals WHERE {_WHERE}", key)
        },
        answers=conn.execute(f"SELECT * FROM problem_answers WHERE {_WHERE} ORDER BY n, id", key).fetchall(),
    )
    return record(ref, problem, touched)


def tally(records: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """A `ProblemTally`: how many problems ended each way, what was opened as help, and the credit earned.

    `hints`, `answers`, and `solutions` count the problems whose part was open
    before they were solved, or that aren't solved yet; a part read after
    solving isn't help. `solutions` is the same count as the `solution`
    outcome.
    """
    found = [r for r in records if r["outcome"]]
    counts = {name: sum(1 for r in found if r["outcome"] == name) for name in OUTCOMES}

    def helped(part: str) -> int:
        return sum(
            1 for r in found if part in r["revealed"] and (not r["solved_at"] or r["revealed"][part] <= r["solved_at"])
        )

    return {
        **counts,
        "touched": len(found),
        "solved": sum(1 for r in found if r["solved_at"]),
        "first_try": sum(1 for r in found if r["solved_try"] == 1),
        "hints": helped("hint"),
        "answers": helped("answer"),
        "solutions": counts["solution"],
        "credit": sum(r["credit"] for r in found),
    }


def overall(conn: sqlite3.Connection, user_id: int) -> dict[str, Any]:
    """A student's tally across the whole book."""
    out = []
    for (slug, ref), touched in touched_problems(conn, user_id).items():
        found = locate(slug, ref)
        if found is not None:
            out.append(record(ref, found[3], touched))
    return tally(out)


def _student(user: User | None) -> bool:
    return user is not None and not user.is_teacher


def _answer(
    conn: sqlite3.Connection, user_id: int, slug: str, tier: str, problem_id: str, answer: Any, correct: bool | None
) -> None:
    """Record one answer: checked, with whether it was right, or written, with `correct` None."""
    at = stamp()
    key = (user_id, slug, tier, problem_id)
    right = None if correct is None else int(correct)
    with db.transaction(conn):
        row = conn.execute(f"SELECT tries, solved_at FROM problem_attempts WHERE {_WHERE}", key).fetchone()
        tries = (row["tries"] if row else 0) + 1
        solving = correct is True and not (row and row["solved_at"])
        solved_at, solved_try = (at, tries) if solving else (None, None)
        if row is None:
            conn.execute(
                """
                INSERT INTO problem_attempts (user_id, chapter_slug, tier, problem, tries, tried_at, solved_at,
                                              solved_try, last_answer, last_correct, updated_at)
                VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
                """,
                (*key, tries, at, solved_at, solved_try, db.dumps(answer), right, at),
            )
        else:
            conn.execute(
                f"""
                UPDATE problem_attempts SET tries = ?, tried_at = COALESCE(tried_at, ?),
                    solved_at = COALESCE(solved_at, ?), solved_try = COALESCE(solved_try, ?),
                    last_answer = ?, last_correct = ?, updated_at = ?
                WHERE {_WHERE}
                """,
                (tries, at, solved_at, solved_try, db.dumps(answer), right, at, *key),
            )
        conn.execute(
            """
            INSERT INTO problem_answers (user_id, chapter_slug, tier, problem, n, answer, correct, created_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (*key, tries, db.dumps(answer), right, at),
        )


def lesson_mark(conn: sqlite3.Connection, user: User, slug: str, ref: str, status: str) -> str:
    """A lesson's mark on a problem as the record lets it stand.

    The answer box keeps the record, so a lesson's mark changes nothing in it.
    "Solved" on a problem whose solution was open first stays "attempted".
    """
    found = locate(slug, ref)
    if found is None or not _student(user):
        return status
    if status == "solved" and _one(conn, user.id, slug, ref)["outcome"] == "solution":
        return "attempted"
    return status


# Routes --------------------------------------------------------------------


class RefIn(classes.Body):
    ref: str = Field(min_length=1, max_length=100)


class RevealIn(RefIn):
    part: Literal["hint", "answer", "solution"]


class CheckIn(RefIn):
    # A number as typed, or the letters picked.
    answer: str | list[str]


class AttemptIn(RefIn):
    # A written answer, as typed.
    answer: str = Field(max_length=WRITTEN_MAX)


class MarkIn(RefIn):
    right: bool


@router.get("/{slug}")
def chapter_record(
    slug: str, user: User = Depends(require_user), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    """The signed-in student's record of every problem they've touched in a chapter, and its tally.

    A teacher's are never recorded, so a teacher gets an empty record with
    `recorded` false.
    """
    if curriculum.get_chapter(slug) is None:
        raise HTTPException(status_code=404, detail="No such chapter")
    grants.require_chapter(conn, user, slug)
    records = _records(conn, user.id, slug) if _student(user) else {}
    return {"recorded": _student(user), "problems": records, "tally": tally(records.values())}


@router.post("/{slug}/reveal")
def reveal(
    slug: str,
    body: RevealIn,
    user: User = Depends(require_user),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """One part of a problem, recorded the first time a student opens it.

    The answer comes with the correct letters and the checked value, so the
    page can mark the right choices. A part the ladder hasn't reached answers
    409 with what opens it, and a problem without a hint answers 404 for its
    hint.
    """
    grants.require_chapter(conn, user, slug)
    _, tier, problem_id, problem = _found(slug, body.ref)
    if body.part == "hint" and not problem.get("hint"):
        raise HTTPException(status_code=404, detail="This problem has no hint")
    rec = None
    if _student(user):
        rec = _one(conn, user.id, slug, body.ref)
        if body.part in rec["locked"]:
            raise HTTPException(status_code=409, detail=rec["locked"][body.part])
        conn.execute(
            """
            INSERT OR IGNORE INTO problem_reveals (user_id, chapter_slug, tier, problem, part, revealed_at)
            VALUES (?, ?, ?, ?, ?, ?)
            """,
            (user.id, slug, tier, problem_id, body.part, stamp()),
        )
        rec = _one(conn, user.id, slug, body.ref)
    out: dict[str, Any] = {"ref": body.ref, "part": body.part, "text": problem[body.part], "record": rec}
    if body.part == "answer":
        out["correct"] = problem.get("correct") or []
        out["numeric"] = problem.get("numeric")
    return out


@router.post("/{slug}/check")
def check(
    slug: str,
    body: CheckIn,
    user: User = Depends(require_user),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """Whether an answer to an auto-checked problem is right, recorded for a student.

    The first right answer solves the problem, and what it earns depends on
    what the student opened before it.
    """
    grants.require_chapter(conn, user, slug)
    _, tier, problem_id, problem = _found(slug, body.ref)
    if not checkable(problem):
        raise HTTPException(status_code=422, detail="This problem takes a written answer, not a checked one")
    letters = body.answer if isinstance(body.answer, list) else []
    if len(body.answer) > 100 or any(len(letter) > 1 for letter in letters):
        raise HTTPException(status_code=422, detail="That isn't an answer this problem takes")
    correct = is_correct(problem, body.answer)
    rec = None
    if _student(user):
        _answer(conn, user.id, slug, tier, problem_id, body.answer, correct)
        rec = _one(conn, user.id, slug, body.ref)
    return {"ref": body.ref, "correct": correct, "record": rec}


@router.post("/{slug}/attempt")
def attempt(
    slug: str,
    body: AttemptIn,
    user: User = Depends(require_user),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """A written answer to a problem that isn't checked here, kept as typed.

    An auto-checked problem answers 422: its answer is checked instead.
    """
    grants.require_chapter(conn, user, slug)
    _, tier, problem_id, problem = _found(slug, body.ref)
    if checkable(problem):
        raise HTTPException(status_code=422, detail="Check an answer to this problem instead")
    text = body.answer.strip()
    if not text:
        raise HTTPException(status_code=422, detail="Write an answer first")
    if not _student(user):
        return {"ref": body.ref, "record": None}
    _answer(conn, user.id, slug, tier, problem_id, text, None)
    return {"ref": body.ref, "record": _one(conn, user.id, slug, body.ref)}


@router.post("/{slug}/mark")
def mark(
    slug: str,
    body: MarkIn,
    user: User = Depends(require_user),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """A student's own word on a written problem, once they've compared their answer with the answer.

    "Right" solves the problem and "wrong" opens the solution. The word is
    given once, and goes on their latest answer as well.
    """
    _, tier, problem_id, problem = _found(slug, body.ref)
    if checkable(problem):
        raise HTTPException(status_code=422, detail="This problem's answer is checked, not marked")
    if not _student(user):
        return {"ref": body.ref, "record": None}
    rec = _one(conn, user.id, slug, body.ref)
    if rec["tries"] == 0:
        raise HTTPException(status_code=409, detail="Submit an answer first")
    if "answer" not in rec["revealed"]:
        raise HTTPException(status_code=409, detail="Open the answer and compare it with yours first")
    if rec["self_mark"] or rec["solved_at"]:
        raise HTTPException(status_code=409, detail="You've already marked this one")
    at = stamp()
    word = "right" if body.right else "wrong"
    key = (user.id, slug, tier, problem_id)
    with db.transaction(conn):
        conn.execute(
            f"""
            UPDATE problem_attempts SET self_mark = ?, marked_at = ?, updated_at = ?,
                solved_at = CASE WHEN ? THEN ? ELSE solved_at END,
                solved_try = CASE WHEN ? THEN tries ELSE solved_try END
            WHERE {_WHERE}
            """,
            (word, at, at, int(body.right), at, int(body.right), *key),
        )
        conn.execute(
            f"""
            UPDATE problem_answers SET self_mark = ?
            WHERE id = (SELECT id FROM problem_answers WHERE {_WHERE} ORDER BY n DESC, id DESC LIMIT 1)
            """,
            (word, *key),
        )
    return {"ref": body.ref, "record": _one(conn, user.id, slug, body.ref)}
