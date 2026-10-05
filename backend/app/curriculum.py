"""Loads chapters from `content/chapters/`.

A chapter is one directory holding `chapter.md`, which carries the front matter
for the whole chapter and the shared opening, and four tier files named after
the tiers. It may also hold `problems.yaml`, the classwork, homework, and
practice pool for the school, undergraduate, and postgraduate tiers, and a
`deep/` directory with one "Going deeper" file per tier. The format is
specified in `docs/CONTENT_CONTRACT.md`.

This module also names the parts of a chapter that lessons and progress refer
to: section ids, which must match the ids the reader puts on the page, and
problem refs. The id helpers are ports of `frontend/src/lib/outline.ts`, and
the two must change together.

Everything is read once and cached. `reload_content` clears the cache, which is
what you want while you are writing.
"""

from __future__ import annotations

import json
import re
from functools import lru_cache
from pathlib import Path
from typing import Any

import frontmatter
import yaml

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


# Section ids ---------------------------------------------------------------

# Ports of `slugify`, `withoutCode`, and `sections` in
# frontend/src/lib/outline.ts. They must agree character for character,
# because a lesson stores the ids and the reader scrolls to them. JavaScript's
# `.` stops at `\r`, `\u2028`, and `\u2029`, so the heading pattern does too.
_SLUG_STRIP = re.compile(r"[`*_$\\]")
_SLUG_JOIN = re.compile(r"[^a-z0-9]+")
_SLUG_TRIM = re.compile(r"^-+|-+$")
_CODE_SPAN = re.compile(r"```[\s\S]*?```")
_H2 = re.compile(r"^## ([^\r\n\u2028\u2029]+?)\s*$")

# A core section's id starts `s-` and a deep section's id starts `d-`, so the
# same heading in both files can never give two sections one id.
CORE_PREFIX = "s"
DEEP_PREFIX = "d"


def slugify(text: str) -> str:
    text = _SLUG_STRIP.sub("", text.lower())
    return _SLUG_TRIM.sub("", _SLUG_JOIN.sub("-", text))


def section_id(title: str, prefix: str = CORE_PREFIX) -> str:
    return f"{prefix}-{slugify(title)}"


def deep_section_id(title: str) -> str:
    return section_id(title, DEEP_PREFIX)


def sections(markdown: str, deep: bool = False) -> list[dict[str, str]]:
    """Every `##` section, as `{id, title}`, ignoring anything inside a fence."""
    prefix = DEEP_PREFIX if deep else CORE_PREFIX
    out: list[dict[str, str]] = []
    for line in _CODE_SPAN.sub("", markdown).split("\n"):
        match = _H2.match(line)
        if match:
            out.append({"id": section_id(match.group(1), prefix), "title": match.group(1)})
    return out


def core_sections(chapter: dict[str, Any], tier: str) -> list[dict[str, str]]:
    loaded = chapter["tiers"].get(tier)
    return sections(loaded["body"]) if loaded else []


def deep_sections(chapter: dict[str, Any], tier: str) -> list[dict[str, str]]:
    loaded = chapter["tiers"].get(tier)
    deep = loaded.get("deep") if loaded else None
    return sections(deep["body"], deep=True) if deep else []


def all_sections(chapter: dict[str, Any], tier: str) -> list[dict[str, str]]:
    """A tier's core sections, then its deep ones."""
    return core_sections(chapter, tier) + deep_sections(chapter, tier)


# Problem refs --------------------------------------------------------------


def problem_refs(
    chapter: dict[str, Any], tier: str, kinds: tuple[str, ...] = ("classwork", "homework")
) -> list[str]:
    """One tier's problems of some kinds, as `"{tier}:{kind}:{index}"` refs.

    The default is classwork and homework, which is what a lesson that names
    no problems sets. The practice pool is `practice_refs`.
    """
    loaded = chapter["tiers"].get(tier)
    if loaded is None:
        return []
    return [f"{tier}:{kind}:{i}" for kind in kinds for i in range(len(loaded["problems"][kind]))]


def practice_refs(chapter: dict[str, Any], tier: str) -> list[str]:
    return problem_refs(chapter, tier, ("practice",))


def all_problem_refs(chapter: dict[str, Any]) -> set[str]:
    return {
        ref for tier in chapter["available"] for ref in problem_refs(chapter, tier, PROBLEM_KINDS)
    }


def ref_kind(ref: str) -> str:
    """The kind a ref names, such as `practice`, or an empty string."""
    parts = ref.split(":")
    return parts[1] if len(parts) == 3 else ""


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


# Loading -------------------------------------------------------------------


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


# Problems ------------------------------------------------------------------

# The kinds a tier's problems come in, in the order the reader shows them.
# Classwork and homework are the set pieces. Practice is the pool a reader
# draws from five at a time, and a teacher picks from for a lesson.
PROBLEM_KINDS = ("classwork", "homework", "practice")
CORE_KINDS = ("classwork", "homework")
PROBLEM_TIERS = ("school", "undergrad", "postgrad")
PROBLEM_TYPES = ("mcq", "msq", "nat", "short", "proof")
PROBLEM_STYLES = ("cbse", "isc", "jee", "jam", "gate", "isi", "cmi", "qual", "textbook", "applied")
LETTERS = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"


def _text(value: Any) -> str | None:
    if isinstance(value, (int, float)) and not isinstance(value, bool):
        value = str(value)
    return value.strip() if isinstance(value, str) and value.strip() else None


def _numeric(value: Any) -> dict[str, float] | None:
    """A `nat` problem's checked value, or nothing when it is malformed."""
    if not isinstance(value, dict):
        return None
    number, tolerance = value.get("value"), value.get("tolerance", 0)
    ok = all(isinstance(v, (int, float)) and not isinstance(v, bool) for v in (number, tolerance))
    if not ok or tolerance < 0:
        return None
    return {"value": float(number), "tolerance": float(tolerance)}


def _problem(item: Any) -> dict[str, Any] | None:
    """One problem in the shape the API serves, or nothing when a part is missing.

    A problem the reader cannot finish, because its answer or its working is
    absent, is worse than no problem, so it never reaches the page. The fields
    that problems v2 added are optional here, and come out as null or empty
    when a problem predates them. `scripts/check_content.py` is what insists
    on them for new problems.
    """
    if not isinstance(item, dict):
        return None
    fields = {f: _text(item.get(f)) for f in ("title", "problem", "answer", "solution")}
    if not all(fields.values()):
        return None
    problem: dict[str, Any] = dict(fields)
    problem["hint"] = _text(item.get("hint"))
    choices = item.get("choices")
    problem["choices"] = [str(c).strip() for c in choices] if isinstance(choices, list) else []
    kind = item.get("type")
    problem["type"] = kind if kind in PROBLEM_TYPES else None
    difficulty = item.get("difficulty")
    problem["difficulty"] = difficulty if difficulty in (1, 2, 3) else None
    style = item.get("style")
    problem["style"] = style if style in PROBLEM_STYLES else None
    topics = item.get("topics")
    problem["topics"] = [str(t).strip() for t in topics if str(t).strip()] if isinstance(topics, list) else []
    correct = item.get("correct")
    if isinstance(correct, str):
        correct = [correct]
    letters = LETTERS[: len(problem["choices"])]
    problem["correct"] = (
        sorted({str(c).strip().upper() for c in correct} & set(letters))
        if isinstance(correct, list) and problem["choices"]
        else []
    )
    problem["numeric"] = _numeric(item.get("numeric"))
    return problem


def _problems(value: Any) -> dict[str, list[dict[str, Any]]]:
    """One tier's classwork, homework, and practice pool."""
    out: dict[str, list[dict[str, Any]]] = {kind: [] for kind in PROBLEM_KINDS}
    if not isinstance(value, dict):
        return out
    for kind in PROBLEM_KINDS:
        items = value.get(kind)
        if not isinstance(items, list):
            continue
        # Refs are stored by index, so a dropped problem shifts every ref
        # after it. `scripts/check_content.py` fails on a problem missing a
        # part, so on content that passes CI this list matches the file.
        for item in items:
            problem = _problem(item)
            if problem is not None:
                out[kind].append(problem)
    return out


def _load_problems(directory: Path) -> dict[str, Any]:
    """The chapter's `problems.yaml`, keyed by tier, or nothing when it is absent."""
    path = directory / "problems.yaml"
    if not path.is_file():
        return {}
    data = yaml.safe_load(path.read_text(encoding="utf-8"))
    return data if isinstance(data, dict) else {}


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


def _deep_sources(value: Any) -> list[dict[str, str]]:
    """A deep file's sources, each a title with an optional link."""
    if not isinstance(value, list):
        return []
    out: list[dict[str, str]] = []
    for item in value:
        if isinstance(item, dict) and _text(item.get("title")):
            out.append({"title": str(item["title"]).strip(), "url": _text(item.get("url")) or ""})
        elif isinstance(item, str) and item.strip():
            out.append({"title": item.strip(), "url": ""})
    return out


def _load_deep(directory: Path, tier: str) -> dict[str, Any] | None:
    """A tier's "Going deeper" file, `deep/<tier>.md`, or nothing when it is absent.

    It renders in the web book after the core body. The PDF build leaves it out.
    """
    path = directory / "deep" / f"{tier}.md"
    if not path.is_file():
        return None
    post = frontmatter.load(path)
    meta = dict(post.metadata)
    minutes = meta.get("minutes")
    return {
        "minutes": int(minutes) if isinstance(minutes, (int, float)) else None,
        "sources": _deep_sources(meta.get("sources", [])),
        "body": post.content,
    }


def _load_tier(
    directory: Path, tier: str, problems: dict[str, Any]
) -> dict[str, Any] | None:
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
        "problems": _problems(problems.get(tier)),
        "body": post.content,
        "deep": _load_deep(directory, tier),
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

        problems = _load_problems(directory)
        tiers = {}
        for tier in TIERS:
            loaded = _load_tier(directory, tier, problems)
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
            worked = " ".join(
                problem["title"] + " " + problem["problem"] + " " + " ".join(problem["topics"])
                for kind in PROBLEM_KINDS
                for problem in loaded["problems"][kind]
            )
            deep = loaded["deep"]["body"] if loaded.get("deep") else ""
            text = f"{shared} {loaded['body']} {deep} {worked}".lower()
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
    from . import decks

    load_chapters.cache_clear()
    decks.reload_decks()
