"""The HTTP surface: the contents, one chapter, search, lectures, and teaching.

The book is private. Every route that serves any of it needs an approved
account, and shows a student only the chapters `grants.may_read` allows them;
the PDF editions hold the whole book, so only a teacher gets them. Only
`/api/health`, sign-in, and the app's shell are public. Teaching adds
accounts, classes, lessons, sharing, progress, the dashboards, and each
reader's own annotations, which live in their own modules: `auth`,
`accounts`, `grants`, `annotations`, `classes`, `sharing`, `learning`,
`solutions`, `tracking`, `dashboard`, `teaching`, and `lectures`. Every write under
`/api` passes the forgery check in `auth.csrf_middleware` first.

The single-page app is served from `frontend/dist` with a catch-all, so a
client-side route survives a reload. The catch-all never answers under
`/api`, so a mistyped API path is a JSON 404 rather than the app's HTML.
"""

from __future__ import annotations

import json
import logging
import sqlite3
from collections.abc import AsyncIterator
from contextlib import asynccontextmanager
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import FileResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles

from . import (
    accounts,
    annotations,
    auth,
    classes,
    curriculum,
    dashboard,
    db,
    grants,
    learning,
    lectures,
    sharing,
    solutions,
    teaching,
    tracking,
)
from .auth import User, require_teacher
from .config import Settings, get_settings

log = logging.getLogger("stats")


@asynccontextmanager
async def lifespan(_: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    # Create the schema now, so a bad data directory fails the start rather
    # than the first sign-in.
    db.ensure_schema(settings)
    if settings.dev_login:
        log.warning("STATS_DEV_LOGIN is on: anyone who can reach this server can sign in as anyone")
    yield


app = FastAPI(
    title="Chance and evidence — statistics", docs_url=None, redoc_url=None, lifespan=lifespan
)
app.middleware("http")(auth.csrf_middleware)
app.include_router(auth.router)
app.include_router(accounts.router)
app.include_router(grants.router)
app.include_router(annotations.router)
app.include_router(teaching.router)
app.include_router(classes.router)
app.include_router(sharing.router)
app.include_router(learning.router)
app.include_router(dashboard.router)
app.include_router(lectures.router)
app.include_router(solutions.router)
app.include_router(tracking.router)


def _auth_mode(settings: Settings) -> str:
    if settings.oidc_configured:
        return "oidc"
    return "dev" if settings.dev_login else "off"


def _db_ok(settings: Settings) -> bool:
    try:
        with db.connect(settings) as conn:
            conn.execute("SELECT 1").fetchone()
    except (OSError, sqlite3.Error):
        return False
    return True


@app.get("/api/health")
def health(settings: Settings = Depends(get_settings)) -> dict[str, Any]:
    chapters = curriculum.load_chapters()
    return {
        "ok": True,
        "commit": settings.git_sha,
        "chapters": len(chapters),
        "lectures": len(lectures.load_lectures()),
        "tiers": list(curriculum.TIERS),
        "book": len(book_editions(settings)),
        "auth": _auth_mode(settings),
        "db": _db_ok(settings),
    }


@app.get("/api/chapters")
def chapters(
    user: User = Depends(grants.require_approved), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    """The contents: the metadata of every chapter the user may read, grouped into parts."""
    return {
        "parts": grants.visible_parts(grants.readable(conn, user)),
        "tiers": [
            {
                "tier": tier,
                "label": curriculum.TIER_LABELS[tier],
                "blurb": curriculum.TIER_BLURBS[tier],
            }
            for tier in curriculum.TIERS
        ],
    }


@app.get("/api/chapters/{slug}")
def chapter(
    slug: str, user: User = Depends(grants.require_approved), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, Any]:
    """One chapter with all four tiers, their deep sections, lectures, and slides.

    `slides` maps each tier that has student slides to its `Slide`s: the
    lecture's frames. The payload is the same for every reader, so it never
    holds the teacher slides. A teacher's views fetch those
    from `/api/teach/chapters/{slug}/slides`.

    Every tier ships in one response. That costs one request and makes
    switching tiers instant, which matters because switching tiers is the
    thing this site is for.

    Only a teacher gets each problem's hint, answer, solution, correct
    letters, and checked value. Anyone else gets the problems without them,
    and `solutions` serves each part on request and records it. A chapter the
    user may not read is a 404, like one that doesn't exist, and a student's
    `prev` and `next` skip what they may not read.
    """
    allowed = grants.readable(conn, user)
    found = curriculum.get_chapter(slug)
    if found is None or (allowed is not None and found["slug"] not in allowed):
        raise HTTPException(status_code=404, detail="No such chapter")
    found = grants.scoped_chapter(found, allowed)
    return {
        **solutions.reader_chapter(found, user),
        "lectures": lectures.chapter_lectures(found["slug"]),
        "extra_lectures": lectures.chapter_extras(found["slug"]),
        "slides": lectures.chapter_slides(found["slug"], lectures.STUDENT),
    }


# The PDF editions are served under /api, so /book stays free for the web
# book's own pages.
BOOK_FILES = "/api/book"


def book_editions(settings: Settings) -> list[dict[str, Any]]:
    """The PDF editions on disk, as the book build's manifest lists them.

    The PDFs are built on the deploying machine and copied beside the site,
    so a fresh clone has none. Then the list is empty and the reader shows no
    download button, rather than one that leads to a 404.
    """
    try:
        manifest = json.loads((settings.book_dir / "manifest.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    editions = []
    for entry in manifest.get("editions", []):
        name = entry.get("file")
        if not isinstance(name, str) or "/" in name or not (settings.book_dir / name).is_file():
            continue
        editions.append(
            {
                "edition": entry.get("edition"),
                "title": entry.get("title"),
                "pages": entry.get("pages"),
                "bytes": entry.get("bytes"),
                "url": f"{BOOK_FILES}/{name}",
                "built": manifest.get("built"),
            }
        )
    return editions


@app.get("/api/book")
def book(_: User = Depends(require_teacher), settings: Settings = Depends(get_settings)) -> dict[str, Any]:
    """The book as PDFs: the complete edition and one edition per tier. Teachers only."""
    return {"editions": book_editions(settings)}


@app.get("/api/book/{name}")
def book_file(
    name: str, _: User = Depends(require_teacher), settings: Settings = Depends(get_settings)
) -> FileResponse:
    """One edition, sent as a download, to a teacher. Only a file the manifest names is served."""
    if not any(edition["url"] == f"{BOOK_FILES}/{name}" for edition in book_editions(settings)):
        raise HTTPException(status_code=404, detail="No such edition")
    response = FileResponse(settings.book_dir / name, media_type="application/pdf", filename=name)
    response.headers["Cache-Control"] = "private, no-store"
    return response


@app.get("/api/search")
def search(
    q: str = Query(default="", max_length=200),
    user: User = Depends(grants.require_approved),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """Chapters matching `q`, among those the user may read."""
    return {"query": q, "hits": curriculum.search(q, allowed=grants.readable(conn, user))}


# Registered after every API route, so it only catches what none of them do.
@app.api_route(
    "/api/{path:path}", methods=["GET", "HEAD", "POST", "PUT", "PATCH", "DELETE"], include_in_schema=False
)
def api_not_found(path: str) -> None:
    raise HTTPException(status_code=404, detail="Not found")


# The single-page app -----------------------------------------------------


def _mount_frontend() -> None:
    dist: Path = get_settings().frontend_dist
    if not dist.is_dir():
        return

    assets = dist / "assets"
    if assets.is_dir():
        app.mount("/assets", StaticFiles(directory=assets), name="assets")

    index = dist / "index.html"

    @app.get("/{path:path}", response_model=None)
    def spa(path: str) -> FileResponse | RedirectResponse:
        if path == "api" or path.startswith("api/"):
            raise HTTPException(status_code=404, detail="Not found")
        # A PDF link from before the editions moved under /api.
        if path.startswith("book/") and path.endswith(".pdf") and "/" not in path[len("book/") :]:
            return RedirectResponse(f"{BOOK_FILES}/{path[len('book/') :]}", status_code=301)
        candidate = dist / path
        if path and candidate.is_file() and candidate.resolve().is_relative_to(dist):
            return FileResponse(candidate)
        return FileResponse(index)


_mount_frontend()
