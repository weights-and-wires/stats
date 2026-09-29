"""The dashboards, and a teacher's view of each of their students.

The teacher's dashboard answers "who needs me?" first. A student needs
attention when they're stuck on a problem, when they've gone quiet, or when a
lesson that's due hasn't been started. A student has gone quiet when they
have at least one lesson to finish and nothing done for seven days, or
nothing done at all more than two days after they joined.

The activity feed is built from what's stored, not from a log: when each
student joined, last opened a lesson, last marked each item, and finished
each lesson. A later mark on the same item replaces the earlier one, so the
feed shows each item's latest state.

The student's dashboard picks the lesson to continue with: the unfinished one
they opened most recently, or failing that the next one due.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime, timezone
from typing import Any

from fastapi import APIRouter, Depends, HTTPException

from . import access, classes, db, progress, sharing
from .auth import User, require_teacher, require_user

router = APIRouter(prefix="/api")

INACTIVE_DAYS = 7
GRACE_DAYS = 2
FEED_LENGTH = 30
ATTENTION_LENGTH = 50

_ACTIVITY = """
    SELECT x.*, u.name, u.username, l.title AS lesson_title, l.chapter_slug, l.tier AS lesson_tier,
           c.name AS class_name
    FROM (
        SELECT 'joined' AS kind, e.joined_at AS at, e.user_id, NULL AS lesson_id, c.id AS class_id,
               NULL AS item, NULL AS item_kind
        FROM enrollments e JOIN classes c ON c.id = e.class_id
        WHERE :admin OR c.teacher_id = :teacher
        UNION ALL
        SELECT 'joined', m.added_at, m.user_id, m.lesson_id, l.class_id, NULL, NULL
        FROM lesson_members m JOIN lessons l ON l.id = m.lesson_id
        WHERE m.added_by = 'link' AND (:admin OR l.teacher_id = :teacher)
        UNION ALL
        SELECT 'opened', a.last_opened_at, a.user_id, a.lesson_id, l.class_id, NULL, NULL
        FROM lesson_activity a JOIN lessons l ON l.id = a.lesson_id
        WHERE a.last_opened_at IS NOT NULL AND (:admin OR l.teacher_id = :teacher)
        UNION ALL
        SELECT CASE i.kind WHEN 'section' THEN 'section' ELSE i.status END,
               i.updated_at, i.user_id, i.lesson_id, l.class_id, i.item, i.kind
        FROM item_progress i JOIN lessons l ON l.id = i.lesson_id
        WHERE :admin OR l.teacher_id = :teacher
        UNION ALL
        SELECT 'completed', p.done_at, p.user_id, p.lesson_id, l.class_id, NULL, NULL
        FROM progress p JOIN lessons l ON l.id = p.lesson_id
        WHERE :admin OR l.teacher_id = :teacher
    ) x
    JOIN users u ON u.id = x.user_id AND u.role = 'student'
    LEFT JOIN lessons l ON l.id = x.lesson_id
    LEFT JOIN classes c ON c.id = x.class_id
    WHERE :student IS NULL OR x.user_id = :student
    ORDER BY x.at DESC, x.user_id, x.lesson_id
    LIMIT :limit
"""


def activity(
    conn: sqlite3.Connection, teacher: User, student_id: int | None = None, limit: int = FEED_LENGTH
) -> list[dict[str, Any]]:
    """The newest `ActivityItem`s across a teacher's classes and lessons."""
    rows = conn.execute(
        _ACTIVITY,
        {"admin": int(teacher.is_admin), "teacher": teacher.id, "student": student_id, "limit": limit},
    ).fetchall()
    chapters = progress.chapters()
    out = []
    for row in rows:
        detail = None
        if row["item"] is not None:
            chapter = chapters.get(row["chapter_slug"])
            if row["item_kind"] == "section":
                detail = progress.item_titles(chapter, row["lesson_tier"], [row["item"]], [])["sections"][0]["title"]
            else:
                detail = progress.problem_title(chapter, row["item"])
        out.append(
            {
                "at": row["at"],
                "kind": row["kind"],
                "student": progress.student_ref(row),
                "lesson": {"id": row["lesson_id"], "title": row["lesson_title"]} if row["lesson_id"] else None,
                "class": {"id": row["class_id"], "name": row["class_name"]} if row["class_id"] else None,
                "detail": detail,
            }
        )
    return out


class Scope:
    """Everything a teacher's pages draw on: their lessons, rosters, and students."""

    def __init__(self, conn: sqlite3.Connection, teacher: User) -> None:
        self.conn = conn
        self.teacher = teacher
        self.lessons = sharing.owned_lessons(conn, teacher)
        self.seats = progress.roster(conn, self.lessons)
        self.students = access.linked_students(conn, teacher)
        self.live_by_student: dict[int, list[progress.Seat]] = {}
        for seats in self.seats.values():
            for seat in seats:
                if seat.live:
                    self.live_by_student.setdefault(seat.student["id"], []).append(seat)
        params = {"admin": int(teacher.is_admin), "teacher": teacher.id}
        self.classes_of: dict[int, list[dict[str, Any]]] = {}
        self.joined: dict[int, str] = {}
        for row in conn.execute(
            """
            SELECT e.user_id, e.joined_at, c.id, c.name FROM enrollments e
            JOIN classes c ON c.id = e.class_id WHERE :admin OR c.teacher_id = :teacher
            ORDER BY c.name COLLATE NOCASE, c.id
            """,
            params,
        ):
            self.classes_of.setdefault(row["user_id"], []).append({"id": row["id"], "name": row["name"]})
            self._joined(row["user_id"], row["joined_at"])
        for row in conn.execute(
            """
            SELECT m.user_id, m.added_at FROM lesson_members m JOIN lessons l ON l.id = m.lesson_id
            WHERE :admin OR l.teacher_id = :teacher
            """,
            params,
        ):
            self._joined(row["user_id"], row["added_at"])

    def _joined(self, user_id: int, at: str) -> None:
        if user_id not in self.joined or at < self.joined[user_id]:
            self.joined[user_id] = at

    def summary(self, student: sqlite3.Row) -> dict[str, Any]:
        """A `StudentSummary`, counting the live lessons of this teacher's the student sees."""
        seats = self.live_by_student.get(student["id"], [])
        moments = [s.progress["last_activity_at"] for s in seats if s.progress["last_activity_at"]]
        return {
            **progress.student_ref(student),
            "email": student["email"] or "",
            "local_account": str(student["sub"]).startswith("local:"),
            "classes": self.classes_of.get(student["id"], []),
            "lessons_assigned": len(seats),
            "lessons_completed": sum(1 for s in seats if s.progress["state"] == "completed"),
            "lessons_in_progress": sum(1 for s in seats if s.progress["state"] == "in_progress"),
            "average_percent": progress.average(s.progress["percent"] for s in seats),
            "needs_help": sum(1 for s in seats if s.progress["needs_help"]),
            "last_activity_at": max(moments) if moments else None,
            "joined_at": self.joined.get(student["id"], student["created_at"]),
        }


def _lesson_ref(seat: progress.Seat) -> dict[str, Any]:
    return {"id": seat.lesson["id"], "title": seat.lesson["title"]}


def _stuck_since(conn: sqlite3.Connection, lesson_ids: list[int]) -> dict[tuple[int, int, str], str]:
    if not lesson_ids:
        return {}
    rows = conn.execute(
        f"""
        SELECT lesson_id, user_id, item, updated_at FROM item_progress
        WHERE status = 'stuck' AND kind = 'problem' AND lesson_id IN ({','.join('?' * len(lesson_ids))})
        """,
        lesson_ids,
    ).fetchall()
    return {(r["lesson_id"], r["user_id"], r["item"]): r["updated_at"] for r in rows}


def needs_attention(scope: Scope) -> list[dict[str, Any]]:
    """Who needs the teacher: stuck first, newest first, then gone quiet, then not started."""
    chapters = progress.chapters()
    stuck: list[dict[str, Any]] = []
    stuck_times = _stuck_since(scope.conn, [row["id"] for row in scope.lessons])
    for seats in scope.live_by_student.values():
        for seat in seats:
            if not seat.progress["needs_help"]:
                continue
            refs = [ref for ref, status in seat.progress["problems"].items() if status == "stuck"]
            chapter = chapters.get(seat.lesson["chapter_slug"])
            times = [stuck_times.get((seat.lesson["id"], seat.student["id"], ref)) for ref in refs]
            stuck.append(
                {
                    "kind": "stuck",
                    "student": seat.student,
                    "lesson": _lesson_ref(seat),
                    "detail": "Stuck on " + ", ".join(progress.problem_title(chapter, ref) for ref in refs),
                    "since": max((t for t in times if t), default=None),
                }
            )
    stuck.sort(key=lambda item: item["since"] or "", reverse=True)

    quiet: list[dict[str, Any]] = []
    quiet_ids: set[int] = set()
    cutoff, grace = db.later(days=-INACTIVE_DAYS), db.later(days=-GRACE_DAYS)
    for student in scope.students:
        seats = scope.live_by_student.get(student["id"], [])
        if not any(s.progress["state"] != "completed" for s in seats):
            continue
        summary = scope.summary(student)
        last, joined = summary["last_activity_at"], summary["joined_at"]
        if last is not None and last < cutoff:
            days = _days_since(last)
            quiet.append(
                {
                    "kind": "inactive",
                    "student": progress.student_ref(student),
                    "lesson": None,
                    "detail": f"No activity for {days} days",
                    "since": last,
                }
            )
        elif last is None and joined < grace:
            quiet.append(
                {
                    "kind": "inactive",
                    "student": progress.student_ref(student),
                    "lesson": None,
                    "detail": "No activity since joining",
                    "since": joined,
                }
            )
        else:
            continue
        quiet_ids.add(student["id"])
    quiet.sort(key=lambda item: item["since"] or "")

    late: list[dict[str, Any]] = []
    today = classes._today()
    for student_id, seats in scope.live_by_student.items():
        if student_id in quiet_ids:
            continue
        for seat in seats:
            due = seat.lesson["scheduled_on"]
            if seat.progress["state"] == "not_started" and due and due <= today:
                late.append(
                    {
                        "kind": "not_started",
                        "student": seat.student,
                        "lesson": _lesson_ref(seat),
                        "detail": f"Not started, and it was due on {due}",
                        "since": due,
                    }
                )
    late.sort(key=lambda item: item["since"] or "")
    return (stuck + quiet + late)[:ATTENTION_LENGTH]


def _days_since(stamp: str) -> int:
    then = datetime.strptime(stamp, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    return (datetime.now(timezone.utc) - then).days


def _upcoming_key(row: sqlite3.Row) -> tuple[Any, ...]:
    return (row["scheduled_on"] is None, row["scheduled_on"] or "", row["position"], row["id"])


def teacher_dashboard(conn: sqlite3.Connection, user: User) -> dict[str, Any]:
    scope = Scope(conn, user)
    live = [seat for seats in scope.live_by_student.values() for seat in seats]
    owned = conn.execute(
        "SELECT * FROM classes WHERE ? OR teacher_id = ? ORDER BY name COLLATE NOCASE, id",
        (int(user.is_admin), user.id),
    ).fetchall()
    upcoming = sorted((row for row in scope.lessons if row["status"] == "planned"), key=_upcoming_key)
    return {
        "role": "teacher",
        "counts": {
            "students": len(scope.students),
            "classes": len(owned),
            "lessons_live": sum(1 for row in scope.lessons if row["status"] != "draft"),
            "lessons_draft": sum(1 for row in scope.lessons if row["status"] == "draft"),
            "needs_help": len({seat.student["id"] for seat in live if seat.progress["needs_help"]}),
            "average_percent": progress.average(seat.progress["percent"] for seat in live),
        },
        "needs_attention": needs_attention(scope),
        "upcoming": sharing.list_items(conn, upcoming),
        "activity": activity(conn, user),
        "classes": [classes.class_summary(conn, row) for row in owned],
    }


def _continue_with(lessons: list[dict[str, Any]]) -> dict[str, Any] | None:
    unfinished = [lesson for lesson in lessons if lesson["progress"]["state"] != "completed"]
    opened = [lesson for lesson in unfinished if lesson["progress"]["last_opened_at"]]
    if opened:
        return max(opened, key=lambda lesson: lesson["progress"]["last_opened_at"])
    if unfinished:
        return min(
            unfinished,
            key=lambda lesson: (lesson["scheduled_on"] is None, lesson["scheduled_on"] or "", lesson["position"]),
        )
    return None


def student_dashboard(conn: sqlite3.Connection, user: User) -> dict[str, Any]:
    lessons = classes.student_lessons(conn, user.id)
    enrolled = conn.execute(
        """
        SELECT c.id, c.name, COALESCE(NULLIF(u.name, ''), u.username, '') AS teacher_name
        FROM enrollments e JOIN classes c ON c.id = e.class_id LEFT JOIN users u ON u.id = c.teacher_id
        WHERE e.user_id = ? ORDER BY c.name COLLATE NOCASE, c.id
        """,
        (user.id,),
    ).fetchall()
    states = [lesson["progress"]["state"] for lesson in lessons]
    return {
        "role": "student",
        "continue": _continue_with(lessons),
        "lessons": lessons,
        "classes": [dict(row) for row in enrolled],
        "stats": {
            "assigned": len(lessons),
            "completed": states.count("completed"),
            "in_progress": states.count("in_progress"),
            "average_percent": progress.average(lesson["progress"]["percent"] for lesson in lessons),
        },
    }


@router.get("/dashboard")
def dashboard(
    user: User = Depends(require_user), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    if user.is_teacher:
        return teacher_dashboard(conn, user)
    return student_dashboard(conn, user)


@router.get("/students")
def students(
    user: User = Depends(require_teacher), conn: sqlite3.Connection = Depends(db.get_db)
) -> list[dict[str, Any]]:
    """Every student in the teacher's classes or lessons, by name."""
    scope = Scope(conn, user)
    return [scope.summary(student) for student in scope.students]


@router.get("/students/{user_id}")
def student(
    user_id: int, user: User = Depends(require_teacher), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    """One student: each of the teacher's lessons they see, with progress, and their activity."""
    row = access.linked_student(conn, user, user_id)
    if row is None:
        raise HTTPException(status_code=404, detail="No such student")
    scope = Scope(conn, user)
    chapters = progress.chapters()
    seats = sorted(
        scope.live_by_student.get(user_id, []),
        key=lambda seat: (seat.lesson["scheduled_on"] is None, seat.lesson["scheduled_on"] or "", seat.lesson["id"]),
    )
    lessons = []
    for seat in seats:
        lesson = seat.lesson
        chapter = chapters.get(lesson["chapter_slug"])
        lessons.append(
            {
                "lesson": {
                    "id": lesson["id"],
                    "title": lesson["title"],
                    "chapter_title": chapter["title"] if chapter else lesson["chapter_slug"],
                    "status": lesson["status"],
                    "scheduled_on": lesson["scheduled_on"],
                    "class_id": lesson["class_id"],
                    "class_name": lesson["class_name"],
                },
                "tier": seat.tier,
                "progress": seat.progress,
                "items": progress.item_titles(chapter, seat.tier, seat.sections, seat.problems),
            }
        )
    return {**scope.summary(row), "lessons": lessons, "activity": activity(conn, user, user_id)}
