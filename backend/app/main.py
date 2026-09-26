"""The HTTP surface: the contents, one chapter, and search.

Everything is public and everything is a read. The single-page app is served
from `frontend/dist` with a catch-all, so a client-side route survives a
reload.
"""

from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from fastapi import Depends, FastAPI, HTTPException, Query
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from . import curriculum
from .config import Settings, get_settings

app = FastAPI(title="Chance and evidence — statistics", docs_url=None, redoc_url=None)


@app.get("/api/health")
def health(settings: Settings = Depends(get_settings)) -> dict[str, Any]:
    chapters = curriculum.load_chapters()
    return {
        "ok": True,
        "commit": settings.git_sha,
        "chapters": len(chapters),
        "tiers": list(curriculum.TIERS),
        "book": len(book_editions(settings)),
    }


@app.get("/api/chapters")
def chapters() -> dict[str, Any]:
    """The contents: every chapter's metadata, grouped into parts."""
    return {
        "parts": curriculum.parts(),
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
def chapter(slug: str) -> dict[str, Any]:
    """One chapter with all four tiers.

    Every tier ships in one response, which is about thirty kilobytes. That
    costs one request and makes switching tiers instant, which matters because
    switching tiers is the thing this site is for.
    """
    found = curriculum.get_chapter(slug)
    if found is None:
        raise HTTPException(status_code=404, detail="No such chapter")
    return found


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
                "url": f"/book/{name}",
                "built": manifest.get("built"),
            }
        )
    return editions


@app.get("/api/book")
def book(settings: Settings = Depends(get_settings)) -> dict[str, Any]:
    """The book as PDFs: the complete edition and one edition per tier."""
    return {"editions": book_editions(settings)}


@app.get("/book/{name}")
def book_file(name: str, settings: Settings = Depends(get_settings)) -> FileResponse:
    """One edition, sent as a download. Only a file the manifest names is served."""
    if not any(edition["url"] == f"/book/{name}" for edition in book_editions(settings)):
        raise HTTPException(status_code=404, detail="No such edition")
    return FileResponse(settings.book_dir / name, media_type="application/pdf", filename=name)


@app.get("/api/search")
def search(q: str = Query(default="", max_length=200)) -> dict[str, Any]:
    return {"query": q, "hits": curriculum.search(q)}


# The single-page app -----------------------------------------------------


def _mount_frontend() -> None:
    dist: Path = get_settings().frontend_dist
    if not dist.is_dir():
        return

    assets = dist / "assets"
    if assets.is_dir():
        app.mount("/assets", StaticFiles(directory=assets), name="assets")

    index = dist / "index.html"

    @app.get("/{path:path}")
    def spa(path: str) -> FileResponse:
        candidate = dist / path
        if path and candidate.is_file() and candidate.resolve().is_relative_to(dist):
            return FileResponse(candidate)
        return FileResponse(index)


_mount_frontend()
