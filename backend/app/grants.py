"""Who may read what: approving accounts, and granting chapters to students.

The book is private. Nobody signed out reads any of it, and neither does a
pending or rejected account. A teacher reads everything. An approved student
reads a chapter when either

- a teacher granted it to them, here, or
- it is the chapter of a lesson they can see, by `access.VISIBLE`: published,
  not tailored away, and theirs as a member or through their class.

So a lesson brings its chapter along, and a grant opens a chapter with no
lesson behind it. Reading a chapter means all of it, every tier, its
lectures, and its student slides: a grant is per chapter, not per tier,
because the chapter ships every tier in one response and moving between
tiers is what the reader is for. A lesson still picks the tier a student
starts at.

`require_approved` and `may_read` are what a route serving book content
calls. `readable` gives the whole set at once, for a list.

A new account waits for a teacher (see `auth`). The requests list shows every
pending and rejected student to every teacher, since nobody is linked to them
yet. Approving one links them to the teacher who approved them, and a grant
links them to the teacher who granted it.
"""

from __future__ import annotations

import logging
import sqlite3
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from . import access, curriculum, db
from .auth import User, require_teacher, require_user

log = logging.getLogger("stats.grants")

router = APIRouter(prefix="/api")

# A route that serves book content depends on this: 401 signed out, 403 for
# an account a teacher hasn't approved.
require_approved = require_user

_LESSON_CHAPTERS = f"""
    SELECT DISTINCT l.chapter_slug FROM lessons l
    LEFT JOIN enrollments e ON e.class_id = l.class_id AND e.user_id = :user
    LEFT JOIN lesson_members m ON m.lesson_id = l.id AND m.user_id = :user
    LEFT JOIN tailoring t ON t.lesson_id = l.id AND t.user_id = :user
    WHERE {access.VISIBLE}
"""


def readable(conn: sqlite3.Connection, user: User | None) -> set[str] | None:
    """The slugs `user` may read, or None for every chapter, which a teacher may."""
    if user is None or not user.is_approved:
        return set()
    if user.is_teacher:
        return None
    rows = conn.execute(
        f"SELECT chapter_slug FROM chapter_grants WHERE user_id = :user UNION {_LESSON_CHAPTERS}",
        {"user": user.id},
    ).fetchall()
    return {row[0] for row in rows}


def may_read(conn: sqlite3.Connection, user: User | None, slug: str) -> bool:
    """Whether `user` may read the chapter `slug`."""
    if user is None or not user.is_approved:
        return False
    if user.is_teacher:
        return True
    row = conn.execute(
        f"""
        SELECT 1 FROM chapter_grants WHERE user_id = :user AND chapter_slug = :slug
        UNION ALL
        SELECT 1 FROM ({_LESSON_CHAPTERS}) WHERE chapter_slug = :slug
        """,
        {"user": user.id, "slug": slug},
    ).fetchone()
    return row is not None


def require_chapter(conn: sqlite3.Connection, user: User, slug: str) -> None:
    """404 unless `user` may read `slug`, so a chapter they can't read looks like no chapter."""
    if not may_read(conn, user, slug):
        raise HTTPException(status_code=404, detail="No such chapter")


def visible_parts(allowed: set[str] | None) -> list[dict[str, Any]]:
    """The contents grouped into parts, keeping only `allowed`, and parts that keep a chapter."""
    if allowed is None:
        return curriculum.parts()
    out = []
    for part in curriculum.parts():
        kept = [chapter for chapter in part["chapters"] if chapter["slug"] in allowed]
        if kept:
            out.append({**part, "chapters": kept})
    return out


def scoped_chapter(chapter: dict[str, Any], allowed: set[str] | None) -> dict[str, Any]:
    """A chapter whose neighbours, overall and per tier, are only chapters in `allowed`.

    `index` and `count` still place the chapter in the whole book, so its
    number matches the printed one.
    """
    if allowed is None:
        return chapter
    shelf = [c for c in curriculum.load_chapters() if c["slug"] in allowed or c["slug"] == chapter["slug"]]

    def around(chapters: list[dict[str, Any]]) -> tuple[dict[str, str] | None, dict[str, str] | None]:
        slugs = [c["slug"] for c in chapters]
        i = slugs.index(chapter["slug"])
        before = chapters[i - 1] if i > 0 else None
        after = chapters[i + 1] if i + 1 < len(chapters) else None
        return (
            {"slug": before["slug"], "title": before["title"]} if before else None,
            {"slug": after["slug"], "title": after["title"]} if after else None,
        )

    out = dict(chapter)
    out["prev"], out["next"] = around(shelf)
    nav = {}
    for tier, place in (chapter.get("nav") or {}).items():
        if place is None:
            nav[tier] = None
            continue
        prev, after = around([c for c in shelf if tier in c["tiers"]])
        nav[tier] = {**place, "prev": prev, "next": after}
    out["nav"] = nav
    return out


# Approval ------------------------------------------------------------------


class _Body(BaseModel):
    model_config = ConfigDict(extra="ignore")


class Review(_Body):
    status: Literal["approved", "rejected", "pending"]


class Grants(_Body):
    chapters: list[str] = Field(max_length=1000)


def _request_out(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "username": row["username"] or "",
        "name": row["name"] or "",
        "email": row["email"] or "",
        "status": row["status"],
        "local_account": str(row["sub"]).startswith("local:"),
        "created_at": row["created_at"],
        "last_login_at": row["last_login_at"],
        "reviewed_at": row["reviewed_at"],
    }


@router.get("/approvals")
def approvals(
    user: User = Depends(require_teacher), conn: sqlite3.Connection = Depends(db.get_db)
) -> list[dict[str, Any]]:
    """Every student waiting for approval or rejected, as `AccountRequest`s, oldest first."""
    rows = conn.execute(
        """
        SELECT * FROM users WHERE role = 'student' AND status != 'approved'
        ORDER BY status = 'rejected', created_at, id
        """
    ).fetchall()
    return [_request_out(row) for row in rows]


@router.put("/approvals/{user_id}")
def review(
    user_id: int,
    body: Review,
    user: User = Depends(require_teacher),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """Approve, reject, or return to pending one student's account.

    Rejecting an approved student is how a teacher takes the book away from
    them again. Their sessions stay, so they see the waiting page at once.
    """
    row = conn.execute("SELECT * FROM users WHERE id = ? AND role = 'student'", (user_id,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="No such student")
    if row["status"] == "approved" and access.linked_student(conn, user, user_id) is None:
        raise HTTPException(status_code=404, detail="No such student")
    conn.execute(
        "UPDATE users SET status = ?, reviewed_by = ?, reviewed_at = ? WHERE id = ?",
        (body.status, user.id, db.now(), user_id),
    )
    log.info("Teacher %s set user %s to %s", user.id, user_id, body.status)
    return _request_out(conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone())


# Grants --------------------------------------------------------------------


def _granted(conn: sqlite3.Connection, user_id: int) -> list[str]:
    order = {chapter["slug"]: i for i, chapter in enumerate(curriculum.load_chapters())}
    slugs = [row[0] for row in conn.execute("SELECT chapter_slug FROM chapter_grants WHERE user_id = ?", (user_id,))]
    return sorted(slugs, key=lambda slug: (order.get(slug, len(order)), slug))


def _grants_out(conn: sqlite3.Connection, user_id: int) -> dict[str, Any]:
    """A `StudentGrants`: the chapters granted, and those the student's lessons open."""
    lessons = conn.execute(_LESSON_CHAPTERS, {"user": user_id}).fetchall()
    return {"granted": _granted(conn, user_id), "from_lessons": sorted(row[0] for row in lessons)}


def _linked(conn: sqlite3.Connection, user: User, user_id: int) -> None:
    if access.linked_student(conn, user, user_id) is None:
        raise HTTPException(status_code=404, detail="No such student")


@router.get("/students/{user_id}/grants")
def student_grants(
    user_id: int, user: User = Depends(require_teacher), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    _linked(conn, user, user_id)
    return _grants_out(conn, user_id)


@router.put("/students/{user_id}/grants")
def set_student_grants(
    user_id: int,
    body: Grants,
    user: User = Depends(require_teacher),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """Replace the chapters granted to a student. A chapter they keep keeps its first grant."""
    _linked(conn, user, user_id)
    known = {chapter["slug"] for chapter in curriculum.load_chapters()}
    wanted = list(dict.fromkeys(body.chapters))
    unknown = [slug for slug in wanted if slug not in known]
    if unknown:
        raise HTTPException(status_code=422, detail=f"No such chapter: {', '.join(unknown[:5])}")
    stamp = db.now()
    with db.transaction(conn):
        if wanted:
            conn.execute(
                f"DELETE FROM chapter_grants WHERE user_id = ? AND chapter_slug NOT IN ({','.join('?' * len(wanted))})",
                (user_id, *wanted),
            )
        else:
            conn.execute("DELETE FROM chapter_grants WHERE user_id = ?", (user_id,))
        conn.executemany(
            """
            INSERT OR IGNORE INTO chapter_grants (user_id, chapter_slug, granted_by, granted_at)
            VALUES (?, ?, ?, ?)
            """,
            [(user_id, slug, user.id, stamp) for slug in wanted],
        )
    log.info("Teacher %s granted user %s %d chapters", user.id, user_id, len(wanted))
    return _grants_out(conn, user_id)
