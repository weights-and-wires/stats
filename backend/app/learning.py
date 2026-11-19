"""A student's progress through a lesson, and the teacher's report on it.

A student records their own progress: opening a lesson, marking a section
read, marking a problem attempted, solved, or one they're stuck on, and how
far through the slides they got. Each write answers with the lesson's
`LessonProgress`, so the page shows the new percent without another request.

A student can only mark what they see. A lesson they can't see answers 404,
and an item outside their tier and the teacher's selection answers 422. A
problem marked solved after its solution was seen is kept as attempted, as
`solutions` explains.

A student's course, at `GET /api/me/course`, is every lesson they see, grouped
by class in each class's teaching order, and the chapters those lessons
cover. The student's "My course" pages draw the book from it.
"""

from __future__ import annotations

import sqlite3
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field

from . import classes, curriculum, db, progress, solutions
from .auth import User, require_teacher, require_user

router = APIRouter(prefix="/api")


class ItemMark(classes.Body):
    kind: Literal["section", "problem"]
    item: str = Field(min_length=1, max_length=200)
    status: Literal["done", "attempted", "solved", "stuck"] | None = None


class SlidesSeen(classes.Body):
    seen: int = Field(ge=0, le=10_000)


def _touch(conn: sqlite3.Connection, lesson_id: int, user_id: int, seen: int = 0) -> None:
    """Record that a student has the lesson open, and the furthest slide they reached."""
    stamp = db.now()
    conn.execute(
        """
        INSERT INTO lesson_activity (lesson_id, user_id, first_opened_at, last_opened_at, slides_seen)
        VALUES (?, ?, ?, ?, ?)
        ON CONFLICT (lesson_id, user_id) DO UPDATE SET
            first_opened_at = COALESCE(first_opened_at, excluded.first_opened_at),
            last_opened_at = excluded.last_opened_at,
            slides_seen = MAX(slides_seen, excluded.slides_seen)
        """,
        (lesson_id, user_id, stamp, stamp, seen),
    )


@router.post("/lessons/{lesson_id}/opened")
def opened(
    lesson_id: int, user: User = Depends(require_user), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    classes.student_lesson(conn, user, lesson_id)
    _touch(conn, lesson_id, user.id)
    return classes.student_lesson(conn, user, lesson_id)["progress"]


@router.put("/lessons/{lesson_id}/items")
def mark_item(
    lesson_id: int,
    body: ItemMark,
    user: User = Depends(require_user),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """Mark one section or problem, or clear its mark with a null status."""
    lesson = classes.student_lesson(conn, user, lesson_id)
    chapter = classes._chapters().get(lesson["chapter_slug"])
    items = progress.item_lists(
        chapter,
        progress.View(
            lesson["tier"],
            lesson["sections"],
            lesson["problems"],
            lesson["practice"],
            lesson["practice_visible"],
            lesson["practice_more"],
        ),
    )
    if body.item not in (items.sections if body.kind == "section" else items.markable):
        raise HTTPException(status_code=422, detail=f"This lesson has no {body.kind} {body.item} for you")
    allowed = progress.SECTION_STATUSES if body.kind == "section" else progress.PROBLEM_STATUSES
    if body.status is not None and body.status not in allowed:
        raise HTTPException(status_code=422, detail=f"A {body.kind} can be marked {' or '.join(allowed)}")
    status = body.status
    if body.kind == "problem" and status is not None:
        status = solutions.lesson_mark(conn, user, lesson["chapter_slug"], body.item, status)
    if status is None:
        conn.execute(
            "DELETE FROM item_progress WHERE lesson_id = ? AND user_id = ? AND kind = ? AND item = ?",
            (lesson_id, user.id, body.kind, body.item),
        )
    else:
        conn.execute(
            """
            INSERT INTO item_progress (lesson_id, user_id, kind, item, status, updated_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT (lesson_id, user_id, kind, item) DO UPDATE SET
                status = excluded.status, updated_at = excluded.updated_at
            """,
            (lesson_id, user.id, body.kind, body.item, status, db.now()),
        )
    return classes.student_lesson(conn, user, lesson_id)["progress"]


@router.put("/lessons/{lesson_id}/slides")
def slides_seen(
    lesson_id: int,
    body: SlidesSeen,
    user: User = Depends(require_user),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """Record the furthest slide reached, counting from 1. A lower number keeps the furthest."""
    lesson = classes.student_lesson(conn, user, lesson_id)
    seen = min(body.seen, lesson["progress"]["slides_total"])
    _touch(conn, lesson_id, user.id, seen)
    return classes.student_lesson(conn, user, lesson_id)["progress"]


@router.get("/lessons/{lesson_id}/progress")
def lesson_progress(
    lesson_id: int, user: User = Depends(require_teacher), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    """Every student a lesson reaches, with their progress through it.

    `items` covers the lesson at its own tier, practice pool included, then
    anything a student sees at another tier or as an extra problem, so each
    column has a title.
    """
    row = classes.teacher_lesson(conn, user, lesson_id)
    chapter = classes._chapters().get(row["chapter_slug"])
    seats = progress.roster(conn, [row])[lesson_id]
    view = progress.student_view(chapter, row, None, None, None)
    items = progress.item_lists(chapter, view)
    sections, problems = items.sections, items.markable
    for seat in seats:
        sections += [s for s in seat.sections if s not in sections]
        problems += [p for p in seat.problems if p not in problems]
    return {
        "lesson_id": lesson_id,
        "items": progress.item_titles(chapter, row["tier"], sections, problems),
        "students": [{"student": seat.student, "progress": seat.progress} for seat in seats],
    }


def course(conn: sqlite3.Connection, user_id: int) -> dict[str, Any]:
    """A `Course`: the student's lessons by class, and the chapters they cover.

    Classes come in the order the student's lessons list them, by name, and
    the lessons the student has from a lesson code alone, without a class,
    come last. Within a class, lessons keep the teacher's order. A chapter
    appears once, at its first lesson, with every lesson that covers it.
    """
    lessons = classes.student_lessons(conn, user_id)
    order = {chapter["slug"]: index for index, chapter in enumerate(curriculum.load_chapters())}
    groups: list[dict[str, Any]] = []
    by_class: dict[int | None, dict[str, Any]] = {}
    chapters: dict[str, dict[str, Any]] = {}
    for lesson in lessons:
        key = lesson["class_id"]
        group = by_class.get(key)
        if group is None:
            group = {
                "class": None
                if key is None
                else {"id": key, "name": lesson["class_name"], "teacher_name": lesson["teacher_name"]},
                "lessons": [],
            }
            by_class[key] = group
            groups.append(group)
        group["lessons"].append(lesson)
        slug = lesson["chapter_slug"]
        if slug not in chapters:
            chapters[slug] = {
                "slug": slug,
                "title": lesson["chapter_title"],
                "index": order.get(slug, -1) + 1,
                "lessons": [],
            }
        chapters[slug]["lessons"].append(lesson["id"])
    # Standalone lessons go last, whatever the query's order.
    groups.sort(key=lambda group: group["class"] is None)
    return {"groups": groups, "chapters": list(chapters.values())}


@router.get("/me/course")
def my_course(user: User = Depends(require_user), conn: sqlite3.Connection = Depends(db.get_db)) -> dict[str, Any]:
    """The signed-in student's course. A teacher has none, and gets 403."""
    if user.is_teacher:
        raise HTTPException(status_code=403, detail="My course is for students. Teachers plan in the teaching book.")
    return course(conn, user.id)
