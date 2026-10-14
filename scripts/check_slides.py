#!/usr/bin/env python3
"""Validates slide decks against `docs/SLIDES.md`.

Run it over one chapter while you write, and over everything in CI:

    python3 scripts/check_slides.py 09-the-standard-families
    python3 scripts/check_slides.py 09-the-standard-families/undergrad
    python3 scripts/check_slides.py

It parses each deck with the same parser the site uses, then checks the
structure (an Introduction first and a Summary last), the slide count, how
much each slide holds, the speaker notes, the anticipated questions, the
diagrams, the `book` and `video` links, the banned words, and the
mathematics. It exits non-zero when anything fails.

A chapter has a deck for each deck tier it is written at: the deck tiers that
its `levels` names, or all of them when it has no `levels`. A deck for a tier
the chapter isn't written at is an error, and a missing deck is a warning.
"""

from __future__ import annotations

import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "backend"))
sys.path.insert(0, str(ROOT / "scripts"))

from app.decks import DECK_TIERS, parse  # noqa: E402
import frontmatter  # noqa: E402
from check_content import (  # noqa: E402
    DISPLAY_MATH,
    FENCE,
    Report,
    chapter_order,
    check_banned,
    check_katex,
    levels_of,
    prose_words,
    registry_ids,
    sections_of,
)

SLIDES = ROOT / "content" / "slides"
CHAPTERS = ROOT / "content" / "chapters"
LECTURES = ROOT / "content" / "lectures"

# Every slide the deck shows, the title and section dividers included.
SLIDE_RANGE = {"school": (16, 28), "undergrad": (22, 38), "postgrad": (22, 38)}
MIN_QUESTIONS = {"school": 4, "undergrad": 6, "postgrad": 6}
MIN_DIAGRAMS = 3

MAX_WORDS = 80  # prose on one slide, with mathematics and fences removed
MAX_WORDS_WITH_FIGURE = 50  # prose on a slide that also holds a diagram or demo
MAX_ITEMS = 6  # list items on one slide
MAX_DISPLAY = 2  # display formulas on one slide
MAX_LINES = 16  # non-blank source lines in one slide's body, fences counted as 4
NOTES_RANGE = (20, 220)  # words of speaker notes on a content slide

MERMAID_KINDS = ("flowchart", "graph", "xychart-beta", "pie", "timeline", "quadrantChart")
CALLOUT = re.compile(r"^>\s*\[!(\w+)\]", re.MULTILINE)
CALLOUT_KINDS = {"KEY", "TIP", "WARNING", "QUESTION"}
MERMAID = re.compile(r"^```mermaid\s*\n(.*?)^```", re.DOTALL | re.MULTILINE)
DEMO = re.compile(r"^```demo\s*\n(.*?)^```", re.DOTALL | re.MULTILINE)
ITEM = re.compile(r"^\s*([-*+]|\d+[.)])\s", re.MULTILINE)
TABLE_RULE = re.compile(r"^\s*\|?[\s:|-]+\|[\s:|-]*$", re.MULTILINE)
SLUG_STRIP = re.compile(r"[`*_$\\]")


def _slug(text: str) -> str:
    text = SLUG_STRIP.sub("", text.lower())
    return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9]+", "-", text))


def book_ids(slug: str, tier: str) -> set[str]:
    ids: set[str] = set()
    core = CHAPTERS / slug / f"{tier}.md"
    deep = CHAPTERS / slug / "deep" / f"{tier}.md"
    if core.exists():
        ids |= {f"s-{_slug(t)}" for t in sections_of(core.read_text(encoding="utf-8"))}
    if deep.exists():
        ids |= {f"d-{_slug(t)}" for t in sections_of(deep.read_text(encoding="utf-8"))}
    return ids


def video_ids(slug: str, tier: str) -> set[str] | None:
    path = LECTURES / slug / f"{tier}.json"
    if not path.exists():
        return None
    return {section["id"] for section in json.loads(path.read_text(encoding="utf-8"))["sections"]}


def body_lines(body: str) -> int:
    lines = len([line for line in FENCE.sub("", body).split("\n") if line.strip()])
    return lines + 4 * len(FENCE.findall(body))


def check_deck(report: Report, slug: str, tier: str, path: Path, demo_ids: set[str]) -> None:
    where = f"{slug}/{tier}"
    text = path.read_text(encoding="utf-8")
    deck = parse(text)
    for error in deck.errors:
        report.error(where, error)

    check_banned(report, where, text)
    check_katex(report, where, text)

    low, high = SLIDE_RANGE[tier]
    if not low <= len(deck.slides) <= high:
        report.error(where, f"{len(deck.slides)} slides, and a {tier} deck has {low} to {high}")

    sections = [s for s in deck.slides if s.kind == "section"]
    if not sections or sections[0].title != "Introduction":
        report.error(where, "the first # section must be 'Introduction'")
    if not sections or not sections[-1].title.startswith("Summary"):
        report.error(where, "the last # section must start with 'Summary'")
    if len(sections) < 4:
        report.error(where, f"{len(sections)} sections; a deck needs Introduction, Summary, and at least two between")

    books = book_ids(slug, tier)
    videos = video_ids(slug, tier)
    questions = 0
    diagrams = 0
    for slide in deck.slides:
        at = f"{where} line {slide.line} ({slide.id})"
        body = slide.body
        figures = MERMAID.findall(body) + DEMO.findall(body)
        diagrams += len(figures)

        for kind in CALLOUT.findall(body):
            if kind.upper() not in CALLOUT_KINDS:
                report.error(at, f"unknown callout [!{kind}]")
            if kind.upper() == "QUESTION":
                questions += 1

        words = prose_words(TABLE_RULE.sub("", body).replace("|", " "))
        limit = MAX_WORDS_WITH_FIGURE if figures else MAX_WORDS
        if words > limit:
            report.error(at, f"{words} words on the slide, over {limit}; split it")
        items = len(ITEM.findall(FENCE.sub("", body)))
        if items > MAX_ITEMS:
            report.error(at, f"{items} list items, over {MAX_ITEMS}; split it")
        displays = len(DISPLAY_MATH.findall(body))
        if displays > MAX_DISPLAY:
            report.error(at, f"{displays} display formulas, over {MAX_DISPLAY}; split it")
        if body_lines(body) > MAX_LINES:
            report.error(at, f"the body runs to {body_lines(body)} lines, over {MAX_LINES}; split it")
        if len(figures) > 1:
            report.error(at, "more than one diagram or demo on one slide")

        for block in MERMAID.findall(body):
            first = block.strip().split()[0] if block.strip() else ""
            if first not in MERMAID_KINDS:
                report.error(at, f"mermaid diagram type {first!r} isn't allowed; use one of {', '.join(MERMAID_KINDS)}")
            if "$" in block:
                report.error(at, "a mermaid diagram can't hold $ mathematics; use Unicode symbols")
        for block in DEMO.findall(body):
            try:
                demo = json.loads(block).get("id")
            except json.JSONDecodeError:
                report.error(at, "a demo block isn't valid JSON")
                continue
            if demo not in demo_ids:
                report.error(at, f"there is no demo called {demo!r}")

        if slide.kind == "slide":
            if not body.strip():
                report.error(at, "the slide has no body")
            notes = len(slide.notes.split())
            if not NOTES_RANGE[0] <= notes <= NOTES_RANGE[1]:
                report.error(at, f"{notes} words of notes; a slide has {NOTES_RANGE[0]} to {NOTES_RANGE[1]}")
        elif not slide.notes.strip():
            report.error(at, "the slide has no speaker notes")
        if re.search(r"^#{4,} ", body, re.MULTILINE):
            report.error(at, "a #### heading inside a slide; use bold text")
        if slide.book and slide.book not in books:
            report.error(at, f"book={slide.book} names no section of {tier}.md or deep/{tier}.md")
        if slide.video:
            if videos is None:
                report.error(at, "video= is set, but the tier has no lecture")
            elif slide.video not in videos:
                report.error(at, f"video={slide.video} names no section of the lecture; valid: {', '.join(sorted(videos))}")

    if questions < MIN_QUESTIONS[tier]:
        report.error(where, f"{questions} [!QUESTION] callouts; a {tier} deck needs at least {MIN_QUESTIONS[tier]}")
    if diagrams < MIN_DIAGRAMS:
        report.error(where, f"{diagrams} diagrams or demos; a deck needs at least {MIN_DIAGRAMS}")
    if not any(s.book for s in deck.slides):
        report.error(where, "no slide names a book= section")


def chapter_levels(chapter: Path) -> list[str]:
    """The tiers a chapter is written at, from its `levels`."""
    head = chapter / "chapter.md"
    return levels_of(dict(frontmatter.load(head).metadata)) if head.is_file() else []


def main() -> int:
    wanted = sys.argv[1:]
    report = Report()
    targets: list[tuple[str, str, Path]] = []
    for chapter in sorted((p for p in CHAPTERS.iterdir() if p.is_dir()), key=chapter_order):
        levels = chapter_levels(chapter)
        for tier in DECK_TIERS:
            name = f"{chapter.name}/{tier}"
            if wanted and chapter.name not in wanted and name not in wanted:
                continue
            path = SLIDES / chapter.name / f"{tier}.md"
            if tier not in levels:
                if path.exists():
                    report.error(name, f"there is a deck for {tier}, but the chapter's levels leave {tier} out")
                continue
            targets.append((chapter.name, tier, path))

    demo_ids = registry_ids()
    checked = 0
    for slug, tier, path in targets:
        if not path.exists():
            report.warn(f"{slug}/{tier}", "no deck yet")
            continue
        checked += 1
        check_deck(report, slug, tier, path, demo_ids)

    for warning in report.warnings:
        print(f"warn  {warning}")
    for error in report.errors:
        print(f"FAIL  {error}")
    if report.errors:
        print(f"\n{len(report.errors)} problems across {checked} decks.")
        return 1
    print(f"\n{checked} decks pass, with {len(report.warnings)} warnings.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
