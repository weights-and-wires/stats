"""Slides, derived from the chapters rather than written beside them.

Every chapter already holds what a lesson needs: a title and a question, a
thread from the chapter before, sections with their formulas and lists, the
self-check questions, and classwork solved in full. A deck is those pieces cut
into slides, so it can never drift from the verified text, and a correction
to a chapter reaches its slides on the next deploy.

The cut only ever selects whole blocks. A formula, a table, or a list item
reaches a slide exactly as the chapter wrote it, because a condensed formula
is a wrong formula. What a slide leaves out goes into its speaker notes, so
the teacher still has the full section in front of them.

This module also names the parts of a chapter that the teaching routes refer
to: section ids, which must match the ids the reader puts on the page, and
problem refs.
"""

from __future__ import annotations

import json
import re
from dataclasses import dataclass, field
from typing import Any

from . import curriculum

# Section ids ---------------------------------------------------------------

# Ports of `slugify`, `withoutCode`, and `sections` in
# frontend/src/lib/outline.ts. They must agree character for character,
# because a lesson stores the ids and the reader scrolls to them. JavaScript's
# `.` stops at `\r`, ` `, and ` `, so the heading pattern does too.
_SLUG_STRIP = re.compile(r"[`*_$\\]")
_SLUG_JOIN = re.compile(r"[^a-z0-9]+")
_SLUG_TRIM = re.compile(r"^-+|-+$")
_CODE_SPAN = re.compile(r"```[\s\S]*?```")
_H2 = re.compile(r"^## ([^\r\n  ]+?)\s*$")


def slugify(text: str) -> str:
    text = _SLUG_STRIP.sub("", text.lower())
    return _SLUG_TRIM.sub("", _SLUG_JOIN.sub("-", text))


def section_id(title: str) -> str:
    return f"s-{slugify(title)}"


def sections(markdown: str) -> list[dict[str, str]]:
    """Every `##` section, as `{id, title}`, ignoring anything inside a fence."""
    out: list[dict[str, str]] = []
    for line in _CODE_SPAN.sub("", markdown).split("\n"):
        match = _H2.match(line)
        if match:
            out.append({"id": section_id(match.group(1)), "title": match.group(1)})
    return out


# Problem refs --------------------------------------------------------------


def problem_refs(chapter: dict[str, Any], tier: str) -> list[str]:
    """Every problem on one tier, as `"{tier}:{kind}:{index}"` refs."""
    loaded = chapter["tiers"].get(tier)
    if loaded is None:
        return []
    return [
        f"{tier}:{kind}:{i}"
        for kind in curriculum.PROBLEM_KINDS
        for i in range(len(loaded["problems"][kind]))
    ]


def all_problem_refs(chapter: dict[str, Any]) -> set[str]:
    return {ref for tier in chapter["available"] for ref in problem_refs(chapter, tier)}


# Counting ------------------------------------------------------------------

_DEMO = re.compile(r"```demo\s*\n(.*?)```", re.DOTALL)
_DISPLAY_MATH = re.compile(r"\$\$.*?\$\$", re.DOTALL)
_INLINE_MATH = re.compile(r"\$[^$\n]+\$")


def demo_ids(markdown: str) -> list[str]:
    """The ids of the demos a body places, in order."""
    ids: list[str] = []
    for block in _DEMO.findall(markdown):
        try:
            spec = json.loads(block)
        except ValueError:
            continue
        if isinstance(spec, dict) and isinstance(spec.get("id"), str):
            ids.append(spec["id"])
    return ids


def word_count(markdown: str) -> int:
    """Words of prose, counted the way `scripts/check_content.py` counts them."""
    text = _CODE_SPAN.sub(" ", markdown)
    text = _DISPLAY_MATH.sub(" ", text)
    text = _INLINE_MATH.sub(" x ", text)
    return len(text.split())


def tier_minutes(chapter: dict[str, Any], tier: str) -> int | None:
    loaded = chapter["tiers"].get(tier) or {}
    value = loaded.get("minutes")
    if isinstance(value, (int, float)):
        return int(value)
    return chapter["minutes"].get(tier)


# Blocks --------------------------------------------------------------------

_FENCE = re.compile(r"^\s*```")
_HEADING = re.compile(r"^#{3,6}\s+(.+?)\s*#*\s*$")
_BULLET = re.compile(r"^ {0,3}[-*+]\s+\S")
_ORDERED = re.compile(r"^ {0,3}\d{1,9}[.)]\s+\S")
_ORDERED_ONE = re.compile(r"^ {0,3}1[.)]\s+\S")


@dataclass
class Block:
    kind: str  # paragraph, list, math, table, demo, code, quote, heading
    lines: list[str] = field(default_factory=list)

    @property
    def text(self) -> str:
        return "\n".join(self.lines).strip("\n")


def _is_item(line: str) -> bool:
    return bool(_BULLET.match(line) or _ORDERED.match(line))


def _math_end(lines: list[str], start: int) -> int:
    """The line closing a display block opened at `start`, or -1.

    This follows `fenceDisplayMath` in the frontend: the block closes on the
    first line that ends in `$$`, and never across a blank line.
    """
    j = start
    while j < len(lines):
        text = lines[j].strip()
        if j == start:
            text = text[2:]
        elif not text:
            return -1
        if text.endswith("$$"):
            return j
        j += 1
    return -1


def blocks(markdown: str) -> list[Block]:
    """Splits Markdown into top-level blocks.

    This is not a full Markdown parser. It recognises the handful of block
    shapes the content contract allows, which is all the slides need, and
    anything else falls through as a paragraph.
    """
    lines = markdown.split("\n")
    out: list[Block] = []
    i = 0
    while i < len(lines):
        line = lines[i]
        stripped = line.strip()
        if not stripped:
            i += 1
            continue

        if _FENCE.match(line):
            info = stripped[3:].strip().lower()
            j = i + 1
            while j < len(lines) and not _FENCE.match(lines[j]):
                j += 1
            out.append(Block("demo" if info == "demo" else "code", lines[i : j + 1]))
            i = j + 1
            continue

        if stripped.startswith("$$"):
            end = _math_end(lines, i)
            if end >= 0:
                out.append(Block("math", lines[i : end + 1]))
                i = end + 1
                continue

        heading = _HEADING.match(line)
        if heading:
            out.append(Block("heading", [line]))
            i += 1
            continue

        if stripped.startswith("|"):
            j = i
            while j < len(lines) and lines[j].strip().startswith("|"):
                j += 1
            out.append(Block("table", lines[i:j]))
            i = j
            continue

        if stripped.startswith(">"):
            j = i
            while j < len(lines) and lines[j].strip():
                j += 1
            out.append(Block("quote", lines[i:j]))
            i = j
            continue

        if _is_item(line):
            j = i + 1
            while j < len(lines):
                if lines[j].strip():
                    if _FENCE.match(lines[j]) and not lines[j].startswith(" "):
                        break
                    if _HEADING.match(lines[j]) or lines[j].startswith("## "):
                        break
                    j += 1
                    continue
                # A blank line ends the list unless an item or an indented
                # continuation follows it.
                k = j
                while k < len(lines) and not lines[k].strip():
                    k += 1
                if k < len(lines) and (_is_item(lines[k]) or lines[k].startswith("  ")):
                    j = k
                    continue
                break
            out.append(Block("list", lines[i:j]))
            i = j
            continue

        # A paragraph runs to a blank line, or to a line that starts a block
        # of another kind, which is what CommonMark lets interrupt one.
        j = i + 1
        while j < len(lines):
            nxt = lines[j]
            s = nxt.strip()
            if (
                not s
                or _FENCE.match(nxt)
                or (s.startswith("$$") and _math_end(lines, j) >= 0)
                or _HEADING.match(nxt)
                or s.startswith(">")
                or _BULLET.match(nxt)
                or _ORDERED_ONE.match(nxt)
            ):
                break
            j += 1
        out.append(Block("paragraph", lines[i:j]))
        i = j
    return out


def list_items(block: Block) -> list[list[str]]:
    """A list's items, each with its continuation lines and nested lists."""
    indent = len(block.lines[0]) - len(block.lines[0].lstrip())
    items: list[list[str]] = []
    for line in block.lines:
        leading = len(line) - len(line.lstrip())
        if line.strip() and leading <= indent and _is_item(line):
            items.append([line])
        elif items:
            items[-1].append(line)
    for item in items:
        while item and not item[-1].strip():
            item.pop()
    return items


def split_sections(markdown: str) -> tuple[str, list[tuple[str, str]]]:
    """The text before the first `##`, and each section as `(title, body)`.

    Fences are tracked line by line here and by span in `sections`. The two
    agree on every chapter the content contract allows, which a test checks.
    """
    intro: list[str] = []
    found: list[tuple[str, list[str]]] = []
    fenced = False
    for line in markdown.split("\n"):
        if _FENCE.match(line):
            fenced = not fenced
        match = None if fenced else _H2.match(line)
        if match:
            found.append((match.group(1), []))
        elif found:
            found[-1][1].append(line)
        else:
            intro.append(line)
    return "\n".join(intro).strip(), [(t, "\n".join(b).strip()) for t, b in found]


# Condensing a section ------------------------------------------------------

KEEP = {"list", "math", "table", "demo"}
MAX_ITEMS = 6
MAX_CHARS = 900


def _chunk_items(items: list[list[str]]) -> list[list[list[str]]]:
    """A list's items in runs of at most `MAX_ITEMS` and about `MAX_CHARS`."""
    chunks: list[list[list[str]]] = []
    size = 0
    for item in items:
        length = sum(len(line) + 1 for line in item)
        if not chunks or len(chunks[-1]) >= MAX_ITEMS or (size and size + length > MAX_CHARS):
            chunks.append([])
            size = 0
        chunks[-1].append(item)
        size += length
    return chunks


def _units(section: list[Block]) -> list[tuple[str, bool]]:
    """The pieces of a section a slide keeps, each as `(markdown, starts_slide)`.

    A `###` heading becomes a bold line and travels with the first kept block
    under it, so a slide never ends on a heading. A list too long for one
    slide is cut between items, and each later piece starts a slide. An
    ordered list's later pieces keep their own numbers, so the count runs on.
    """
    units: list[tuple[str, bool]] = []
    heading: str | None = None
    for block in section:
        if block.kind == "heading":
            match = _HEADING.match(block.lines[0])
            heading = f"**{match.group(1)}**" if match else None
            continue
        if block.kind not in KEEP:
            continue
        pieces: list[tuple[str, bool]]
        if block.kind == "list":
            pieces = [
                ("\n".join(line for item in chunk for line in item), k > 0)
                for k, chunk in enumerate(_chunk_items(list_items(block)))
            ]
        else:
            pieces = [(block.text, False)]
        if heading is not None:
            first, starts = pieces[0]
            pieces[0] = (f"{heading}\n\n{first}", starts)
            heading = None
        units.extend(pieces)
    if not units:
        first = next((b for b in section if b.kind == "paragraph"), None)
        if first is not None:
            units.append((first.text, False))
    return units


def _paginate(units: list[tuple[str, bool]]) -> list[str]:
    pages: list[list[str]] = []
    size = 0
    for text, starts in units:
        if not pages or starts or (size and size + len(text) + 2 > MAX_CHARS):
            pages.append([])
            size = 0
        pages[-1].append(text)
        size += len(text) + 2
    return ["\n\n".join(page) for page in pages] or [""]


def section_slides(title: str, body: str) -> list[dict[str, str]]:
    sid = section_id(title)
    pages = _paginate(_units(blocks(body)))
    return [
        {
            "id": sid if n == 1 else f"{sid}-{n}",
            "kind": "section",
            "title": title if n == 1 else f"{title} (continued)",
            "body": page,
            "notes": body,
        }
        for n, page in enumerate(pages, start=1)
    ]


# The deck ------------------------------------------------------------------


def _first_paragraph(markdown: str) -> str:
    first = next((b for b in blocks(markdown) if b.kind == "paragraph"), None)
    return first.text if first else ""


def _indent(text: str, by: str = "   ") -> str:
    """Continuation lines of a list item, indented so they stay in the item."""
    head, *rest = text.split("\n")
    return "\n".join([head, *(by + line if line.strip() else line for line in rest)])


def _problem_slide(kind: str, index: int, problem: dict[str, Any]) -> dict[str, str]:
    body = problem["problem"]
    if problem["choices"]:
        letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
        body += "\n\n" + "\n".join(
            f"- **{letters[i % 26]}.** {_indent(choice, '  ')}"
            for i, choice in enumerate(problem["choices"])
        )
    notes = f"**Answer.** {problem['answer']}\n\n{problem['solution']}"
    if problem.get("hint"):
        notes = f"**Hint.** {problem['hint']}\n\n{notes}"
    return {
        "id": f"{kind}-{index}",
        "kind": kind,
        "title": problem["title"],
        "body": body,
        "notes": notes,
    }


def derive_deck(chapter: dict[str, Any], tier: str) -> list[dict[str, str]]:
    """One tier's slides, in teaching order. The same input gives the same ids."""
    loaded = chapter["tiers"][tier]
    slides: list[dict[str, str]] = [
        {
            "id": "title",
            "kind": "title",
            "title": chapter["title"],
            "body": f"**{curriculum.TIER_LABELS[tier]}**\n\n{chapter['question']}".strip(),
            "notes": chapter["summary"],
        }
    ]
    if chapter["builds_on"].strip():
        slides.append(
            {
                "id": "builds-on",
                "kind": "builds-on",
                "title": "Where this starts",
                "body": chapter["builds_on"].strip(),
                "notes": _first_paragraph(chapter["opening"]),
            }
        )

    _, found = split_sections(loaded["body"])
    for title, body in found:
        slides.extend(section_slides(title, body))

    questions = loaded["questions"]
    if questions:
        slides.append(
            {
                "id": "check",
                "kind": "check",
                "title": "Check yourself",
                "body": "\n".join(
                    f"{n}. {_indent(q['q'])}" for n, q in enumerate(questions, start=1)
                ),
                "notes": "\n\n".join(
                    f"**{n}.** {q['q']}\n\n{q['a']}" for n, q in enumerate(questions, start=1)
                ),
            }
        )

    for i, problem in enumerate(loaded["problems"]["classwork"]):
        slides.append(_problem_slide("classwork", i, problem))

    if chapter["leads_to"].strip():
        slides.append(
            {
                "id": "leads-to",
                "kind": "leads-to",
                "title": "Where this leads",
                "body": chapter["leads_to"].strip(),
                "notes": "",
            }
        )
    return slides


def lesson_deck(
    chapter: dict[str, Any],
    tier: str,
    hidden: list[str],
    extra: list[dict[str, Any]],
) -> list[dict[str, str]]:
    """A lesson's deck: the derived one with its extra slides placed and its hidden ones removed.

    Extras are placed before anything is hidden, so an extra slide anchored
    to a hidden slide keeps its place in the order. An extra whose anchor is
    missing, or names no slide at all, goes at the end.
    """
    deck = derive_deck(chapter, tier)
    for slide in extra:
        custom = {
            "id": str(slide.get("id", "")),
            "kind": "custom",
            "title": str(slide.get("title", "")),
            "body": str(slide.get("body", "")),
            "notes": str(slide.get("notes", "")),
        }
        after = slide.get("after")
        index = next((k for k, s in enumerate(deck) if s["id"] == after), None)
        if after is None or index is None:
            deck.append(custom)
        else:
            deck.insert(index + 1, custom)
    hide = set(hidden)
    return [s for s in deck if s["kind"] == "custom" or s["id"] not in hide]


def tier_overview(chapter: dict[str, Any], tier: str) -> dict[str, Any]:
    loaded = chapter["tiers"][tier]
    return {
        "minutes": tier_minutes(chapter, tier),
        "words": word_count(loaded["body"]),
        "sections": sections(loaded["body"]),
        "demos": demo_ids(loaded["body"]),
        "questions": len(loaded["questions"]),
        "classwork": len(loaded["problems"]["classwork"]),
        "homework": len(loaded["problems"]["homework"]),
        "slides": len(derive_deck(chapter, tier)),
    }
