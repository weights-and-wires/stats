"""The loader: section ids, deep sections, problems v2, refs, and search."""

from __future__ import annotations

import shutil
import textwrap
from collections.abc import Iterator
from pathlib import Path

import pytest
import yaml
from fastapi.testclient import TestClient

from backend.app import curriculum
from backend.app.config import get_settings
from backend.app.main import app

REPO = Path(__file__).resolve().parents[2]

# Each id was produced by running `sectionId` from frontend/src/lib/outline.ts
# under Node, so these pin the Python port to the TypeScript original.
SECTION_IDS = [
    ("Why $S^2$ divides by $n-1$", "s-why-s-2-divides-by-n-1"),
    ("When correlation is exactly $\\pm 1$", "s-when-correlation-is-exactly-pm-1"),
    ("The sample correlation coefficient and Fisher's $z$", "s-the-sample-correlation-coefficient-and-fisher-s-z"),
    ("Šidák's sharper bound under independence", "s-id-k-s-sharper-bound-under-independence"),
    ("p-values as random variables", "s-p-values-as-random-variables"),
    ("`code` and **bold** _x_", "s-code-and-bold-x"),
    ("  --Hello, World--  ", "s-hello-world"),
    ("Residuals and R²", "s-residuals-and-r"),
    ("d-separation, backdoor, and frontdoor", "s-d-separation-backdoor-and-frontdoor"),
    ("$\\hat\\theta_{\\text{MLE}}$ is consistent", "s-hattheta-text-mle-is-consistent"),
]


@pytest.mark.parametrize(("title", "expected"), SECTION_IDS)
def test_section_id_matches_typescript(title: str, expected: str) -> None:
    assert curriculum.section_id(title) == expected
    assert curriculum.deep_section_id(title) == "d-" + expected[2:]


def test_sections_ignore_fenced_headings() -> None:
    markdown = (
        "intro\n\n## First one  \n\n```python\n## not a heading\n```\n\n"
        "## Second $x$\ntext\n### Sub\n## Third\r\n"
    )
    assert [(s["id"], s["title"]) for s in curriculum.sections(markdown)] == [
        ("s-first-one", "First one"),
        ("s-second-x", "Second $x$"),
        ("s-third", "Third"),
    ]
    assert [s["id"] for s in curriculum.sections(markdown, deep=True)] == ["d-first-one", "d-second-x", "d-third"]


def test_every_chapter_has_every_tier_it_is_written_at() -> None:
    chapters = curriculum.load_chapters()
    assert len(chapters) >= 28
    for chapter in chapters:
        assert chapter["available"] == chapter["levels"]
        assert chapter["dedicated"] == (len(chapter["levels"]) < 4)
    for chapter in chapters:
        for tier in chapter["available"]:
            loaded = chapter["tiers"][tier]
            assert set(loaded["problems"]) == {"classwork", "homework", "practice"}
            assert "deep" in loaded


# A chapter of our own ----------------------------------------------------

DEEP = textwrap.dedent(
    """\
    ---
    tier: undergrad
    minutes: 20
    sources:
      - title: "Some notes"
        url: "https://example.org/notes"
    ---
    ## A zyzzyva argument

    Text with $x$.

    ```python
    ## not a heading
    ```

    ## Further reading

    - [One](https://example.org/1)
    """
)

PRACTICE = textwrap.indent(
    textwrap.dedent(
        """\
    practice:
        - title: "Pick the bound"
          type: mcq
          difficulty: 1
          style: jam
          topics: [correlation]
          problem: |
            Which is always true?
          choices: ["$|r| \\\\le 1$", "$r > 0$", "$r = 1$", "$r < 0$"]
          correct: [A]
          hint: "Cauchy-Schwarz."
          answer: "A."
          solution: |
            By Cauchy-Schwarz.
        - title: "Compute a correlation"
          type: nat
          difficulty: 2
          style: gate
          topics: [correlation, computation]
          problem: |
            Find it to two decimal places.
          numeric: { value: 0.44, tolerance: 0.005 }
          answer: "0.44"
          solution: |
            Work.
        - title: "Missing its answer"
          type: short
          problem: |
            Dropped.
          solution: |
            Dropped.
    """
    ),
    "  ",
)


def install_content(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, practice: str, deep: str) -> Path:
    """Two chapters copied from the book, with a deep file and an undergraduate pool added.

    `practice` is the YAML for `undergrad.practice`, indented under the tier.
    Returns the directory of 03-correlation.
    """
    root = tmp_path / "content"
    for slug in ("03-correlation", "04-fitting-a-line"):
        shutil.copytree(REPO / "content" / "chapters" / slug, root / "chapters" / slug)
    chapter = root / "chapters" / "03-correlation"
    (chapter / "deep").mkdir(exist_ok=True)
    for old in (chapter / "deep").iterdir():
        old.unlink()
    (chapter / "deep" / "undergrad.md").write_text(deep, encoding="utf-8")
    data = yaml.safe_load((chapter / "problems.yaml").read_text(encoding="utf-8"))
    # Whatever pools the copied file already has are replaced by ours.
    for sets in data.values():
        sets.pop("practice", None)
    data["undergrad"]["practice"] = yaml.safe_load(practice)["practice"]
    (chapter / "problems.yaml").write_text(yaml.safe_dump(data, allow_unicode=True, sort_keys=False), encoding="utf-8")
    monkeypatch.setenv("STATS_CONTENT_DIR", str(root))
    get_settings.cache_clear()
    curriculum.reload_content()
    return chapter


@pytest.fixture
def own_content(tmp_path: Path, monkeypatch: pytest.MonkeyPatch) -> Iterator[Path]:
    yield install_content(tmp_path, monkeypatch, PRACTICE, DEEP)
    curriculum.reload_content()


def test_deep_file_loads_with_its_own_ids(own_content: Path) -> None:
    chapter = curriculum.get_chapter("03-correlation")
    assert chapter is not None
    deep = chapter["tiers"]["undergrad"]["deep"]
    assert deep["minutes"] == 20
    assert deep["sources"] == [{"title": "Some notes", "url": "https://example.org/notes"}]
    assert [s["id"] for s in curriculum.deep_sections(chapter, "undergrad")] == ["d-a-zyzzyva-argument", "d-further-reading"]
    assert chapter["tiers"]["school"]["deep"] is None
    core = {s["id"] for s in curriculum.core_sections(chapter, "undergrad")}
    assert all(s["id"].startswith("s-") for s in curriculum.core_sections(chapter, "undergrad"))
    assert [s["id"] for s in curriculum.all_sections(chapter, "undergrad")][: len(core)] == [
        s["id"] for s in curriculum.core_sections(chapter, "undergrad")
    ]


def test_practice_pool_loads_with_v2_fields(own_content: Path) -> None:
    chapter = curriculum.get_chapter("03-correlation")
    assert chapter is not None
    pool = chapter["tiers"]["undergrad"]["problems"]["practice"]
    # The problem with no answer never reaches the page.
    assert [p["title"] for p in pool] == ["Pick the bound", "Compute a correlation"]
    mcq, nat = pool
    assert (mcq["type"], mcq["difficulty"], mcq["style"], mcq["topics"]) == ("mcq", 1, "jam", ["correlation"])
    assert mcq["correct"] == ["A"] and len(mcq["choices"]) == 4 and mcq["numeric"] is None
    assert nat["numeric"] == {"value": 0.44, "tolerance": 0.005} and nat["correct"] == []
    # Old problems keep working with the new fields empty.
    old = curriculum._problem({"title": "T", "problem": "P", "answer": "A", "solution": "S", "choices": ["a", "b"]})
    assert old is not None
    assert (old["type"], old["difficulty"], old["style"]) == (None, None, None)
    assert old["topics"] == [] and old["correct"] == [] and old["numeric"] is None and old["choices"] == ["a", "b"]
    # Letters that name no choice, and a malformed checked value, are dropped.
    odd = curriculum._problem(
        {"title": "T", "problem": "P", "answer": "A", "solution": "S", "type": "mcq",
         "choices": ["a", "b"], "correct": ["b", "Z"], "numeric": {"value": "x"}}
    )
    assert odd is not None and odd["correct"] == ["B"] and odd["numeric"] is None

    assert curriculum.practice_refs(chapter, "undergrad") == ["undergrad:practice:0", "undergrad:practice:1"]
    assert "undergrad:practice:1" in curriculum.all_problem_refs(chapter)
    assert all(curriculum.ref_kind(r) != "practice" for r in curriculum.problem_refs(chapter, "undergrad"))


def test_search_finds_deep_and_practice_text(own_content: Path) -> None:
    del own_content
    assert [h["tiers"] for h in curriculum.search("zyzzyva")] == [["undergrad"]]
    assert [h["slug"] for h in curriculum.search("Pick the bound")] == ["03-correlation"]


def test_chapter_route_carries_deep_and_lectures(own_content: Path, teacher: TestClient) -> None:
    del own_content
    body = teacher.get("/api/chapters/03-correlation").json()
    assert body["tiers"]["undergrad"]["deep"]["body"].startswith("## A zyzzyva argument")
    # The fixture lectures: school and undergraduate, and no postgraduate one.
    assert sorted(body["lectures"]) == ["school", "undergrad"]


def test_book_dump_leaves_deep_out(own_content: Path, tmp_path: Path) -> None:
    del own_content
    import subprocess
    import sys

    out = tmp_path / "book.json"
    subprocess.run(
        [sys.executable, str(REPO / "scripts" / "dump_book.py"), str(out)],
        check=True,
        capture_output=True,
        env={**__import__("os").environ},
    )
    import json

    chapters = json.loads(out.read_text())["chapters"]
    assert len(chapters) == 2
    for chapter in chapters:
        for loaded in chapter["tiers"].values():
            assert "deep" not in loaded
            assert "practice" not in loaded["problems"]
