"""Classes, lessons, tailoring, and progress.

A teacher owns classes. A class holds an ordered list of lessons, and each
lesson is one tier of one chapter, narrowed to some of its sections and
problems if the teacher wants, with notes, a date, and a status. Students
join a class with its code, and the teacher can tailor any lesson to any one
of them: a different tier, a private note, extra problems, or leaving the
lesson out for them altogether.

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

from fastapi import APIRouter, Depends, HTTPException, Response
from pydantic import AfterValidator, BaseModel, ConfigDict, Field

from . import curriculum, db, slides
from .auth import User, require_teacher, require_user

router = APIRouter(prefix="/api")

Tier = Literal["school", "undergrad", "postgrad", "research"]
Status = Literal["draft", "planned", "taught"]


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
SlideId = Annotated[str, Field(min_length=1, max_length=120, pattern=r"^[A-Za-z0-9_-]+$")]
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
    duration_minutes: int | None = Field(default=None, ge=1, le=1440)
    status: Status | None = None
    objectives: str | None = Field(default=None, max_length=10000)
    teacher_notes: str | None = Field(default=None, max_length=10000)
    student_notes: str | None = Field(default=None, max_length=10000)
    sections: list[Annotated[str, Field(max_length=200)]] | None = Field(default=None, max_length=200)
    problems: list[Ref] | None = Field(default=None, max_length=500)
    hidden_slides: list[SlideId] | None = Field(default=None, max_length=500)
    extra_slides: list[ExtraSlide] | None = Field(default=None, max_length=100)
    position: int | None = Field(default=None, ge=0)


class LessonIn(LessonFields):
    chapter_slug: str = Field(min_length=1, max_length=120)


class LessonPatch(LessonFields):
    chapter_slug: str | None = Field(default=None, min_length=1, max_length=120)
    class_id: int | None = None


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
    for tier in (preferred, "undergrad"):
        if tier and tier in chapter["tiers"]:
            return tier
    return chapter["available"][0]


def _section_ids(chapter: dict[str, Any], tier: str) -> list[str]:
    return [s["id"] for s in slides.sections(chapter["tiers"][tier]["body"])]


def _check_sections(chapter: dict[str, Any], tier: str, ids: list[str]) -> list[str]:
    known = set(_section_ids(chapter, tier))
    for sid in ids:
        if sid not in known:
            raise _invalid(f"The {tier} tier has no section {sid}")
    return list(dict.fromkeys(ids))


def _check_refs(chapter: dict[str, Any], refs: list[str]) -> list[str]:
    known = slides.all_problem_refs(chapter)
    for ref in refs:
        if ref not in known:
            raise _invalid(f"This chapter has no problem {ref}")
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


def effective_tier(
    chapter: dict[str, Any] | None,
    lesson_tier: str,
    enrollment_tier: str | None,
    tailoring_tier: str | None,
) -> str:
    """The tier one student reads a lesson at.

    The lesson's own tailoring wins, then the student's default for the
    class, then the lesson's tier. A choice the chapter does not have falls
    back to the lesson's tier.
    """
    choice = tailoring_tier or enrollment_tier or lesson_tier
    if chapter is not None and choice not in chapter["tiers"]:
        return lesson_tier
    return choice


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


def _lessons(conn: sqlite3.Connection, where: str, params: tuple[Any, ...]) -> list[dict[str, Any]]:
    """Lessons as a teacher sees them, with their tailoring and done counts."""
    rows = conn.execute(
        f"SELECT * FROM lessons WHERE {where} ORDER BY class_id, position, id", params
    ).fetchall()
    if not rows:
        return []
    ids = [row["id"] for row in rows]
    marks = ",".join("?" * len(ids))
    tailoring: dict[int, list[dict[str, Any]]] = {}
    for t in conn.execute(
        f"SELECT * FROM tailoring WHERE lesson_id IN ({marks}) ORDER BY user_id", ids
    ).fetchall():
        tailoring.setdefault(t["lesson_id"], []).append(_tailoring_out(t))
    done = dict(
        conn.execute(
            f"""
            SELECT p.lesson_id, COUNT(*) FROM progress p
            JOIN lessons l ON l.id = p.lesson_id
            JOIN enrollments e ON e.class_id = l.class_id AND e.user_id = p.user_id
            WHERE p.lesson_id IN ({marks}) GROUP BY p.lesson_id
            """,
            ids,
        ).fetchall()
    )
    chapters = _chapters()
    return [
        _lesson_out(row, chapters.get(row["chapter_slug"]), tailoring.get(row["id"], []), done.get(row["id"], 0))
        for row in rows
    ]


def _lesson_out(
    row: sqlite3.Row, chapter: dict[str, Any] | None, tailoring: list[dict[str, Any]], done: int
) -> dict[str, Any]:
    return {
        "id": row["id"],
        "class_id": row["class_id"],
        "position": row["position"],
        "title": row["title"],
        "chapter_slug": row["chapter_slug"],
        "chapter_title": chapter["title"] if chapter else row["chapter_slug"],
        "tier": row["tier"],
        "scheduled_on": row["scheduled_on"],
        "duration_minutes": row["duration_minutes"],
        "status": row["status"],
        "objectives": row["objectives"],
        "teacher_notes": row["teacher_notes"],
        "student_notes": row["student_notes"],
        "sections": db.loads(row["sections"]),
        "problems": db.loads(row["problems"]),
        "hidden_slides": db.loads(row["hidden_slides"], []),
        "extra_slides": db.loads(row["extra_slides"], []),
        "tailoring": tailoring,
        "done": done,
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
    return _lessons(conn, "id = ?", (lesson_id,))[0]


# A lesson as one student sees it. The query joins everything that shapes it:
# their enrollment, their tailoring, and whether they have finished it. Draft
# lessons and lessons tailored away from them are left out here, once.
_STUDENT_LESSONS = """
    SELECT l.*, c.name AS class_name, e.tier AS enrollment_tier,
           t.tier AS t_tier, t.note AS t_note, t.extra_problems AS t_extra,
           p.done_at AS done_at
    FROM lessons l
    JOIN classes c ON c.id = l.class_id
    JOIN enrollments e ON e.class_id = l.class_id AND e.user_id = ?
    LEFT JOIN tailoring t ON t.lesson_id = l.id AND t.user_id = e.user_id
    LEFT JOIN progress p ON p.lesson_id = l.id AND p.user_id = e.user_id
    WHERE l.status != 'draft' AND COALESCE(t.skip, 0) = 0 {where}
    ORDER BY c.name, c.id, l.position, l.id
"""


def _student_lessons(
    conn: sqlite3.Connection, user_id: int, where: str = "", params: tuple[Any, ...] = ()
) -> list[dict[str, Any]]:
    rows = conn.execute(_STUDENT_LESSONS.format(where=where), (user_id, *params)).fetchall()
    chapters = _chapters()
    return [_student_lesson_out(row, chapters.get(row["chapter_slug"])) for row in rows]


def _student_lesson_out(row: sqlite3.Row, chapter: dict[str, Any] | None) -> dict[str, Any]:
    tier = effective_tier(chapter, row["tier"], row["enrollment_tier"], row["t_tier"])

    # Section ids are per tier. At another tier, keep the ones it shares, and
    # fall back to the whole tier when it shares none.
    sections = db.loads(row["sections"])
    if sections is not None and chapter is not None and tier != row["tier"]:
        known = set(_section_ids(chapter, tier))
        sections = [s for s in sections if s in known] or None

    # Null means every problem the tier has. Extra problems make it a list.
    problems = db.loads(row["problems"])
    extra = db.loads(row["t_extra"], [])
    if extra:
        base = problems if problems is not None else (slides.problem_refs(chapter, tier) if chapter else [])
        problems = list(dict.fromkeys([*base, *extra]))

    return {
        "id": row["id"],
        "class_id": row["class_id"],
        "class_name": row["class_name"],
        "position": row["position"],
        "title": row["title"],
        "chapter_slug": row["chapter_slug"],
        "chapter_title": chapter["title"] if chapter else row["chapter_slug"],
        "tier": tier,
        "scheduled_on": row["scheduled_on"],
        "duration_minutes": row["duration_minutes"],
        "status": row["status"],
        "objectives": row["objectives"],
        "student_notes": row["student_notes"],
        "note": row["t_note"] or "",
        "sections": sections,
        "problems": problems,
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
    lessons = _lessons(conn, "class_id = ?", (row["id"],))
    out = _summary(conn, row, lessons, teacher_view=True)
    out["students"] = [
        _student_out(conn, row["id"], s)
        for s in conn.execute(_STUDENTS.format(where=""), (row["id"],)).fetchall()
    ]
    out["lessons"] = lessons
    return out


def _student_detail(conn: sqlite3.Connection, row: sqlite3.Row, user: User) -> dict[str, Any]:
    lessons = _student_lessons(conn, user.id, "AND l.class_id = ?", (row["id"],))
    out = _summary(conn, row, lessons, teacher_view=False)
    out["lessons"] = lessons
    return out


# Access --------------------------------------------------------------------


def _teacher_class(conn: sqlite3.Connection, user: User, class_id: int) -> sqlite3.Row:
    row = conn.execute("SELECT * FROM classes WHERE id = ?", (class_id,)).fetchone()
    if row is None or not (user.is_admin or row["teacher_id"] == user.id):
        raise _not_found("class")
    return row


def _teacher_lesson(conn: sqlite3.Connection, user: User, lesson_id: int) -> sqlite3.Row:
    row = conn.execute(
        """
        SELECT lessons.*, classes.teacher_id FROM lessons
        JOIN classes ON classes.id = lessons.class_id WHERE lessons.id = ?
        """,
        (lesson_id,),
    ).fetchone()
    if row is None or not (user.is_admin or row["teacher_id"] == user.id):
        raise _not_found("lesson")
    return row


def _student_lesson(conn: sqlite3.Connection, user: User, lesson_id: int) -> dict[str, Any]:
    found = _student_lessons(conn, user.id, "AND l.id = ?", (lesson_id,))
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


def _order(conn: sqlite3.Connection, class_id: int) -> list[int]:
    return [
        r[0]
        for r in conn.execute(
            "SELECT id FROM lessons WHERE class_id = ? ORDER BY position, id", (class_id,)
        ).fetchall()
    ]


def _compact(conn: sqlite3.Connection, class_id: int) -> None:
    """Renumber a class's lessons 0 to n-1, keeping their order."""
    _write_order(conn, _order(conn, class_id))


def _place(conn: sqlite3.Connection, class_id: int, lesson_id: int, position: int | None) -> None:
    """Put a lesson at `position` in its class, or at the end, and renumber."""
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
        return [_summary(conn, r, _lessons(conn, "class_id = ?", (r["id"],)), True) for r in rows]
    rows = conn.execute(
        """
        SELECT classes.* FROM classes JOIN enrollments ON enrollments.class_id = classes.id
        WHERE enrollments.user_id = ? ORDER BY classes.name COLLATE NOCASE, classes.id
        """,
        (user.id,),
    ).fetchall()
    return [
        _summary(conn, r, _student_lessons(conn, user.id, "AND l.class_id = ?", (r["id"],)), False)
        for r in rows
    ]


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
    body: JoinIn, user: User = Depends(require_user), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    if user.is_teacher:
        raise HTTPException(status_code=400, detail="Teachers cannot join a class")
    code = "".join(c for c in body.code.upper() if c.isalnum())
    row = conn.execute("SELECT * FROM classes WHERE join_code = ?", (code,)).fetchone()
    if row is None:
        raise HTTPException(status_code=404, detail="No class has that code")
    conn.execute(
        "INSERT OR IGNORE INTO enrollments (class_id, user_id, joined_at) VALUES (?, ?, ?)",
        (row["id"], user.id, db.now()),
    )
    lessons = _student_lessons(conn, user.id, "AND l.class_id = ?", (row["id"],))
    return _summary(conn, row, lessons, teacher_view=False)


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
    """Take a student out of a class, with their tailoring and progress in it."""
    _teacher_class(conn, user, class_id)
    _enrolled(conn, class_id, user_id)
    lessons = "SELECT id FROM lessons WHERE class_id = ?"
    with db.transaction(conn):
        conn.execute(f"DELETE FROM tailoring WHERE user_id = ? AND lesson_id IN ({lessons})", (user_id, class_id))
        conn.execute(f"DELETE FROM progress WHERE user_id = ? AND lesson_id IN ({lessons})", (user_id, class_id))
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
        known = set(_section_ids(chapter, tier))
        kept = [s for s in current["sections"] if s in known]
        out["sections"] = db.dumps(kept) if kept else None
    if "problems" in given:
        out["problems"] = None if body.problems is None else db.dumps(_check_refs(chapter, body.problems))
    if "hidden_slides" in given:
        out["hidden_slides"] = db.dumps(list(dict.fromkeys(body.hidden_slides or [])))
    if "extra_slides" in given:
        out["extra_slides"] = db.dumps(_check_extra(body.extra_slides or []))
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
        "position": 1_000_000,
        "title": chapter["title"],
        "chapter_slug": chapter["slug"],
        "tier": tier,
        "duration_minutes": slides.tier_minutes(chapter, tier),
        "status": "draft",
        "created_at": stamp,
        "updated_at": stamp,
        **fields,
    }
    with db.transaction(conn):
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
        _teacher_lesson(conn, user, lesson_id)
        return _one_lesson(conn, lesson_id)
    return _student_lesson(conn, user, lesson_id)


@router.patch("/lessons/{lesson_id}")
def update_lesson(
    lesson_id: int,
    body: LessonPatch,
    user: User = Depends(require_teacher),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    row = _teacher_lesson(conn, user, lesson_id)
    given = body.model_fields_set
    current = {
        "tier": row["tier"],
        "sections": db.loads(row["sections"]),
    }

    slug = row["chapter_slug"]
    changes: dict[str, Any] = {}
    new_chapter = "chapter_slug" in given and body.chapter_slug and body.chapter_slug != slug
    if new_chapter:
        chapter = _require_chapter(body.chapter_slug or "")
        # Sections, problems, and hidden slides all name parts of the old
        # chapter, so they start again unless this edit sets them.
        changes.update({"chapter_slug": chapter["slug"], "sections": None, "problems": None, "hidden_slides": "[]"})
        current["sections"] = None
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
    if "class_id" in given and body.class_id is not None and body.class_id != row["class_id"]:
        target = _teacher_class(conn, user, body.class_id)["id"]

    with db.transaction(conn):
        if changes:
            changes["updated_at"] = db.now()
            assignments = ", ".join(f"{column} = ?" for column in changes)
            conn.execute(f"UPDATE lessons SET {assignments} WHERE id = ?", (*changes.values(), lesson_id))
        if new_chapter:
            conn.execute("UPDATE tailoring SET extra_problems = '[]' WHERE lesson_id = ?", (lesson_id,))
        if target != row["class_id"]:
            # Tailoring and progress belong to students of the old class.
            # Whoever is also in the new class keeps theirs.
            conn.execute("UPDATE lessons SET class_id = ? WHERE id = ?", (target, lesson_id))
            for table in ("tailoring", "progress"):
                conn.execute(
                    f"""
                    DELETE FROM {table} WHERE lesson_id = ?
                    AND user_id NOT IN (SELECT user_id FROM enrollments WHERE class_id = ?)
                    """,
                    (lesson_id, target),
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
    row = _teacher_lesson(conn, user, lesson_id)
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
    return _lessons(conn, "class_id = ?", (class_id,))


@router.post("/lessons/{lesson_id}/duplicate", status_code=201)
def duplicate_lesson(
    lesson_id: int,
    body: Duplicate | None = None,
    user: User = Depends(require_teacher),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """Copy a lesson, as a draft at the end of this class or another.

    The copy leaves tailoring and progress behind: both belong to the
    students of the lesson it was copied from.
    """
    row = _teacher_lesson(conn, user, lesson_id)
    target = row["class_id"]
    if body is not None and body.class_id is not None:
        target = _teacher_class(conn, user, body.class_id)["id"]
    copied = (
        "title", "chapter_slug", "tier", "scheduled_on", "duration_minutes", "objectives",
        "teacher_notes", "student_notes", "sections", "problems", "hidden_slides", "extra_slides",
    )
    stamp = db.now()
    columns: dict[str, Any] = {
        **{column: row[column] for column in copied},
        "class_id": target,
        "position": 1_000_000,
        "status": "draft",
        "created_at": stamp,
        "updated_at": stamp,
    }
    with db.transaction(conn):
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
    row = _teacher_lesson(conn, user, lesson_id)
    _enrolled(conn, row["class_id"], user_id)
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
    _teacher_lesson(conn, user, lesson_id)
    conn.execute("DELETE FROM tailoring WHERE lesson_id = ? AND user_id = ?", (lesson_id, user_id))
    return Response(status_code=204)


@router.get("/lessons/{lesson_id}/slides")
def lesson_slides(
    lesson_id: int, user: User = Depends(require_user), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    """The deck a lesson is taught from, at the tier the viewer reads it at."""
    if user.is_teacher:
        row = _teacher_lesson(conn, user, lesson_id)
        tier = row["tier"]
    else:
        tier = _student_lesson(conn, user, lesson_id)["tier"]
        row = conn.execute("SELECT * FROM lessons WHERE id = ?", (lesson_id,)).fetchone()
    chapter = _chapters().get(row["chapter_slug"])
    if chapter is None or tier not in chapter["tiers"]:
        raise _not_found("chapter")
    deck = slides.lesson_deck(
        chapter, tier, db.loads(row["hidden_slides"], []), db.loads(row["extra_slides"], [])
    )
    return {
        "slug": chapter["slug"],
        "title": chapter["title"],
        "tier": tier,
        "slides": deck,
        "lesson_id": row["id"],
        "lesson_title": row["title"],
    }


# Students ------------------------------------------------------------------


@router.get("/me/lessons")
def my_lessons(
    user: User = Depends(require_user), conn: sqlite3.Connection = Depends(db.get_db)
) -> list[dict[str, Any]]:
    return _student_lessons(conn, user.id)


@router.put("/lessons/{lesson_id}/progress")
def mark_progress(
    lesson_id: int,
    body: ProgressIn,
    user: User = Depends(require_user),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    _student_lesson(conn, user, lesson_id)
    if body.done:
        conn.execute(
            "INSERT OR IGNORE INTO progress (lesson_id, user_id, done_at) VALUES (?, ?, ?)",
            (lesson_id, user.id, db.now()),
        )
    else:
        conn.execute("DELETE FROM progress WHERE lesson_id = ? AND user_id = ?", (lesson_id, user.id))
    return _student_lesson(conn, user, lesson_id)
