#!/usr/bin/env python3
"""Validates chapters against `docs/CONTENT_CONTRACT.md`.

Run it over one chapter while you write, and over everything in CI:

    python3 scripts/check_content.py 11-sampling-distributions
    python3 scripts/check_content.py

It checks the front matter, the required sections and their order, the word
counts, the demo ids against the registry the app actually loads, the banned
words, the mathematics for commands KaTeX cannot render, and the thread that
runs from each chapter to the next. It exits non-zero when anything fails.

A chapter may also carry `problems.yaml`, the classwork and homework for the
undergraduate and postgraduate tiers. When it is there, the same banned-word
and mathematics checks run over every problem, answer, and solution in it.

`scripts/check_links.py` is the companion: it fetches every URL the chapters
and the research notes cite, because a citation pointing nowhere is worse than
no citation.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

try:
    import frontmatter
    import yaml
except ImportError:  # pragma: no cover - the message is the point
    sys.exit("Install the dependencies first: pip install -r backend/requirements.txt")

REPO = Path(__file__).resolve().parents[1]
CHAPTERS = REPO / "content" / "chapters"
REGISTRY = REPO / "frontend" / "src" / "demos" / "index.ts"

TIERS = ("school", "undergrad", "postgrad", "research")

REQUIRED_HEAD_FIELDS = (
    "title",
    "slug",
    "part",
    "question",
    "summary",
    "builds_on",
    "leads_to",
    "minutes",
)

# The sections each tier must carry, in this order. A tier may add `##`
# sections of its own between them, but these must appear and must not swap.
REQUIRED_SECTIONS: dict[str, tuple[str, ...]] = {
    "school": (
        "The idea",
        "The formulas you need",
        "A worked example",
        "Common mistakes",
        "Stepping up",
    ),
    "undergrad": (
        "What you already know",
        "Assumptions and when they fail",
        "A worked example",
        "Stepping up",
    ),
    "postgrad": (
        "What you already know",
        "Where the conditions bite",
        "Stepping up",
    ),
    "research": (
        "What is settled",
        "Open questions",
        "How to think about this",
        "In modern machine learning",
        "Where to start reading",
    ),
}

WORD_RANGE: dict[str, tuple[int, int]] = {
    "school": (700, 1400),
    "undergrad": (900, 1700),
    "postgrad": (900, 1700),
    "research": (800, 1600),
}

BANNED = (
    "simply",
    "just ",
    "easily",
    "obviously",
    "note that",
    "e.g.",
    "i.e.",
    "etc.",
    "of course",
    "clearly",
    "currently",
    "state of the art",
    "recently",
)

# Words that rot, checked only at the start of a word so "clearly" does not
# match "unclearly" and "just " does not match "justify".
BANNED_PATTERNS = tuple(
    re.compile(rf"(?<![a-z]){re.escape(word)}", re.IGNORECASE) for word in BANNED
)

# Commands KaTeX does not implement. Each one renders as red error text on the
# page rather than failing loudly at build time, so it gets caught here.
# `\argmin` and `\argmax` are LaTeX habits that KaTeX has no macro for; the
# contract points at `\operatorname*{arg\,min}` instead.
KATEX_UNSUPPORTED = (
    r"\begin{align}",
    r"\begin{align*}",
    r"\begin{equation}",
    r"\begin{eqnarray}",
    r"\begin{split}",
    r"\begin{multline}",
    r"\begin{gather}",
    r"\eqref",
    r"\label{",
    r"\ref{",
    r"\mathscr",
    r"\mathbbm",
    r"\bm{",
    r"\require",
    r"\argmin",
    r"\argmax",
    r"\nicefrac",
    r"\intertext",
)

FENCE = re.compile(r"```.*?```", re.DOTALL)
DISPLAY_MATH = re.compile(r"\$\$.*?\$\$", re.DOTALL)
INLINE_MATH = re.compile(r"\$[^$\n]+\$")
DEMO_BLOCK = re.compile(r"```demo\s*\n(.*?)```", re.DOTALL)
HEADING = re.compile(r"^(#{1,6})\s+(.+?)\s*$", re.MULTILINE)
LINK = re.compile(r"\]\((https?://[^)]+)\)")


class Report:
    def __init__(self) -> None:
        self.errors: list[str] = []
        self.warnings: list[str] = []

    def error(self, where: str, message: str) -> None:
        self.errors.append(f"{where}: {message}")

    def warn(self, where: str, message: str) -> None:
        self.warnings.append(f"{where}: {message}")


def registry_ids() -> set[str]:
    """The demo ids the app can actually render."""
    if not REGISTRY.is_file():
        return set()
    text = REGISTRY.read_text()
    # Each entry in DEMOS is `"id": {`, which is specific enough not to catch
    # the type declarations above it.
    return set(re.findall(r'^\s*"([a-z0-9-]+)":\s*\{', text, re.MULTILINE))


def prose_words(body: str) -> int:
    """Words in the prose, with code, mathematics, and demo blocks removed."""
    text = FENCE.sub(" ", body)
    text = DISPLAY_MATH.sub(" ", text)
    text = INLINE_MATH.sub(" x ", text)
    return len(text.split())


def sections_of(body: str) -> list[str]:
    """Every `##` heading, in order, ignoring anything inside a fence."""
    stripped = FENCE.sub("", body)
    return [m.group(2) for m in HEADING.finditer(stripped) if len(m.group(1)) == 2]


def check_banned(report: Report, where: str, body: str) -> None:
    text = FENCE.sub(" ", body)
    for pattern in BANNED_PATTERNS:
        found = pattern.search(text)
        if found:
            line = text[: found.start()].count("\n") + 1
            report.error(where, f"line {line} uses the banned phrase {found.group(0)!r}")


def check_katex(report: Report, where: str, body: str) -> None:
    """Catches mathematics the renderer cannot draw.

    KaTeX reports an unknown command by printing it in red inside the page, and
    `throwOnError` is off so nothing else complains. An unbalanced delimiter is
    worse: it swallows the prose after it into a formula.
    """
    text = FENCE.sub("", body)

    for command in KATEX_UNSUPPORTED:
        index = text.find(command)
        if index != -1:
            line = text[:index].count("\n") + 1
            report.error(where, f"line {line} uses {command!r}, which KaTeX cannot render")

    if text.count("$$") % 2 != 0:
        report.error(where, "an odd number of $$ delimiters, so a display formula is unclosed")

    # Inline delimiters, counted after the display ones are removed. A dollar
    # meant as currency has to be escaped, which the contract asks for anyway.
    inline = DISPLAY_MATH.sub("", text).count("$") - DISPLAY_MATH.sub("", text).count("\\$")
    if inline % 2 != 0:
        report.error(where, "an odd number of $ delimiters, so an inline formula is unclosed")

    # A wrapped line inside inline maths that starts with `- `, `+ `, or `1. `
    # is a list item to Markdown. The formula breaks in two and the dollar
    # signs after it pair up across the prose.
    inside = False
    for number, line in enumerate(body.split("\n"), start=1):
        if not line.strip() or line.lstrip().startswith(("```", "$$")):
            inside = False
            continue
        if inside and re.match(r"\s*([-+*]|\d+[.)])\s", line):
            report.error(
                where,
                f"line {number} starts with {line.split()[0]!r} inside inline maths, which Markdown "
                "reads as a list item; rewrap it so the formula starts on the line",
            )
        if line.replace("\\$", "").replace("$$", "").count("$") % 2 == 1:
            inside = not inside


def check_mappings(report: Report, where: str, meta: dict) -> None:
    """Catches the YAML colon trap before it blanks a page."""
    for key, value in meta.items():
        if isinstance(value, list):
            for item in value:
                if isinstance(item, dict) and key != "questions":
                    report.error(
                        where,
                        f"{key} holds a mapping, which means an unquoted colon: {item}",
                    )


def check_head(report: Report, directory: Path, demo_ids: set[str]) -> dict:
    where = f"{directory.name}/chapter.md"
    path = directory / "chapter.md"
    if not path.is_file():
        report.error(directory.name, "there is no chapter.md")
        return {}

    post = frontmatter.load(path)
    meta = dict(post.metadata)
    check_mappings(report, where, meta)

    for field in REQUIRED_HEAD_FIELDS:
        if field not in meta:
            report.error(where, f"the front matter has no {field}")
        # The first chapter inherits nothing and the last hands nothing on, so
        # an empty thread line is legal here. `check_thread` is what decides
        # whether this particular chapter is allowed one.
        elif field not in ("builds_on", "leads_to") and meta[field] in (None, "", [], {}):
            report.error(where, f"the front matter has no {field}")

    slug = str(meta.get("slug", ""))
    if slug and slug != directory.name:
        report.error(where, f"slug {slug!r} does not match the directory name")

    question = str(meta.get("question", ""))
    if question and not question.rstrip().endswith("?"):
        report.error(where, "question does not end with a question mark")

    summary = str(meta.get("summary", ""))
    if len(summary) > 140:
        report.error(where, f"summary is {len(summary)} characters, over the 140 limit")

    minutes = meta.get("minutes")
    if isinstance(minutes, dict):
        for tier in TIERS:
            if tier not in minutes:
                report.error(where, f"minutes has no entry for {tier}")
    elif minutes is not None:
        report.error(where, "minutes must be a mapping of tier to whole minutes")

    body = post.content.strip()
    if HEADING.search(FENCE.sub("", body)):
        report.error(where, "the shared opening carries a heading, and it must not")
    words = prose_words(body)
    if not 150 <= words <= 480:
        report.error(where, f"the shared opening is {words} words, outside 150 to 480")
    check_banned(report, where, body)
    check_katex(report, where, body)
    for block in DEMO_BLOCK.findall(body):
        report.error(where, "the shared opening holds a demo, which belongs in a tier")
        del block

    del demo_ids
    return meta


def check_tier(
    report: Report, directory: Path, tier: str, head: dict, demo_ids: set[str]
) -> None:
    where = f"{directory.name}/{tier}.md"
    path = directory / f"{tier}.md"
    if not path.is_file():
        report.error(directory.name, f"there is no {tier}.md")
        return

    post = frontmatter.load(path)
    meta = dict(post.metadata)
    body = post.content
    check_mappings(report, where, meta)

    if meta.get("tier") != tier:
        report.error(where, f"the front matter says tier {meta.get('tier')!r}")

    head_minutes = head.get("minutes")
    if isinstance(head_minutes, dict) and meta.get("minutes") != head_minutes.get(tier):
        report.error(
            where,
            f"minutes is {meta.get('minutes')} but chapter.md says {head_minutes.get(tier)}",
        )

    sources = meta.get("sources")
    if not isinstance(sources, list) or not sources:
        report.error(where, "the front matter has no sources")

    questions = meta.get("questions")
    if not isinstance(questions, list) or not 3 <= len(questions) <= 5:
        report.error(where, "questions must hold between three and five entries")
    else:
        for i, item in enumerate(questions, start=1):
            if not isinstance(item, dict) or not item.get("q") or not item.get("a"):
                report.error(where, f"question {i} is missing its q or its a")
            elif len(str(item["a"]).split()) < 12:
                report.warn(where, f"the answer to question {i} is very short")

    found = sections_of(body)
    if HEADING.search(FENCE.sub("", body)) and body.lstrip().startswith("#"):
        report.error(where, "the body opens with a heading, and it must open with a paragraph")

    wanted = REQUIRED_SECTIONS[tier]
    position = 0
    for name in wanted:
        if name not in found[position:]:
            if name in found:
                report.error(where, f"the section {name!r} is out of order")
            else:
                report.error(where, f"the section {name!r} is missing")
        else:
            position = found.index(name, position) + 1

    if "Check yourself" in found:
        report.error(where, "Check yourself is rendered from the front matter, not written")

    low, high = WORD_RANGE[tier]
    words = prose_words(body)
    if words < low:
        report.error(where, f"the body is {words} words, under the {low} minimum")
    elif words > high:
        report.warn(where, f"the body is {words} words, over the {high} target")

    check_banned(report, where, body)
    check_katex(report, where, body)

    demos = DEMO_BLOCK.findall(body)
    if len(demos) > 2:
        report.error(where, f"{len(demos)} demos in one tier, and the limit is two")
    for block in demos:
        import json

        try:
            parsed = json.loads(block)
        except json.JSONDecodeError as exc:
            report.error(where, f"a demo block is not valid JSON: {exc}")
            continue
        demo_id = parsed.get("id")
        if demo_id not in demo_ids:
            report.error(where, f"there is no demo called {demo_id!r}")
        if not parsed.get("caption"):
            report.error(where, f"the demo {demo_id!r} has no caption")

    if tier == "research":
        links = LINK.findall(body)
        if len(links) < 4:
            report.error(where, f"the research tier carries {len(links)} links, and needs four")


# The tiers that carry classwork and homework, and how many of each a tier
# holds. The problem sets they are modelled on sit between a first course and
# a graduate sequence, so the school and research tiers carry none.
PROBLEM_TIERS = ("undergrad", "postgrad")
PROBLEM_COUNTS = {"classwork": (2, 4), "homework": (4, 6)}
PROBLEM_FIELDS = ("title", "problem", "answer", "solution")


def check_problems(report: Report, directory: Path) -> None:
    """Checks `problems.yaml`, which is optional."""
    where = f"{directory.name}/problems.yaml"
    path = directory / "problems.yaml"
    if not path.is_file():
        return

    try:
        data = yaml.safe_load(path.read_text())
    except yaml.YAMLError as exc:
        report.error(where, f"is not valid YAML: {exc}")
        return
    if not isinstance(data, dict):
        report.error(where, "must be a mapping of tier to classwork and homework")
        return

    for tier in data:
        if tier not in PROBLEM_TIERS:
            report.error(where, f"{tier!r} is not a tier that carries problems")

    for tier in PROBLEM_TIERS:
        sets = data.get(tier)
        if not isinstance(sets, dict):
            report.error(where, f"there is no {tier} entry")
            continue
        for kind, (low, high) in PROBLEM_COUNTS.items():
            items = sets.get(kind)
            if not isinstance(items, list) or not low <= len(items) <= high:
                report.error(where, f"{tier}.{kind} must hold between {low} and {high} problems")
                continue
            for i, item in enumerate(items, start=1):
                at = f"{where} {tier}.{kind}[{i}]"
                if not isinstance(item, dict):
                    report.error(at, "is not a mapping")
                    continue
                for field in PROBLEM_FIELDS:
                    if not isinstance(item.get(field), str) or not item[field].strip():
                        report.error(at, f"has no {field}")
                extra = set(item) - set(PROBLEM_FIELDS) - {"choices", "hint"}
                if extra:
                    report.error(at, f"has fields the site does not render: {sorted(extra)}")
                if "hint" in item and (not isinstance(item["hint"], str) or not item["hint"].strip()):
                    report.error(at, "has an empty hint")
                if kind == "classwork" and "hint" in item:
                    report.error(at, "carries a hint, and only homework does")
                choices = item.get("choices")
                if choices is not None and (
                    not isinstance(choices, list)
                    or not 2 <= len(choices) <= 5
                    or not all(isinstance(c, str) and c.strip() for c in choices)
                ):
                    report.error(at, "choices must be two to five non-empty strings")
                title = str(item.get("title", ""))
                if len(title) > 80:
                    report.error(at, f"the title is {len(title)} characters, over the 80 limit")
                if len(str(item.get("solution", "")).split()) < 30:
                    report.warn(at, "the solution is very short")
                text = "\n\n".join(
                    str(item.get(f, "")) for f in ("problem", "hint", "answer", "solution")
                ) + "\n\n" + "\n\n".join(str(c) for c in (choices or []))
                check_banned(report, at, text + "\n\n" + title)
                for field in ("problem", "hint", "answer", "solution"):
                    if field in item:
                        check_katex(report, f"{at}.{field}", str(item[field]))
                for c, choice in enumerate(choices or [], start=1):
                    check_katex(report, f"{at}.choices[{c}]", str(choice))


def check_thread(report: Report, heads: list[tuple[str, dict]]) -> None:
    """The first chapter inherits nothing and the last hands on nothing."""
    for index, (name, meta) in enumerate(heads):
        where = f"{name}/chapter.md"
        if index > 0 and not str(meta.get("builds_on", "")).strip():
            report.error(where, "builds_on is empty, and the thread breaks here")
        if index < len(heads) - 1 and not str(meta.get("leads_to", "")).strip():
            report.error(where, "leads_to is empty, and the thread breaks here")


def main() -> int:
    if not CHAPTERS.is_dir():
        print("There is no content/chapters directory yet.")
        return 1

    wanted = sys.argv[1] if len(sys.argv) > 1 else None
    directories = sorted(p for p in CHAPTERS.iterdir() if p.is_dir())
    if wanted:
        directories = [p for p in directories if p.name == wanted]
        if not directories:
            print(f"No chapter called {wanted}.")
            return 1

    demo_ids = registry_ids()
    if not demo_ids:
        print("Warning: the demo registry gave no ids, so demo blocks go unchecked.")

    report = Report()
    heads: list[tuple[str, dict]] = []

    for directory in directories:
        if not re.fullmatch(r"\d{2}-[a-z0-9-]+", directory.name):
            report.error(directory.name, "the directory name is not NN-slug")
        head = check_head(report, directory, demo_ids)
        heads.append((directory.name, head))
        for tier in TIERS:
            check_tier(report, directory, tier, head, demo_ids)
        check_problems(report, directory)

    if not wanted:
        check_thread(report, heads)

    for warning in report.warnings:
        print(f"warn  {warning}")
    for error in report.errors:
        print(f"FAIL  {error}")

    checked = len(directories)
    if report.errors:
        print(f"\n{len(report.errors)} problems across {checked} chapters.")
        return 1
    print(f"\n{checked} chapters pass, with {len(report.warnings)} warnings.")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
