"""Lectures: one narrated video per chapter and teaching tier, and every tier's slides.

The render pipeline in `lectures/` writes one manifest per lecture to
`content/lectures/<slug>/<tier>.json`. A manifest names the video, its poster
and captions, and the sections the video is cut into. Each section is one
slide: its final frame as an image, its title, its narration, and where it
starts and ends in the video. The media live in a public bucket, so a
manifest carries a `base_url` and every other path in it is relative to that.

Only the school, undergraduate, and postgraduate tiers have lectures. A tier
without one, or a manifest that doesn't parse, is absent: the reader shows no
player.

Each tier has two sets of slides:

- The student slides are the lecture's sections, one frame each. They go
  with the chapter: anyone signed in gets them.
- The teacher slides are the tier's authored deck in `content/slides/` (see
  decks.py), with speaker notes. Only a teacher gets them.

A tier without a lecture has no student slides, and a tier without a valid
deck has no teacher slides. A lesson's deck in either set holds the teacher's
custom slides as well.

The lecture routes, like the chapters, need someone signed in, and give
them every lecture.

Everything is read once and cached, like the chapters. `reload_lectures`
clears the lecture cache and the deck cache.
"""

from __future__ import annotations

import json
import logging
from functools import lru_cache
from pathlib import Path
from typing import Any

from fastapi import APIRouter, Depends, HTTPException

from . import curriculum, decks
from .auth import User, require_user
from .config import get_settings

log = logging.getLogger("stats")

router = APIRouter(prefix="/api")

LECTURE_TIERS = ("school", "undergrad", "postgrad")

# Extra lectures: a chapter may have a longer lecture beside its tier
# lectures, at `content/lectures/<slug>/<kind>.json`. Each kind names the
# tiers whose readers are offered it. An extra lecture has no slides in
# either set and plays no part in lessons.
EXTRA_LECTURES = {"advanced": ("undergrad", "postgrad")}

# A lesson's slide ids for lecture sections carry this prefix, so they can't
# collide with a teacher's `custom-` slides or a deck's `deck:` slides.
SLIDE_PREFIX = "lecture:"


def _lectures_dir() -> Path:
    return get_settings().content_dir / "lectures"


def _number(value: Any) -> float | None:
    if isinstance(value, (int, float)) and not isinstance(value, bool) and value >= 0:
        return float(value)
    return None


# The bucket's public host, which every manifest's `base_url` starts with.
MEDIA_PUBLIC_BASE = "https://stats-media.ifkash.dev/"


def _media_base(base: str) -> str:
    """`base` moved onto the `media_url` setting, when one is set."""
    media = get_settings().media_url.strip()
    if media and base.startswith(MEDIA_PUBLIC_BASE):
        return media.rstrip("/") + "/" + base[len(MEDIA_PUBLIC_BASE):]
    return base


def _url(base: str, path: Any) -> str | None:
    """A manifest path resolved against the lecture's `base_url`."""
    if not isinstance(path, str) or not path.strip():
        return None
    path = path.strip()
    if path.startswith(("https://", "http://", "/")):
        return path
    return base + path.lstrip("/")


def parse_manifest(data: Any, slug: str, tier: str) -> dict[str, Any] | None:
    """A manifest in the shape the API serves, or nothing when it is unusable.

    The directory and file name decide the slug and tier, whatever the
    manifest says, so a copied manifest can't claim another chapter. Every
    media path comes back as an absolute URL. A section missing its id or
    title is dropped, and its times are clamped to the video.
    """
    if not isinstance(data, dict):
        return None
    base = data.get("base_url")
    video = data.get("video")
    if not isinstance(base, str) or not base.strip() or not isinstance(video, dict):
        return None
    base = base.strip()
    if not base.endswith("/"):
        base += "/"
    base = _media_base(base)
    src = _url(base, video.get("src"))
    if src is None:
        return None
    duration = _number(video.get("duration")) or 0.0

    out_sections: list[dict[str, Any]] = []
    seen: set[str] = set()
    for item in data.get("sections") or []:
        if not isinstance(item, dict):
            continue
        sid, title = item.get("id"), item.get("title")
        if not isinstance(sid, str) or not sid.strip() or not isinstance(title, str) or sid in seen:
            continue
        seen.add(sid)
        start = _number(item.get("start")) or 0.0
        end = _number(item.get("end"))
        if end is None or end < start:
            end = start
        if duration:
            start, end = min(start, duration), min(end, duration)
        book = item.get("book_section")
        out_sections.append(
            {
                "id": sid.strip(),
                "title": title.strip(),
                "start": start,
                "end": end,
                "image": _url(base, item.get("slide")),
                "notes": str(item.get("notes") or "").strip(),
                "book_section": book if isinstance(book, str) and book.strip() else None,
            }
        )

    return {
        "slug": slug,
        "tier": tier,
        "title": str(data.get("title") or "").strip(),
        "version": str(data.get("version") or ""),
        "base_url": base,
        "video": {
            "src": src,
            "duration": duration,
            "width": int(_number(video.get("width")) or 0),
            "height": int(_number(video.get("height")) or 0),
            "poster": _url(base, video.get("poster")),
        },
        "captions": _url(base, data.get("captions")),
        "sections": out_sections,
    }


@lru_cache
def load_lectures() -> dict[tuple[str, str], dict[str, Any]]:
    """Every lecture on disk, keyed by `(slug, tier)`."""
    found: dict[tuple[str, str], dict[str, Any]] = {}
    root = _lectures_dir()
    if not root.is_dir():
        return found
    for directory in sorted(p for p in root.iterdir() if p.is_dir()):
        for tier in LECTURE_TIERS:
            path = directory / f"{tier}.json"
            if not path.is_file():
                continue
            try:
                data = json.loads(path.read_text(encoding="utf-8"))
            except (OSError, ValueError) as exc:
                log.warning("Skipping the lecture manifest %s: %s", path, exc)
                continue
            lecture = parse_manifest(data, directory.name, tier)
            if lecture is None:
                log.warning("Skipping the lecture manifest %s: it has no base_url or video", path)
                continue
            found[(directory.name, tier)] = lecture
    return found


@lru_cache
def load_extras() -> dict[tuple[str, str], dict[str, Any]]:
    """Every extra lecture on disk, keyed by `(slug, kind)`."""
    found: dict[tuple[str, str], dict[str, Any]] = {}
    root = _lectures_dir()
    if not root.is_dir():
        return found
    for directory in sorted(p for p in root.iterdir() if p.is_dir()):
        for kind in EXTRA_LECTURES:
            path = directory / f"{kind}.json"
            if not path.is_file():
                continue
            try:
                lecture = parse_manifest(json.loads(path.read_text(encoding="utf-8")), directory.name, kind)
            except (OSError, ValueError) as exc:
                log.warning("Skipping the lecture manifest %s: %s", path, exc)
                continue
            if lecture is None:
                log.warning("Skipping the lecture manifest %s: it has no base_url or video", path)
                continue
            found[(directory.name, kind)] = lecture
    return found


def chapter_extras(slug: str) -> dict[str, dict[str, Any]]:
    """A chapter's extra lectures, keyed by kind."""
    return {kind: lecture for (s, kind), lecture in load_extras().items() if s == slug}


def reload_lectures() -> None:
    load_lectures.cache_clear()
    load_extras.cache_clear()
    decks.reload_decks()


def get_lecture(slug: str, tier: str) -> dict[str, Any] | None:
    return load_lectures().get((slug, tier))


def chapter_lectures(slug: str) -> dict[str, dict[str, Any]]:
    """A chapter's lectures, keyed by tier."""
    return {tier: lecture for (s, tier), lecture in load_lectures().items() if s == slug}


def summary(lecture: dict[str, Any]) -> dict[str, Any]:
    """A `LectureSummary`: a lecture without its sections."""
    return {
        "slug": lecture["slug"],
        "tier": lecture["tier"],
        "title": lecture["title"],
        "version": lecture["version"],
        "duration": lecture["video"]["duration"],
        "poster": lecture["video"]["poster"],
        "sections": len(lecture["sections"]),
    }


# Slides --------------------------------------------------------------------
#
# A tier has two sets of slides. The student set is its lecture's frames, one
# slide per section, and is public. The teacher set is its authored deck (see
# decks.py), and only a teacher may have it. Every slide has the shape of a
# `Slide`:
#
#   id            `deck:<id>`, `lecture:<section id>`, or `custom-<hex>`
#   kind          "title", "section", or "slide" for a deck slide, "lecture"
#                 for a lecture frame, "custom" for a teacher's own slide
#   title, body   Markdown; a lecture frame has no body
#   notes         speaker notes, or the lecture's narration
#   image         the lecture frame's URL, or null
#   start, end    the stretch of the lecture video the slide plays, or null
#   book_section  the tier section the slide teaches, or null
#   section, subsection  the deck's `#` and `##` headings above the slide
#   video         the lecture section the slide plays, or null

# The two sets of a tier's slides. The student set is the default everywhere.
STUDENT = "student"
TEACHER = "teacher"
SLIDE_SETS = (STUDENT, TEACHER)


def _blank(**fields: Any) -> dict[str, Any]:
    slide: dict[str, Any] = {
        "id": "",
        "kind": "custom",
        "title": "",
        "body": "",
        "notes": "",
        "image": None,
        "start": None,
        "end": None,
        "book_section": None,
        "section": None,
        "subsection": None,
        "video": None,
    }
    slide.update(fields)
    return slide


def lecture_slides(lecture: dict[str, Any] | None) -> list[dict[str, Any]]:
    """A lecture's sections as `Slide`s, one per section, in order."""
    if lecture is None:
        return []
    return [
        _blank(
            id=SLIDE_PREFIX + section["id"],
            kind="lecture",
            title=section["title"],
            notes=section["notes"],
            image=section["image"],
            start=section["start"],
            end=section["end"],
            book_section=section["book_section"],
            video=section["id"],
        )
        for section in lecture["sections"]
    ]


def deck_slides(slug: str, tier: str) -> list[dict[str, Any]] | None:
    """A tier's authored deck as `Slide`s, or None when it has no valid deck.

    A slide whose `video` names a section of the tier's lecture plays that
    section's stretch of the video. A `video` that names no section, or a
    tier with no lecture, leaves `start` and `end` null. The title slide's
    body is the deck's subtitle, or the chapter's question when it has none.
    """
    deck = decks.get_deck(slug, tier)
    if deck is None:
        return None
    lecture = get_lecture(slug, tier)
    times = {s["id"]: (s["start"], s["end"]) for s in lecture["sections"]} if lecture else {}
    out: list[dict[str, Any]] = []
    for slide in deck.slides:
        body = slide.body
        if slide.kind == "title" and not body:
            chapter = curriculum.get_chapter(slug)
            body = str(chapter.get("question") or "") if chapter else ""
        start, end = times.get(slide.video or "", (None, None))
        out.append(
            _blank(
                id=decks.SLIDE_PREFIX + slide.id,
                kind=slide.kind,
                title=slide.title,
                body=body,
                notes=slide.notes,
                start=start,
                end=end,
                book_section=slide.book,
                section=slide.section,
                subsection=slide.subsection,
                video=slide.video if slide.video in times else None,
            )
        )
    return out


def set_slides(slug: str, tier: str, which: str = STUDENT) -> list[dict[str, Any]]:
    """One set of a tier's slides: the lecture's frames, or the authored deck.

    The student set is empty for a tier without a lecture, and the teacher
    set is empty for a tier without a valid deck.
    """
    if which == TEACHER:
        return deck_slides(slug, tier) or []
    return lecture_slides(get_lecture(slug, tier))


def chapter_slides(slug: str, which: str = STUDENT) -> dict[str, list[dict[str, Any]]]:
    """One set of a chapter's slides, keyed by tier, for each tier that has any."""
    out: dict[str, list[dict[str, Any]]] = {}
    for tier in decks.DECK_TIERS:
        slides = set_slides(slug, tier, which)
        if slides:
            out[tier] = slides
    return out


def slides_version(slug: str, tier: str, which: str = STUDENT) -> str:
    """A key that changes whenever one set of a tier's slides does, for caching counts."""
    if which == TEACHER:
        deck = decks.get_deck(slug, tier)
        return "deck:" + (",".join(slide.id for slide in deck.slides) if deck else "")
    lecture = get_lecture(slug, tier)
    return "lecture:" + (lecture["version"] if lecture else "")


def slide_ids(slug: str, tier: str) -> set[str]:
    """Every slide id a tier has, in both sets, as a lesson may hide any of them."""
    return {slide["id"] for which in SLIDE_SETS for slide in set_slides(slug, tier, which)}


def _translate(slug: str, tier: str, after: str) -> str | list[str] | None:
    """What an anchor from the other set means in this one.

    A deck slide and a lecture section are linked by the deck slide's
    `video`. An anchor of `deck:<id>` reads, in the student set, as the
    lecture section that slide plays, or the one the nearest earlier deck
    slide plays. An anchor of `lecture:<section>` reads, in the teacher set,
    as the deck slides that play that section, or an earlier section, the
    nearest first. The caller takes the last of a list that it finds.
    """
    if after.startswith(decks.SLIDE_PREFIX):
        deck = deck_slides(slug, tier) or []
        index = next((k for k, s in enumerate(deck) if s["id"] == after), None)
        if index is None:
            return None
        for slide in reversed(deck[: index + 1]):
            if slide["video"]:
                return SLIDE_PREFIX + slide["video"]
        return None
    if after.startswith(SLIDE_PREFIX):
        lecture = get_lecture(slug, tier)
        sections = [s["id"] for s in lecture["sections"]] if lecture else []
        section = after[len(SLIDE_PREFIX):]
        if section not in sections:
            return [section]
        return list(reversed(sections[: sections.index(section) + 1]))
    return None


def _anchor(slug: str, tier: str, slides: list[dict[str, Any]], after: Any) -> int | None:
    """Where a custom slide anchored `after` a slide goes: that slide's index.

    An anchor in this set's own ids is used as it is. An anchor in the other
    set's ids is read through `_translate`, so a custom slide placed among
    the deck's slides lands near the same point of the lecture's frames, and
    the other way round. A teacher set anchored to a lecture section follows
    the last deck slide that plays it. An anchor that maps to nothing gives
    None, and the slide goes at the end.
    """
    if not isinstance(after, str):
        return None
    index = next((k for k, s in enumerate(slides) if s["id"] == after), None)
    if index is not None:
        return index
    other = _translate(slug, tier, after)
    if isinstance(other, str):
        return next((k for k, s in enumerate(slides) if s["id"] == other), None)
    for section in other or []:
        matches = [k for k, s in enumerate(slides) if s["kind"] != "lecture" and s["kind"] != "custom" and s["video"] == section]
        if matches:
            return matches[-1]
    return None


def lesson_deck(
    slug: str, tier: str, hidden: list[str], extra: list[dict[str, Any]], which: str = STUDENT
) -> list[dict[str, Any]]:
    """A lesson's deck: one set of the tier's slides with the teacher's changes applied.

    The teacher's own slides appear in both sets. They are placed before
    anything is hidden, so a custom slide anchored to a hidden slide keeps
    its place in the order. A custom slide whose anchor is missing, or names
    no slide in either set, goes at the end. Each set honours its own hidden
    ids: a `lecture:` id hides nothing in the teacher set, and a `deck:` id
    hides nothing in the student set. A tier with no slides in the set gives
    a deck of custom slides alone.
    """
    deck = set_slides(slug, tier, which)
    for slide in extra:
        custom = _blank(
            id=str(slide.get("id", "")),
            title=str(slide.get("title", "")),
            body=str(slide.get("body", "")),
            notes=str(slide.get("notes", "")),
        )
        index = _anchor(slug, tier, deck, slide.get("after"))
        if index is None:
            deck.append(custom)
        else:
            deck.insert(index + 1, custom)
    hide = set(hidden)
    return [s for s in deck if s["kind"] == "custom" or s["id"] not in hide]


# Routes --------------------------------------------------------------------


@router.get("/lectures")
def list_lectures(user: User = Depends(require_user)) -> dict[str, Any]:
    """Every lecture, in book order, as `LectureSummary`s with their chapter.

    `slides` lists every chapter and tier that has student slides, in book
    order, with how many. It says nothing of the teacher slides, which the
    teaching overview counts for a teacher.

    `extras` lists the extra lectures, such as the advanced ones, the same way,
    with their kind in `tier`. They stay out of `lectures`, which holds only the
    tier lectures.
    """
    order = {chapter["slug"]: (i, chapter) for i, chapter in enumerate(curriculum.load_chapters())}
    out: list[dict[str, Any]] = []
    for (slug, tier), lecture in load_lectures().items():
        if slug not in order:
            continue
        index, chapter = order[slug]
        out.append(
            {
                **summary(lecture),
                "chapter_title": chapter["title"],
                "chapter_index": index + 1,
                "part": chapter["part"],
            }
        )
    out.sort(key=lambda entry: (entry["chapter_index"], LECTURE_TIERS.index(entry["tier"])))
    extras: list[dict[str, Any]] = []
    for (slug, kind), lecture in load_extras().items():
        if slug not in order:
            continue
        index, chapter = order[slug]
        extras.append(
            {
                **summary(lecture),
                "chapter_title": chapter["title"],
                "chapter_index": index + 1,
                "part": chapter["part"],
            }
        )
    extras.sort(key=lambda entry: (entry["chapter_index"], list(EXTRA_LECTURES).index(entry["tier"])))
    slides: list[dict[str, Any]] = []
    for slug, (_, chapter) in order.items():
        for tier in LECTURE_TIERS:
            if tier not in chapter["tiers"]:
                continue
            count = len(set_slides(slug, tier, STUDENT))
            if count:
                slides.append({"slug": slug, "tier": tier, "count": count})
    return {"tiers": list(LECTURE_TIERS), "lectures": out, "extras": extras, "slides": slides}


@router.get("/lectures/{slug}/{tier}")
def one_lecture(
    slug: str, tier: str, user: User = Depends(require_user)
) -> dict[str, Any]:
    lecture = get_lecture(slug, tier) or load_extras().get((slug, tier))
    if lecture is None or curriculum.get_chapter(slug) is None:
        raise HTTPException(status_code=404, detail="No such lecture")
    return lecture
