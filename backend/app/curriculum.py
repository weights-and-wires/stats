"""Loads chapters from `content/chapters/`.

A chapter is one directory holding `chapter.md`, which carries the front matter
for the whole chapter and the shared opening, and four tier files named after
the tiers. The format is specified in `docs/CONTENT_CONTRACT.md`.

Everything is read once and cached. `reload_content` clears the cache, which is
what you want while you are writing.
"""

from __future__ import annotations

import re
from functools import lru_cache
from pathlib import Path
from typing import Any

import frontmatter

from .config import get_settings

TIERS = ("school", "undergrad", "postgrad", "research")

TIER_LABELS = {
    "school": "School",
    "undergrad": "Undergraduate",
    "postgrad": "Postgraduate",
    "research": "Research",
}

TIER_BLURBS = {
    "school": "Class 12. The idea in plain words, the formulas, one worked example.",
    "undergrad": "The derivation, the assumptions, and what breaks when they fail.",
    "postgrad": "The theorem, the proof idea, and the framework it sits in.",
    "research": "What is open, how to think about it, and where it turns up in machine learning.",
}


def _text_list(value: Any) -> list[str]:
    """Coerce a front-matter list to strings.

    An unquoted colon in a YAML list item parses as a mapping rather than a
    string, and a mapping reaching the client renders as nothing at all, which
    blanks the page. `scripts/check_content.py` rejects that at authoring time.
    This keeps a slip from taking the site down.
    """
    if not isinstance(value, list):
        return []
    out: list[str] = []
    for item in value:
        if isinstance(item, str):
            out.append(item)
        elif isinstance(item, dict):
            out.extend(f"{k}: {v}" for k, v in item.items())
        else:
            out.append(str(item))
    return out


def _questions(value: Any) -> list[dict[str, str]]:
    """The self-check questions, dropping any entry missing a half."""
    if not isinstance(value, list):
        return []
    out: list[dict[str, str]] = []
    for item in value:
        if not isinstance(item, dict):
            continue
        q, a = item.get("q"), item.get("a")
        if isinstance(q, str) and isinstance(a, str) and q.strip() and a.strip():
            out.append({"q": q.strip(), "a": a.strip()})
    return out


def _minutes(value: Any) -> dict[str, int]:
    if not isinstance(value, dict):
        return {}
    out: dict[str, int] = {}
    for tier in TIERS:
        raw = value.get(tier)
        if isinstance(raw, (int, float)):
            out[tier] = int(raw)
    return out


def _chapters_dir() -> Path:
    return get_settings().content_dir / "chapters"


def _load_tier(directory: Path, tier: str) -> dict[str, Any] | None:
    path = directory / f"{tier}.md"
    if not path.is_file():
        return None
    post = frontmatter.load(path)
    meta = dict(post.metadata)
    return {
        "tier": tier,
        "label": TIER_LABELS[tier],
        "minutes": meta.get("minutes"),
        "sources": _text_list(meta.get("sources", [])),
        "questions": _questions(meta.get("questions", [])),
        "body": post.content,
    }


@lru_cache
def load_chapters() -> list[dict[str, Any]]:
    """Every chapter, ordered by the numeric prefix of its directory."""
    chapters: list[dict[str, Any]] = []
    root = _chapters_dir()
    if not root.is_dir():
        return chapters

    for directory in sorted(p for p in root.iterdir() if p.is_dir()):
        head = directory / "chapter.md"
        if not head.is_file():
            continue
        post = frontmatter.load(head)
        meta = dict(post.metadata)
        slug = str(meta.get("slug") or directory.name)

        tiers = {}
        for tier in TIERS:
            loaded = _load_tier(directory, tier)
            if loaded is not None:
                tiers[tier] = loaded

        chapters.append(
            {
                "slug": slug,
                "title": str(meta.get("title", slug)),
                "part": str(meta.get("part", "Uncategorised")),
                "question": str(meta.get("question", "")),
                "summary": str(meta.get("summary", "")),
                "builds_on": str(meta.get("builds_on", "")),
                "leads_to": str(meta.get("leads_to", "")),
                "minutes": _minutes(meta.get("minutes")),
                "opening": post.content,
                "tiers": tiers,
                "available": [t for t in TIERS if t in tiers],
            }
        )
    return chapters


def chapter_list() -> list[dict[str, Any]]:
    """Chapter metadata without any body, for the sidebar and the contents."""
    drop = {"opening", "tiers"}
    return [
        {k: v for k, v in chapter.items() if k not in drop} for chapter in load_chapters()
    ]


def parts() -> list[dict[str, Any]]:
    """Chapters grouped into parts, in the order the parts first appear."""
    grouped: list[dict[str, Any]] = []
    index: dict[str, dict[str, Any]] = {}
    for chapter in chapter_list():
        part = chapter["part"]
        if part not in index:
            index[part] = {"part": part, "chapters": []}
            grouped.append(index[part])
        index[part]["chapters"].append(chapter)
    return grouped


def get_chapter(slug: str) -> dict[str, Any] | None:
    """One chapter with every tier, and the slugs on either side of it."""
    chapters = load_chapters()
    order = {chapter["slug"]: i for i, chapter in enumerate(chapters)}
    if slug not in order:
        return None
    i = order[slug]
    chapter = dict(chapters[i])
    chapter["prev"] = (
        {"slug": chapters[i - 1]["slug"], "title": chapters[i - 1]["title"]}
        if i > 0
        else None
    )
    chapter["next"] = (
        {"slug": chapters[i + 1]["slug"], "title": chapters[i + 1]["title"]}
        if i + 1 < len(chapters)
        else None
    )
    chapter["index"] = i + 1
    chapter["count"] = len(chapters)
    return chapter


_WORD = re.compile(r"[a-z0-9]+")


def search(query: str, limit: int = 20) -> list[dict[str, Any]]:
    """Chapters whose text holds every word of the query.

    The corpus is under a megabyte, so a scan beats an index. Each hit reports
    the tiers the words were found on, which is what tells a reader whether the
    answer they want is above or below where they are reading.
    """
    terms = _WORD.findall(query.lower())
    if not terms:
        return []

    hits: list[dict[str, Any]] = []
    for chapter in load_chapters():
        shared = " ".join(
            [chapter["title"], chapter["question"], chapter["summary"], chapter["opening"]]
        ).lower()
        matched_tiers = []
        for tier, loaded in chapter["tiers"].items():
            text = shared + " " + loaded["body"].lower()
            if all(term in text for term in terms):
                matched_tiers.append(tier)
        if not matched_tiers and not all(term in shared for term in terms):
            continue
        hits.append(
            {
                "slug": chapter["slug"],
                "title": chapter["title"],
                "part": chapter["part"],
                "question": chapter["question"],
                "summary": chapter["summary"],
                "tiers": matched_tiers or list(chapter["tiers"]),
            }
        )
        if len(hits) >= limit:
            break
    return hits


def reload_content() -> None:
    load_chapters.cache_clear()
