"""Migrating a version 1 database keeps every row that points at a lesson."""

from __future__ import annotations

import sqlite3
from pathlib import Path

import pytest
from fastapi.testclient import TestClient

from backend.app import db
from backend.app.config import get_settings
from backend.app.main import app

STAMP = "2026-01-05T09:00:00Z"


def build_v1(path: Path) -> None:
    """A version 1 database with two teachers' classes, lessons, and student data."""
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path, isolation_level=None)
    conn.execute("PRAGMA foreign_keys = ON")
    for statement in db.MIGRATIONS[0]:
        conn.execute(statement)  # type: ignore[arg-type]
    conn.execute("PRAGMA user_version = 1")
    users = [
        (1, "dev:tara", "tara", "teacher"),
        (2, "dev:sam", "sam", "student"),
        (3, "dev:kim", "kim", "student"),
        (4, "dev:tom", "tom", "teacher"),
    ]
    conn.executemany(
        """
        INSERT INTO users (id, sub, username, name, email, role, created_at, last_login_at)
        VALUES (?, ?, ?, ?, '', ?, ?, ?)
        """,
        [(uid, sub, name, name, role, STAMP, STAMP) for uid, sub, name, role in users],
    )
    conn.executemany(
        """
        INSERT INTO classes (id, teacher_id, name, join_code, created_at, updated_at)
        VALUES (?, ?, ?, ?, ?, ?)
        """,
        [(10, 1, "Stats 101", "ABCDEF", STAMP, STAMP), (11, 4, "Tom's class", "GHJKMN", STAMP, STAMP)],
    )
    conn.executemany(
        "INSERT INTO enrollments (class_id, user_id, tier, note, joined_at) VALUES (?, ?, ?, ?, ?)",
        [(10, 2, "school", "Go gently", STAMP), (10, 3, None, "", STAMP), (11, 3, None, "", STAMP)],
    )
    conn.executemany(
        """
        INSERT INTO lessons (id, class_id, position, title, chapter_slug, tier, status, sections,
                             hidden_slides, extra_slides, created_at, updated_at)
        VALUES (?, ?, ?, ?, '03-correlation', 'undergrad', ?, ?, ?, ?, ?, ?)
        """,
        [
            (100, 10, 0, "Correlation", "planned", '["s-what-you-already-know"]', '["builds-on"]',
             '[{"id":"custom-1","title":"Mine","body":"$x$","notes":"","after":"title"}]', STAMP, STAMP),
            (101, 10, 1, "Draft one", "draft", None, "[]", "[]", STAMP, STAMP),
            (102, 11, 0, "Tom's lesson", "taught", None, "[]", "[]", STAMP, STAMP),
        ],
    )
    conn.executemany(
        "INSERT INTO tailoring (lesson_id, user_id, tier, note, skip, extra_problems) VALUES (?, ?, ?, ?, ?, ?)",
        [(100, 2, "postgrad", "Try this", 0, '["undergrad:homework:0"]'), (100, 3, None, "", 1, "[]")],
    )
    conn.executemany(
        "INSERT INTO progress (lesson_id, user_id, done_at) VALUES (?, ?, ?)",
        [(100, 2, STAMP), (102, 3, STAMP)],
    )
    conn.close()


def dump(conn: sqlite3.Connection, table: str) -> list[tuple]:
    return [tuple(row) for row in conn.execute(f"SELECT * FROM {table} ORDER BY 1, 2")]


def test_step_two_keeps_tailoring_progress_and_enrollments(environment: Path) -> None:
    settings = get_settings()
    build_v1(settings.db_path)
    before = sqlite3.connect(settings.db_path)
    kept = {table: dump(before, table) for table in ("users", "classes", "enrollments", "tailoring", "progress")}
    before.close()

    db.ensure_schema(settings)

    with db.connect(settings) as conn:
        assert conn.execute("PRAGMA user_version").fetchone()[0] == len(db.MIGRATIONS)
        assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1
        assert conn.execute("PRAGMA foreign_key_check").fetchall() == []
        for table in ("classes", "enrollments", "tailoring", "progress"):
            assert dump(conn, table) == kept[table], table
        # Users gain columns, and nothing else changes. Every user already
        # there is approved, so nobody in use is locked out.
        users = dump(conn, "users")
        assert [row[:10] for row in users] == kept["users"]
        assert {row[11] for row in users} == {"approved"}

        lessons = conn.execute("SELECT * FROM lessons ORDER BY id").fetchall()
        assert [(l["id"], l["class_id"], l["teacher_id"], l["audience"]) for l in lessons] == [
            (100, 10, 1, "class"), (101, 10, 1, "class"), (102, 11, 4, "class"),
        ]
        assert lessons[0]["extra_slides"].startswith('[{"id":"custom-1"')
        assert lessons[0]["sections"] == '["s-what-you-already-know"]'
        codes = [l["share_code"] for l in lessons]
        assert len(set(codes) | {"ABCDEF", "GHJKMN"}) == 5
        assert all(len(code) == 6 and set(code) <= set(db.JOIN_ALPHABET) for code in codes)

        # The rebuilt table takes standalone lessons and keeps its indexes.
        indexes = {row["name"] for row in conn.execute("PRAGMA index_list(lessons)")}
        assert {"lessons_class", "lessons_teacher"} <= indexes
        conn.execute(
            """
            INSERT INTO lessons (teacher_id, class_id, share_code, audience, position, title, chapter_slug,
                                 tier, created_at, updated_at)
            VALUES (1, NULL, 'PQRSTU', 'selected', 0, 'Solo', '03-correlation', 'undergrad', ?, ?)
            """,
            (STAMP, STAMP),
        )
        # Foreign keys still cascade after the rebuild.
        conn.execute("DELETE FROM lessons WHERE id = 100")
        assert conn.execute("SELECT COUNT(*) FROM tailoring").fetchone()[0] == 0

    # Migrating again changes nothing.
    db.reset_ready()
    db.ensure_schema(settings)


def test_migrated_data_reaches_students_and_teachers(environment: Path) -> None:
    build_v1(get_settings().db_path)
    sam = TestClient(app, headers={"X-Requested-With": "stats"})
    assert sam.post("/api/auth/dev-login", json={"username": "sam", "role": "student"}).json()["user"]["id"] == 2
    lessons = sam.get("/api/me/lessons").json()
    assert [l["id"] for l in lessons] == [100]
    mine = lessons[0]
    assert mine["tier"] == "postgrad" and mine["note"] == "Try this" and mine["done"] is True
    assert mine["problems"][-1] == "undergrad:homework:0"
    assert mine["progress"]["state"] == "completed" and mine["class_name"] == "Stats 101"

    kim = TestClient(app, headers={"X-Requested-With": "stats"})
    kim.post("/api/auth/dev-login", json={"username": "kim", "role": "student"})
    assert [l["id"] for l in kim.get("/api/me/lessons").json()] == [102]

    tara = TestClient(app, headers={"X-Requested-With": "stats"})
    tara.post("/api/auth/dev-login", json={"username": "tara", "role": "teacher"})
    assert [l["id"] for l in tara.get("/api/lessons").json()] == [101, 100]
    assert tara.get("/api/lessons/102").status_code == 404
    detail = tara.get("/api/classes/10").json()
    assert [s["username"] for s in detail["students"]] == ["kim", "sam"]
    assert detail["lessons"][0]["done"] == 1 and len(detail["lessons"][0]["tailoring"]) == 2
    # Moving a lesson still works with its share code in place.
    assert tara.post("/api/lessons/100/duplicate", json={}).status_code == 201


def test_a_step_that_breaks_foreign_keys_rolls_back(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> None:
    path = tmp_path / "broken.db"
    conn = sqlite3.connect(path, isolation_level=None)
    steps = [
        ["CREATE TABLE parent (id INTEGER PRIMARY KEY)",
         "CREATE TABLE child (parent_id INTEGER REFERENCES parent (id))"],
        db.Step(foreign_keys=False, statements=("INSERT INTO child VALUES (42)",)),
    ]
    monkeypatch.setattr(db, "MIGRATIONS", steps)
    with pytest.raises(sqlite3.IntegrityError):
        db.migrate(conn)
    assert conn.execute("PRAGMA user_version").fetchone()[0] == 1
    assert conn.execute("SELECT COUNT(*) FROM child").fetchone()[0] == 0
    assert conn.execute("PRAGMA foreign_keys").fetchone()[0] == 1
    conn.close()


def test_a_break_that_was_already_there_doesnt_stop_step_two(environment: Path) -> None:
    settings = get_settings()
    build_v1(settings.db_path)
    # Deleting a class by hand, with foreign keys off, leaves its lesson, the
    # lesson's progress, and the class's enrollments pointing at nothing.
    conn = sqlite3.connect(settings.db_path, isolation_level=None)
    conn.execute("DELETE FROM classes WHERE id = 11")
    conn.close()

    db.ensure_schema(settings)

    with db.connect(settings) as conn:
        assert conn.execute("PRAGMA user_version").fetchone()[0] == len(db.MIGRATIONS)
        assert [row["id"] for row in conn.execute("SELECT id FROM lessons ORDER BY id")] == [100, 101]
        assert conn.execute("SELECT COUNT(*) FROM progress WHERE lesson_id = 102").fetchone()[0] == 0
        # The orphaned enrollment was there before and is still there: the
        # migration leaves alone what it doesn't need to touch.
        assert {row[0] for row in conn.execute("PRAGMA foreign_key_check")} == {"enrollments"}


def test_step_three_adds_the_pool_and_drops_derived_slide_ids(environment: Path) -> None:
    settings = get_settings()
    build_v1(settings.db_path)
    conn = sqlite3.connect(settings.db_path, isolation_level=None)
    conn.row_factory = sqlite3.Row
    # Bring the database to version 2, as a deployed site has it.
    steps = db.MIGRATIONS
    try:
        db.MIGRATIONS = steps[:2]
        db.migrate(conn)
    finally:
        db.MIGRATIONS = steps
    assert conn.execute("PRAGMA user_version").fetchone()[0] == 2
    extra = (
        '[{"id":"custom-1","title":"A","body":"","notes":"","after":"s-covariance"},'
        '{"id":"custom-2","title":"B","body":"","notes":"","after":"custom-1"},'
        '{"id":"custom-3","title":"C","body":"","notes":"","after":"lecture:title"}]'
    )
    conn.execute(
        "UPDATE lessons SET hidden_slides = ?, extra_slides = ?, problems = ? WHERE id = 100",
        ('["builds-on","s-covariance-2","lecture:bounds"]', extra, '["undergrad:classwork:0"]'),
    )
    conn.execute(
        "INSERT INTO lesson_activity (lesson_id, user_id, first_opened_at, last_opened_at, slides_seen) VALUES (100, 2, ?, ?, 7)",
        (STAMP, STAMP),
    )
    conn.close()

    db.ensure_schema(settings)

    with db.connect(settings) as conn:
        assert conn.execute("PRAGMA user_version").fetchone()[0] == len(db.MIGRATIONS)
        row = conn.execute("SELECT * FROM lessons WHERE id = 100").fetchone()
        assert db.loads(row["hidden_slides"]) == ["lecture:bounds"]
        assert [s["after"] for s in db.loads(row["extra_slides"])] == [None, "custom-1", "lecture:title"]
        # A lesson from before the pool gets none, whether or not its teacher
        # chose its problems, so no student's percent changes.
        assert (row["practice"], row["practice_visible"], row["practice_more"]) == ("[]", None, 1)
        assert conn.execute("SELECT practice FROM lessons WHERE id = 101").fetchone()[0] == "[]"
        assert conn.execute("SELECT slides_seen FROM lesson_activity").fetchone()[0] == 0
        # The other lessons, and everything hanging off them, are untouched.
        assert conn.execute("SELECT COUNT(*) FROM tailoring").fetchone()[0] == 2
        assert conn.execute("SELECT hidden_slides FROM lessons WHERE id = 101").fetchone()[0] == "[]"
