"""The teacher's view of the whole book, and every chapter's slides.

The overview is what a teacher plans from: for each chapter and tier, how
long it takes, what sections it has, which demos and problems it carries, and
whether it has a lecture. It also says where this teacher has already planned
the chapter, so a gap or a repeat shows at a glance.

A chapter's slides are its lecture's sections, and they are public, like the
lecture. A lesson's deck, with the teacher's hidden and custom slides
applied, is served from `classes.py`, which knows who may see it.
"""

from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query

from . import curriculum, db, lectures
from .auth import User, require_teacher

router = APIRouter(prefix="/api")


@router.get("/chapters/{slug}/slides")
def chapter_slides(slug: str, tier: str = Query(default="undergrad", max_length=20)) -> dict[str, Any]:
    """A `Deck` of one tier's lecture slides. A tier with no lecture has none."""
    chapter = curriculum.get_chapter(slug)
    if chapter is None:
        raise HTTPException(status_code=404, detail="No such chapter")
    if tier not in chapter["tiers"]:
        raise HTTPException(status_code=404, detail="No such tier")
    lecture = lectures.get_lecture(chapter["slug"], tier)
    return {
        "slug": chapter["slug"],
        "title": chapter["title"],
        "tier": tier,
        "lecture": lecture,
        "slides": lectures.lecture_slides(lecture),
    }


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
        "slides": len(lecture["sections"]) if lecture else 0,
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
            "classwork", "homework", "practice", "slides", "lectures",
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
            for key in ("questions", "classwork", "homework", "practice", "slides"):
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
                "tiers": tiers,
                "used_in": used.get(chapter["slug"], []),
            }
        )
    return {"totals": totals, "chapters": chapters}
