"""The content validator's rules for problems v2 and deep files."""

from __future__ import annotations

import importlib.util
import textwrap
from pathlib import Path
from types import ModuleType

import pytest
import yaml

REPO = Path(__file__).resolve().parents[2]


def load_checker() -> ModuleType:
    spec = importlib.util.spec_from_file_location("check_content", REPO / "scripts" / "check_content.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(module)
    return module


check = load_checker()

SOLUTION = "Every step of the working, written out in full so a reader can follow it from the data to the result. " * 2


def problem(**fields: object) -> dict:
    base = {"title": "A title", "problem": "Find $x$.", "answer": "$x = 1$.", "solution": SOLUTION}
    return {**base, **fields}


def v2(kind: str, **fields: object) -> dict:
    extra: dict[str, object] = {"type": kind, "difficulty": 2, "style": "jam", "topics": ["correlation"]}
    if kind in ("mcq", "msq"):
        extra.update(choices=["$1$", "$2$", "$3$", "$4$"], correct=["B"] if kind == "mcq" else ["A", "C"])
    if kind == "nat":
        extra.update(numeric={"value": 0.5, "tolerance": 0.01})
    return problem(**{**extra, **fields})


def run_problems(tmp_path: Path, data: dict) -> "check.Report":
    directory = tmp_path / "01-x"
    directory.mkdir(exist_ok=True)
    (directory / "problems.yaml").write_text(yaml.safe_dump(data, sort_keys=False))
    report = check.Report()
    check.check_problems(report, directory)
    return report


def full_tier(pool: int = 20) -> dict:
    kinds = ["mcq", "msq", "nat", "nat", "short", "short", "proof", "mcq", "nat", "short"]
    return {
        "classwork": [problem(), problem()],
        "homework": [problem(hint="Start here.") for _ in range(4)],
        "practice": [
            v2(kinds[i % len(kinds)], difficulty=(1, 2, 2, 3)[i % 4], style=("jam", "gate", "isi")[i % 3])
            for i in range(pool)
        ],
    }


def test_a_complete_file_passes(tmp_path: Path) -> None:
    report = run_problems(tmp_path, {tier: full_tier() for tier in ("school", "undergrad", "postgrad")})
    # The school tier's classwork and homework are new, so they need the v2 fields.
    assert any("school.classwork[1]: has no type" in e for e in report.errors)
    data = {tier: full_tier() for tier in ("school", "undergrad", "postgrad")}
    data["school"]["classwork"] = [v2("short"), v2("nat")]
    data["school"]["homework"] = [v2("mcq", hint="Start here.") for _ in range(4)]
    report = run_problems(tmp_path, data)
    assert report.errors == []


def test_mcq_keys_warn_when_one_letter_dominates(tmp_path: Path) -> None:
    def tier_with(practice: list) -> dict:
        tier = full_tier(pool=0)
        tier["practice"] = practice
        return tier

    quiet = tier_with([v2("short") for _ in range(18)])
    report = run_problems(
        tmp_path,
        {"undergrad": tier_with([v2("mcq", correct=["A"]) for _ in range(4)]), "postgrad": quiet},
    )
    assert any("4 of 4 multiple-choice keys are A" in w for w in report.warnings)

    report = run_problems(
        tmp_path,
        {
            "undergrad": tier_with([v2("mcq", correct=[letter]) for letter in "ABCD"]),
            "postgrad": quiet,
        },
    )
    assert not any("multiple-choice keys" in w for w in report.warnings)


def test_missing_new_tiers_and_kinds_only_warn(tmp_path: Path) -> None:
    tier = full_tier()
    del tier["practice"]
    report = run_problems(tmp_path, {"undergrad": tier, "postgrad": dict(tier)})
    assert report.errors == []
    assert any("no school entry" in w for w in report.warnings)
    assert any("undergrad.practice is not written yet" in w for w in report.warnings)
    # The old tiers' classwork and homework stay required.
    del tier["homework"]
    report = run_problems(tmp_path, {"undergrad": tier, "postgrad": tier})
    assert any("undergrad.homework must hold" in e for e in report.errors)


@pytest.mark.parametrize(
    ("item", "message"),
    [
        (v2("mcq", correct=["A", "B"]), "exactly one correct letter"),
        (v2("msq", correct=["E"]), "only A to D name a choice"),
        (v2("mcq", choices=["1", "2", "3"]), "exactly four choices"),
        (v2("mcq", correct=None), "needs correct"),
        (v2("nat", numeric={"value": "half", "tolerance": 0.1}), "numeric.value must be a number"),
        (v2("nat", numeric={"value": 1, "tolerance": -1}), "tolerance must be a number at least 0"),
        (v2("nat", numeric=None), "needs numeric"),
        (v2("short", choices=["a", "b"]), "carries choices"),
        (v2("proof", numeric={"value": 1, "tolerance": 0}), "carries numeric"),
        (v2("short", style="olympiad"), "style 'olympiad'"),
        (v2("short", difficulty=4), "difficulty must be 1, 2, or 3"),
        (v2("short", topics=["Not Kebab"]), "kebab-case"),
        (v2("short", topics=[]), "one to four tags"),
        (v2("essay"), "type 'essay'"),
        (v2("short", problem="Compute $\\argmax_x f$."), "KaTeX cannot render"),
        (v2("short", title="Odd $x"), "unclosed"),
        (v2("short", hint="This is obviously true."), "banned phrase"),
        (v2("short", source="copied"), "does not render"),
    ],
)
def test_practice_problem_rules(tmp_path: Path, item: dict, message: str) -> None:
    tier = full_tier()
    tier["practice"][0] = {k: v for k, v in item.items() if v is not None}
    report = run_problems(tmp_path, {"undergrad": tier, "postgrad": full_tier()})
    assert any(message in e for e in report.errors), report.errors


def test_pool_counts_and_type_required(tmp_path: Path) -> None:
    tier = full_tier(pool=12)
    tier["practice"].append(problem())
    report = run_problems(tmp_path, {"undergrad": tier, "postgrad": full_tier()})
    assert any("undergrad.practice holds 13 problems, and must hold 18 to 22" in e for e in report.errors)
    assert any("undergrad.practice[13]: has no type" in e for e in report.errors)
    assert any("'research' is not a tier" in e for e in run_problems(tmp_path, {"research": {}}).errors)


def test_an_old_problem_with_a_type_is_checked_too(tmp_path: Path) -> None:
    tier = full_tier()
    tier["homework"][0] = problem(type="mcq", choices=["a", "b", "c", "d"])
    report = run_problems(tmp_path, {"undergrad": tier, "postgrad": full_tier()})
    assert any("homework[1]: has no difficulty" in e for e in report.errors)
    assert any("homework[1]: an mcq problem needs correct" in e for e in report.errors)


# Deep files ----------------------------------------------------------------

WORDS = " ".join(["Prose that explains the idea with care."] * 60)


def deep_file(sections: list[str], tier: str = "school", links: int = 3, **meta: object) -> str:
    head = {"tier": tier, "minutes": 20, "sources": [{"title": "Notes", "url": "https://example.org"}], **meta}
    body = "\n\n".join(f"## {title}\n\n{WORDS}" for title in sections)
    reading = "\n".join(f"- [Link {i}](https://example.org/{i}) says what it gives you." for i in range(links))
    return f"---\n{yaml.safe_dump(head)}---\n{body}\n\n{reading}\n"


def run_deep(tmp_path: Path, files: dict[str, str], core: str = "## The idea\n\nText.\n") -> "check.Report":
    directory = tmp_path / "01-x"
    (directory / "deep").mkdir(parents=True, exist_ok=True)
    (directory / "school.md").write_text(f"---\ntier: school\n---\n{core}")
    for name, text in files.items():
        (directory / "deep" / name).write_text(text)
    report = check.Report()
    check.check_deep(report, directory, {"clt-sampler"}, {"01-x", "02-y"})
    return report


def test_a_good_deep_file_passes(tmp_path: Path) -> None:
    report = run_deep(tmp_path, {"school.md": deep_file(["A proof", "A second example", "Further reading"])})
    assert report.errors == []
    assert any("no file yet for undergrad" in w for w in report.warnings)


@pytest.mark.parametrize(
    ("text", "message"),
    [
        (deep_file(["A proof", "Further reading"]), "holds 2 ## sections"),
        (deep_file(["A", "B", "C", "D", "E", "F", "G", "Further reading"]), "holds 8 ## sections"),
        (deep_file(["A proof", "Further reading", "After"]), "last section must be"),
        (deep_file(["The idea", "A proof", "Further reading"]), "repeats a heading in school.md"),
        (deep_file(["A proof", "B proof", "Further reading"], links=2), "holds 2 links"),
        (deep_file(["A proof", "B proof", "Further reading"], tier="undergrad"), "says tier 'undergrad'"),
        (deep_file(["A proof", "B proof", "Further reading"], minutes="soon"), "whole number of minutes"),
        (deep_file(["A proof", "B proof", "Further reading"], sources=["Just a title"]), "source 1 needs a title"),
        (deep_file(["A proof", "B proof", "Further reading"], extra=1), "does not use"),
        (deep_file(["A proof", "B proof", "Further reading"]).replace("with care", "with obviously care", 1), "banned"),
        (
            deep_file(["A proof", "B proof", "Further reading"]).replace(
                "## B proof", '## B proof\n\n```demo\n{ "id": "nope", "caption": "x" }\n```'
            ),
            "no demo called 'nope'",
        ),
        (deep_file(["A proof", "B proof", "Further reading"]).replace("care.", "care [see](/book/09-z).", 1), "no such chapter"),
    ],
)
def test_deep_rules(tmp_path: Path, text: str, message: str) -> None:
    report = run_deep(tmp_path, {"school.md": text})
    assert any(message in e for e in report.errors), report.errors


def test_deep_length_and_stray_files(tmp_path: Path) -> None:
    short = textwrap.dedent(
        """\
        ---
        tier: school
        minutes: 5
        sources:
          - title: Notes
            url: https://example.org
        ---
        ## A proof

        Short.

        ## B proof

        Short.

        ## Further reading

        - [One](https://example.org/1)
        - [Two](https://example.org/2)
        - [Three](https://example.org/3)
        """
    )
    report = run_deep(tmp_path, {"school.md": short, "notes.txt": "stray"})
    assert any("under the 1200 minimum" in e for e in report.errors)
    assert any("notes.txt: is not a tier's deep file" in e for e in report.errors)
    long = deep_file(["A proof", "B proof", "C proof", "D proof", "E proof", "F proof", "Further reading"])
    assert any("over the 2200 target" in w for w in run_deep(tmp_path, {"school.md": long}).warnings)



def test_choice_letters_must_match_correct(tmp_path: Path) -> None:
    def run(item: dict) -> "check.Report":
        tier = full_tier()
        tier["practice"][0] = item
        return run_problems(tmp_path, {"undergrad": tier, "postgrad": full_tier()})

    # Choices reordered after the text was written: the answer names the old keys.
    report = run(v2("msq", correct=["A", "D"], answer="A and B.\n"))
    assert any("the answer opens with A, B, but correct is A, D" in e for e in report.errors)
    report = run(v2("mcq", correct=["C"], answer="B. The variance is 8.25."))
    assert any("the answer opens with B, but correct is C" in e for e in report.errors)

    # The solution's verdicts are heuristics, so they only warn.
    stale = v2("mcq", correct=["A"], answer="A. It holds.", solution=SOLUTION + "\n\n**B is true.** It holds.")
    report = run(stale)
    assert report.errors == []
    assert any("the solution calls B true" in w for w in report.warnings)
    report = run(v2("mcq", correct=["D"], answer="D.", solution=SOLUTION + "\n\nThat makes C true."))
    assert any("the solution calls C true" in w for w in report.warnings)
    distractors = "**The distractors.** A is the independent case. B counts too many terms."
    report = run(v2("mcq", correct=["A"], answer="A.", solution=SOLUTION + "\n\n" + distractors))
    assert any("the solution calls A false" in w for w in report.warnings)

    # Consistent text, an answer that opens with an article, and a question
    # that asks for the false statement all pass quietly.
    good = v2(
        "msq",
        correct=["B", "C"],
        answer="B and C.",
        solution=SOLUTION + "\n\n**B is true.** Yes.\n\n**A is false.** No.\n\n**D.** It fails. False.",
    )
    for item in (
        good,
        v2("mcq", correct=["B"], answer="A statistic uses only the data."),
        v2("mcq", correct=["D"], problem="Which statement is false?", answer="D is false: it fails.",
           solution=SOLUTION + "\n\n**A is true.** Yes.\n\n**D is false.** No."),
    ):
        report = run(item)
        assert not any("correct is" in m for m in report.errors + report.warnings), report.warnings
