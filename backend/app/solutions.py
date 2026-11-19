"""Solutions as a last resort: each problem's hint, answer, and working, served one at a time and recorded.

A student's chapter comes without any problem's hint, answer, solution,
correct letters, or checked value. Each part comes from
`POST /api/problems/{slug}/reveal`, which records the first time the student
opened it, and an answer is checked by `POST /api/problems/{slug}/check`
rather than on the page. A reader who isn't signed in gets the same stripped
chapter and the same two routes, with nothing recorded. A teacher gets every
part inline, as before, and nothing a teacher opens is recorded.

The ladder. The hint is always there. The answer and the solution open only
after the student has had a go:

- An auto-checked problem, a choice problem with its letters or a numerical
  one with its value, needs one answer checked.
- A paper problem, any other, needs the student to say they've had a go, here
  or by marking it in a lesson.
- Either kind opens `WAIT_SECONDS` after its hint was opened.

Once the answer or the solution is open, the other is too. The page asks
"are you sure?" before either, and the routes refuse a part the ladder hasn't
reached yet with 409.

Scoring. Each problem a student has touched has one outcome, from what they
opened before they solved it:

- `own`: solved with nothing open. Full credit.
- `hint`: solved after opening the hint and nothing more. Half credit.
- `viewed`: the solution was open first, or, for an auto-checked problem,
  the answer, which gives the result away. No credit, and a right answer
  after that earns none.
- `tried`: had a go, or opened something, and not solved yet. No credit.

A paper problem can't be checked on the page, so its answer is how the
student checks their own working: opening it after having a go costs
nothing, and the student then says whether they got it. Solved means the
first right answer checked here for an auto-checked problem, and the
student's own word for a paper one, given here or in a lesson.

Rows are per chapter and ref, not per lesson, so a solution seen in the open
book counts in every lesson that sets the problem. A lesson's "solved" mark
on a problem whose outcome is `viewed` is kept as "attempted".
"""

from __future__ import annotations

import copy
import math
import re
import sqlite3
from collections.abc import Iterable, Mapping
from datetime import datetime, timedelta, timezone
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field

from . import classes, curriculum, db, grants, progress
from .auth import User, require_user

router = APIRouter(prefix="/api/problems")

PARTS = ("hint", "answer", "solution")
# How long the hint has to be open before it unlocks the answer and the solution.
WAIT_SECONDS = 60
CREDIT = {"own": 1.0, "hint": 0.5}
OUTCOMES = ("own", "hint", "viewed", "tried")


def clock() -> datetime:
    """The current time. Tests replace it to skip the wait."""
    return datetime.now(timezone.utc)


def stamp(moment: datetime | None = None) -> str:
    """A UTC time to the millisecond, in a form that sorts as it compares."""
    moment = moment or clock()
    return moment.strftime("%Y-%m-%dT%H:%M:%S.") + f"{moment.microsecond // 1000:03d}Z"


def _parse(value: str) -> datetime:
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


def outcome(paper: bool, attempt: Mapping[str, Any] | None, reveals: Mapping[str, str]) -> str | None:
    """A problem's outcome, one of `OUTCOMES`, or None when it is untouched."""
    solved = attempt["solved_at"] if attempt else None

    def first(part: str) -> bool:
        at = reveals.get(part)
        # A reveal in the same millisecond as the solve counts as before it.
        return at is not None and (solved is None or at <= solved)

    if first("solution") or (not paper and first("answer")):
        return "viewed"
    if solved:
        return "hint" if first("hint") else "own"
    if attempt or reveals:
        return "tried"
    return None


def unlocks_at(paper: bool, attempt: Mapping[str, Any] | None, reveals: Mapping[str, str]) -> str | None:
    """When the answer and the solution open: a time, possibly past, or None until the student has a go."""
    shown = [reveals[part] for part in ("answer", "solution") if part in reveals]
    if shown:
        return min(shown)
    if attempt and attempt["tried_at"] and (attempt["tries"] or paper):
        return attempt["tried_at"]
    if "hint" in reveals:
        return stamp(_parse(reveals["hint"]) + timedelta(seconds=WAIT_SECONDS))
    return None


def record(ref: str, problem: Mapping[str, Any], attempt: Mapping[str, Any] | None, reveals: Mapping[str, str]) -> dict[str, Any]:
    """A `ProblemRecord`: what one student has done with one problem, and what it earned."""
    paper = not checkable(problem)
    result = outcome(paper, attempt, reveals)
    opens = unlocks_at(paper, attempt, reveals)
    return {
        "ref": ref,
        "paper": paper,
        "revealed": dict(reveals),
        "tries": attempt["tries"] if attempt else 0,
        "tried_at": attempt["tried_at"] if attempt else None,
        "solved_at": attempt["solved_at"] if attempt else None,
        "last_answer": db.loads(attempt["last_answer"]) if attempt else None,
        "last_correct": None if not attempt or attempt["last_correct"] is None else bool(attempt["last_correct"]),
        "outcome": result,
        "credit": CREDIT.get(result or "", 0.0),
        "unlocks_at": opens,
        "unlocked": opens is not None and opens <= stamp(),
    }


def _rows(conn: sqlite3.Connection, user_id: int, slug: str | None = None) -> dict[tuple[str, str], tuple[sqlite3.Row | None, dict[str, str]]]:
    """Each touched problem's attempt row and reveal times, by (slug, ref)."""
    where, params = ("user_id = ?", [user_id]) if slug is None else ("user_id = ? AND chapter_slug = ?", [user_id, slug])
    out: dict[tuple[str, str], tuple[sqlite3.Row | None, dict[str, str]]] = {}
    for row in conn.execute(f"SELECT * FROM problem_attempts WHERE {where}", params):
        out[(row["chapter_slug"], f"{row['tier']}:{row['problem']}")] = (row, {})
    for row in conn.execute(f"SELECT * FROM problem_reveals WHERE {where}", params):
        key = (row["chapter_slug"], f"{row['tier']}:{row['problem']}")
        out.setdefault(key, (None, {}))[1][row["part"]] = row["revealed_at"]
    return out


def _records(conn: sqlite3.Connection, user_id: int, slug: str) -> dict[str, dict[str, Any]]:
    out = {}
    for (_, ref), (attempt, reveals) in _rows(conn, user_id, slug).items():
        found = locate(slug, ref)
        if found is not None:
            out[ref] = record(ref, found[3], attempt, reveals)
    return out


def _one(conn: sqlite3.Connection, user_id: int, slug: str, ref: str) -> dict[str, Any]:
    _, tier, problem_id, problem = _found(slug, ref)
    attempt = conn.execute(
        "SELECT * FROM problem_attempts WHERE user_id = ? AND chapter_slug = ? AND tier = ? AND problem = ?",
        (user_id, slug, tier, problem_id),
    ).fetchone()
    reveals = {
        row["part"]: row["revealed_at"]
        for row in conn.execute(
            "SELECT part, revealed_at FROM problem_reveals WHERE user_id = ? AND chapter_slug = ? AND tier = ? AND problem = ?",
            (user_id, slug, tier, problem_id),
        )
    }
    return record(ref, problem, attempt, reveals)


def tally(records: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """A `ProblemTally`: how many problems ended each way, and the credit they earned."""
    found = [r["outcome"] for r in records if r["outcome"]]
    counts = {name: found.count(name) for name in OUTCOMES}
    return {**counts, "touched": len(found), "credit": sum(CREDIT.get(name, 0.0) for name in found)}


def _student(user: User | None) -> bool:
    return user is not None and not user.is_teacher


def _attempt(
    conn: sqlite3.Connection,
    user_id: int,
    slug: str,
    tier: str,
    problem_id: str,
    *,
    checked: tuple[Any, bool] | None = None,
    solved: bool = False,
) -> None:
    """Record a go at a problem: an answer checked, or the student's word that they tried or solved it."""
    at = stamp()
    answer, correct = checked if checked else (None, None)
    conn.execute(
        """
        INSERT INTO problem_attempts (user_id, chapter_slug, tier, problem, tries, tried_at, solved_at,
                                      last_answer, last_correct, updated_at)
        VALUES (:user, :slug, :tier, :problem, :tries, :at, :solved, :answer, :correct, :at)
        ON CONFLICT (user_id, chapter_slug, tier, problem) DO UPDATE SET
            tries = tries + excluded.tries,
            tried_at = COALESCE(tried_at, excluded.tried_at),
            solved_at = COALESCE(solved_at, excluded.solved_at),
            last_answer = COALESCE(excluded.last_answer, last_answer),
            last_correct = COALESCE(excluded.last_correct, last_correct),
            updated_at = excluded.updated_at
        """,
        {
            "user": user_id,
            "slug": slug,
            "tier": tier,
            "problem": problem_id,
            "tries": 1 if checked else 0,
            "at": at,
            "solved": at if (correct or solved) else None,
            "answer": db.dumps(answer) if checked else None,
            "correct": None if correct is None else int(correct),
        },
    )


def lesson_mark(conn: sqlite3.Connection, user: User, slug: str, ref: str, status: str) -> str:
    """Record a lesson's mark on a problem, and return the mark as the record lets it stand.

    Any mark on a paper problem says the student had a go, and "solved" is
    their word that they solved it. An auto-checked problem is solved only by
    a checked answer, so its marks record nothing. Either way, "solved" on a
    problem whose solution was seen first stays "attempted".
    """
    found = locate(slug, ref)
    if found is None or not _student(user):
        return status
    _, tier, problem_id, problem = found
    if not checkable(problem):
        _attempt(conn, user.id, slug, tier, problem_id, solved=status == "solved")
    if status == "solved" and _one(conn, user.id, slug, ref)["outcome"] == "viewed":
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
    solved: bool = False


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
    409, and a problem without a hint answers 404 for its hint.
    """
    grants.require_chapter(conn, user, slug)
    _, tier, problem_id, problem = _found(slug, body.ref)
    if body.part == "hint" and not problem.get("hint"):
        raise HTTPException(status_code=404, detail="This problem has no hint")
    rec = None
    if _student(user):
        rec = _one(conn, user.id, slug, body.ref)
        if body.part != "hint" and not rec["unlocked"]:
            raise HTTPException(
                status_code=409,
                detail=(
                    "Have a go first: check an answer, or open the hint and give it a minute."
                    if not rec["paper"]
                    else "Have a go first: say you've tried it, or open the hint and give it a minute."
                ),
            )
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
        raise HTTPException(status_code=422, detail="This problem is worked on paper, not checked here")
    letters = body.answer if isinstance(body.answer, list) else []
    if len(body.answer) > 100 or any(len(letter) > 1 for letter in letters):
        raise HTTPException(status_code=422, detail="That isn't an answer this problem takes")
    correct = is_correct(problem, body.answer)
    rec = None
    if _student(user):
        _attempt(conn, user.id, slug, tier, problem_id, checked=(body.answer, correct))
        rec = _one(conn, user.id, slug, body.ref)
    return {"ref": body.ref, "correct": correct, "record": rec}


@router.post("/{slug}/attempt")
def attempt(
    slug: str,
    body: AttemptIn,
    user: User = Depends(require_user),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """A student's word on a paper problem: that they've had a go, or with `solved`, that they solved it.

    An auto-checked problem answers 422: its answer is checked instead.
    """
    grants.require_chapter(conn, user, slug)
    _, tier, problem_id, problem = _found(slug, body.ref)
    if checkable(problem):
        raise HTTPException(status_code=422, detail="Check an answer to this problem instead")
    if not _student(user):
        return {"ref": body.ref, "record": None}
    _attempt(conn, user.id, slug, tier, problem_id, solved=body.solved)
    return {"ref": body.ref, "record": _one(conn, user.id, slug, body.ref)}


# The teacher's view --------------------------------------------------------


def student_report(conn: sqlite3.Connection, user_id: int) -> dict[str, Any]:
    """A `SolutionReport` on one student: a tally per chapter, and every problem whose answer or solution they opened.

    Chapters come in book order. The opened problems come newest first, each
    with when the student first had a go and solved it, so a teacher can tell
    a student checking their working from one who went straight to it.
    """
    order = {chapter["slug"]: i for i, chapter in enumerate(curriculum.load_chapters())}
    by_chapter: dict[str, list[dict[str, Any]]] = {}
    opened: list[dict[str, Any]] = []
    for (slug, ref), (attempt, reveals) in _rows(conn, user_id).items():
        found = locate(slug, ref)
        if found is None:
            continue
        chapter, _, _, problem = found
        rec = record(ref, problem, attempt, reveals)
        by_chapter.setdefault(slug, []).append(rec)
        shown = [part for part in ("answer", "solution") if part in reveals]
        if shown:
            opened.append(
                {
                    "chapter_slug": slug,
                    "chapter_title": chapter["title"],
                    "ref": ref,
                    "title": progress.problem_title(chapter, ref),
                    "paper": rec["paper"],
                    "outcome": rec["outcome"],
                    "parts": shown,
                    "revealed": rec["revealed"],
                    "tried_at": rec["tried_at"],
                    "solved_at": rec["solved_at"],
                    "at": min(reveals[part] for part in shown),
                }
            )
    chapters = curriculum.load_chapters()
    titles = {chapter["slug"]: chapter["title"] for chapter in chapters}
    return {
        "chapters": [
            {"slug": slug, "title": titles.get(slug, slug), **tally(records)}
            for slug, records in sorted(by_chapter.items(), key=lambda item: order.get(item[0], len(order)))
        ],
        "opened": sorted(opened, key=lambda entry: entry["at"], reverse=True),
    }
