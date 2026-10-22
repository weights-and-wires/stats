"""Share codes, joining, and a teacher's lessons across their classes.

Every class has a join code and every lesson has a share code. Both come from
one alphabet and share one namespace, so a student can type either into the
same box, or open either as a link to `/join/CODE`. Joining a class enrolls
the student in it. Joining a lesson makes them a member of that lesson alone,
and never enrolls them in its class. A student can join a draft: the
membership is kept, and the lesson appears once the teacher publishes it.

The preview of a code is public, so a link can say where it leads before
anyone signs in. It shows the title, the teacher's name, and the chapter,
tier, and class, and nothing about who else has joined.

A lesson made here is published by default, because the point of the
creation wizard is to get a lesson to a student in one step. A lesson made
from a class's planner starts as a draft, as it always has.
"""

from __future__ import annotations

import sqlite3
import threading
import time
from collections import deque

from dataclasses import dataclass
from fastapi import APIRouter, Depends, HTTPException, Request
from pydantic import Field

from . import access, classes, curriculum, db
from .auth import User, require_teacher, require_user

router = APIRouter(prefix="/api")

# Guessing codes is how someone would find a class or lesson they weren't
# given, so an address that tries too many unknown ones is turned away. A
# known code never counts, so a class on one school network isn't.
UNKNOWN_CODE_LIMIT = 30


_guess_failures: dict[str, deque[float]] = {}
_guess_failures_lock = threading.Lock()


def _client_key(request: Request) -> str:
    return request.client.host if request.client else "unknown"


def _recent_guesses(host: str, cutoff: float) -> deque[float]:
    attempts = _guess_failures.get(host)
    if attempts is None:
        return deque()
    while attempts and attempts[0] <= cutoff:
        attempts.popleft()
    if not attempts:
        _guess_failures.pop(host, None)
    return attempts


def _check_guessing(request: Request) -> None:
    cutoff = time.monotonic() - 15 * 60
    with _guess_failures_lock:
        if len(_recent_guesses(_client_key(request), cutoff)) >= UNKNOWN_CODE_LIMIT:
            raise HTTPException(status_code=429, detail="Too many attempts. Wait a few minutes and try again.")


def _unknown_code(request: Request) -> HTTPException:
    now = time.monotonic()
    host = _client_key(request)
    with _guess_failures_lock:
        # Keep memory bounded when many addresses make isolated guesses.
        if len(_guess_failures) > 10_000:
            cutoff = now - 15 * 60
            for key in list(_guess_failures):
                _recent_guesses(key, cutoff)
        _guess_failures.setdefault(host, deque(maxlen=UNKNOWN_CODE_LIMIT)).append(now)
    return HTTPException(status_code=404, detail="No class or lesson has that code")

LIST_FIELDS = (
    "id", "title", "chapter_slug", "chapter_title", "tier", "status", "scheduled_on", "due_on", "class_id",
    "class_name", "audience", "share_code", "share_url", "members", "progress_summary",
)


class NewLesson(classes.LessonIn):
    class_id: int | None = None
    audience: classes.Audience | None = None
    member_ids: list[int] | None = Field(default=None, max_length=500)


class Members(classes.Body):
    user_ids: list[int] = Field(max_length=500)


@dataclass(frozen=True)
class Target:
    """What a code leads to: a class or a lesson."""

    kind: Literal["class", "lesson"]
    row: sqlite3.Row


def find_code(conn: sqlite3.Connection, code: str) -> Target | None:
    """The class or lesson a normalized code belongs to, or None."""
    if not code:
        return None
    row = conn.execute("SELECT * FROM classes WHERE join_code = ?", (code,)).fetchone()
    if row is not None:
        return Target("class", row)
    row = conn.execute("SELECT * FROM lessons WHERE share_code = ?", (code,)).fetchone()
    return Target("lesson", row) if row is not None else None


def _teacher_name(conn: sqlite3.Connection, teacher_id: int) -> str:
    return classes._teacher_ref(conn, teacher_id)["name"]


def join_target(conn: sqlite3.Connection, user: User, target: Target) -> dict[str, Any]:
    """Join a class or a lesson as `user`, and describe the result as a `JoinResult`.

    Joining something twice changes nothing and answers the same.
    """
    row = target.row
    if target.kind == "class":
        classes.enroll(conn, row["id"], user.id)
        summary = classes.student_class_summary(conn, row, user.id)
        return {"kind": "class", "pending": False, "class": summary, "lesson": None}
    conn.execute(
        """
        INSERT OR IGNORE INTO lesson_members (lesson_id, user_id, added_at, added_by)
        VALUES (?, ?, ?, 'link')
        """,
        (row["id"], user.id, db.now()),
    )
    found = classes.student_lessons(conn, user.id, "AND l.id = :lesson", {"lesson": row["id"]})
    return {
        "kind": "lesson",
        "pending": row["status"] == "draft",
        "class": None,
        "lesson": found[0] if found else None,
    }


@router.get("/join/{code}")
def join_preview(code: str, request: Request, conn: sqlite3.Connection = Depends(db.get_db)) -> dict[str, Any]:
    """What a code leads to, for anyone, signed in or not."""
    _check_guessing(request)
    normalized = db.normalize_code(code[:64])
    target = find_code(conn, normalized)
    if target is None:
        raise _unknown_code(request)
    row = target.row
    if target.kind == "class":
        return {
            "kind": "class",
            "code": normalized,
            "title": row["name"],
            "teacher_name": _teacher_name(conn, row["teacher_id"]),
            "chapter_title": None,
            "tier": row["default_tier"],
            "class_name": row["name"],
        }
    chapter = classes._chapters().get(row["chapter_slug"])
    cls = (
        conn.execute("SELECT name FROM classes WHERE id = ?", (row["class_id"],)).fetchone()
        if row["class_id"] is not None
        else None
    )
    return {
        "kind": "lesson",
        "code": normalized,
        "title": row["title"],
        "teacher_name": _teacher_name(conn, row["teacher_id"]),
        "chapter_title": chapter["title"] if chapter else row["chapter_slug"],
        "tier": row["tier"],
        "class_name": cls["name"] if cls else None,
    }


@router.post("/join")
def join(
    body: classes.JoinIn,
    request: Request,
    user: User = Depends(require_user),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """Join a class or a lesson by its code."""
    if user.is_teacher:
        raise HTTPException(status_code=403, detail="Teachers can't join a class or lesson")
    _check_guessing(request)
    target = find_code(conn, db.normalize_code(body.code))
    if target is None:
        raise _unknown_code(request)
    return join_target(conn, user, target)


# The teacher's lessons -----------------------------------------------------


def list_items(conn: sqlite3.Connection, rows: list[sqlite3.Row]) -> list[dict[str, Any]]:
    """Lesson rows, each with a `class_name` column, as `LessonListItem`s."""
    return [
        {**{key: lesson[key] for key in LIST_FIELDS}, "created_at": row["created_at"], "updated_at": row["updated_at"]}
        for lesson, row in zip(classes.lessons_out(conn, rows), rows, strict=True)
    ]


def owned_lessons(conn: sqlite3.Connection, user: User, where: str = "1", order: str = "l.id") -> list[sqlite3.Row]:
    """The lesson rows a teacher owns, or every lesson for an admin, with `class_name`."""
    return conn.execute(
        f"""
        SELECT l.*, c.name AS class_name FROM lessons l LEFT JOIN classes c ON c.id = l.class_id
        WHERE (? OR l.teacher_id = ?) AND {where} ORDER BY {order}
        """,
        (int(user.is_admin), user.id),
    ).fetchall()


def _check_members(conn: sqlite3.Connection, user: User, user_ids: list[int]) -> list[int]:
    ids = list(dict.fromkeys(user_ids))
    if access.unlinked(conn, user, ids):
        raise HTTPException(
            status_code=422, detail="Add only students who are in one of your classes or lessons"
        )
    return ids


@router.get("/lessons")
def all_lessons(
    user: User = Depends(require_teacher), conn: sqlite3.Connection = Depends(db.get_db)
) -> list[dict[str, Any]]:
    """Every lesson the teacher owns, standalone ones included, newest first."""
    return list_items(conn, owned_lessons(conn, user, order="l.created_at DESC, l.id DESC"))


@router.post("/lessons", status_code=201)
def create_lesson(
    body: NewLesson, user: User = Depends(require_teacher), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    """Create a lesson in a class or on its own, and share it with some students."""
    cls = classes._teacher_class(conn, user, body.class_id) if body.class_id is not None else None
    chapter = classes._require_chapter(body.chapter_slug)
    if body.tier:
        tier = classes._check_tier(chapter, body.tier)
    else:
        tier = classes._default_tier(chapter, cls["default_tier"] if cls else None)
    fields = classes._apply_fields(body, chapter, tier, {"tier": tier})
    member_ids = _check_members(conn, user, body.member_ids or [])
    audience = body.audience or ("selected" if member_ids or cls is None else "class")
    if cls is None and audience == "class":
        raise HTTPException(status_code=422, detail="A lesson with no class goes to selected students only")
    stamp = db.now()
    columns: dict[str, Any] = {
        "class_id": cls["id"] if cls else None,
        "teacher_id": cls["teacher_id"] if cls else user.id,
        "audience": audience,
        "position": 1_000_000,
        "title": chapter["title"],
        "chapter_slug": chapter["slug"],
        "tier": tier,
        "duration_minutes": curriculum.tier_minutes(chapter, tier),
        "status": "planned",
        "created_at": stamp,
        "updated_at": stamp,
        **fields,
    }
    with db.transaction(conn):
        columns["share_code"] = db.new_join_code(conn)
        lesson_id = int(
            conn.execute(
                f"INSERT INTO lessons ({', '.join(columns)}) VALUES ({', '.join('?' * len(columns))})",
                tuple(columns.values()),
            ).lastrowid
        )
        classes._place(conn, columns["class_id"], lesson_id, body.position)
        conn.executemany(
            "INSERT INTO lesson_members (lesson_id, user_id, added_at, added_by) VALUES (?, ?, ?, 'teacher')",
            [(lesson_id, uid, stamp) for uid in member_ids],
        )
    return classes._one_lesson(conn, lesson_id)


@router.put("/lessons/{lesson_id}/members")
def set_members(
    lesson_id: int,
    body: Members,
    user: User = Depends(require_teacher),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """Replace a lesson's members. Students who stay keep when and how they joined."""
    classes.teacher_lesson(conn, user, lesson_id)
    ids = _check_members(conn, user, body.user_ids)
    stamp = db.now()
    with db.transaction(conn):
        marks = ",".join("?" * len(ids))
        keep = f"AND user_id NOT IN ({marks})" if ids else ""
        conn.execute(f"DELETE FROM lesson_members WHERE lesson_id = ? {keep}", (lesson_id, *ids))
        conn.executemany(
            """
            INSERT OR IGNORE INTO lesson_members (lesson_id, user_id, added_at, added_by)
            VALUES (?, ?, ?, 'teacher')
            """,
            [(lesson_id, uid, stamp) for uid in ids],
        )
    return classes._one_lesson(conn, lesson_id)


@router.post("/lessons/{lesson_id}/share-code")
def rotate_share_code(
    lesson_id: int, user: User = Depends(require_teacher), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    """Give a lesson a new share code. The old code and link stop working."""
    classes.teacher_lesson(conn, user, lesson_id)
    with db.transaction(conn):
        conn.execute(
            "UPDATE lessons SET share_code = ?, updated_at = ? WHERE id = ?",
            (db.new_join_code(conn), db.now(), lesson_id),
        )
    return classes._one_lesson(conn, lesson_id)
