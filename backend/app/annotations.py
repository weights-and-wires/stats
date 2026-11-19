"""A reader's own highlights, underlines, and notes on the chapter text.

Every annotation belongs to one account and nobody else ever sees it: not a
teacher, not another student. Every query here names the session user's id,
so an annotation someone else owns is a 404, exactly like one that doesn't
exist, and its id tells the asker nothing.

An annotation is anchored by a text-quote selector rather than by a position
in the DOM: the passage itself (`quote`), up to 32 characters either side of
it (`prefix` and `suffix`), and where it started in the tier's text (`pos`),
which only breaks a tie when the passage appears more than once. The reader
finds the passage again by searching the rendered text, so a highlight
survives a re-render, a new build, and small edits to the chapter. One it
can't find is listed rather than lost.
"""

from __future__ import annotations

import sqlite3
from typing import Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Response
from pydantic import Field

from . import classes, curriculum, db
from .auth import User, require_user

router = APIRouter(prefix="/api/annotations")

Color = Literal["yellow", "green", "blue", "pink", "orange"]
Style = Literal["highlight", "underline"]
Tier = Literal["school", "undergrad", "postgrad", "research"]

QUOTE_MAX = 2000
CONTEXT_MAX = 64
NOTE_MAX = 5000
# Enough for anyone's reading of one tier of one chapter, and a ceiling on
# what one account can store there.
PER_CHAPTER_MAX = 1000

SLUG = Field(min_length=1, max_length=120, pattern=r"^[a-z0-9][a-z0-9-]*$")


class AnnotationIn(classes.Body):
    chapter_slug: str = SLUG
    tier: Tier
    quote: str = Field(min_length=1, max_length=QUOTE_MAX)
    prefix: str = Field(default="", max_length=CONTEXT_MAX)
    suffix: str = Field(default="", max_length=CONTEXT_MAX)
    pos: int = Field(default=0, ge=0, le=10_000_000)
    color: Color = "yellow"
    style: Style = "highlight"
    note: str = Field(default="", max_length=NOTE_MAX)


class AnnotationEdit(classes.Body):
    """The look and the note, and a fresh anchor when the reader found the passage moved."""

    color: Color | None = None
    style: Style | None = None
    note: str | None = Field(default=None, max_length=NOTE_MAX)
    quote: str | None = Field(default=None, min_length=1, max_length=QUOTE_MAX)
    prefix: str | None = Field(default=None, max_length=CONTEXT_MAX)
    suffix: str | None = Field(default=None, max_length=CONTEXT_MAX)
    pos: int | None = Field(default=None, ge=0, le=10_000_000)


def _out(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "id": row["id"],
        "chapter_slug": row["chapter_slug"],
        "tier": row["tier"],
        "quote": row["quote"],
        "prefix": row["prefix"],
        "suffix": row["suffix"],
        "pos": row["pos"],
        "color": row["color"],
        "style": row["style"],
        "note": row["note"],
        "created_at": row["created_at"],
        "updated_at": row["updated_at"],
    }


def _chapter(slug: str, tier: str) -> None:
    """Refuse a chapter that isn't in the book, or a tier it isn't written at."""
    found = next((chapter for chapter in curriculum.load_chapters() if chapter["slug"] == slug), None)
    if found is None:
        raise HTTPException(status_code=404, detail="No such chapter")
    if tier not in found["levels"]:
        raise HTTPException(status_code=422, detail="This chapter isn't written at that level")
    # TODO(grants): once approval and private content land, check
    # `grants.may_read(conn, user, slug)` here and answer 404 for a chapter
    # the reader can't open, so annotations can't be made on hidden text.


def _own(conn: sqlite3.Connection, user: User, annotation_id: int) -> sqlite3.Row:
    row = conn.execute(
        "SELECT * FROM annotations WHERE id = ? AND user_id = ?", (annotation_id, user.id)
    ).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="No such annotation")
    return row


@router.get("")
def list_annotations(
    chapter: str = Query(min_length=1, max_length=120),
    tier: Tier = Query(),
    user: User = Depends(require_user),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """The signed-in reader's own annotations on one tier of one chapter, by position."""
    _chapter(chapter, tier)
    rows = conn.execute(
        """
        SELECT * FROM annotations
        WHERE user_id = ? AND chapter_slug = ? AND tier = ?
        ORDER BY pos, id
        """,
        (user.id, chapter, tier),
    ).fetchall()
    return {"annotations": [_out(row) for row in rows]}


@router.post("", status_code=201)
def create_annotation(
    body: AnnotationIn,
    user: User = Depends(require_user),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    _chapter(body.chapter_slug, body.tier)
    if not body.quote.strip():
        raise HTTPException(status_code=422, detail="Select some text to annotate")
    with db.transaction(conn):
        (count,) = conn.execute(
            "SELECT COUNT(*) FROM annotations WHERE user_id = ? AND chapter_slug = ? AND tier = ?",
            (user.id, body.chapter_slug, body.tier),
        ).fetchone()
        if count >= PER_CHAPTER_MAX:
            raise HTTPException(status_code=409, detail="You have too many annotations on this chapter")
        stamp = db.now()
        row = conn.execute(
            """
            INSERT INTO annotations (user_id, chapter_slug, tier, quote, prefix, suffix, pos,
                                     color, style, note, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
            RETURNING *
            """,
            (
                user.id,
                body.chapter_slug,
                body.tier,
                body.quote,
                body.prefix,
                body.suffix,
                body.pos,
                body.color,
                body.style,
                body.note,
                stamp,
                stamp,
            ),
        ).fetchone()
    return _out(row)


@router.patch("/{annotation_id}")
def update_annotation(
    annotation_id: int,
    body: AnnotationEdit,
    user: User = Depends(require_user),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    _own(conn, user, annotation_id)
    changes = body.model_dump(exclude_unset=True, exclude_none=True)
    if "quote" in changes and not changes["quote"].strip():
        raise HTTPException(status_code=422, detail="An annotation needs some text")
    if changes:
        columns = ", ".join(f"{name} = ?" for name in changes)
        conn.execute(
            f"UPDATE annotations SET {columns}, updated_at = ? WHERE id = ? AND user_id = ?",
            (*changes.values(), db.now(), annotation_id, user.id),
        )
    return _out(_own(conn, user, annotation_id))


@router.delete("/{annotation_id}", status_code=204)
def delete_annotation(
    annotation_id: int,
    user: User = Depends(require_user),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> Response:
    _own(conn, user, annotation_id)
    conn.execute("DELETE FROM annotations WHERE id = ? AND user_id = ?", (annotation_id, user.id))
    return Response(status_code=204)
