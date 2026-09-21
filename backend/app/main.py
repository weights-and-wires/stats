"""The HTTP surface: the contents, one chapter, and search.

Everything is public and everything is a read. The single-page app is served
from `frontend/dist` with a catch-all, so a client-side route survives a
reload.
"""

from __future__ import annotations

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
