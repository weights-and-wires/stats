"""The teaching state: users, sessions, classes, lessons, and progress.

SQLite is enough. One teacher's classes are a few hundred rows, the site runs
as one process, and a single file is one thing to back up. There is no ORM:
the queries are few and plain, and the schema is short enough to read here.

Each request opens its own connection and closes it at the end. The
connection runs in autocommit mode, and a write that touches more than one row
goes through `transaction`, so it commits before the handler returns rather
than whenever FastAPI gets round to closing the dependency.

The schema is versioned with `PRAGMA user_version`. `MIGRATIONS` is a list of
steps applied in order, and each step is a list of statements. To change the
schema, append a step. Never edit one that has shipped.
"""

from __future__ import annotations

import json
import secrets
import sqlite3
import threading
from collections.abc import Iterator
from contextlib import contextmanager
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

from fastapi import Depends

from .config import Settings, get_settings

MIGRATIONS: list[list[str]] = [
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


def migrate(conn: sqlite3.Connection) -> None:
    """Apply every step the database has not seen, each in its own transaction."""
    conn.execute("PRAGMA journal_mode = WAL")
    conn.execute("BEGIN IMMEDIATE")
    try:
        version = conn.execute("PRAGMA user_version").fetchone()[0]
        for number, step in enumerate(MIGRATIONS[version:], start=version + 1):
            for statement in step:
                conn.execute(statement)
            conn.execute(f"PRAGMA user_version = {number:d}")
        conn.execute("COMMIT")
    except BaseException:
        conn.execute("ROLLBACK")
        raise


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


# Join codes leave out 0, O, 1, I, and L, which read alike on a whiteboard.
JOIN_ALPHABET = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"
JOIN_LENGTH = 6


def new_join_code(conn: sqlite3.Connection) -> str:
    """A join code no class holds yet."""
    while True:
        code = "".join(secrets.choice(JOIN_ALPHABET) for _ in range(JOIN_LENGTH))
        if conn.execute("SELECT 1 FROM classes WHERE join_code = ?", (code,)).fetchone() is None:
            return code
