"""Time spent reading and solving, and what a teacher sees of a student's work.

While a signed-in student has a chapter open, the page counts *active* time:
the tab is visible and the student scrolled, typed, pointed, or touched in
the last minute. Each active second goes to the problem being worked on, the
card whose answer box has the focus or else the one across the middle of the
screen, or, when there is none, to reading the chapter at its tier. A part of
the page counts as seen once it has been on screen for five active seconds:
the opening, each `##` section of the tier and of Going deeper, by the ids
`curriculum.sections` gives them. The page sends what it counted every 15
seconds, and when the tab hides or closes, to `POST /api/study/{slug}`.

The server doesn't take the page's word for the time. A beat adds no more
than the time since the student's last counted beat, and never more than
`BEAT_MAX` seconds, so two tabs, a replayed request, or a doctored page can't
count more time than has passed. A beat that claims more has every item in it
scaled down to fit. Time is kept per day, on the student's own calendar when
the page names a day within one of the server's, with the first and last
moment of each.

Nothing is counted for a teacher: the route takes nothing from one, and a
teacher viewing the site as a student can't write at all.

The teacher's view, `student_work` and `chapter_work`, joins this time with
the answer ladder's record in `solutions`.
"""

from __future__ import annotations

import re
import sqlite3
from collections.abc import Iterable, Mapping
from datetime import date, datetime, timedelta
from typing import Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import Field

from . import access, classes, curriculum, db, progress, solutions
from .auth import User, require_teacher, require_user

router = APIRouter()

# The most one beat can add, in seconds. The page sends one every 15.
BEAT_MAX = 30.0
# The opening's id among a tier's sections. Every tier shows the chapter's opening.
OPENING = "opening"
TIMELINE_LENGTH = 60


def _clock() -> datetime:
    return solutions.clock()


def _day(asked: str | None, now: datetime) -> str:
    """The day a beat counts towards: the page's own, when it is within a day of the server's."""
    today = now.date()
    if asked and re.fullmatch(r"\d{4}-\d{2}-\d{2}", asked):
        try:
            found = date.fromisoformat(asked)
        except ValueError:
            found = None
        if found is not None and abs((found - today).days) <= 1:
            return asked
    return today.isoformat()


def seen_ids(chapter: Mapping[str, Any], tier: str) -> tuple[list[str], list[str]]:
    """What can be seen at a tier: the opening and the core sections, then the deep sections."""
    core = ([OPENING] if chapter.get("opening") else []) + [s["id"] for s in curriculum.core_sections(dict(chapter), tier)]
    return core, [s["id"] for s in curriculum.deep_sections(dict(chapter), tier)]


# The heartbeat -------------------------------------------------------------


class BeatIn(classes.Body):
    tier: str = Field(max_length=20)
    # The student's own date, YYYY-MM-DD.
    day: str | None = Field(default=None, max_length=10)
    # Active seconds reading the chapter at `tier`.
    reading: float = Field(default=0, ge=0, le=3600)
    # Active seconds on each problem, by ref.
    problems: dict[str, float] = Field(default_factory=dict, max_length=100)
    # Ids newly seen at `tier`.
    seen: list[str] = Field(default_factory=list, max_length=300)


@router.post("/api/study/{slug}")
def beat(
    slug: str, body: BeatIn, user: User = Depends(require_user), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    """Count a student's active time and the parts they've seen. Returns the seconds counted."""
    chapter = curriculum.get_chapter(slug)
    if chapter is None:
        raise HTTPException(status_code=404, detail="No such chapter")
    if body.tier not in chapter["tiers"]:
        raise HTTPException(status_code=422, detail="The chapter has no such level")
    items: list[tuple[str, str, float]] = [(body.tier, "", body.reading)] if body.reading > 0 else []
    for ref, seconds in body.problems.items():
        found = solutions.locate(slug, ref)
        if found is None or not 0 <= seconds <= 3600:
            raise HTTPException(status_code=422, detail=f"No problem {ref} to count time on")
        if seconds > 0:
            items.append((found[1], found[2], seconds))
    if user.is_teacher:
        return {"counted": 0.0, "seen": 0}

    now = _clock()
    at = solutions.stamp(now)
    day = _day(body.day, now)
    claimed = sum(seconds for _, _, seconds in items)
    core, deep = seen_ids(chapter, body.tier)
    valid = set(core) | set(deep)
    counted = 0.0
    added = 0
    with db.transaction(conn):
        if claimed > 0:
            last = conn.execute("SELECT beat_at FROM study_beats WHERE user_id = ?", (user.id,)).fetchone()
            room = BEAT_MAX
            if last is not None:
                room = min(BEAT_MAX, max(0.0, (now - solutions.parse_stamp(last["beat_at"])).total_seconds()))
            scale = min(1.0, room / claimed)
            for tier, item, seconds in items:
                share = seconds * scale
                if share <= 0:
                    continue
                counted += share
                conn.execute(
                    """
                    INSERT INTO study_time (user_id, chapter_slug, tier, item, day, seconds, first_at, last_at)
                    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
                    ON CONFLICT (user_id, chapter_slug, tier, item, day) DO UPDATE SET
                        seconds = seconds + excluded.seconds, last_at = excluded.last_at
                    """,
                    (user.id, slug, tier, item, day, share, solutions.stamp(now - timedelta(seconds=share)), at),
                )
            conn.execute(
                """
                INSERT INTO study_beats (user_id, beat_at) VALUES (?, ?)
                ON CONFLICT (user_id) DO UPDATE SET beat_at = excluded.beat_at
                """,
                (user.id, at),
            )
        for section in dict.fromkeys(body.seen):
            if section in valid:
                added += conn.execute(
                    """
                    INSERT OR IGNORE INTO sections_seen (user_id, chapter_slug, tier, section, seen_at)
                    VALUES (?, ?, ?, ?, ?)
                    """,
                    (user.id, slug, body.tier, section, at),
                ).rowcount
    return {"counted": round(counted, 3), "seen": added}


# The teacher's view --------------------------------------------------------


def problem_label(ref: str) -> str:
    """A problem's kind and number, such as "Practice 3"."""
    _, kind, index = (ref.split(":") + ["", ""])[:3]
    return f"{kind.capitalize()} {int(index) + 1}" if index.isdigit() else ref


def _later(*moments: str | None) -> str | None:
    found = [moment for moment in moments if moment]
    return max(found) if found else None


class _Work:
    """One student's rows across the book, loaded once."""

    def __init__(self, conn: sqlite3.Connection, user_id: int, slug: str | None = None) -> None:
        where, params = ("user_id = ?", [user_id]) if slug is None else ("user_id = ? AND chapter_slug = ?", [user_id, slug])
        self.time = conn.execute(f"SELECT * FROM study_time WHERE {where}", params).fetchall()
        self.seen = conn.execute(f"SELECT * FROM sections_seen WHERE {where}", params).fetchall()
        self.records: dict[str, dict[str, dict[str, Any]]] = {}
        self.answers: dict[tuple[str, str], list[sqlite3.Row]] = {}
        for (chapter, ref), touched in solutions.touched_problems(conn, user_id, slug).items():
            found = solutions.locate(chapter, ref)
            if found is None:
                continue
            self.records.setdefault(chapter, {})[ref] = solutions.record(ref, found[3], touched)
            self.answers[(chapter, ref)] = touched.answers

    def slugs(self) -> set[str]:
        return {row["chapter_slug"] for row in [*self.time, *self.seen]} | set(self.records)


def _last_moment(record: Mapping[str, Any]) -> str | None:
    return _later(record["tried_at"], record["solved_at"], *record["revealed"].values())


def _chapter_row(chapter: Mapping[str, Any], work: _Work) -> dict[str, Any]:
    slug = chapter["slug"]
    time = [row for row in work.time if row["chapter_slug"] == slug]
    seen = [row for row in work.seen if row["chapter_slug"] == slug]
    records = work.records.get(slug, {})
    tiers = {row["tier"] for row in [*time, *seen]} | {ref.split(":")[0] for ref in records}
    tiers = [tier for tier in curriculum.TIERS if tier in tiers and tier in chapter["tiers"]]
    core_seen = core_total = deep_seen = deep_total = 0
    for tier in tiers:
        core, deep = seen_ids(chapter, tier)
        got = {row["section"] for row in seen if row["tier"] == tier}
        core_seen += len(got & set(core))
        deep_seen += len(got & set(deep))
        core_total += len(core)
        deep_total += len(deep)
    tally = solutions.tally(records.values())
    return {
        "slug": slug,
        "title": chapter["title"],
        "tiers": tiers,
        "sections_seen": core_seen,
        "sections_total": core_total,
        "deep_seen": deep_seen,
        "deep_total": deep_total,
        "percent": round(100 * core_seen / core_total) if core_total else 0,
        "reading_seconds": round(sum(row["seconds"] for row in time if row["item"] == "")),
        "question_seconds": round(sum(row["seconds"] for row in time if row["item"] != "")),
        "attempted": sum(1 for record in records.values() if record["tries"] > 0),
        **{key: tally[key] for key in ("touched", "solved", "first_try", "hints", "answers", "solutions", "credit")},
        "last_active": _later(
            *(row["last_at"] for row in time), *(row["seen_at"] for row in seen), *map(_last_moment, records.values())
        ),
    }


def _timeline(work: _Work, chapters: Mapping[str, Mapping[str, Any]]) -> list[dict[str, Any]]:
    """What the student did, newest first: time on each chapter each day, and each problem's milestones."""
    events: list[dict[str, Any]] = []
    sessions: dict[tuple[str, str, str], dict[str, Any]] = {}
    for row in work.time:
        kind = "read" if row["item"] == "" else "worked"
        entry = sessions.setdefault(
            (row["chapter_slug"], row["day"], kind), {"kind": kind, "seconds": 0.0, "at": row["last_at"], "problems": 0}
        )
        entry["seconds"] += row["seconds"]
        entry["at"] = max(entry["at"], row["last_at"])
        entry["problems"] += kind == "worked"
    for (slug, day, _), entry in sessions.items():
        events.append({**entry, "chapter_slug": slug, "day": day, "seconds": round(entry["seconds"])})

    for slug, records in work.records.items():
        for ref, record in records.items():
            base = {"chapter_slug": slug, "ref": ref, "label": problem_label(ref), "tier": ref.split(":")[0]}
            title = solutions.locate(slug, ref)
            base["title"] = (title[3].get("title") if title else None) or base["label"]
            if record["tried_at"] and record["solved_try"] != 1:
                events.append({**base, "kind": "started", "at": record["tried_at"]})
            if record["solved_at"]:
                events.append(
                    {**base, "kind": "solved", "at": record["solved_at"], "try": record["solved_try"], "outcome": record["outcome"]}
                )
            for part, at in record["revealed"].items():
                after = bool(record["solved_at"]) and at > record["solved_at"]
                events.append({**base, "kind": "revealed", "part": part, "at": at, "after_solving": after})
            if record["self_mark"] == "wrong":
                wrong = [row for row in work.answers.get((slug, ref), []) if row["self_mark"] == "wrong"]
                if wrong:
                    events.append({**base, "kind": "marked_wrong", "at": wrong[-1]["created_at"]})
    for event in events:
        chapter = chapters.get(event["chapter_slug"])
        event["chapter_title"] = chapter["title"] if chapter else event["chapter_slug"]
    events.sort(key=lambda event: event["at"], reverse=True)
    return events[:TIMELINE_LENGTH]


def _days(work: _Work) -> set[str]:
    days = {row["day"] for row in work.time}
    for slug, records in work.records.items():
        for ref, record in records.items():
            days |= {row["created_at"][:10] for row in work.answers.get((slug, ref), [])}
            days |= {at[:10] for at in record["revealed"].values()}
    return days


def student_work(conn: sqlite3.Connection, user_id: int) -> dict[str, Any]:
    """A `StudentWork`: totals across the book, a row per chapter touched in book order, and a timeline."""
    work = _Work(conn, user_id)
    book = curriculum.load_chapters()
    chapters = {chapter["slug"]: chapter for chapter in book}
    slugs = work.slugs()
    rows = [_chapter_row(chapter, work) for chapter in book if chapter["slug"] in slugs]
    every = [record for records in work.records.values() for record in records.values()]
    tally = solutions.tally(every)
    return {
        "totals": {
            "reading_seconds": sum(row["reading_seconds"] for row in rows),
            "question_seconds": sum(row["question_seconds"] for row in rows),
            "attempted": sum(row["attempted"] for row in rows),
            **{key: tally[key] for key in ("touched", "solved", "first_try", "hints", "answers", "solutions", "credit")},
            "active_days": len(_days(work)),
            "last_active": _later(*(row["last_active"] for row in rows)),
        },
        "chapters": rows,
        "timeline": _timeline(work, chapters),
    }


WEEK_DAYS = 7


def week(conn: sqlite3.Connection, students: list[sqlite3.Row]) -> list[dict[str, Any]]:
    """Each student's last seven days, for the teacher's dashboard: active time, answers, solves, and solutions opened as help.

    Every student comes back, the quiet ones with zeros, most active first.
    """
    if not students:
        return []
    now = _clock()
    since_day = (now.date() - timedelta(days=WEEK_DAYS - 1)).isoformat()
    since = solutions.stamp(now - timedelta(days=WEEK_DAYS))
    ids = [student["id"] for student in students]
    marks = ",".join("?" * len(ids))

    def counts(sql: str, *params: Any) -> dict[int, sqlite3.Row]:
        return {row["user_id"]: row for row in conn.execute(sql.format(ids=marks), [*ids, *params])}

    time = counts(
        """
        SELECT user_id, SUM(CASE WHEN item = '' THEN seconds ELSE 0 END) AS reading,
               SUM(CASE WHEN item != '' THEN seconds ELSE 0 END) AS problems, MAX(last_at) AS last_at
        FROM study_time WHERE user_id IN ({ids}) AND day >= ? GROUP BY user_id
        """,
        since_day,
    )
    answers = counts(
        "SELECT user_id, COUNT(*) AS n, MAX(created_at) AS last_at FROM problem_answers"
        " WHERE user_id IN ({ids}) AND created_at >= ? GROUP BY user_id",
        since,
    )
    solved = counts(
        "SELECT user_id, COUNT(*) AS n FROM problem_attempts WHERE user_id IN ({ids}) AND solved_at >= ? GROUP BY user_id",
        since,
    )
    # A solution opened before its problem was solved, or on one still unsolved.
    viewed = counts(
        """
        SELECT r.user_id, COUNT(*) AS n FROM problem_reveals r
        LEFT JOIN problem_attempts a USING (user_id, chapter_slug, tier, problem)
        WHERE r.user_id IN ({ids}) AND r.part = 'solution' AND r.revealed_at >= ?
              AND (a.solved_at IS NULL OR r.revealed_at <= a.solved_at)
        GROUP BY r.user_id
        """,
        since,
    )
    out = []
    for student in students:
        sid = student["id"]
        spent = time.get(sid)
        out.append(
            {
                "student": progress.student_ref(student),
                "reading_seconds": round(spent["reading"]) if spent else 0,
                "question_seconds": round(spent["problems"]) if spent else 0,
                "answers": answers[sid]["n"] if sid in answers else 0,
                "solved": solved[sid]["n"] if sid in solved else 0,
                "solutions": viewed[sid]["n"] if sid in viewed else 0,
                "last_active": _later(spent["last_at"] if spent else None, answers[sid]["last_at"] if sid in answers else None),
            }
        )
    out.sort(key=lambda row: (-(row["reading_seconds"] + row["question_seconds"]), -row["answers"]))
    return out


def _answers(rows: Iterable[sqlite3.Row]) -> list[dict[str, Any]]:
    return [
        {
            "n": row["n"],
            "answer": db.loads(row["answer"]),
            "correct": None if row["correct"] is None else bool(row["correct"]),
            "self_mark": row["self_mark"],
            "at": row["created_at"],
        }
        for row in rows
    ]


def chapter_work(conn: sqlite3.Connection, user_id: int, chapter: Mapping[str, Any]) -> dict[str, Any]:
    """A `ChapterWork`: one chapter in full, each tier's sections with when each was seen, and every problem touched."""
    slug = chapter["slug"]
    work = _Work(conn, user_id, slug)
    row = _chapter_row(chapter, work)
    seen = {(r["tier"], r["section"]): r["seen_at"] for r in work.seen}
    tiers = []
    for tier in row["tiers"]:
        titles = {s["id"]: s["title"] for s in curriculum.all_sections(dict(chapter), tier)}
        core, deep = seen_ids(chapter, tier)
        tiers.append(
            {
                "tier": tier,
                "reading_seconds": round(sum(r["seconds"] for r in work.time if r["tier"] == tier and r["item"] == "")),
                "sections": [
                    {
                        "id": section,
                        "title": "Opening" if section == OPENING else titles.get(section, section),
                        "deep": section in deep,
                        "seen_at": seen.get((tier, section)),
                    }
                    for section in [*core, *deep]
                ],
            }
        )
    days: dict[str, dict[str, float]] = {}
    for r in work.time:
        entry = days.setdefault(r["day"], {"reading_seconds": 0.0, "question_seconds": 0.0})
        entry["question_seconds" if r["item"] else "reading_seconds"] += r["seconds"]

    timed: dict[str, dict[str, Any]] = {}
    for r in work.time:
        if not r["item"]:
            continue
        entry = timed.setdefault(f"{r['tier']}:{r['item']}", {"seconds": 0.0, "opened_at": r["first_at"], "last_at": r["last_at"]})
        entry["seconds"] += r["seconds"]
        entry["opened_at"] = min(entry["opened_at"], r["first_at"])
        entry["last_at"] = max(entry["last_at"], r["last_at"])
    records = work.records.get(slug, {})
    problems = []
    for ref in sorted(set(timed) | set(records), key=_ref_order):
        found = solutions.locate(slug, ref)
        if found is None:
            continue
        problem = found[3]
        record = records.get(ref)
        time = timed.get(ref, {})
        problems.append(
            {
                "ref": ref,
                "tier": ref.split(":")[0],
                "label": problem_label(ref),
                "title": problem.get("title") or problem_label(ref),
                "type": problem.get("type"),
                "paper": not solutions.checkable(problem),
                "seconds": round(time.get("seconds", 0.0)),
                "opened_at": time.get("opened_at"),
                "last_at": _later(time.get("last_at"), _last_moment(record) if record else None),
                "record": record,
                "answers": _answers(work.answers.get((slug, ref), [])),
            }
        )
    return {
        **row,
        "levels": tiers,
        "days": [
            {"day": day, "reading_seconds": round(v["reading_seconds"]), "question_seconds": round(v["question_seconds"])}
            for day, v in sorted(days.items(), reverse=True)
        ],
        "problems": problems,
    }


def _ref_order(ref: str) -> tuple[int, int, int]:
    tier, kind, index = (ref.split(":") + ["", ""])[:3]
    tiers = list(curriculum.TIERS)
    kinds = list(curriculum.PROBLEM_KINDS)
    return (
        tiers.index(tier) if tier in tiers else len(tiers),
        kinds.index(kind) if kind in kinds else len(kinds),
        int(index) if index.isdigit() else 0,
    )


@router.get("/api/students/{user_id}/work/{slug}")
def student_chapter(
    user_id: int, slug: str, user: User = Depends(require_teacher), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    """One student's work on one chapter, for their teacher."""
    if access.linked_student(conn, user, user_id) is None:
        raise HTTPException(status_code=404, detail="No such student")
    chapter = curriculum.get_chapter(slug)
    if chapter is None:
        raise HTTPException(status_code=404, detail="No such chapter")
    return chapter_work(conn, user_id, chapter)
