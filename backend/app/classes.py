"""Classes, lessons, tailoring, and progress.

A teacher owns classes and lessons. A class holds an ordered list of lessons,
and a lesson with no class is a standalone lesson, typically one made for a
single student. Each lesson is one tier of one chapter, narrowed to some of
its sections and problems if the teacher wants, with notes, a date, and a
status. Students join a class with its code, or a lesson with its share code,
and the teacher can tailor any lesson to any one of them: a different tier, a
private note, extra problems, or leaving the lesson out for them altogether.
`access` has the rule for who sees which lesson, and `progress` works out how
far each student has got.

Everything a lesson points at is checked against the content when it is
saved: the chapter exists, the tier is available for it, and every section id
and problem ref names something real. A lesson whose chapter later vanishes
from disk still loads, with its chapter shown by slug.

Anything the caller cannot see answers 404, the same as something that does
not exist, so an id reveals nothing about another teacher's classes. An admin
sees and edits every class.
"""

from __future__ import annotations

import secrets
import sqlite3
from datetime import date, datetime, timezone
from typing import Annotated, Any, Literal

from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from pydantic import AfterValidator, BaseModel, ConfigDict, Field

from . import access, curriculum, db, lectures, progress
from .auth import User, require_teacher, require_user
from .config import get_settings
from .progress import effective_tier

__all__ = ["effective_tier", "router"]

router = APIRouter(prefix="/api")

Tier = Literal["school", "undergrad", "postgrad", "research"]
Status = Literal["draft", "planned", "taught"]
Audience = Literal["class", "selected"]


def _iso_date(value: str | None) -> str | None:
    # An emptied date field arrives as an empty string, which means no date.
    if not value:
        return None
    try:
        parsed = date.fromisoformat(value)
    except ValueError:
        raise ValueError("Use a date in the form YYYY-MM-DD") from None
    if parsed.isoformat() != value:
        raise ValueError("Use a date in the form YYYY-MM-DD")
    return value


IsoDate = Annotated[str, Field(max_length=10), AfterValidator(_iso_date)]
# A teacher slide's id is `deck:<id>`, a student slide's is
# `lecture:<section id>`, and a custom slide's is `custom-<hex>`. One list of
# hidden ids serves both sets: each set honours the ids of its own slides.
# A hidden id is stored as given, even one that names no slide, so saving an
# old lesson again never fails because of one.
SlideId = Annotated[str, Field(min_length=1, max_length=120, pattern=r"^[A-Za-z0-9_:-]+$")]
Ref = Annotated[str, Field(max_length=80)]


class Body(BaseModel):
    # A client may send back a whole object it was given, read-only fields
    # included. They are ignored rather than refused.
    model_config = ConfigDict(extra="ignore")


class ClassIn(Body):
    name: str = Field(min_length=1, max_length=120)
    description: str = Field(default="", max_length=2000)
    default_tier: Tier | None = None


class ClassPatch(Body):
    name: str | None = Field(default=None, min_length=1, max_length=120)
    description: str | None = Field(default=None, max_length=2000)
    default_tier: Tier | None = None


class StudentPatch(Body):
    tier: Tier | None = None
    note: str | None = Field(default=None, max_length=2000)


class ExtraSlide(Body):
    id: str | None = Field(default=None, max_length=64, pattern=r"^[A-Za-z0-9_-]*$")
    title: str = Field(default="", max_length=200)
    body: str = Field(default="", max_length=20000)
    notes: str = Field(default="", max_length=20000)
    after: str | None = Field(default=None, max_length=120)


class LessonFields(Body):
    title: str | None = Field(default=None, min_length=1, max_length=200)
    tier: Tier | None = None
    scheduled_on: IsoDate | None = None
    # When the homework is due. It's separate from `scheduled_on`, the day
    # the lesson is taught.
    due_on: IsoDate | None = None
    duration_minutes: int | None = Field(default=None, ge=1, le=1440)
    status: Status | None = None
    objectives: str | None = Field(default=None, max_length=10000)
    teacher_notes: str | None = Field(default=None, max_length=10000)
    student_notes: str | None = Field(default=None, max_length=10000)
    sections: list[Annotated[str, Field(max_length=200)]] | None = Field(default=None, max_length=200)
    problems: list[Ref] | None = Field(default=None, max_length=500)
    # The practice pool: chosen refs in the order a student sees them, or
    # null for the whole pool. Then how many show first, null for the
    # default, and whether a student may ask for more.
    practice: list[Ref] | None = Field(default=None, max_length=200)
    practice_visible: int | None = Field(default=None, ge=1, le=50)
    practice_more: bool | None = None
    hidden_slides: list[SlideId] | None = Field(default=None, max_length=500)
    extra_slides: list[ExtraSlide] | None = Field(default=None, max_length=100)
    position: int | None = Field(default=None, ge=0)


class LessonIn(LessonFields):
    chapter_slug: str = Field(min_length=1, max_length=120)


class LessonPatch(LessonFields):
    chapter_slug: str | None = Field(default=None, min_length=1, max_length=120)
    # Null makes the lesson standalone.
    class_id: int | None = None
    audience: Audience | None = None


class Reorder(Body):
    order: list[int] = Field(max_length=2000)


class Duplicate(Body):
    class_id: int | None = None


class TailoringIn(Body):
    tier: Tier | None = None
    note: str | None = Field(default=None, max_length=2000)
    skip: bool | None = None
    extra_problems: list[Ref] | None = Field(default=None, max_length=100)


class JoinIn(Body):
    code: str = Field(min_length=1, max_length=32)


class ProgressIn(Body):
    done: bool


# Content lookups -----------------------------------------------------------


def _chapters() -> dict[str, dict[str, Any]]:
    return {chapter["slug"]: chapter for chapter in curriculum.load_chapters()}


def _invalid(detail: str) -> HTTPException:
    return HTTPException(status_code=422, detail=detail)


def _not_found(what: str) -> HTTPException:
    return HTTPException(status_code=404, detail=f"No such {what}")


def _require_chapter(slug: str) -> dict[str, Any]:
    chapter = _chapters().get(slug)
    if chapter is None:
        raise _invalid("No chapter has that slug")
    return chapter


def _check_tier(chapter: dict[str, Any], tier: str) -> str:
    if tier not in chapter["tiers"]:
        raise _invalid(f"This chapter has no {tier} tier")
    return tier


def _default_tier(chapter: dict[str, Any], preferred: str | None) -> str:
    """The class's tier, or undergraduate, or the nearest tier the chapter is written at."""
    return curriculum.nearest_tier(chapter, preferred or "undergrad")


def _check_sections(chapter: dict[str, Any], tier: str, ids: list[str]) -> list[str]:
    known = set(progress.all_section_ids(chapter, tier))
    for sid in ids:
        if sid not in known:
            raise _invalid(f"The {tier} tier has no section {sid}")
    return list(dict.fromkeys(ids))


def _check_refs(chapter: dict[str, Any], refs: list[str], kinds: tuple[str, ...] | None = None) -> list[str]:
    """Refs that name real problems, of `kinds` when it is given, without repeats."""
    known = curriculum.all_problem_refs(chapter)
    for ref in refs:
        if ref not in known:
            raise _invalid(f"This chapter has no problem {ref}")
        if kinds is not None and curriculum.ref_kind(ref) not in kinds:
            where = "practice" if curriculum.ref_kind(ref) == "practice" else "problems"
            raise _invalid(f"{ref} belongs in {where}")
    return list(dict.fromkeys(refs))


def _check_extra(extra: list[ExtraSlide]) -> list[dict[str, Any]]:
    """Custom slides, each with an id that is unique and cannot clash with a derived one."""
    out: list[dict[str, Any]] = []
    seen: set[str] = set()
    for slide in extra:
        sid = slide.id or ""
        if not sid or sid in seen or not sid.startswith("custom-"):
            sid = f"custom-{secrets.token_hex(4)}"
            while sid in seen:
                sid = f"custom-{secrets.token_hex(4)}"
        seen.add(sid)
        out.append(
            {"id": sid, "title": slide.title, "body": slide.body, "notes": slide.notes, "after": slide.after}
        )
    return out


# Shaping rows --------------------------------------------------------------


def _today() -> str:
    return datetime.now(timezone.utc).date().isoformat()


def _next_lesson(lessons: list[dict[str, Any]]) -> dict[str, Any] | None:
    """The first lesson still to teach: the soonest one dated today or later,
    or failing that the first undated one."""
    today = _today()
    pending = [l for l in lessons if l["status"] != "taught"]
    dated = sorted(
        (l for l in pending if l["scheduled_on"] and l["scheduled_on"] >= today),
        key=lambda l: (l["scheduled_on"], l["position"]),
    )
    undated = [l for l in pending if not l["scheduled_on"]]
    chosen = dated[0] if dated else (undated[0] if undated else None)
    if chosen is None:
        return None
    return {"id": chosen["id"], "title": chosen["title"], "scheduled_on": chosen["scheduled_on"]}


def _teacher_ref(conn: sqlite3.Connection, teacher_id: int) -> dict[str, Any]:
    row = conn.execute("SELECT id, name, username FROM users WHERE id = ?", (teacher_id,)).fetchone()
    if row is None:
        return {"id": teacher_id, "name": ""}
    return {"id": row["id"], "name": row["name"] or row["username"] or ""}


def _summary(
    conn: sqlite3.Connection, row: sqlite3.Row, lessons: list[dict[str, Any]], teacher_view: bool
) -> dict[str, Any]:
    """A class in brief. `lessons` is what the viewer may see of its lessons."""
    students = conn.execute(
        "SELECT COUNT(*) FROM enrollments WHERE class_id = ?", (row["id"],)
    ).fetchone()[0]
    out: dict[str, Any] = {
        "id": row["id"],
        "name": row["name"],
        "description": row["description"],
        "default_tier": row["default_tier"],
    }
    if teacher_view:
        out["join_code"] = row["join_code"]
    out.update(
        {
            "teacher": _teacher_ref(conn, row["teacher_id"]),
            "students": students,
            "lessons": len(lessons),
            "next_lesson": _next_lesson(lessons),
        }
    )
    return out


def share_url(code: str) -> str:
    return f"{get_settings().base_url}/join/{code}"


def _lessons(conn: sqlite3.Connection, where: str, params: tuple[Any, ...]) -> list[dict[str, Any]]:
    """Lessons as a teacher sees them, with tailoring, members, and progress.

    `where` names the lesson as `l`.
    """
    rows = conn.execute(
        f"""
        SELECT l.*, c.name AS class_name FROM lessons l LEFT JOIN classes c ON c.id = l.class_id
        WHERE {where} ORDER BY l.class_id IS NULL, l.class_id, l.position, l.id
        """,
        params,
    ).fetchall()
    return lessons_out(conn, rows)


def lessons_out(conn: sqlite3.Connection, rows: list[sqlite3.Row]) -> list[dict[str, Any]]:
    """Shape lesson rows, each with a `class_name` column, as `Lesson`s."""
    if not rows:
        return []
    ids = [row["id"] for row in rows]
    marks = ",".join("?" * len(ids))
    tailoring: dict[int, list[dict[str, Any]]] = {}
    for t in conn.execute(
        f"SELECT * FROM tailoring WHERE lesson_id IN ({marks}) ORDER BY user_id", ids
    ).fetchall():
        tailoring.setdefault(t["lesson_id"], []).append(_tailoring_out(t))
    seats = progress.roster(conn, rows)
    members = access.members(conn, ids)
    chapters = _chapters()
    return [
        _lesson_out(
            row,
            chapters.get(row["chapter_slug"]),
            tailoring.get(row["id"], []),
            members[row["id"]],
            progress.summarize(seat.progress for seat in seats[row["id"]]),
        )
        for row in rows
    ]


def _lesson_out(
    row: sqlite3.Row,
    chapter: dict[str, Any] | None,
    tailoring: list[dict[str, Any]],
    members: list[dict[str, Any]],
    summary: dict[str, Any],
) -> dict[str, Any]:
    return {
        "id": row["id"],
        "class_id": row["class_id"],
        "class_name": row["class_name"],
        "share_code": row["share_code"],
        "share_url": share_url(row["share_code"]),
        "audience": row["audience"],
        "members": members,
        "progress_summary": summary,
        "position": row["position"],
        "title": row["title"],
        "chapter_slug": row["chapter_slug"],
        "chapter_title": chapter["title"] if chapter else row["chapter_slug"],
        "tier": row["tier"],
        "scheduled_on": row["scheduled_on"],
        "due_on": row["due_on"],
        "duration_minutes": row["duration_minutes"],
        "status": row["status"],
        "objectives": row["objectives"],
        "teacher_notes": row["teacher_notes"],
        "student_notes": row["student_notes"],
        "sections": db.loads(row["sections"]),
        "problems": db.loads(row["problems"]),
        "practice": db.loads(row["practice"]),
        "practice_visible": row["practice_visible"] or progress.DEFAULT_PRACTICE_VISIBLE,
        "practice_more": bool(row["practice_more"]),
        "hidden_slides": db.loads(row["hidden_slides"], []),
        "extra_slides": db.loads(row["extra_slides"], []),
        "tailoring": tailoring,
        "done": summary["completed"],
    }


def _tailoring_out(row: sqlite3.Row) -> dict[str, Any]:
    return {
        "user_id": row["user_id"],
        "tier": row["tier"],
        "note": row["note"],
        "skip": bool(row["skip"]),
        "extra_problems": db.loads(row["extra_problems"], []),
    }


def _one_lesson(conn: sqlite3.Connection, lesson_id: int) -> dict[str, Any]:
    return _lessons(conn, "l.id = ?", (lesson_id,))[0]


# A lesson as one student sees it. The query joins everything that shapes it:
# their membership, their enrollment, their tailoring, and whether they have
# finished it. `access.VISIBLE` leaves out what they can't see, once.
_STUDENT_LESSONS = """
    SELECT l.*, c.name AS class_name, e.tier AS enrollment_tier,
           t.tier AS t_tier, t.note AS t_note, t.extra_problems AS t_extra,
           p.done_at AS done_at, COALESCE(NULLIF(u.name, ''), u.username, '') AS teacher_name
    FROM lessons l
    LEFT JOIN classes c ON c.id = l.class_id
    LEFT JOIN enrollments e ON e.class_id = l.class_id AND e.user_id = :user
    LEFT JOIN lesson_members m ON m.lesson_id = l.id AND m.user_id = :user
    LEFT JOIN tailoring t ON t.lesson_id = l.id AND t.user_id = :user
    LEFT JOIN progress p ON p.lesson_id = l.id AND p.user_id = :user
    LEFT JOIN users u ON u.id = l.teacher_id
    WHERE {visible} {where}
    ORDER BY l.class_id IS NULL, c.name, c.id, l.position, l.id
"""


def student_lessons(
    conn: sqlite3.Connection, user_id: int, where: str = "", params: dict[str, Any] | None = None
) -> list[dict[str, Any]]:
    """The lessons a student sees, as `StudentLesson`s. `where` names the lesson as `l`."""
    rows = conn.execute(
        _STUDENT_LESSONS.format(visible=access.VISIBLE, where=where), {"user": user_id, **(params or {})}
    ).fetchall()
    records = progress.load(conn, [row["id"] for row in rows], [user_id])
    chapters = _chapters()
    return [_student_lesson_out(row, chapters.get(row["chapter_slug"]), records, user_id) for row in rows]


def _student_minutes(row: sqlite3.Row, chapter: dict[str, Any] | None, tier: str) -> int | None:
    """How long the lesson runs for a student, who may read it at another tier.

    The lesson's duration fits its own tier. At another tier, the student
    gets that tier's running time, or the lesson's when the tier gives none.
    """
    if chapter is None or tier == row["tier"]:
        return row["duration_minutes"]
    return curriculum.tier_minutes(chapter, tier) or row["duration_minutes"]


def _student_lesson_out(
    row: sqlite3.Row, chapter: dict[str, Any] | None, records: progress.Records, user_id: int
) -> dict[str, Any]:
    view = progress.student_view(chapter, row, row["enrollment_tier"], row["t_tier"], row["t_extra"])
    items = progress.item_lists(chapter, view)
    return {
        "id": row["id"],
        "class_id": row["class_id"],
        "class_name": row["class_name"],
        "teacher_name": row["teacher_name"],
        "slides_url": f"/learn/lessons/{row['id']}/slides",
        "progress": progress.compute(records, row, user_id, chapter, view),
        "position": row["position"],
        "title": row["title"],
        "chapter_slug": row["chapter_slug"],
        "chapter_title": chapter["title"] if chapter else row["chapter_slug"],
        "tier": view.tier,
        "scheduled_on": row["scheduled_on"],
        "due_on": row["due_on"],
        "duration_minutes": _student_minutes(row, chapter, view.tier),
        "status": row["status"],
        "objectives": row["objectives"],
        "student_notes": row["student_notes"],
        "note": row["t_note"] or "",
        "sections": view.sections,
        "problems": view.problems,
        # The pool this student may open, in order: the first
        # `practice_visible` show at once, and the rest behind "Solve more"
        # when `practice_more` allows it.
        "practice": items.practice,
        "practice_visible": view.practice_visible,
        "practice_more": view.practice_more,
        "done": row["done_at"] is not None,
    }


def _student_out(conn: sqlite3.Connection, class_id: int, row: sqlite3.Row) -> dict[str, Any]:
    done = conn.execute(
        """
        SELECT COUNT(*) FROM progress p JOIN lessons l ON l.id = p.lesson_id
        WHERE l.class_id = ? AND p.user_id = ?
        """,
        (class_id, row["id"]),
    ).fetchone()[0]
    return {
        "id": row["id"],
        "name": row["name"] or row["username"] or "",
        "username": row["username"] or "",
        "email": row["email"] or "",
        "tier": row["tier"],
        "note": row["note"],
        "joined_at": row["joined_at"],
        "done": done,
    }


_STUDENTS = """
    SELECT users.id, users.name, users.username, users.email,
           enrollments.tier, enrollments.note, enrollments.joined_at
    FROM enrollments JOIN users ON users.id = enrollments.user_id
    WHERE enrollments.class_id = ? {where}
    ORDER BY COALESCE(NULLIF(users.name, ''), users.username) COLLATE NOCASE, users.id
"""


def _teacher_detail(conn: sqlite3.Connection, row: sqlite3.Row) -> dict[str, Any]:
    lessons = _lessons(conn, "l.class_id = ?", (row["id"],))
    out = _summary(conn, row, lessons, teacher_view=True)
    out["students"] = [
        _student_out(conn, row["id"], s)
        for s in conn.execute(_STUDENTS.format(where=""), (row["id"],)).fetchall()
    ]
    out["lessons"] = lessons
    return out


def _student_detail(conn: sqlite3.Connection, row: sqlite3.Row, user: User) -> dict[str, Any]:
    lessons = student_lessons(conn, user.id, "AND l.class_id = :class", {"class": row["id"]})
    out = _summary(conn, row, lessons, teacher_view=False)
    out["lessons"] = lessons
    return out


# Access --------------------------------------------------------------------


def _teacher_class(conn: sqlite3.Connection, user: User, class_id: int) -> sqlite3.Row:
    row = conn.execute("SELECT * FROM classes WHERE id = ?", (class_id,)).fetchone()
    if row is None or not (user.is_admin or row["teacher_id"] == user.id):
        raise _not_found("class")
    return row


def teacher_lesson(conn: sqlite3.Connection, user: User, lesson_id: int) -> sqlite3.Row:
    """A lesson the teacher owns, or any lesson for an admin. Anything else is 404."""
    row = conn.execute("SELECT * FROM lessons WHERE id = ?", (lesson_id,)).fetchone()
    if row is None or not (user.is_admin or row["teacher_id"] == user.id):
        raise _not_found("lesson")
    return row


def student_lesson(conn: sqlite3.Connection, user: User, lesson_id: int) -> dict[str, Any]:
    """A lesson the student sees, as a `StudentLesson`. Anything else is 404."""
    found = student_lessons(conn, user.id, "AND l.id = :lesson", {"lesson": lesson_id})
    if not found:
        raise _not_found("lesson")
    return found[0]



def _enrolled(conn: sqlite3.Connection, class_id: int, user_id: int) -> sqlite3.Row:
    row = conn.execute(
        "SELECT * FROM enrollments WHERE class_id = ? AND user_id = ?", (class_id, user_id)
    ).fetchone()
    if row is None:
        raise _not_found("student")
    return row


# Positions -----------------------------------------------------------------


def _write_order(conn: sqlite3.Connection, ids: list[int]) -> None:
    for position, lesson_id in enumerate(ids):
        conn.execute("UPDATE lessons SET position = ? WHERE id = ?", (position, lesson_id))


def _order(conn: sqlite3.Connection, class_id: int | None) -> list[int]:
    # A standalone lesson has no order to keep.
    if class_id is None:
        return []
    return [
        r[0]
        for r in conn.execute(
            "SELECT id FROM lessons WHERE class_id = ? ORDER BY position, id", (class_id,)
        ).fetchall()
    ]


def _compact(conn: sqlite3.Connection, class_id: int | None) -> None:
    """Renumber a class's lessons 0 to n-1, keeping their order."""
    _write_order(conn, _order(conn, class_id))


def _place(conn: sqlite3.Connection, class_id: int | None, lesson_id: int, position: int | None) -> None:
    """Put a lesson at `position` in its class, or at the end, and renumber."""
    if class_id is None:
        conn.execute("UPDATE lessons SET position = 0 WHERE id = ?", (lesson_id,))
        return
    ids = [i for i in _order(conn, class_id) if i != lesson_id]
    at = len(ids) if position is None else min(position, len(ids))
    ids.insert(at, lesson_id)
    _write_order(conn, ids)


# Classes -------------------------------------------------------------------


@router.get("/classes")
def list_classes(
    user: User = Depends(require_user), conn: sqlite3.Connection = Depends(db.get_db)
) -> list[dict[str, Any]]:
    if user.is_teacher:
        rows = conn.execute(
            "SELECT * FROM classes WHERE ? OR teacher_id = ? ORDER BY name COLLATE NOCASE, id",
            (int(user.is_admin), user.id),
        ).fetchall()
        return [class_summary(conn, r) for r in rows]
    rows = conn.execute(
        """
        SELECT classes.* FROM classes JOIN enrollments ON enrollments.class_id = classes.id
        WHERE enrollments.user_id = ? ORDER BY classes.name COLLATE NOCASE, classes.id
        """,
        (user.id,),
    ).fetchall()
    return [
        _summary(conn, r, student_lessons(conn, user.id, "AND l.class_id = :class", {"class": r["id"]}), False)
        for r in rows
    ]


def class_summary(conn: sqlite3.Connection, row: sqlite3.Row) -> dict[str, Any]:
    """A class in brief, as its teacher sees it."""
    lessons = conn.execute(
        "SELECT id, title, status, scheduled_on, position FROM lessons WHERE class_id = ?", (row["id"],)
    ).fetchall()
    return _summary(conn, row, [dict(lesson) for lesson in lessons], True)


def student_class_summary(conn: sqlite3.Connection, row: sqlite3.Row, user_id: int) -> dict[str, Any]:
    """A class in brief, as one of its students sees it."""
    lessons = student_lessons(conn, user_id, "AND l.class_id = :class", {"class": row["id"]})
    return _summary(conn, row, lessons, False)


@router.post("/classes", status_code=201)
def create_class(
    body: ClassIn, user: User = Depends(require_teacher), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    name = body.name.strip()
    if not name:
        raise _invalid("A class needs a name")
    stamp = db.now()
    with db.transaction(conn):
        class_id = conn.execute(
            """
            INSERT INTO classes (teacher_id, name, description, default_tier, join_code, created_at, updated_at)
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (user.id, name, body.description.strip(), body.default_tier, db.new_join_code(conn), stamp, stamp),
        ).lastrowid
    return _teacher_detail(conn, _teacher_class(conn, user, int(class_id)))


@router.post("/classes/join")
def join_class(
    body: JoinIn,
    request: Request,
    user: User = Depends(require_user),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    # Imported here because sharing imports this module.
    from .sharing import _check_guessing, _unknown_code

    if user.is_teacher:
        raise HTTPException(status_code=400, detail="Teachers cannot join a class")
    _check_guessing(request)
    code = db.normalize_code(body.code)
    row = conn.execute("SELECT * FROM classes WHERE join_code = ?", (code,)).fetchone()
    if row is None:
        raise _unknown_code(request)
    enroll(conn, row["id"], user.id)
    return student_class_summary(conn, row, user.id)


def enroll(conn: sqlite3.Connection, class_id: int, user_id: int) -> None:
    """Put a student in a class. Joining twice keeps the first join."""
    conn.execute(
        "INSERT OR IGNORE INTO enrollments (class_id, user_id, joined_at) VALUES (?, ?, ?)",
        (class_id, user_id, db.now()),
    )


@router.get("/classes/{class_id}")
def get_class(
    class_id: int, user: User = Depends(require_user), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    if user.is_teacher:
        return _teacher_detail(conn, _teacher_class(conn, user, class_id))
    row = conn.execute(
        """
        SELECT classes.* FROM classes JOIN enrollments ON enrollments.class_id = classes.id
        WHERE classes.id = ? AND enrollments.user_id = ?
        """,
        (class_id, user.id),
    ).fetchone()
    if row is None:
        raise _not_found("class")
    return _student_detail(conn, row, user)


@router.patch("/classes/{class_id}")
def update_class(
    class_id: int,
    body: ClassPatch,
    user: User = Depends(require_teacher),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    _teacher_class(conn, user, class_id)
    given = body.model_fields_set
    changes: dict[str, Any] = {}
    if "name" in given:
        name = (body.name or "").strip()
        if not name:
            raise _invalid("A class needs a name")
        changes["name"] = name
    if "description" in given:
        changes["description"] = (body.description or "").strip()
    if "default_tier" in given:
        changes["default_tier"] = body.default_tier
    if changes:
        changes["updated_at"] = db.now()
        assignments = ", ".join(f"{column} = ?" for column in changes)
        conn.execute(
            f"UPDATE classes SET {assignments} WHERE id = ?", (*changes.values(), class_id)
        )
    return _teacher_detail(conn, _teacher_class(conn, user, class_id))


@router.delete("/classes/{class_id}", status_code=204)
def delete_class(
    class_id: int, user: User = Depends(require_teacher), conn: sqlite3.Connection = Depends(db.get_db)
) -> Response:
    _teacher_class(conn, user, class_id)
    conn.execute("DELETE FROM classes WHERE id = ?", (class_id,))
    return Response(status_code=204)


@router.post("/classes/{class_id}/join-code")
def rotate_join_code(
    class_id: int, user: User = Depends(require_teacher), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    _teacher_class(conn, user, class_id)
    with db.transaction(conn):
        conn.execute(
            "UPDATE classes SET join_code = ?, updated_at = ? WHERE id = ?",
            (db.new_join_code(conn), db.now(), class_id),
        )
    return _teacher_detail(conn, _teacher_class(conn, user, class_id))


@router.patch("/classes/{class_id}/students/{user_id}")
def update_student(
    class_id: int,
    user_id: int,
    body: StudentPatch,
    user: User = Depends(require_teacher),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    _teacher_class(conn, user, class_id)
    _enrolled(conn, class_id, user_id)
    given = body.model_fields_set
    if "tier" in given:
        conn.execute(
            "UPDATE enrollments SET tier = ? WHERE class_id = ? AND user_id = ?",
            (body.tier, class_id, user_id),
        )
    if "note" in given:
        conn.execute(
            "UPDATE enrollments SET note = ? WHERE class_id = ? AND user_id = ?",
            ((body.note or "").strip(), class_id, user_id),
        )
    row = conn.execute(_STUDENTS.format(where="AND users.id = ?"), (class_id, user_id)).fetchone()
    return _student_out(conn, class_id, row)


@router.delete("/classes/{class_id}/students/{user_id}", status_code=204)
def remove_student(
    class_id: int,
    user_id: int,
    user: User = Depends(require_teacher),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> Response:
    """Take a student out of a class, with their tailoring and progress in it.

    A lesson in the class that the student is a member of still reaches them,
    so they keep what they have in that one.
    """
    _teacher_class(conn, user, class_id)
    _enrolled(conn, class_id, user_id)
    lessons = """
        SELECT id FROM lessons WHERE class_id = ?
        AND id NOT IN (SELECT lesson_id FROM lesson_members WHERE user_id = ?)
    """
    with db.transaction(conn):
        for table in LEARNER_TABLES:
            conn.execute(
                f"DELETE FROM {table} WHERE user_id = ? AND lesson_id IN ({lessons})",
                (user_id, class_id, user_id),
            )
        conn.execute("DELETE FROM enrollments WHERE class_id = ? AND user_id = ?", (class_id, user_id))
    return Response(status_code=204)


@router.get("/classes/{class_id}/progress")
def class_progress(
    class_id: int, user: User = Depends(require_teacher), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    _teacher_class(conn, user, class_id)
    lessons = conn.execute(
        "SELECT id, title FROM lessons WHERE class_id = ? ORDER BY position, id", (class_id,)
    ).fetchall()
    students = conn.execute(_STUDENTS.format(where=""), (class_id,)).fetchall()
    done: dict[str, list[int]] = {str(l["id"]): [] for l in lessons}
    for row in conn.execute(
        """
        SELECT p.lesson_id, p.user_id FROM progress p
        JOIN lessons l ON l.id = p.lesson_id
        JOIN enrollments e ON e.class_id = l.class_id AND e.user_id = p.user_id
        WHERE l.class_id = ? ORDER BY p.user_id
        """,
        (class_id,),
    ).fetchall():
        done[str(row["lesson_id"])].append(row["user_id"])
    return {
        "lessons": [{"id": l["id"], "title": l["title"]} for l in lessons],
        "students": [{"id": s["id"], "name": s["name"] or s["username"] or ""} for s in students],
        "done": done,
    }


# Lessons -------------------------------------------------------------------

# Everything stored about one student in one lesson.
LEARNER_TABLES = ("tailoring", "progress", "item_progress", "lesson_activity")


def _apply_fields(
    body: LessonFields, chapter: dict[str, Any], tier: str, current: dict[str, Any]
) -> dict[str, Any]:
    """The columns a create or an edit sets, checked against the content.

    `current` holds the lesson as it stands, so a section list can be checked
    against the tier the lesson will have after the edit, not before it.
    """
    given = body.model_fields_set
    out: dict[str, Any] = {}
    if "title" in given:
        title = (body.title or "").strip()
        if not title:
            raise _invalid("A lesson needs a title")
        out["title"] = title
    if "scheduled_on" in given:
        out["scheduled_on"] = body.scheduled_on
    if "due_on" in given:
        out["due_on"] = body.due_on
    scheduled = out.get("scheduled_on", current.get("scheduled_on"))
    due = out.get("due_on", current.get("due_on"))
    if scheduled and due and due < scheduled:
        raise _invalid("The due date can't be before the scheduled date")
    if "duration_minutes" in given:
        out["duration_minutes"] = body.duration_minutes
    if "status" in given:
        if body.status is None:
            raise _invalid("A lesson needs a status")
        out["status"] = body.status
    for text in ("objectives", "teacher_notes", "student_notes"):
        if text in given:
            out[text] = getattr(body, text) or ""
    if "sections" in given:
        out["sections"] = (
            None if body.sections is None else db.dumps(_check_sections(chapter, tier, body.sections))
        )
    elif current.get("sections") is not None and tier != current.get("tier"):
        # A new tier keeps the chosen sections it shares with the old one.
        known = set(progress.all_section_ids(chapter, tier))
        kept = [s for s in current["sections"] if s in known]
        out["sections"] = db.dumps(kept) if kept else None
    if tier != current.get("tier"):
        out.update(_follow_tier(chapter, current, tier, given))
    if "problems" in given:
        out["problems"] = (
            None if body.problems is None else db.dumps(_check_refs(chapter, body.problems, curriculum.CORE_KINDS))
        )
    if "practice" in given:
        out["practice"] = (
            None if body.practice is None else db.dumps(_check_refs(chapter, body.practice, ("practice",)))
        )
    if "practice_visible" in given:
        out["practice_visible"] = body.practice_visible
    if "practice_more" in given:
        out["practice_more"] = 1 if body.practice_more is None else int(body.practice_more)
    if "hidden_slides" in given:
        out["hidden_slides"] = db.dumps(list(dict.fromkeys(body.hidden_slides or [])))
    if "extra_slides" in given:
        out["extra_slides"] = db.dumps(_check_extra(body.extra_slides or []))
    return out


def _follow_tier(
    chapter: dict[str, Any], current: dict[str, Any], tier: str, given: set[str]
) -> dict[str, Any]:
    """What a change of tier does to the problems, the pool, and the hidden slides.

    A problem ref names its tier, so the refs picked at the old tier go. A
    list that loses every ref goes back to everything at the new tier, but
    an empty pool stays empty. Refs from any other tier stay, because a
    teacher put them there on purpose. Hidden slides keep only the ids the
    new tier's slides have, in either set. A field the same edit sets is left
    to the edit.
    """
    old = current.get("tier")
    out: dict[str, Any] = {}
    for field in ("problems", "practice"):
        refs = current.get(field)
        if field in given or not isinstance(refs, list) or not refs:
            continue
        kept = [ref for ref in refs if not ref.startswith(f"{old}:")]
        if len(kept) != len(refs):
            out[field] = db.dumps(kept) if kept else None
    hidden = current.get("hidden_slides")
    if "hidden_slides" not in given and isinstance(hidden, list) and hidden:
        known = lectures.slide_ids(chapter["slug"], tier)
        out["hidden_slides"] = db.dumps([h for h in hidden if h in known])
    return out


@router.post("/classes/{class_id}/lessons", status_code=201)
def create_lesson(
    class_id: int,
    body: LessonIn,
    user: User = Depends(require_teacher),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    cls = _teacher_class(conn, user, class_id)
    chapter = _require_chapter(body.chapter_slug)
    tier = _check_tier(chapter, body.tier) if body.tier else _default_tier(chapter, cls["default_tier"])
    fields = _apply_fields(body, chapter, tier, {"tier": tier})
    stamp = db.now()
    columns: dict[str, Any] = {
        "class_id": class_id,
        "teacher_id": cls["teacher_id"],
        "audience": "class",
        "position": 1_000_000,
        "title": chapter["title"],
        "chapter_slug": chapter["slug"],
        "tier": tier,
        "duration_minutes": curriculum.tier_minutes(chapter, tier),
        "status": "draft",
        "created_at": stamp,
        "updated_at": stamp,
        **fields,
    }
    with db.transaction(conn):
        columns["share_code"] = db.new_join_code(conn)
        lesson_id = conn.execute(
            f"INSERT INTO lessons ({', '.join(columns)}) VALUES ({', '.join('?' * len(columns))})",
            tuple(columns.values()),
        ).lastrowid
        _place(conn, class_id, int(lesson_id), body.position)
    return _one_lesson(conn, int(lesson_id))


@router.get("/lessons/{lesson_id}")
def get_lesson(
    lesson_id: int, user: User = Depends(require_user), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    if user.is_teacher:
        teacher_lesson(conn, user, lesson_id)
        return _one_lesson(conn, lesson_id)
    return student_lesson(conn, user, lesson_id)


@router.patch("/lessons/{lesson_id}")
def update_lesson(
    lesson_id: int,
    body: LessonPatch,
    user: User = Depends(require_teacher),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    row = teacher_lesson(conn, user, lesson_id)
    given = body.model_fields_set
    current = {
        "tier": row["tier"],
        "sections": db.loads(row["sections"]),
        "problems": db.loads(row["problems"]),
        "practice": db.loads(row["practice"]),
        "hidden_slides": db.loads(row["hidden_slides"], []),
        "scheduled_on": row["scheduled_on"],
        "due_on": row["due_on"],
    }

    slug = row["chapter_slug"]
    changes: dict[str, Any] = {}
    new_chapter = "chapter_slug" in given and body.chapter_slug and body.chapter_slug != slug
    if new_chapter:
        chapter = _require_chapter(body.chapter_slug or "")
        # Sections, problems, and hidden slides all name parts of the old
        # chapter, so they start again unless this edit sets them.
        changes.update(
            {"chapter_slug": chapter["slug"], "sections": None, "problems": None, "practice": None, "hidden_slides": "[]"}
        )
        current.update(sections=None, problems=None, practice=None, hidden_slides=[])
        # A title that was only ever the old chapter's follows the new one.
        old_chapter = _chapters().get(slug)
        if old_chapter is not None and row["title"] == old_chapter["title"]:
            changes["title"] = chapter["title"]
    else:
        chapter = _chapters().get(slug)
        if chapter is None:
            raise _invalid("This lesson's chapter no longer exists")

    if "tier" in given and body.tier is not None:
        tier = _check_tier(chapter, body.tier)
    elif row["tier"] in chapter["tiers"]:
        tier = row["tier"]
    else:
        tier = _default_tier(chapter, None)
    if tier != row["tier"]:
        changes["tier"] = tier
    changes.update(_apply_fields(body, chapter, tier, current))

    target = row["class_id"]
    target_teacher = row["teacher_id"]
    if "class_id" in given and body.class_id != row["class_id"]:
        if body.class_id is None:
            target = None
        else:
            moved_to = _teacher_class(conn, user, body.class_id)
            target, target_teacher = moved_to["id"], moved_to["teacher_id"]

    # A standalone lesson reaches its members alone.
    audience = body.audience if "audience" in given and body.audience else row["audience"]
    if target is None:
        if "audience" in given and body.audience == "class":
            raise _invalid("A lesson with no class goes to selected students only")
        audience = "selected"
    if audience != row["audience"]:
        changes["audience"] = audience

    with db.transaction(conn):
        if changes:
            changes["updated_at"] = db.now()
            assignments = ", ".join(f"{column} = ?" for column in changes)
            conn.execute(f"UPDATE lessons SET {assignments} WHERE id = ?", (*changes.values(), lesson_id))
        if new_chapter:
            conn.execute("UPDATE tailoring SET extra_problems = '[]' WHERE lesson_id = ?", (lesson_id,))
            conn.execute("DELETE FROM item_progress WHERE lesson_id = ?", (lesson_id,))
        if target != row["class_id"]:
            # What students have in a lesson belongs to the students it
            # reached. Members, and whoever is also in the new class, keep it.
            conn.execute(
                "UPDATE lessons SET class_id = ?, teacher_id = ? WHERE id = ?",
                (target, target_teacher, lesson_id),
            )
            for table in LEARNER_TABLES:
                conn.execute(
                    f"""
                    DELETE FROM {table} WHERE lesson_id = ?
                    AND user_id NOT IN (SELECT user_id FROM enrollments WHERE class_id IS ?)
                    AND user_id NOT IN (SELECT user_id FROM lesson_members WHERE lesson_id = ?)
                    """,
                    (lesson_id, target, lesson_id),
                )
            _compact(conn, row["class_id"])
            _place(conn, target, lesson_id, body.position)
        elif "position" in given and body.position is not None:
            _place(conn, target, lesson_id, body.position)
    return _one_lesson(conn, lesson_id)


@router.delete("/lessons/{lesson_id}", status_code=204)
def delete_lesson(
    lesson_id: int, user: User = Depends(require_teacher), conn: sqlite3.Connection = Depends(db.get_db)
) -> Response:
    row = teacher_lesson(conn, user, lesson_id)
    with db.transaction(conn):
        conn.execute("DELETE FROM lessons WHERE id = ?", (lesson_id,))
        _compact(conn, row["class_id"])
    return Response(status_code=204)


@router.post("/classes/{class_id}/lessons/reorder")
def reorder_lessons(
    class_id: int,
    body: Reorder,
    user: User = Depends(require_teacher),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> list[dict[str, Any]]:
    _teacher_class(conn, user, class_id)
    with db.transaction(conn):
        existing = _order(conn, class_id)
        if len(body.order) != len(existing) or set(body.order) != set(existing):
            raise _invalid("The order must list every lesson in the class once")
        _write_order(conn, body.order)
    return _lessons(conn, "l.class_id = ?", (class_id,))


@router.post("/lessons/{lesson_id}/duplicate", status_code=201)
def duplicate_lesson(
    lesson_id: int,
    body: Duplicate | None = None,
    user: User = Depends(require_teacher),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """Copy a lesson, as a draft at the end of this class or another.

    The copy gets its own share code and leaves members, tailoring, and
    progress behind: they all belong to the students of the lesson it was
    copied from.
    """
    row = teacher_lesson(conn, user, lesson_id)
    target, teacher_id = row["class_id"], row["teacher_id"]
    if body is not None and body.class_id is not None:
        cls = _teacher_class(conn, user, body.class_id)
        target, teacher_id = cls["id"], cls["teacher_id"]
    copied = (
        "title", "chapter_slug", "tier", "scheduled_on", "due_on", "duration_minutes", "objectives",
        "teacher_notes", "student_notes", "sections", "problems", "practice", "practice_visible",
        "practice_more", "hidden_slides", "extra_slides",
    )
    stamp = db.now()
    columns: dict[str, Any] = {
        **{column: row[column] for column in copied},
        "class_id": target,
        "teacher_id": teacher_id,
        "audience": row["audience"] if target is not None else "selected",
        "position": 1_000_000,
        "status": "draft",
        "created_at": stamp,
        "updated_at": stamp,
    }
    with db.transaction(conn):
        columns["share_code"] = db.new_join_code(conn)
        new_id = conn.execute(
            f"INSERT INTO lessons ({', '.join(columns)}) VALUES ({', '.join('?' * len(columns))})",
            tuple(columns.values()),
        ).lastrowid
        _place(conn, target, int(new_id), None)
    return _one_lesson(conn, int(new_id))


@router.put("/lessons/{lesson_id}/tailoring/{user_id}")
def tailor_lesson(
    lesson_id: int,
    user_id: int,
    body: TailoringIn,
    user: User = Depends(require_teacher),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """Set how one lesson reaches one student. Fields left out keep their value."""
    row = teacher_lesson(conn, user, lesson_id)
    if not access.reaches(conn, row, user_id):
        raise _not_found("student")
    chapter = _chapters().get(row["chapter_slug"])
    given = body.model_fields_set
    existing = conn.execute(
        "SELECT * FROM tailoring WHERE lesson_id = ? AND user_id = ?", (lesson_id, user_id)
    ).fetchone()
    values = {
        "tier": existing["tier"] if existing else None,
        "note": existing["note"] if existing else "",
        "skip": existing["skip"] if existing else 0,
        "extra_problems": existing["extra_problems"] if existing else "[]",
    }
    if "tier" in given:
        if body.tier is not None and chapter is not None:
            _check_tier(chapter, body.tier)
        values["tier"] = body.tier
    if "note" in given:
        values["note"] = (body.note or "").strip()
    if "skip" in given:
        values["skip"] = int(bool(body.skip))
    if "extra_problems" in given:
        refs = body.extra_problems or []
        if refs and chapter is None:
            raise _invalid("This lesson's chapter no longer exists")
        values["extra_problems"] = db.dumps(_check_refs(chapter, refs) if refs else [])
    conn.execute(
        """
        INSERT INTO tailoring (lesson_id, user_id, tier, note, skip, extra_problems)
        VALUES (?, ?, ?, ?, ?, ?)
        ON CONFLICT (lesson_id, user_id) DO UPDATE SET
            tier = excluded.tier, note = excluded.note,
            skip = excluded.skip, extra_problems = excluded.extra_problems
        """,
        (lesson_id, user_id, values["tier"], values["note"], values["skip"], values["extra_problems"]),
    )
    saved = conn.execute(
        "SELECT * FROM tailoring WHERE lesson_id = ? AND user_id = ?", (lesson_id, user_id)
    ).fetchone()
    return _tailoring_out(saved)


@router.delete("/lessons/{lesson_id}/tailoring/{user_id}", status_code=204)
def untailor_lesson(
    lesson_id: int,
    user_id: int,
    user: User = Depends(require_teacher),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> Response:
    teacher_lesson(conn, user, lesson_id)
    conn.execute("DELETE FROM tailoring WHERE lesson_id = ? AND user_id = ?", (lesson_id, user_id))
    return Response(status_code=204)


@router.get("/lessons/{lesson_id}/slides")
def lesson_slides(
    lesson_id: int,
    response: Response,
    which: str | None = Query(default=None, alias="set", pattern="^(student|teacher)$"),
    user: User = Depends(require_user),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """The `Deck` a lesson is taught from, at the tier the viewer reads it at.

    The slides are one set of the tier's slides, less the ones the teacher
    hid, with the teacher's own slides placed among them. A teacher gets the
    teacher set unless `set=student` asks for the other. A student gets the
    student set only, and asking for the teacher set is refused. A tier with
    no slides in the set gives the custom slides alone. `lecture` is the
    tier's lecture, or null. A student gets no speaker notes, because a
    teacher's notes may hold answers.
    """
    if user.is_teacher:
        row = teacher_lesson(conn, user, lesson_id)
        tier = row["tier"]
    else:
        if which == lectures.TEACHER:
            raise HTTPException(status_code=403, detail="Only a teacher can see the teacher slides")
        tier = student_lesson(conn, user, lesson_id)["tier"]
        row = conn.execute("SELECT * FROM lessons WHERE id = ?", (lesson_id,)).fetchone()
    which = which or (lectures.TEACHER if user.is_teacher else lectures.STUDENT)
    chapter = _chapters().get(row["chapter_slug"])
    if chapter is None or tier not in chapter["tiers"]:
        raise _not_found("chapter")
    # A student tailored to another tier gets that tier's slides whole,
    # because the slides the teacher hid belong to the lesson's tier.
    hidden = db.loads(progress.student_hidden_slides(row, tier), [])
    deck = lectures.lesson_deck(chapter["slug"], tier, hidden, db.loads(row["extra_slides"], []), which)
    if not user.is_teacher:
        deck = [{**slide, "notes": ""} for slide in deck]
    # The lesson is the viewer's own, so no cache keeps it for anyone else.
    response.headers["Cache-Control"] = "private, no-store"
    return {
        "slug": chapter["slug"],
        "title": chapter["title"],
        "tier": tier,
        "set": which,
        "lecture": lectures.get_lecture(chapter["slug"], tier),
        "slides": deck,
        "lesson_id": row["id"],
        "lesson_title": row["title"],
        "teacher_notes": row["teacher_notes"] if user.is_teacher else "",
    }


# Students ------------------------------------------------------------------


@router.get("/me/lessons")
def my_lessons(
    user: User = Depends(require_user), conn: sqlite3.Connection = Depends(db.get_db)
) -> list[dict[str, Any]]:
    return student_lessons(conn, user.id)


@router.put("/lessons/{lesson_id}/progress")
def mark_progress(
    lesson_id: int,
    body: ProgressIn,
    user: User = Depends(require_user),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    student_lesson(conn, user, lesson_id)
    if body.done:
        conn.execute(
            "INSERT OR IGNORE INTO progress (lesson_id, user_id, done_at) VALUES (?, ?, ?)",
            (lesson_id, user.id, db.now()),
        )
    else:
        conn.execute("DELETE FROM progress WHERE lesson_id = ? AND user_id = ?", (lesson_id, user.id))
    return student_lesson(conn, user, lesson_id)
