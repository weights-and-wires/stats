"""How far each student has got with each lesson.

One student's progress through one lesson comes from four tables. `progress`
holds the lesson marked done, `item_progress` holds each section read and each
problem attempted, solved, or stuck on, and `lesson_activity` holds when they
opened the lesson and the furthest slide they reached. No percent is stored.
It's worked out on each read from the items the student sees at that moment,
so a teacher who narrows a lesson or changes a student's tier changes the
totals too, and a mark on an item the student no longer sees stops counting.

A lesson's roster is every student it reaches: its members, and the students
of its class when its audience is the whole class, less anyone the teacher
tailored the lesson away from. The roster ignores the lesson's status, so a
teacher sees who a draft will reach before publishing it.

This module holds no routes. The modules that serve lessons, sharing, and the
dashboards all shape progress, and they import it from here.
"""

from __future__ import annotations

import math
import sqlite3
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field
from typing import Any

from . import curriculum, db, slides

SECTION_STATUSES = ("done",)
PROBLEM_STATUSES = ("attempted", "solved", "stuck")


def round_half_up(value: float) -> int:
    """`value` rounded to the nearest integer, halves upward, as JavaScript rounds."""
    return int(math.floor(value + 0.5))


def section_ids(chapter: Mapping[str, Any], tier: str) -> list[str]:
    loaded = chapter["tiers"].get(tier)
    return [s["id"] for s in slides.sections(loaded["body"])] if loaded else []


def effective_tier(
    chapter: Mapping[str, Any] | None,
    lesson_tier: str,
    enrollment_tier: str | None,
    tailoring_tier: str | None,
) -> str:
    """The tier one student reads a lesson at.

    The lesson's own tailoring wins, then the student's default for the
    class, then the lesson's tier. A choice the chapter doesn't have falls
    back to the lesson's tier.
    """
    choice = tailoring_tier or enrollment_tier or lesson_tier
    if chapter is not None and choice not in chapter["tiers"]:
        return lesson_tier
    return choice


def student_view(
    chapter: Mapping[str, Any] | None,
    lesson: Mapping[str, Any],
    enrollment_tier: str | None,
    tailoring_tier: str | None,
    extra_problems: str | None,
) -> tuple[str, list[str] | None, list[str] | None]:
    """The tier, sections, and problems one student gets for a lesson.

    Null sections or problems mean the whole tier, as on the lesson itself.
    """
    tier = effective_tier(chapter, lesson["tier"], enrollment_tier, tailoring_tier)

    # Section ids are per tier. At another tier, keep the ones it shares, and
    # fall back to the whole tier when it shares none.
    sections = db.loads(lesson["sections"])
    if sections is not None and chapter is not None and tier != lesson["tier"]:
        known = set(section_ids(chapter, tier))
        sections = [s for s in sections if s in known] or None

    # Extra problems turn "every problem the tier has" into a list.
    problems = db.loads(lesson["problems"])
    extra = db.loads(extra_problems, [])
    if extra:
        base = problems if problems is not None else (slides.problem_refs(chapter, tier) if chapter else [])
        problems = list(dict.fromkeys([*base, *extra]))
    return tier, sections, problems


def item_lists(
    chapter: Mapping[str, Any] | None, tier: str, sections: list[str] | None, problems: list[str] | None
) -> tuple[list[str], list[str]]:
    """The concrete section ids and problem refs a student sees."""
    if sections is None:
        sections = section_ids(chapter, tier) if chapter else []
    if problems is None:
        problems = slides.problem_refs(chapter, tier) if chapter else []
    return list(sections), list(problems)


def problem_title(chapter: Mapping[str, Any] | None, ref: str) -> str:
    """A problem's own title, or its kind and number when it has none."""
    tier, _, rest = ref.partition(":")
    kind, _, index = rest.partition(":")
    fallback = f"{kind.capitalize() or 'Problem'} {int(index) + 1 if index.isdigit() else index}".strip()
    if chapter is None or not index.isdigit():
        return fallback
    loaded = chapter["tiers"].get(tier)
    found = loaded["problems"].get(kind, []) if loaded else []
    if int(index) >= len(found):
        return fallback
    return str(found[int(index)].get("title") or fallback)


def item_titles(
    chapter: Mapping[str, Any] | None, tier: str, sections: Iterable[str], problems: Iterable[str]
) -> dict[str, list[dict[str, str]]]:
    """Titles for section ids and problem refs, so a teacher reads names rather than ids."""
    names: dict[str, str] = {}
    if chapter is not None:
        # The student's tier names a section first. Another tier's title
        # covers an id kept from a lesson at a different tier.
        for name in (tier, *chapter["tiers"]):
            loaded = chapter["tiers"].get(name)
            for s in slides.sections(loaded["body"]) if loaded else []:
                names.setdefault(s["id"], s["title"])
    return {
        "sections": [{"id": sid, "title": names.get(sid, sid)} for sid in sections],
        "problems": [{"ref": ref, "title": problem_title(chapter, ref)} for ref in problems],
    }


# A lesson's deck length, per chapter object, tier, and slide edits. Deriving
# a deck parses the chapter, and a dashboard asks for many.
_deck_sizes: dict[tuple[int, str, str, str], tuple[Mapping[str, Any], int]] = {}


def slides_total(chapter: Mapping[str, Any] | None, tier: str, hidden: str | None, extra: str | None) -> int:
    if chapter is None or tier not in chapter["tiers"]:
        return 0
    key = (id(chapter), tier, hidden or "[]", extra or "[]")
    cached = _deck_sizes.get(key)
    # The cache holds the chapter itself, so its id can't be reused while cached.
    if cached is not None and cached[0] is chapter:
        return cached[1]
    if len(_deck_sizes) > 4096:
        _deck_sizes.clear()
    count = len(
        slides.lesson_deck(chapter, tier, db.loads(hidden, []), db.loads(extra, []))  # type: ignore[arg-type]
    )
    _deck_sizes[key] = (chapter, count)
    return count


def chapters() -> dict[str, dict[str, Any]]:
    return {chapter["slug"]: chapter for chapter in curriculum.load_chapters()}


# Records -------------------------------------------------------------------


@dataclass
class Records:
    """Everything stored about some students' progress through some lessons."""

    marks: dict[tuple[int, int], dict[tuple[str, str], tuple[str, str]]] = field(default_factory=dict)
    activity: dict[tuple[int, int], sqlite3.Row] = field(default_factory=dict)
    completed: dict[tuple[int, int], str] = field(default_factory=dict)


def load(conn: sqlite3.Connection, lesson_ids: Iterable[int], user_ids: Iterable[int] | None = None) -> Records:
    ids = list(dict.fromkeys(lesson_ids))
    records = Records()
    if not ids:
        return records
    where = f"lesson_id IN ({','.join('?' * len(ids))})"
    params: list[Any] = list(ids)
    if user_ids is not None:
        users = list(dict.fromkeys(user_ids))
        if not users:
            return records
        where += f" AND user_id IN ({','.join('?' * len(users))})"
        params += users
    for row in conn.execute(
        f"SELECT lesson_id, user_id, kind, item, status, updated_at FROM item_progress WHERE {where}", params
    ):
        records.marks.setdefault((row["lesson_id"], row["user_id"]), {})[(row["kind"], row["item"])] = (
            row["status"],
            row["updated_at"],
        )
    for row in conn.execute(f"SELECT * FROM lesson_activity WHERE {where}", params):
        records.activity[(row["lesson_id"], row["user_id"])] = row
    for row in conn.execute(f"SELECT lesson_id, user_id, done_at FROM progress WHERE {where}", params):
        records.completed[(row["lesson_id"], row["user_id"])] = row["done_at"]
    return records


def compute(
    records: Records,
    lesson: Mapping[str, Any],
    user_id: int,
    chapter: Mapping[str, Any] | None,
    tier: str,
    sections: list[str] | None,
    problems: list[str] | None,
) -> dict[str, Any]:
    """A `LessonProgress` for one student, counting only the items they see."""
    key = (lesson["id"], user_id)
    section_list, problem_list = item_lists(chapter, tier, sections, problems)
    marks = records.marks.get(key, {})
    activity = records.activity.get(key)
    completed_at = records.completed.get(key)

    sections_done = [s for s in section_list if marks.get(("section", s), ("",))[0] == "done"]
    problem_marks = {
        ref: marks[("problem", ref)][0] for ref in problem_list if ("problem", ref) in marks
    }
    counted = len(sections_done) + sum(1 for s in problem_marks.values() if s in ("solved", "attempted"))
    total = len(section_list) + len(problem_list)
    if completed_at:
        percent = 100
    elif total == 0:
        percent = 0
    else:
        percent = round_half_up(100 * counted / total)

    first_opened = activity["first_opened_at"] if activity else None
    last_opened = activity["last_opened_at"] if activity else None
    visible_marks = [
        marks[(kind, item)][1]
        for kind, items in (("section", sections_done), ("problem", problem_marks))
        for item in items
    ]
    if completed_at:
        state = "completed"
    elif first_opened or visible_marks:
        state = "in_progress"
    else:
        state = "not_started"
    moments = [m for m in (first_opened, last_opened, completed_at, *visible_marks) if m]
    total_slides = slides_total(chapter, tier, lesson["hidden_slides"], lesson["extra_slides"])
    return {
        "percent": percent,
        "state": state,
        "needs_help": "stuck" in problem_marks.values(),
        "sections_total": len(section_list),
        "problems_total": len(problem_list),
        "sections_done": sections_done,
        "problems": problem_marks,
        "slides_seen": min(activity["slides_seen"] if activity else 0, total_slides),
        "slides_total": total_slides,
        "first_opened_at": first_opened,
        "last_opened_at": last_opened,
        "completed_at": completed_at,
        "last_activity_at": max(moments) if moments else None,
    }


def summarize(progresses: Iterable[Mapping[str, Any]]) -> dict[str, Any]:
    """A `ProgressSummary` over some students' progress through one lesson."""
    items = list(progresses)
    return {
        "students": len(items),
        "not_started": sum(1 for p in items if p["state"] == "not_started"),
        "in_progress": sum(1 for p in items if p["state"] == "in_progress"),
        "completed": sum(1 for p in items if p["state"] == "completed"),
        "needs_help": sum(1 for p in items if p["needs_help"]),
        "average_percent": average(p["percent"] for p in items),
    }


def average(values: Iterable[int]) -> int:
    got = list(values)
    return round_half_up(sum(got) / len(got)) if got else 0


# Rosters -------------------------------------------------------------------


def student_ref(row: Mapping[str, Any]) -> dict[str, Any]:
    """A `StudentRef` from a row with `id` or `user_id`, `name`, and `username`."""
    uid = row["user_id"] if "user_id" in row.keys() else row["id"]  # type: ignore[attr-defined]
    return {"id": uid, "name": row["name"] or row["username"] or "", "username": row["username"] or ""}


@dataclass(frozen=True)
class Seat:
    """One student's place in one lesson's roster."""

    lesson: sqlite3.Row
    student: dict[str, Any]
    tier: str
    sections: list[str]
    problems: list[str]
    progress: dict[str, Any]

    @property
    def live(self) -> bool:
        """Whether the student sees the lesson, which a draft never is."""
        return self.lesson["status"] != "draft"


_ROSTER = """
    WITH seats (lesson_id, user_id) AS (
        SELECT l.id, e.user_id FROM lessons l JOIN enrollments e ON e.class_id = l.class_id
        WHERE l.audience = 'class' AND l.id IN ({marks})
        UNION
        SELECT lesson_id, user_id FROM lesson_members WHERE lesson_id IN ({marks})
    )
    SELECT s.lesson_id, u.id AS user_id, u.name, u.username,
           e.tier AS enrollment_tier, t.tier AS t_tier, t.extra_problems AS t_extra
    FROM seats s
    JOIN lessons l ON l.id = s.lesson_id
    JOIN users u ON u.id = s.user_id AND u.role = 'student'
    LEFT JOIN enrollments e ON e.class_id = l.class_id AND e.user_id = u.id
    LEFT JOIN tailoring t ON t.lesson_id = l.id AND t.user_id = u.id
    WHERE COALESCE(t.skip, 0) = 0 {where}
    ORDER BY COALESCE(NULLIF(u.name, ''), u.username) COLLATE NOCASE, u.id
"""


def roster(
    conn: sqlite3.Connection, lessons: Iterable[sqlite3.Row], user_id: int | None = None
) -> dict[int, list[Seat]]:
    """Each lesson's roster, with every student's tier, items, and progress.

    Pass `user_id` to keep only that student's seats.
    """
    by_id = {row["id"]: row for row in lessons}
    out: dict[int, list[Seat]] = {lesson_id: [] for lesson_id in by_id}
    if not by_id:
        return out
    ids = list(by_id)
    marks = ",".join("?" * len(ids))
    where, extra = ("AND u.id = ?", (user_id,)) if user_id is not None else ("", ())
    rows = conn.execute(_ROSTER.format(marks=marks, where=where), (*ids, *ids, *extra)).fetchall()
    records = load(conn, ids, None if user_id is None else [user_id])
    found = chapters()
    for row in rows:
        lesson = by_id[row["lesson_id"]]
        chapter = found.get(lesson["chapter_slug"])
        tier, sections, problems = student_view(
            chapter, lesson, row["enrollment_tier"], row["t_tier"], row["t_extra"]
        )
        section_list, problem_list = item_lists(chapter, tier, sections, problems)
        out[lesson["id"]].append(
            Seat(
                lesson=lesson,
                student=student_ref(row),
                tier=tier,
                sections=section_list,
                problems=problem_list,
                progress=compute(records, lesson, row["user_id"], chapter, tier, section_list, problem_list),
            )
        )
    return out
