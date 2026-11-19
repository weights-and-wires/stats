"""The teaching state: users, sessions, classes, lessons, and progress.

SQLite is enough. One teacher's classes are a few hundred rows, the site runs
as one process, and a single file is one thing to back up. There is no ORM:
the queries are few and plain, and the schema is short enough to read here.

Each request opens its own connection and closes it at the end. The
connection runs in autocommit mode, and a write that touches more than one row
goes through `transaction`, so it commits before the handler returns rather
than whenever FastAPI gets round to closing the dependency.

The schema is versioned with `PRAGMA user_version`. `MIGRATIONS` is a list of
steps applied in order, each in its own transaction. A step is a list of SQL
statements, or a `Step` when it also needs Python, such as to generate codes,
or needs foreign keys off, such as to rebuild a table. To change the schema,
append a step. Never edit one that has shipped.

Rebuilding a table means creating a copy, moving the rows, and dropping the
original. With foreign keys on, that drop cascades and deletes every row that
points at the table, so a rebuild runs with them off and checks them before
it commits. SQLite ignores `PRAGMA foreign_keys` inside a transaction, which is
why the runner sets it before `BEGIN`.
"""

from __future__ import annotations

import json
import secrets
import sqlite3
import threading
from collections.abc import Callable, Iterator
from contextlib import contextmanager
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from fastapi import Depends

from .config import Settings, get_settings

Statement = str | Callable[[sqlite3.Connection], None]


@dataclass(frozen=True)
class Step:
    """A migration step that runs Python, or runs with foreign keys off.

    `statements` run in order, and a callable runs with the connection. When
    `foreign_keys` is false, enforcement is off for the step, and the step
    fails unless `PRAGMA foreign_key_check` finds nothing before it commits.
    """

    statements: tuple[Statement, ...]
    foreign_keys: bool = True


# Join codes leave out 0, O, 1, I, and L, which read alike on a whiteboard.
JOIN_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
JOIN_LENGTH = 6


def _backfill_share_codes(conn: sqlite3.Connection) -> None:
    """Give every lesson a share code that no class or other lesson holds.

    Part of step 2, so it must not change once shipped. It reads only the
    columns step 2 creates.
    """
    taken = {row[0] for row in conn.execute("SELECT join_code FROM classes")}
    for (lesson_id,) in conn.execute("SELECT id FROM lessons_v2 ORDER BY id").fetchall():
        while True:
            code = "".join(secrets.choice(JOIN_ALPHABET) for _ in range(JOIN_LENGTH))
            if code not in taken:
                break
        taken.add(code)
        conn.execute("UPDATE lessons_v2 SET share_code = ? WHERE id = ?", (code, lesson_id))


def _drop_derived_slide_ids(conn: sqlite3.Connection) -> None:
    """Forget slide ids from the derived decks, which lectures replaced.

    Part of step 3, so it must not change once shipped. A hidden slide keeps
    its id only if it names a lecture section, and a custom slide anchored
    to a derived slide moves to the end of the deck.
    """
    rows = conn.execute("SELECT id, hidden_slides, extra_slides FROM lessons").fetchall()
    for lesson_id, hidden, extra in rows:
        hidden_ids = loads(hidden, [])
        kept = [h for h in hidden_ids if isinstance(h, str) and h.startswith("lecture:")] if isinstance(hidden_ids, list) else []
        slides = loads(extra, [])
        if not isinstance(slides, list):
            slides = []
        for slide in slides:
            if isinstance(slide, dict):
                after = slide.get("after")
                if not (isinstance(after, str) and after.startswith(("lecture:", "custom-"))):
                    slide["after"] = None
        conn.execute(
            "UPDATE lessons SET hidden_slides = ?, extra_slides = ? WHERE id = ?",
            (dumps(kept), dumps(slides), lesson_id),
        )


MIGRATIONS: list[list[str] | Step] = [
    [
        """
        CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            sub TEXT UNIQUE NOT NULL,
            username TEXT,
            name TEXT,
            email TEXT,
            role TEXT NOT NULL CHECK (role IN ('teacher', 'student')),
            is_admin INTEGER NOT NULL DEFAULT 0,
            groups TEXT NOT NULL DEFAULT '[]',
            created_at TEXT NOT NULL,
            last_login_at TEXT NOT NULL
        )
        """,
        """
        CREATE TABLE sessions (
            token_hash TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
            created_at TEXT NOT NULL,
            expires_at TEXT NOT NULL
        )
        """,
        "CREATE INDEX sessions_user ON sessions (user_id)",
        "CREATE INDEX sessions_expiry ON sessions (expires_at)",
        """
        CREATE TABLE auth_requests (
            state TEXT PRIMARY KEY,
            nonce TEXT NOT NULL,
            code_verifier TEXT NOT NULL,
            next_path TEXT NOT NULL,
            created_at TEXT NOT NULL
        )
        """,
        """
        CREATE TABLE classes (
            id INTEGER PRIMARY KEY,
            teacher_id INTEGER NOT NULL REFERENCES users (id),
            name TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '',
            default_tier TEXT,
            join_code TEXT UNIQUE NOT NULL,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """,
        "CREATE INDEX classes_teacher ON classes (teacher_id)",
        """
        CREATE TABLE enrollments (
            class_id INTEGER NOT NULL REFERENCES classes (id) ON DELETE CASCADE,
            user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
            tier TEXT,
            note TEXT NOT NULL DEFAULT '',
            joined_at TEXT NOT NULL,
            PRIMARY KEY (class_id, user_id)
        )
        """,
        "CREATE INDEX enrollments_user ON enrollments (user_id)",
        """
        CREATE TABLE lessons (
            id INTEGER PRIMARY KEY,
            class_id INTEGER NOT NULL REFERENCES classes (id) ON DELETE CASCADE,
            position INTEGER NOT NULL,
            title TEXT NOT NULL,
            chapter_slug TEXT NOT NULL,
            tier TEXT NOT NULL,
            scheduled_on TEXT,
            duration_minutes INTEGER,
            status TEXT NOT NULL DEFAULT 'draft'
                CHECK (status IN ('draft', 'planned', 'taught')),
            objectives TEXT NOT NULL DEFAULT '',
            teacher_notes TEXT NOT NULL DEFAULT '',
            student_notes TEXT NOT NULL DEFAULT '',
            sections TEXT,
            problems TEXT,
            hidden_slides TEXT NOT NULL DEFAULT '[]',
            extra_slides TEXT NOT NULL DEFAULT '[]',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """,
        "CREATE INDEX lessons_class ON lessons (class_id, position)",
        """
        CREATE TABLE tailoring (
            lesson_id INTEGER NOT NULL REFERENCES lessons (id) ON DELETE CASCADE,
            user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
            tier TEXT,
            note TEXT NOT NULL DEFAULT '',
            skip INTEGER NOT NULL DEFAULT 0,
            extra_problems TEXT NOT NULL DEFAULT '[]',
            PRIMARY KEY (lesson_id, user_id)
        )
        """,
        """
        CREATE TABLE progress (
            lesson_id INTEGER NOT NULL REFERENCES lessons (id) ON DELETE CASCADE,
            user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
            done_at TEXT NOT NULL,
            PRIMARY KEY (lesson_id, user_id)
        )
        """,
        "CREATE INDEX progress_user ON progress (user_id)",
    ],
    # Step 2: accounts on this site, standalone and shared lessons, and
    # progress item by item.
    Step(
        foreign_keys=False,
        statements=(
            "ALTER TABLE users ADD COLUMN password_hash TEXT",
            """
            CREATE UNIQUE INDEX users_local_username ON users (lower(username))
            WHERE sub LIKE 'local:%'
            """,
            # A lesson whose class is gone has no teacher to copy across, and
            # nobody could reach it anyway, so it goes along with what hangs
            # off it. Such rows exist only if a class was deleted by hand.
            "DELETE FROM tailoring WHERE lesson_id IN (SELECT id FROM lessons WHERE class_id NOT IN (SELECT id FROM classes))",
            "DELETE FROM progress WHERE lesson_id IN (SELECT id FROM lessons WHERE class_id NOT IN (SELECT id FROM classes))",
            "DELETE FROM lessons WHERE class_id NOT IN (SELECT id FROM classes)",
            """
            CREATE TABLE lessons_v2 (
                id INTEGER PRIMARY KEY,
                teacher_id INTEGER NOT NULL REFERENCES users (id),
                class_id INTEGER REFERENCES classes (id) ON DELETE CASCADE,
                share_code TEXT UNIQUE NOT NULL,
                audience TEXT NOT NULL DEFAULT 'class'
                    CHECK (audience IN ('class', 'selected')),
                position INTEGER NOT NULL,
                title TEXT NOT NULL,
                chapter_slug TEXT NOT NULL,
                tier TEXT NOT NULL,
                scheduled_on TEXT,
                duration_minutes INTEGER,
                status TEXT NOT NULL DEFAULT 'draft'
                    CHECK (status IN ('draft', 'planned', 'taught')),
                objectives TEXT NOT NULL DEFAULT '',
                teacher_notes TEXT NOT NULL DEFAULT '',
                student_notes TEXT NOT NULL DEFAULT '',
                sections TEXT,
                problems TEXT,
                hidden_slides TEXT NOT NULL DEFAULT '[]',
                extra_slides TEXT NOT NULL DEFAULT '[]',
                created_at TEXT NOT NULL,
                updated_at TEXT NOT NULL
            )
            """,
            # The placeholder share code is unique per row, and the Python
            # step that follows replaces it.
            """
            INSERT INTO lessons_v2 (
                id, teacher_id, class_id, share_code, audience, position, title,
                chapter_slug, tier, scheduled_on, duration_minutes, status, objectives,
                teacher_notes, student_notes, sections, problems, hidden_slides,
                extra_slides, created_at, updated_at
            )
            SELECT l.id, c.teacher_id, l.class_id, 'pending-' || l.id, 'class', l.position,
                   l.title, l.chapter_slug, l.tier, l.scheduled_on, l.duration_minutes,
                   l.status, l.objectives, l.teacher_notes, l.student_notes, l.sections,
                   l.problems, l.hidden_slides, l.extra_slides, l.created_at, l.updated_at
            FROM lessons l JOIN classes c ON c.id = l.class_id
            """,
            _backfill_share_codes,
            "DROP TABLE lessons",
            "ALTER TABLE lessons_v2 RENAME TO lessons",
            "CREATE INDEX lessons_class ON lessons (class_id, position)",
            "CREATE INDEX lessons_teacher ON lessons (teacher_id)",
            """
            CREATE TABLE lesson_members (
                lesson_id INTEGER NOT NULL REFERENCES lessons (id) ON DELETE CASCADE,
                user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
                added_at TEXT NOT NULL,
                added_by TEXT NOT NULL CHECK (added_by IN ('teacher', 'link')),
                PRIMARY KEY (lesson_id, user_id)
            )
            """,
            "CREATE INDEX lesson_members_user ON lesson_members (user_id)",
            """
            CREATE TABLE item_progress (
                lesson_id INTEGER NOT NULL REFERENCES lessons (id) ON DELETE CASCADE,
                user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
                kind TEXT NOT NULL CHECK (kind IN ('section', 'problem')),
                item TEXT NOT NULL,
                status TEXT NOT NULL CHECK (status IN ('done', 'attempted', 'solved', 'stuck')),
                updated_at TEXT NOT NULL,
                PRIMARY KEY (lesson_id, user_id, kind, item)
            )
            """,
            "CREATE INDEX item_progress_user ON item_progress (user_id)",
            """
            CREATE TABLE lesson_activity (
                lesson_id INTEGER NOT NULL REFERENCES lessons (id) ON DELETE CASCADE,
                user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
                first_opened_at TEXT,
                last_opened_at TEXT,
                slides_seen INTEGER NOT NULL DEFAULT 0,
                PRIMARY KEY (lesson_id, user_id)
            )
            """,
            "CREATE INDEX lesson_activity_user ON lesson_activity (user_id)",
        ),
    ),
    # Step 3: the practice pool, and lectures in place of derived slides.
    # `practice` is a JSON list of practice refs, or null for the whole pool.
    # Every lesson made before the pool existed gets an empty pool, so no
    # student's percent changes under them. A teacher adds the pool by hand.
    # `practice_visible` is how many a student sees first, or null for the
    # default. The furthest slide reached counted slides of the old decks,
    # so it starts again.
    Step(
        statements=(
            "ALTER TABLE lessons ADD COLUMN practice TEXT",
            "ALTER TABLE lessons ADD COLUMN practice_visible INTEGER",
            "ALTER TABLE lessons ADD COLUMN practice_more INTEGER NOT NULL DEFAULT 1",
            "UPDATE lessons SET practice = '[]'",
            _drop_derived_slide_ids,
            "UPDATE lesson_activity SET slides_seen = 0",
        ),
    ),
    # Step 4: the date a lesson's homework is due, separate from the date the
    # lesson is taught. Null means no due date, which every existing lesson
    # keeps.
    ["ALTER TABLE lessons ADD COLUMN due_on TEXT"],
    # Step 5: a password for any account, provider accounts included, and a teacher
    # viewing the site as a student. Every account that can sign in with a
    # password does so with its username, so those usernames are unique
    # whatever the case. `acting_as` is the student a teacher's session is
    # viewing as; it clears itself if that student's account goes.
    [
        "ALTER TABLE sessions ADD COLUMN acting_as INTEGER REFERENCES users (id) ON DELETE SET NULL",
        """
        CREATE UNIQUE INDEX users_password_username ON users (lower(username))
        WHERE password_hash IS NOT NULL OR sub LIKE 'local:%'
        """,
    ],
    # Step 6: each student's own record of each problem, for `solutions`:
    # when they first had a go, how many answers they checked, when they
    # solved it, and when they first opened its hint, answer, and solution.
    # Rows are keyed by chapter and ref rather than by lesson, because one
    # problem can sit in several lessons and in the open book, and a solution
    # seen in one of them is seen in all. The times carry milliseconds, so a
    # reveal and a check in the same second still come in order.
    [
        """
        CREATE TABLE problem_attempts (
            user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
            chapter_slug TEXT NOT NULL,
            tier TEXT NOT NULL,
            problem TEXT NOT NULL,
            tries INTEGER NOT NULL DEFAULT 0,
            tried_at TEXT,
            solved_at TEXT,
            last_answer TEXT,
            last_correct INTEGER,
            updated_at TEXT NOT NULL,
            PRIMARY KEY (user_id, chapter_slug, tier, problem)
        )
        """,
        """
        CREATE TABLE problem_reveals (
            user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
            chapter_slug TEXT NOT NULL,
            tier TEXT NOT NULL,
            problem TEXT NOT NULL,
            part TEXT NOT NULL CHECK (part IN ('hint', 'answer', 'solution')),
            revealed_at TEXT NOT NULL,
            PRIMARY KEY (user_id, chapter_slug, tier, problem, part)
        )
        """,
    ],
    # Step 7: approval, and chapters granted to one student. A new account is
    # pending until a teacher approves it, so the column defaults to pending,
    # and every account that already exists is approved, so nobody in use is
    # locked out. `reviewed_by` is the teacher who last approved or rejected
    # the account. A grant names a chapter by slug, so it outlives a reorder.
    [
        """
        ALTER TABLE users ADD COLUMN status TEXT NOT NULL DEFAULT 'pending'
            CHECK (status IN ('pending', 'approved', 'rejected'))
        """,
        "ALTER TABLE users ADD COLUMN reviewed_by INTEGER REFERENCES users (id) ON DELETE SET NULL",
        "ALTER TABLE users ADD COLUMN reviewed_at TEXT",
        "UPDATE users SET status = 'approved'",
        """
        CREATE TABLE chapter_grants (
            user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
            chapter_slug TEXT NOT NULL,
            granted_by INTEGER REFERENCES users (id) ON DELETE SET NULL,
            granted_at TEXT NOT NULL,
            PRIMARY KEY (user_id, chapter_slug)
        )
        """,
    ],
    # Step 8: a reader's own highlights, underlines, and notes. Each is anchored
    # by the passage's text and the text either side of it, so it survives a
    # re-render and small edits to the chapter. `pos` is where the passage
    # started in the tier's text, a hint for when it appears more than once.
    [
        """
        CREATE TABLE annotations (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
            chapter_slug TEXT NOT NULL,
            tier TEXT NOT NULL,
            quote TEXT NOT NULL,
            prefix TEXT NOT NULL DEFAULT '',
            suffix TEXT NOT NULL DEFAULT '',
            pos INTEGER NOT NULL DEFAULT 0,
            color TEXT NOT NULL
                CHECK (color IN ('yellow', 'green', 'blue', 'pink', 'orange')),
            style TEXT NOT NULL DEFAULT 'highlight'
                CHECK (style IN ('highlight', 'underline')),
            note TEXT NOT NULL DEFAULT '',
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        )
        """,
        "CREATE INDEX annotations_user_chapter ON annotations (user_id, chapter_slug, tier)",
    ],
    # Step 9: no more approval, and passwords the teacher can read back. Every
    # signed-in account reads the whole book, so every account is approved,
    # and the approval columns and `chapter_grants` stay only so an older
    # build still runs on this file; nothing reads them now. `password_sealed`
    # is the password encrypted with `STATS_PASSWORD_KEY` (see accounts.py),
    # beside the hash that signing in checks. It is NULL for a password set
    # before this step or while no key was configured.
    [
        "UPDATE users SET status = 'approved'",
        "ALTER TABLE users ADD COLUMN password_sealed TEXT",
    ],
    # Step 10: the answer ladder, and time spent reading and solving.
    # `problem_answers` keeps every answer a student checks or submits, in
    # order: `n` counts from 1, `correct` is null for a written answer, and
    # `self_mark` is the student's own word on a written one once they've
    # compared it with the answer. Only the last answer of each problem was
    # kept before, so each attempt row gives one answer, numbered with its
    # tries. `solved_try` is the answer that solved the problem.
    #
    # `study_time` is active time, summed per day: `item` is '' for reading
    # the chapter at a tier, or a problem's `kind:index` for time on it.
    # `sections_seen` is the first time each part of a tier was on screen
    # long enough to count, and `study_beats` the last time a student's time
    # was counted, which caps what the next count can add.
    [
        "ALTER TABLE problem_attempts ADD COLUMN self_mark TEXT CHECK (self_mark IN ('right', 'wrong'))",
        "ALTER TABLE problem_attempts ADD COLUMN marked_at TEXT",
        "ALTER TABLE problem_attempts ADD COLUMN solved_try INTEGER",
        "UPDATE problem_attempts SET solved_try = tries WHERE solved_at IS NOT NULL AND tries > 0",
        """
        CREATE TABLE problem_answers (
            id INTEGER PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
            chapter_slug TEXT NOT NULL,
            tier TEXT NOT NULL,
            problem TEXT NOT NULL,
            n INTEGER NOT NULL,
            answer TEXT NOT NULL,
            correct INTEGER,
            self_mark TEXT CHECK (self_mark IN ('right', 'wrong')),
            created_at TEXT NOT NULL
        )
        """,
        "CREATE INDEX problem_answers_problem ON problem_answers (user_id, chapter_slug, tier, problem, n)",
        """
        INSERT INTO problem_answers (user_id, chapter_slug, tier, problem, n, answer, correct, created_at)
        SELECT user_id, chapter_slug, tier, problem, MAX(tries, 1), last_answer, last_correct, updated_at
        FROM problem_attempts WHERE last_answer IS NOT NULL
        """,
        """
        CREATE TABLE study_time (
            user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
            chapter_slug TEXT NOT NULL,
            tier TEXT NOT NULL,
            item TEXT NOT NULL DEFAULT '',
            day TEXT NOT NULL,
            seconds REAL NOT NULL DEFAULT 0,
            first_at TEXT NOT NULL,
            last_at TEXT NOT NULL,
            PRIMARY KEY (user_id, chapter_slug, tier, item, day)
        )
        """,
        """
        CREATE TABLE sections_seen (
            user_id INTEGER NOT NULL REFERENCES users (id) ON DELETE CASCADE,
            chapter_slug TEXT NOT NULL,
            tier TEXT NOT NULL,
            section TEXT NOT NULL,
            seen_at TEXT NOT NULL,
            PRIMARY KEY (user_id, chapter_slug, tier, section)
        )
        """,
        """
        CREATE TABLE study_beats (
            user_id INTEGER PRIMARY KEY REFERENCES users (id) ON DELETE CASCADE,
            beat_at TEXT NOT NULL
        )
        """,
    ],
]

# Paths whose schema this process has already brought up to date.
_ready: set[Path] = set()
_ready_lock = threading.Lock()


def now() -> str:
    """The current UTC time, in a form that sorts as it compares."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def later(**delta: float) -> str:
    return (datetime.now(timezone.utc) + timedelta(**delta)).strftime("%Y-%m-%dT%H:%M:%SZ")


def _open(path: Path) -> sqlite3.Connection:
    # A sync dependency is entered and left on worker threads, not always the
    # same one, so the thread check has to go. One request still uses its
    # connection from one place at a time.
    conn = sqlite3.connect(path, isolation_level=None, check_same_thread=False, timeout=10)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA busy_timeout = 10000")
    return conn


def _broken_keys(conn: sqlite3.Connection) -> set[tuple[Any, ...]]:
    """Every foreign key that points at nothing, as (table, rowid, parent, key)."""
    return {tuple(row) for row in conn.execute("PRAGMA foreign_key_check").fetchall()}


def _run(conn: sqlite3.Connection, step: list[str] | Step) -> None:
    for statement in step.statements if isinstance(step, Step) else step:
        if callable(statement):
            statement(conn)
        else:
            conn.execute(statement)


def migrate(conn: sqlite3.Connection) -> None:
    """Apply every step the database has not seen, each in its own transaction."""
    conn.execute("PRAGMA journal_mode = WAL")
    while True:
        version = conn.execute("PRAGMA user_version").fetchone()[0]
        if version >= len(MIGRATIONS):
            return
        step = MIGRATIONS[version]
        keys_off = isinstance(step, Step) and not step.foreign_keys
        if keys_off:
            conn.execute("PRAGMA foreign_keys = OFF")
        try:
            conn.execute("BEGIN IMMEDIATE")
            try:
                # Another process may have migrated while this one waited.
                if conn.execute("PRAGMA user_version").fetchone()[0] == version:
                    # A break that was already there, say from a row deleted by
                    # hand with foreign keys off, isn't this step's to answer for.
                    # Only a break the step itself makes stops it.
                    already = _broken_keys(conn) if keys_off else set()
                    _run(conn, step)
                    if keys_off:
                        broken = _broken_keys(conn) - already
                        if broken:
                            raise sqlite3.IntegrityError(
                                f"Migration step {version + 1} breaks {len(broken)} foreign keys"
                            )
                    conn.execute(f"PRAGMA user_version = {version + 1:d}")
                conn.execute("COMMIT")
            except BaseException:
                conn.execute("ROLLBACK")
                raise
        finally:
            if keys_off:
                conn.execute("PRAGMA foreign_keys = ON")


def ensure_schema(settings: Settings) -> Path:
    """Create the data directory and the schema once per process and path."""
    path = settings.db_path
    if path in _ready:
        return path
    with _ready_lock:
        if path not in _ready:
            settings.data_dir.mkdir(parents=True, exist_ok=True)
            conn = _open(path)
            try:
                migrate(conn)
            finally:
                conn.close()
            _ready.add(path)
    return path


def reset_ready() -> None:
    """Forget which schemas are up to date. Tests call it between data dirs."""
    with _ready_lock:
        _ready.clear()


@contextmanager
def connect(settings: Settings) -> Iterator[sqlite3.Connection]:
    conn = _open(ensure_schema(settings))
    try:
        yield conn
    finally:
        conn.close()


def get_db(settings: Settings = Depends(get_settings)) -> Iterator[sqlite3.Connection]:
    """A FastAPI dependency: one connection for the length of a request."""
    with connect(settings) as conn:
        yield conn


@contextmanager
def transaction(conn: sqlite3.Connection) -> Iterator[sqlite3.Connection]:
    """Run a group of writes as one, taking the write lock up front."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield conn
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    conn.execute("COMMIT")


def dumps(value: Any) -> str:
    return json.dumps(value, ensure_ascii=False, separators=(",", ":"))


def loads(value: str | None, default: Any = None) -> Any:
    """A JSON column, or `default` when it is empty or not valid JSON."""
    if value is None or value == "":
        return default
    try:
        return json.loads(value)
    except ValueError:
        return default


def new_join_code(conn: sqlite3.Connection) -> str:
    """A code that no class and no lesson holds yet.

    Class join codes and lesson share codes share one namespace, so one code
    box can take either.
    """
    while True:
        code = "".join(secrets.choice(JOIN_ALPHABET) for _ in range(JOIN_LENGTH))
        taken = conn.execute(
            """
            SELECT 1 FROM classes WHERE join_code = ?
            UNION ALL SELECT 1 FROM lessons WHERE share_code = ?
            """,
            (code, code),
        ).fetchone()
        if taken is None:
            return code


def normalize_code(value: str) -> str:
    """A code as typed, with letter case, spaces, and dashes ignored."""
    return "".join(c for c in value.upper() if c.isascii() and c.isalnum())
