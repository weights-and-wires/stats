"""The teacher's view of the whole book, and every chapter's slides.

The overview is what a teacher plans from: for each chapter and tier, how
long it takes, what sections it has, which demos and problems it carries, and
whether it has a lecture and how many slides of each set. It also says
where this teacher has already planned the chapter, so a gap or a repeat
shows at a glance.

Each tier has two sets of slides (see lectures.py). The student slides, the
lecture's frames, go to whoever may read the chapter, like the lecture. The teacher slides, the
authored deck with its speaker notes, go only to a teacher, and their
responses are marked `Cache-Control: private, no-store` so no cache hands
one to anybody else. A lesson's deck, with the teacher's hidden and custom
slides applied, is served from `classes.py`, which knows who may see it.

The teaching book is the whole book seen through one class, or through the
teacher's standalone lessons. What a teacher picks for a chapter is stored as
that class's lesson for the chapter, so the book is a lens on lessons and
progress tracking keeps working. Its coverage says how much of the book the
class has: for each chapter, the share of its core sections the best-covering
lesson teaches.
"""

from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query, Response

from . import classes, curriculum, db, grants, lectures
from .auth import PENDING, User, current_user, require_teacher

router = APIRouter(prefix="/api")


# Marks a response that holds teacher slides, so neither the browser nor a
# shared cache keeps it.
PRIVATE = "private, no-store"


def require_slide_set(which: str, user: User | None) -> None:
    """Refuses the teacher set to anyone who isn't a teacher: 401 signed out, 403 a student."""
    if which != lectures.TEACHER:
        return
    if user is None:
        raise HTTPException(status_code=401, detail="Sign in as a teacher to see the teacher slides")
    if not user.is_teacher:
        raise HTTPException(status_code=403, detail="Only a teacher can see the teacher slides")


@router.get("/chapters/{slug}/slides")
def chapter_slides(
    slug: str,
    response: Response,
    tier: str = Query(default="undergrad", max_length=20),
    which: str = Query(default=lectures.STUDENT, alias="set", pattern="^(student|teacher)$"),
    user: User | None = Depends(current_user),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """A `Deck` of one set of a tier's slides.

    `set=student`, the default, gives the lecture's frames, to anyone who
    may read the chapter. `set=teacher` gives the authored deck, and only to
    a teacher. A tier has
    no student slides without a lecture and no teacher slides without a
    deck. `lecture` is the tier's lecture, or null, because a slide of either
    set can play a stretch of it.
    """
    require_slide_set(which, user)
    if user is None:
        raise HTTPException(status_code=401, detail="Sign in first")
    if not user.is_approved:
        raise HTTPException(status_code=403, detail=PENDING)
    chapter = curriculum.get_chapter(slug)
    if chapter is None or not grants.may_read(conn, user, chapter["slug"]):
        raise HTTPException(status_code=404, detail="No such chapter")
    if tier not in chapter["tiers"]:
        raise HTTPException(status_code=404, detail="No such tier")
    if which == lectures.TEACHER:
        response.headers["Cache-Control"] = PRIVATE
    return {
        "slug": chapter["slug"],
        "title": chapter["title"],
        "tier": tier,
        "set": which,
        "lecture": lectures.get_lecture(chapter["slug"], tier),
        "slides": lectures.set_slides(chapter["slug"], tier, which),
    }


@router.get("/teach/chapters/{slug}/slides")
def chapter_teacher_slides(slug: str, response: Response, user: User = Depends(require_teacher)) -> dict[str, Any]:
    """Every tier's teacher slides for one chapter, keyed by tier, for a teacher's planning views.

    It is the teacher's counterpart of the chapter payload's `slides`, which
    holds the student slides only.
    """
    chapter = curriculum.get_chapter(slug)
    if chapter is None:
        raise HTTPException(status_code=404, detail="No such chapter")
    response.headers["Cache-Control"] = PRIVATE
    return {"slug": chapter["slug"], "slides": lectures.chapter_slides(chapter["slug"], lectures.TEACHER)}


@router.get("/teach/slides")
def teacher_slide_counts(response: Response, user: User = Depends(require_teacher)) -> dict[str, Any]:
    """How many teacher slides each chapter and tier has, in book order, for a teacher's slide index.

    It is the teacher's counterpart of `/api/lectures`'s `slides`, which
    counts the student slides only. A tier without a deck is left out.
    """
    response.headers["Cache-Control"] = PRIVATE
    out: list[dict[str, Any]] = []
    for chapter in curriculum.load_chapters():
        for tier in lectures.LECTURE_TIERS:
            if tier not in chapter["tiers"]:
                continue
            count = len(lectures.set_slides(chapter["slug"], tier, lectures.TEACHER))
            if count:
                out.append({"slug": chapter["slug"], "tier": tier, "count": count})
    return {"slides": out}


def tier_overview(chapter: dict[str, Any], tier: str) -> dict[str, Any]:
    """A `TierOverview`: what one tier of a chapter holds, for planning."""
    loaded = chapter["tiers"][tier]
    lecture = lectures.get_lecture(chapter["slug"], tier)
    deep = loaded.get("deep")
    return {
        "minutes": curriculum.tier_minutes(chapter, tier),
        "words": curriculum.word_count(loaded["body"]),
        "sections": curriculum.core_sections(chapter, tier),
        "deep_sections": curriculum.deep_sections(chapter, tier),
        "deep_minutes": deep["minutes"] if deep else None,
        "demos": curriculum.demo_ids(loaded["body"]),
        "questions": len(loaded["questions"]),
        "classwork": len(loaded["problems"]["classwork"]),
        "homework": len(loaded["problems"]["homework"]),
        "practice": len(loaded["problems"]["practice"]),
        "slides": len(lectures.set_slides(chapter["slug"], tier, lectures.STUDENT)),
        "teacher_slides": len(lectures.set_slides(chapter["slug"], tier, lectures.TEACHER)),
        "lecture": lectures.summary(lecture) if lecture else None,
    }


@router.get("/teach/overview")
def overview(
    user: User = Depends(require_teacher), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    # An admin sees every class, so an admin's `used_in` covers every class.
    # `used_in` names a class, so it lists the lessons in one and leaves
    # standalone lessons out.
    rows = conn.execute(
        """
        SELECT lessons.id AS lesson_id, lessons.chapter_slug, lessons.tier, lessons.scheduled_on,
               classes.id AS class_id, classes.name AS class_name
        FROM lessons JOIN classes ON classes.id = lessons.class_id
        WHERE ? OR lessons.teacher_id = ?
        ORDER BY classes.name, classes.id, lessons.position
        """,
        (int(user.is_admin), user.id),
    ).fetchall()
    used: dict[str, list[dict[str, Any]]] = {}
    for row in rows:
        used.setdefault(row["chapter_slug"], []).append(
            {
                "class_id": row["class_id"],
                "class_name": row["class_name"],
                "lesson_id": row["lesson_id"],
                "tier": row["tier"],
                "scheduled_on": row["scheduled_on"],
            }
        )

    totals = dict.fromkeys(
        (
            "chapters", "sections", "deep_sections", "demos", "questions",
            "classwork", "homework", "practice", "slides", "teacher_slides", "lectures",
        ),
        0,
    )
    chapters: list[dict[str, Any]] = []
    for index, chapter in enumerate(curriculum.load_chapters(), start=1):
        tiers = {tier: tier_overview(chapter, tier) for tier in chapter["available"]}
        for tier in tiers.values():
            totals["sections"] += len(tier["sections"])
            totals["deep_sections"] += len(tier["deep_sections"])
            totals["demos"] += len(tier["demos"])
            totals["lectures"] += int(tier["lecture"] is not None)
            for key in ("questions", "classwork", "homework", "practice", "slides", "teacher_slides"):
                totals[key] += tier[key]
        totals["chapters"] += 1
        chapters.append(
            {
                "slug": chapter["slug"],
                "title": chapter["title"],
                "part": chapter["part"],
                "index": index,
                "question": chapter["question"],
                "summary": chapter["summary"],
                "levels": chapter["levels"],
                "dedicated": chapter["dedicated"],
                "tiers": tiers,
                "used_in": used.get(chapter["slug"], []),
            }
        )
    return {"totals": totals, "chapters": chapters}


def _core_share(chapter: dict[str, Any], lesson: dict[str, Any]) -> float:
    """The share of its tier's core sections a lesson teaches, from 0 to 1."""
    core = [s["id"] for s in curriculum.core_sections(chapter, lesson["tier"])]
    if not core:
        return 0.0
    chosen = lesson["sections"]
    if chosen is None:
        return 1.0
    return len(set(chosen) & set(core)) / len(core)


@router.get("/teach/book")
def teaching_book(
    class_id: int | None = Query(default=None),
    user: User = Depends(require_teacher),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """A `TeachingBook`: every chapter with the lessons one class has for it.

    With no `class_id`, the lens is the teacher's own standalone lessons. A
    draft counts as selected, since the teacher chose it, and `published`
    says whether any of a chapter's lessons reaches students yet.
    """
    if class_id is not None:
        row = classes._teacher_class(conn, user, class_id)
        lessons = classes._lessons(conn, "l.class_id = ?", (class_id,))
        cls: dict[str, Any] | None = classes.class_summary(conn, row)
    else:
        lessons = classes._lessons(conn, "l.class_id IS NULL AND l.teacher_id = ?", (user.id,))
        cls = None
    by_slug: dict[str, list[dict[str, Any]]] = {}
    for lesson in lessons:
        by_slug.setdefault(lesson["chapter_slug"], []).append(lesson)

    chapters: list[dict[str, Any]] = []
    included = published = 0
    share_sum = 0.0
    for index, chapter in enumerate(curriculum.load_chapters(), start=1):
        mine = by_slug.get(chapter["slug"], [])
        share = max((_core_share(chapter, lesson) for lesson in mine if lesson["tier"] in chapter["tiers"]), default=0.0)
        live = any(lesson["status"] != "draft" for lesson in mine)
        included += int(bool(mine))
        published += int(live)
        share_sum += share
        chapters.append(
            {
                "slug": chapter["slug"],
                "title": chapter["title"],
                "part": chapter["part"],
                "index": index,
                "levels": chapter["levels"],
                "dedicated": chapter["dedicated"],
                "lessons": mine,
                "coverage": {"share": round(share, 4), "published": live},
            }
        )
    total = len(chapters)
    return {
        "class": cls,
        "chapters": chapters,
        "coverage": {
            "chapters": total,
            "included": included,
            "published": published,
            "share": round(share_sum / total, 4) if total else 0.0,
        },
    }
