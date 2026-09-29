"""The teacher's view of the whole book, and every chapter's slides.

The overview is what a teacher plans from: for each chapter and tier, how
long it takes, what sections it has, which demos and problems it carries, and
how many slides its deck runs to. It also says where this teacher has already
planned the chapter, so a gap or a repeat shows at a glance.

A chapter's derived deck is public, like the chapter it comes from. A
lesson's deck, with the teacher's hidden and extra slides applied, is served
from `classes.py`, which knows who may see it.
"""

from __future__ import annotations

import sqlite3
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Query

from . import curriculum, db, slides
from .auth import User, require_teacher

router = APIRouter(prefix="/api")


@router.get("/chapters/{slug}/slides")
def chapter_slides(slug: str, tier: str = Query(default="undergrad", max_length=20)) -> dict[str, Any]:
    chapter = curriculum.get_chapter(slug)
    if chapter is None:
        raise HTTPException(status_code=404, detail="No such chapter")
    if tier not in chapter["tiers"]:
        raise HTTPException(status_code=404, detail="No such tier")
    return {
        "slug": chapter["slug"],
        "title": chapter["title"],
        "tier": tier,
        "slides": slides.derive_deck(chapter, tier),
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
        ("chapters", "sections", "demos", "questions", "classwork", "homework", "slides"), 0
    )
    chapters: list[dict[str, Any]] = []
    for index, chapter in enumerate(curriculum.load_chapters(), start=1):
        tiers = {tier: slides.tier_overview(chapter, tier) for tier in chapter["available"]}
        for tier in tiers.values():
            totals["sections"] += len(tier["sections"])
            totals["demos"] += len(tier["demos"])
            for key in ("questions", "classwork", "homework", "slides"):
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
