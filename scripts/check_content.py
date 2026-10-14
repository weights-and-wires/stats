#!/usr/bin/env python3
"""Validates chapters against `docs/CONTENT_CONTRACT.md`.

Run it over one chapter while you write, and over everything in CI:

    python3 scripts/check_content.py 11-sampling-distributions
    python3 scripts/check_content.py

It checks the front matter, the required sections and their order, the word
counts, the demo ids against the registry the app actually loads, the banned
words, the mathematics for commands KaTeX cannot render, and the thread that
runs from each chapter to the next. It exits non-zero when anything fails.

A chapter is written at all four tiers unless its front matter has a
`levels` list, such as `[undergrad, postgrad]`. Then exactly those tier files
must exist, `minutes` names exactly those tiers, and problems and deep files
belong to those tiers only.

A chapter may also carry `problems.yaml`, the classwork, homework, and
practice pool for the school, undergraduate, and postgraduate tiers. When it
is there, the script checks the counts, the fields each problem type needs,
the letters the text names against each choice problem's `correct`, and the
same banned words and mathematics over every text field.

A chapter may also carry `deep/<tier>.md`, the "Going deeper" sections for
the web book. The script checks their front matter, their sections, their
length, and that they end with further reading.

Content still being written must not fail CI, so a tier or kind that isn't
there yet, such as a chapter with no practice pool or no deep files, is a
warning. What is there is checked in full.

`scripts/check_links.py` is the companion: it fetches every URL the chapters
and the research notes cite, because a citation pointing nowhere is worse than
no citation.
"""

from __future__ import annotations

import json
import math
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

# A chapter directory: a two-digit order prefix, an optional letter that slots
# a chapter between two numbered ones, and the slug. `22a-analysis-of-variance`
# sits between `22-the-linear-model` and `23-generalised-linear-models`.
CHAPTER_DIR = re.compile(r"(\d{2})([a-z]?)-[a-z0-9-]+")


def chapter_order(path: Path) -> tuple[int, str, str]:
    """Book order: the number, then the letter, then the name."""
    match = CHAPTER_DIR.fullmatch(path.name)
    if match is None:
        return (10**6, "", path.name)
    return (int(match.group(1)), match.group(2), path.name)


def levels_of(meta: dict) -> list[str]:
    """The tiers a chapter is written at, in tier order. No `levels` means all four.

    An invalid `levels` falls back to all four here; `check_head` reports it.
    """
    value = meta.get("levels")
    if isinstance(value, list) and value and all(isinstance(v, str) and v in TIERS for v in value):
        return [tier for tier in TIERS if tier in value]
    return list(TIERS)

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

    if "levels" in meta:
        value = meta["levels"]
        if not isinstance(value, list) or not value:
            report.error(where, f"levels must be a list of tiers drawn from {', '.join(TIERS)}")
        else:
            for item in value:
                if item not in TIERS:
                    report.error(where, f"levels names {item!r}, which is not one of {', '.join(TIERS)}")
            if len(set(map(str, value))) != len(value):
                report.error(where, "levels names a tier twice")
            elif all(item in TIERS for item in value) and list(value) != [t for t in TIERS if t in value]:
                report.error(where, f"levels must list its tiers in the order {', '.join(TIERS)}")
    levels = levels_of(meta)

    minutes = meta.get("minutes")
    if isinstance(minutes, dict):
        for tier in levels:
            if tier not in minutes:
                report.error(where, f"minutes has no entry for {tier}")
        for tier in minutes:
            if tier not in levels:
                report.error(where, f"minutes has an entry for {tier}, which levels leaves out")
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

    check_demos(report, where, body, demo_ids)

    if tier == "research":
        links = LINK.findall(body)
        if len(links) < 4:
            report.error(where, f"the research tier carries {len(links)} links, and needs four")


# The tiers that carry problems, and how many of each kind a tier holds. The
# research tier carries none. Undergraduate and postgraduate classwork and
# homework came first, so their absence is an error. The rest is new, so its
# absence is a warning until every chapter has it.
PROBLEM_TIERS = ("school", "undergrad", "postgrad")
PROBLEM_COUNTS = {"classwork": (2, 4), "homework": (4, 6), "practice": (18, 22)}
REQUIRED_PROBLEM_SETS = {("undergrad", "classwork"), ("undergrad", "homework"), ("postgrad", "classwork"), ("postgrad", "homework")}
PROBLEM_FIELDS = ("title", "problem", "answer", "solution")
PROBLEM_V2_FIELDS = ("type", "difficulty", "style", "topics")
PROBLEM_OPTIONAL = ("choices", "correct", "numeric", "hint")
PROBLEM_TYPES = ("mcq", "msq", "nat", "short", "proof")
PROBLEM_STYLES = ("cbse", "isc", "jee", "jam", "gate", "isi", "cmi", "qual", "textbook", "applied")
TOPIC = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
LETTERS = "ABCD"


def _is_number(value: object) -> bool:
    return isinstance(value, (int, float)) and not isinstance(value, bool)


def check_problem_v2(report: Report, at: str, item: dict, required: bool) -> None:
    """The fields problems v2 added. `required` is true for every new problem.

    An old problem may leave all four out. Once a problem names a type, its
    choices, letters, and checked value have to agree with it.
    """
    present = [f for f in PROBLEM_V2_FIELDS if f in item]
    if required or present:
        for field in PROBLEM_V2_FIELDS:
            if field not in item:
                report.error(at, f"has no {field}")
    kind = item.get("type")
    if "type" in item and kind not in PROBLEM_TYPES:
        report.error(at, f"type {kind!r} is not one of {', '.join(PROBLEM_TYPES)}")
    if "difficulty" in item and item["difficulty"] not in (1, 2, 3):
        report.error(at, "difficulty must be 1, 2, or 3")
    if "style" in item and item["style"] not in PROBLEM_STYLES:
        report.error(at, f"style {item['style']!r} is not one of {', '.join(PROBLEM_STYLES)}")
    if "topics" in item:
        topics = item["topics"]
        if not isinstance(topics, list) or not 1 <= len(topics) <= 4:
            report.error(at, "topics must hold one to four tags")
        else:
            for topic in topics:
                if not isinstance(topic, str) or not TOPIC.match(topic) or len(topic) > 40:
                    report.error(at, f"the topic {topic!r} is not a short kebab-case tag")

    choices = item.get("choices")
    correct = item.get("correct")
    numeric = item.get("numeric")
    if kind in ("mcq", "msq"):
        if not isinstance(choices, list) or len(choices) != 4:
            report.error(at, f"an {kind} problem needs exactly four choices")
        if not isinstance(correct, list) or not correct:
            report.error(at, f"an {kind} problem needs correct, a list of letters")
        else:
            letters = [str(c) for c in correct]
            if any(c not in LETTERS for c in letters):
                report.error(at, f"correct holds {letters}, and only A to D name a choice")
            if len(set(letters)) != len(letters):
                report.error(at, "correct names a letter twice")
            if kind == "mcq" and len(letters) != 1:
                report.error(at, "an mcq problem has exactly one correct letter; use msq for more")
        if numeric is not None:
            report.error(at, f"an {kind} problem carries numeric, which only nat uses")
    elif kind == "nat":
        if not isinstance(numeric, dict):
            report.error(at, "a nat problem needs numeric, with a value and a tolerance")
        else:
            extra = set(numeric) - {"value", "tolerance"}
            if extra:
                report.error(at, f"numeric has fields the site does not use: {sorted(extra)}")
            if not _is_number(numeric.get("value")):
                report.error(at, "numeric.value must be a number")
            if not _is_number(numeric.get("tolerance")) or numeric.get("tolerance", -1) < 0:
                report.error(at, "numeric.tolerance must be a number at least 0")
            elif _is_number(numeric.get("value")) and numeric["tolerance"] > 0:
                # The site accepts |entry - value| <= tolerance, boundary included, so a
                # value halfway between two roundings accepts both of them.
                value, tolerance = float(numeric["value"]), float(numeric["tolerance"])
                step = 2 * tolerance
                below = math.floor((value - tolerance) / step - 1e-12) * step
                accepted = [
                    below + j * step
                    for j in range(4)
                    if abs(below + j * step - value) <= tolerance + 1e-9
                ]
                if len(accepted) > 1:
                    report.error(
                        at,
                        f"numeric.value {value} sits halfway between two roundings, so both "
                        "are marked right; store the unrounded value",
                    )
        if choices is not None or correct is not None:
            report.error(at, "a nat problem carries choices or correct, which only mcq and msq use")
    elif kind in ("short", "proof"):
        for field in ("choices", "correct", "numeric"):
            if field in item:
                report.error(at, f"a {kind} problem carries {field}, which it does not use")
    else:
        # A problem from before problems v2, which may still list choices.
        if correct is not None or numeric is not None:
            report.error(at, "correct and numeric need a type")


def check_pool_mix(report: Report, where: str, items: list) -> None:
    """Warns when a practice pool leans too far one way. The targets are rough."""
    problems = [item for item in items if isinstance(item, dict)]
    if not problems:
        return
    n = len(problems)
    kinds = [item.get("type") for item in problems]
    choice = sum(1 for k in kinds if k in ("mcq", "msq")) / n
    nat = sum(1 for k in kinds if k == "nat") / n
    if not 0.2 <= choice <= 0.45:
        report.warn(where, f"{choice:.0%} of the pool is mcq or msq, against a target near 30%")
    if not 0.15 <= nat <= 0.4:
        report.warn(where, f"{nat:.0%} of the pool is nat, against a target near 25%")
    levels = [item.get("difficulty") for item in problems]
    for level, target in ((1, 0.30), (2, 0.45), (3, 0.25)):
        share = levels.count(level) / n
        if abs(share - target) > 0.15:
            report.warn(where, f"{share:.0%} of the pool is difficulty {level}, against a target near {target:.0%}")
    styles = {item.get("style") for item in problems if item.get("style")}
    if len(styles) < 3:
        report.warn(where, f"the pool uses {len(styles)} styles, and the target is at least three")


def check_choice_keys(report: Report, where: str, sets: dict) -> None:
    """Warns when multiple-choice keys pile onto one letter.

    The site labels choices A–D in file order, so a tier whose correct keys
    are almost all A is guessable. Four or more items is enough to judge.
    An even spread puts at most ceil(n/4) answers on any one letter.
    """
    letters: list[str] = []
    for items in sets.values():
        if not isinstance(items, list):
            continue
        for item in items:
            if not isinstance(item, dict) or item.get("type") != "mcq":
                continue
            correct = item.get("correct")
            if (
                isinstance(correct, list)
                and len(correct) == 1
                and isinstance(correct[0], str)
                and correct[0] in LETTERS
            ):
                letters.append(correct[0])
    count = len(letters)
    if count < 4:
        return
    ceiling = (count + 3) // 4
    top = max(letters.count(letter) for letter in LETTERS)
    if top > ceiling:
        letter = max(LETTERS, key=letters.count)
        report.warn(
            where,
            f"{top} of {count} multiple-choice keys are {letter}, "
            f"and an even spread puts at most {ceiling} on any one letter",
        )


# The letters an answer opens with: "B.", "A and D.", "B, C, and D.",
# "Choice C:", "B is false: ...", or "A, the Gumbel cdf."
_LEADING_LETTERS = re.compile(
    r"^\s*(?:\*\*)?(?:(?:Choices?|Statements?|Options?)\s+)?"
    r"(?P<letters>[A-D](?:(?:\s*,\s*(?:and\s+)?|\s+and\s+)[A-D])*)(?:\*\*)?"
    r"(?=[.;:)]|\s*$|\s+only\b|,\s+(?![A-D]\b)|\s+(?:is|are)\s+(?:true|false|correct|the\s+answer)\b)"
)
# A question that asks for the false statement, so its key is a false choice.
_ASKS_FOR_FALSE = re.compile(
    r"\b(?:[Ww]hich|[Ww]hat)\b[^.?]*?\b(?:is|are)\s+"
    r"(?:false|incorrect|not\s+(?:true|correct|valid|necessarily\s+true))\b"
    r"|\bNOT\b|\bEXCEPT\b"
)
_LETTER_LIST = r"(?:[A-D](?:\s*,\s*|\s*,?\s*and\s+))*[A-D]"
_VERDICT_LABEL = re.compile(rf"\*\*({_LETTER_LIST})\s+(?:is|are)\s+(true|false|correct|wrong)\b")
_LABEL_START = re.compile(r"\s*(?:- )?\*\*([A-D])[.)]?(?:\*\*|[ .])")
_NAMED_VERDICT = re.compile(r"\b(?:[Cc]hoice|[Ss]tatement|[Oo]ption)\s+([A-D])\s+(?:is|holds|fails)\s+(\w+)")
_RUN_IN_VERDICT = re.compile(
    r"\b(?:makes|so|answer is|key is|leaves)\s+(?:choice\s+)?([A-D])\b(?:\s+(?:is\s+)?(true|false|correct))?"
)
_DISTRACTOR_PARAGRAPH = re.compile(
    r"(?i)distractor|wrong (?:choice|answer|option)s?|other (?:choice|option)s|the others\b"
)
_SLIP_VERBS = (
    r"is|counts|uses|treats|forgets|keeps|gives|drops|assumes|comes|confuses|ignores|adds|"
    r"multiplies|divides|puts|solves|swaps|omits|misreads|reverses|squares|subtracts|takes"
)
_DISTRACTOR_LETTER = re.compile(rf"(?:^|[.:]\s+|\*\*\s*|\n-\s+|\bChoice\s+)([A-D])\s+(?:{_SLIP_VERBS})\b")
_CHOICE_SLIP = re.compile(
    r"\b[Cc]hoice\s+([A-D])\s+(?:forgets|drops|ignores|confuses|treats|assumes|misreads|swaps|omits|keeps only|reverses)\b"
)


def leading_letters(answer: str) -> set[str] | None:
    """Returns the letters an answer opens with, or None if it opens with none."""
    match = _LEADING_LETTERS.match(answer)
    return set(re.findall(r"[A-D]", match.group("letters"))) if match else None


def letter_claims(text: str) -> list[tuple[str, bool, str]]:
    """Finds the places a text calls a lettered choice true or false.

    Returns (letter, called true, snippet) triples. The patterns are
    heuristics: a bold "**B is true.**", a "**C.**" paragraph that ends in
    "True." or "False.", "Choice D is correct", "That makes C true", and a
    letter named as a slip in a paragraph about the distractors.
    """
    claims: list[tuple[str, bool, str]] = []
    for match in _VERDICT_LABEL.finditer(text):
        verdict = match.group(2) in ("true", "correct")
        claims += [(letter, verdict, match.group(0)) for letter in re.findall(r"[A-D]", match.group(1))]
    for paragraph in re.split(r"\n\s*\n|\n(?=\s*- )", text):
        label = _LABEL_START.match(paragraph)
        if not label:
            continue
        tail = re.search(r"\b(True|False)\b[^A-Za-z]*$", paragraph.strip()) or re.search(
            r"(?:^|[.]\s+)(True|False)[.:]", paragraph
        )
        if tail:
            claims.append((label.group(1), tail.group(1) == "True", paragraph.strip()[:60]))
    for match in _NAMED_VERDICT.finditer(text):
        word = match.group(2)
        if word in ("true", "correct", "right", "holds"):
            claims.append((match.group(1), True, match.group(0)))
        elif word in ("false", "wrong", "incorrect", "fails"):
            claims.append((match.group(1), False, match.group(0)))
    for match in _RUN_IN_VERDICT.finditer(text):
        if match.group(2) is None and not re.search(r"answer is|key is", match.group(0)):
            continue
        claims.append((match.group(1), (match.group(2) or "true") in ("true", "correct"), match.group(0)))
    for paragraph in re.split(r"\n\s*\n", text):
        if _DISTRACTOR_PARAGRAPH.search(paragraph):
            claims += [(m.group(1), False, m.group(0).strip()) for m in _DISTRACTOR_LETTER.finditer(paragraph)]
    claims += [(m.group(1), False, m.group(0)) for m in _CHOICE_SLIP.finditer(text)]
    return claims


def check_choice_letters(report: Report, at: str, item: dict) -> None:
    """Flags lettered references that disagree with `correct`.

    Choices can be reordered after the text is written, so a solution may
    still name the letters from before. If the answer opens with letters
    that differ from `correct`, the check reports an error. Letters that the
    hint, answer, or solution call true or false against `correct` raise a
    warning, because those patterns are heuristics.
    """
    if item.get("type") not in ("mcq", "msq"):
        return
    correct = item.get("correct")
    if not isinstance(correct, list) or not all(isinstance(c, str) for c in correct):
        return
    keys = set(correct)
    answer = str(item.get("answer", ""))
    named = leading_letters(answer)
    if named is not None and named != keys:
        report.error(
            at,
            f"the answer opens with {', '.join(sorted(named))}, but correct is "
            f"{', '.join(correct)}; update the letters in the text to the current choice order",
        )
    # In a "which is false?" question, the keyed choice is the false one.
    asks_for_false = bool(_ASKS_FOR_FALSE.search(str(item.get("problem", ""))))
    for field in ("hint", "answer", "solution"):
        for letter, called_true, snippet in letter_claims(str(item.get(field, ""))):
            if called_true != ((letter in keys) != asks_for_false):
                verdict = "true" if called_true else "false"
                report.warn(
                    at,
                    f"the {field} calls {letter} {verdict} ({snippet!r}), but correct is "
                    f"{', '.join(correct)}; check the letter references",
                )


def check_parsed_escapes(report: Report, where: str, value: object, at: str = "") -> None:
    """Flags a string that YAML itself turned into a control character.

    In a double-quoted YAML string, `"\\to"` parses as a tab followed by "o",
    so the file looks clean while the page shows a broken formula.
    """
    if isinstance(value, dict):
        for key, item in value.items():
            check_parsed_escapes(report, where, item, f"{at}.{key}" if at else str(key))
    elif isinstance(value, list):
        for index, item in enumerate(value):
            check_parsed_escapes(report, where, item, f"{at}[{index}]")
    elif isinstance(value, str) and re.search(r"[\x00-\x08\t\x0b-\x0d\x0e-\x1f]", value):
        report.error(
            where,
            f"{at} holds a tab or control character after parsing; in a double-quoted "
            "string write each backslash twice, or use a block scalar",
        )


def check_problems(report: Report, directory: Path, levels: list[str] | tuple[str, ...] = TIERS) -> None:
    """Checks `problems.yaml`, which is optional.

    Only the tiers in `levels` that carry problems may have an entry.
    """
    where = f"{directory.name}/problems.yaml"
    path = directory / "problems.yaml"
    if not path.is_file():
        return

    try:
        data = yaml.safe_load(path.read_text())
    except yaml.YAMLError as exc:
        report.error(where, f"is not valid YAML: {exc}")
        return
    check_parsed_escapes(report, where, data)
    if not isinstance(data, dict):
        report.error(where, "must be a mapping of tier to classwork, homework, and practice")
        return

    for tier in data:
        if tier not in PROBLEM_TIERS:
            report.error(where, f"{tier!r} is not a tier that carries problems")
        elif tier not in levels:
            report.error(where, f"{tier!r} has problems, but the chapter's levels leave it out")

    for tier in (t for t in PROBLEM_TIERS if t in levels):
        sets = data.get(tier)
        if sets is None:
            if tier == "school":
                report.warn(where, "there is no school entry yet")
            else:
                report.error(where, f"there is no {tier} entry")
            continue
        if not isinstance(sets, dict):
            report.error(where, f"{tier} must be a mapping of kind to problems")
            continue
        for kind in sets:
            if kind not in PROBLEM_COUNTS:
                report.error(where, f"{tier}.{kind} is not a kind of problem: use classwork, homework, or practice")
        for kind, (low, high) in PROBLEM_COUNTS.items():
            items = sets.get(kind)
            if items is None:
                if (tier, kind) in REQUIRED_PROBLEM_SETS:
                    report.error(where, f"{tier}.{kind} must hold between {low} and {high} problems")
                else:
                    report.warn(where, f"{tier}.{kind} is not written yet")
                continue
            if not isinstance(items, list) or not low <= len(items) <= high:
                count = len(items) if isinstance(items, list) else "no"
                report.error(where, f"{tier}.{kind} holds {count} problems, and must hold {low} to {high}")
                if not isinstance(items, list):
                    continue
            # Every practice problem, and every school problem, is new, so it
            # carries the problems v2 fields.
            required = kind == "practice" or tier == "school"
            for i, item in enumerate(items, start=1):
                at = f"{where} {tier}.{kind}[{i}]"
                check_problem(report, at, kind, item, required)
            if kind == "practice":
                check_pool_mix(report, f"{where} {tier}.practice", items)
        check_choice_keys(report, f"{where} {tier}", sets)


def check_problem(report: Report, at: str, kind: str, item: object, required: bool) -> None:
    if not isinstance(item, dict):
        report.error(at, "is not a mapping")
        return
    for field in PROBLEM_FIELDS:
        if not isinstance(item.get(field), str) or not item[field].strip():
            report.error(at, f"has no {field}")
    extra = set(item) - set(PROBLEM_FIELDS) - set(PROBLEM_V2_FIELDS) - set(PROBLEM_OPTIONAL)
    if extra:
        report.error(at, f"has fields the site does not render: {sorted(extra)}")
    if "hint" in item and (not isinstance(item["hint"], str) or not item["hint"].strip()):
        report.error(at, "has an empty hint")
    if kind == "classwork" and "hint" in item:
        report.error(at, "carries a hint, and only homework and practice do")
    choices = item.get("choices")
    if choices is not None and (
        not isinstance(choices, list)
        or not 2 <= len(choices) <= 5
        or not all(isinstance(c, str) and c.strip() for c in choices)
    ):
        report.error(at, "choices must be two to five non-empty strings")
    check_problem_v2(report, at, item, required)
    check_choice_letters(report, at, item)
    title = str(item.get("title", ""))
    if len(title) > 80:
        report.error(at, f"the title is {len(title)} characters, over the 80 limit")
    if len(str(item.get("solution", "")).split()) < 30:
        report.warn(at, "the solution is very short")
    choice_list = choices if isinstance(choices, list) else []
    text = "\n\n".join(
        str(item.get(f, "")) for f in ("problem", "hint", "answer", "solution")
    ) + "\n\n" + "\n\n".join(str(c) for c in choice_list)
    check_banned(report, at, text + "\n\n" + title)
    for field in ("title", "problem", "hint", "answer", "solution"):
        if field in item:
            check_katex(report, f"{at}.{field}", str(item[field]))
    for c, choice in enumerate(choice_list, start=1):
        check_katex(report, f"{at}.choices[{c}]", str(choice))


# Deep files ----------------------------------------------------------------

DEEP_WORDS: dict[str, tuple[int, int]] = {
    "school": (1200, 2200),
    "undergrad": (1800, 3200),
    "postgrad": (2000, 3500),
    "research": (1500, 3000),
}
DEEP_SECTIONS = (3, 7)
FURTHER_READING = "Further reading"
FURTHER_LINKS = (3, 6)
CHAPTER_LINK = re.compile(r"\]\(/(?:book|chapters)/([^)#\s]+)")


def _slug(text: str) -> str:
    """The slug the reader turns a heading into, as in frontend/src/lib/outline.ts."""
    text = re.sub(r"[`*_$\\]", "", text.lower())
    return re.sub(r"^-+|-+$", "", re.sub(r"[^a-z0-9]+", "-", text))


def check_deep(
    report: Report,
    directory: Path,
    demo_ids: set[str],
    chapter_slugs: set[str],
    levels: list[str] | tuple[str, ...] = TIERS,
) -> None:
    """Checks `deep/<tier>.md`, the "Going deeper" sections, which are optional.

    Only the tiers in `levels` may have a deep file.
    """
    folder = directory / "deep"
    if not folder.is_dir():
        report.warn(directory.name, "there is no deep/ directory yet")
        return
    for path in sorted(folder.iterdir()):
        if path.suffix != ".md" or path.stem not in TIERS:
            report.error(f"{directory.name}/deep/{path.name}", "is not a tier's deep file")
        elif path.stem not in levels:
            report.error(f"{directory.name}/deep/{path.name}", "is a deep file for a tier the chapter's levels leave out")
    missing = [tier for tier in levels if not (folder / f"{tier}.md").is_file()]
    if missing:
        report.warn(f"{directory.name}/deep", f"has no file yet for {', '.join(missing)}")

    for tier in levels:
        path = folder / f"{tier}.md"
        if not path.is_file():
            continue
        where = f"{directory.name}/deep/{tier}.md"
        post = frontmatter.load(path)
        meta = dict(post.metadata)
        body = post.content

        if meta.get("tier") != tier:
            report.error(where, f"the front matter says tier {meta.get('tier')!r}")
        minutes = meta.get("minutes")
        if not isinstance(minutes, int) or isinstance(minutes, bool) or minutes <= 0:
            report.error(where, "minutes must be a whole number of minutes")
        sources = meta.get("sources")
        if not isinstance(sources, list) or not sources:
            report.error(where, "the front matter has no sources")
        else:
            for i, source in enumerate(sources, start=1):
                if not isinstance(source, dict) or not str(source.get("title", "")).strip():
                    report.error(where, f"source {i} needs a title")
                elif not re.match(r"^https?://", str(source.get("url", ""))):
                    report.error(where, f"source {i} needs a url starting https://")
        extra = set(meta) - {"tier", "minutes", "sources"}
        if extra:
            report.error(where, f"the front matter has fields the site does not use: {sorted(extra)}")

        found = sections_of(body)
        low, high = DEEP_SECTIONS
        if not low <= len(found) <= high:
            report.error(where, f"holds {len(found)} ## sections, and must hold {low} to {high}")
        if len({_slug(t) for t in found}) != len(found):
            report.error(where, "two ## headings give the same section id")
        core_path = directory / f"{tier}.md"
        if core_path.is_file():
            core = {_slug(t) for t in sections_of(frontmatter.load(core_path).content)}
            for title in found:
                if _slug(title) in core:
                    report.error(where, f"the heading {title!r} repeats a heading in {tier}.md")
        if not found or found[-1] != FURTHER_READING:
            report.error(where, f"the last section must be '## {FURTHER_READING}'")
        else:
            reading = FENCE.sub("", body).split(f"## {FURTHER_READING}", 1)[-1]
            links = len(LINK.findall(reading))
            lo, hi = FURTHER_LINKS
            if not lo <= links <= hi:
                report.error(where, f"further reading holds {links} links, and must hold {lo} to {hi}")

        words = prose_words(body)
        low, high = DEEP_WORDS[tier]
        if words < low:
            report.error(where, f"the body is {words} words, under the {low} minimum")
        elif words > high:
            report.warn(where, f"the body is {words} words, over the {high} target")

        check_banned(report, where, body)
        check_katex(report, where, body)
        check_demos(report, where, body, demo_ids)
        for slug in CHAPTER_LINK.findall(body):
            if slug not in chapter_slugs:
                report.error(where, f"links to /book/{slug}, and there is no such chapter")


def check_demos(report: Report, where: str, body: str, demo_ids: set[str]) -> None:
    demos = DEMO_BLOCK.findall(body)
    if len(demos) > 2:
        report.error(where, f"{len(demos)} demos in one file, and the limit is two")
    for block in demos:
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


def check_thread(report: Report, heads: list[tuple[str, dict]]) -> None:
    """The first chapter inherits nothing and the last hands on nothing.

    The thread runs through the whole book in order, whatever levels each
    chapter is written at, so every chapter between the first and the last
    needs both lines.
    """
    for index, (name, meta) in enumerate(heads):
        where = f"{name}/chapter.md"
        if index > 0 and not str(meta.get("builds_on", "")).strip():
            report.error(where, "builds_on is empty, and the thread breaks here")
        if index < len(heads) - 1 and not str(meta.get("leads_to", "")).strip():
            report.error(where, "leads_to is empty, and the thread breaks here")


# A backslash that a tool read as an escape turns `\frac` into a form feed and
# `\right` into a carriage return. KaTeX then fails on the page, so a control
# character anywhere in a chapter file is an error. Tabs and newlines are fine.
_CONTROL = re.compile(r"[\x00-\x08\x0b-\x0d\x0e-\x1f]")


def check_control_characters(report: Report, directory: Path) -> None:
    for path in sorted(directory.rglob("*")):
        if path.suffix not in (".md", ".yaml") or not path.is_file():
            continue
        for number, line in enumerate(path.read_text().split("\n"), start=1):
            match = _CONTROL.search(line)
            if match:
                where = f"{path.relative_to(CHAPTERS)}:{number}"
                report.error(
                    where,
                    f"control character {match.group()!r}; a backslash escape was probably lost",
                )


def check_chapter(
    report: Report,
    directory: Path,
    demo_ids: set[str],
    chapter_slugs: set[str],
    heads: list[tuple[str, dict]],
) -> None:
    """Checks one chapter directory, everything but the thread across chapters."""
    if not CHAPTER_DIR.fullmatch(directory.name):
        report.error(directory.name, "the directory name is not NN-slug or NNa-slug")
    head = check_head(report, directory, demo_ids)
    heads.append((directory.name, head))
    levels = levels_of(head)
    for tier in levels:
        check_tier(report, directory, tier, head, demo_ids)
    for tier in TIERS:
        if tier not in levels and (directory / f"{tier}.md").is_file():
            report.error(directory.name, f"there is a {tier}.md, but the chapter's levels leave {tier} out")
    check_problems(report, directory, levels)
    check_deep(report, directory, demo_ids, chapter_slugs, levels)
    check_control_characters(report, directory)


def main() -> int:
    if not CHAPTERS.is_dir():
        print("There is no content/chapters directory yet.")
        return 1

    wanted = sys.argv[1] if len(sys.argv) > 1 else None
    directories = sorted((p for p in CHAPTERS.iterdir() if p.is_dir()), key=chapter_order)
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
    chapter_slugs = {p.name for p in CHAPTERS.iterdir() if p.is_dir()}

    for directory in directories:
        check_chapter(report, directory, demo_ids, chapter_slugs, heads)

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
