"""Who belongs to whom: a teacher's students and a lesson's members.

A student is linked to a teacher when they're enrolled in one of that
teacher's classes, are a member of one of that teacher's lessons, were
approved by that teacher, or hold a chapter that teacher granted. Only a
linked student shows up on the teacher's pages, and a teacher can add, tailor,
grant chapters to, or reset the password of a linked student alone. An admin
is linked to every student, so the owner, who is the admin, reaches a new
student who is in no class yet.

The students list holds approved students only: one waiting for approval, or
turned away, is listed among the requests instead (see `grants`). Their own
page still opens, so a teacher can look at them, reset their password, and
choose their chapters before approving them. No one can be added to a lesson
until they're approved.

A student sees a lesson when it isn't a draft, the teacher hasn't tailored it
away from them, and either they're a member or they're enrolled in its class
and its audience is the whole class. `VISIBLE` is that rule as SQL, for any
query that joins the lesson as `l`, the member row as `m`, the enrollment as
`e`, and the tailoring as `t`.
"""

from __future__ import annotations

import sqlite3
from collections.abc import Iterable
from typing import Any

from .auth import User

VISIBLE = """
    l.status != 'draft' AND COALESCE(t.skip, 0) = 0
    AND (m.user_id IS NOT NULL OR (e.user_id IS NOT NULL AND l.audience = 'class'))
"""

_LINKED = """
    SELECT e.user_id FROM enrollments e JOIN classes c ON c.id = e.class_id
    WHERE :admin OR c.teacher_id = :teacher
    UNION
    SELECT m.user_id FROM lesson_members m JOIN lessons l ON l.id = m.lesson_id
    WHERE :admin OR l.teacher_id = :teacher
    UNION
    SELECT g.user_id FROM chapter_grants g WHERE g.granted_by = :teacher
    UNION
    SELECT u.id FROM users u WHERE :admin OR u.reviewed_by = :teacher
"""


def linked_students(conn: sqlite3.Connection, teacher: User) -> list[sqlite3.Row]:
    """Every approved student linked to `teacher`, by name."""
    return conn.execute(
        f"""
        SELECT * FROM users WHERE role = 'student' AND status = 'approved' AND id IN ({_LINKED})
        ORDER BY COALESCE(NULLIF(name, ''), username) COLLATE NOCASE, id
        """,
        {"admin": int(teacher.is_admin), "teacher": teacher.id},
    ).fetchall()


def linked_student(conn: sqlite3.Connection, teacher: User, user_id: int) -> sqlite3.Row | None:
    """One student linked to `teacher`, whatever their approval, or None."""
    return conn.execute(
        f"""
        SELECT * FROM users WHERE id = :user AND role = 'student' AND id IN ({_LINKED})
        """,
        {"admin": int(teacher.is_admin), "teacher": teacher.id, "user": user_id},
    ).fetchone()


def unlinked(conn: sqlite3.Connection, teacher: User, user_ids: Iterable[int]) -> list[int]:
    """The ids in `user_ids` that aren't students linked to `teacher`."""
    known = {row["id"] for row in linked_students(conn, teacher)}
    return [uid for uid in user_ids if uid not in known]


def reaches(conn: sqlite3.Connection, lesson: sqlite3.Row, user_id: int) -> bool:
    """Whether a lesson can reach a student, as a member or through its class.

    Tailoring needs this rather than visibility, because a teacher tailors a
    lesson for a student before it's published, or to skip it.
    """
    row = conn.execute(
        """
        SELECT 1 FROM lesson_members WHERE lesson_id = ? AND user_id = ?
        UNION ALL
        SELECT 1 FROM enrollments WHERE class_id = ? AND user_id = ?
        """,
        (lesson["id"], user_id, lesson["class_id"], user_id),
    ).fetchone()
    return row is not None


def members(conn: sqlite3.Connection, lesson_ids: Iterable[int]) -> dict[int, list[dict[str, Any]]]:
    """Each lesson's members as `MemberRef`s, by name."""
    ids = list(dict.fromkeys(lesson_ids))
    out: dict[int, list[dict[str, Any]]] = {lesson_id: [] for lesson_id in ids}
    if not ids:
        return out
    for row in conn.execute(
        f"""
        SELECT m.lesson_id, u.id, u.name, u.username FROM lesson_members m
        JOIN users u ON u.id = m.user_id
        WHERE m.lesson_id IN ({','.join('?' * len(ids))})
        ORDER BY COALESCE(NULLIF(u.name, ''), u.username) COLLATE NOCASE, u.id
        """,
        ids,
    ):
        out[row["lesson_id"]].append(
            {"id": row["id"], "name": row["name"] or row["username"] or "", "username": row["username"] or ""}
        )
    return out
