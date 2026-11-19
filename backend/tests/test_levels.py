"""Chapters written at some levels only, and slugs with a letter after the number.

The fixture book in `fixtures/levels/` has seven chapters. Four are written at
every level. `02a-design-of-experiments` is written for undergraduates and
postgraduates, and carries a stray `school.md` that its `levels` leave out.
`02b-index-numbers` is school only, and `03a-conformal-prediction` is research
only. `10-tenth` checks that the order is numeric, not alphabetical.
"""

from __future__ import annotations

import importlib.util
import json
import shutil
import subprocess
import sys
from collections.abc import Iterator
from pathlib import Path
from types import ModuleType

import pytest
from fastapi.testclient import TestClient

from backend.app import curriculum, decks
from backend.app.config import get_settings
from backend.app.main import app

REPO = Path(__file__).resolve().parents[2]
FIXTURE = Path(__file__).parent / "fixtures" / "levels"
DEDICATED = "02a-design-of-experiments"
ORDER = [
    "01-first",
    "02-second",
    "02a-design-of-experiments",
    "02b-index-numbers",
    "03-third",
    "03a-conformal-prediction",
    "10-tenth",
]


@pytest.fixture
def book(monkeypatch: pytest.MonkeyPatch) -> Iterator[None]:
    monkeypatch.setenv("STATS_CONTENT_DIR", str(FIXTURE))
    monkeypatch.setattr(decks, "_slides_dir", lambda: FIXTURE / "slides")
    get_settings.cache_clear()
    curriculum.reload_content()
    yield
    get_settings.cache_clear()
    curriculum.reload_content()


def by_slug() -> dict[str, dict]:
    return {chapter["slug"]: chapter for chapter in curriculum.load_chapters()}


# Loading and order -----------------------------------------------------------


def test_order_puts_a_lettered_chapter_after_its_number(book: None) -> None:
    assert [chapter["slug"] for chapter in curriculum.load_chapters()] == ORDER
    assert sorted(reversed(ORDER), key=curriculum.chapter_sort_key) == ORDER
    assert curriculum.chapter_number("02a-design-of-experiments") == "2a"
    assert curriculum.chapter_number("10-tenth") == "10"


def test_levels_and_dedicated(book: None) -> None:
    chapters = by_slug()
    assert chapters["01-first"]["levels"] == list(curriculum.TIERS)
    assert chapters["01-first"]["dedicated"] is False
    dedicated = chapters[DEDICATED]
    assert dedicated["levels"] == dedicated["available"] == ["undergrad", "postgrad"]
    assert dedicated["dedicated"] is True
    # The stray school file is never read.
    assert sorted(dedicated["tiers"]) == ["postgrad", "undergrad"]
    assert dedicated["minutes"] == {"undergrad": 15, "postgrad": 20}
    assert chapters["02b-index-numbers"]["levels"] == ["school"]
    assert chapters["03a-conformal-prediction"]["levels"] == ["research"]


def test_parse_levels() -> None:
    assert curriculum.parse_levels(None) == list(curriculum.TIERS)
    assert curriculum.parse_levels(["postgrad", "undergrad"]) == ["undergrad", "postgrad"]
    for bad in ([], ["masters"], "undergrad", ["school", "school"], [1]):
        assert curriculum.parse_levels(bad) is None


def test_nav_counts_only_the_chapters_at_each_tier(book: None) -> None:
    chapter = curriculum.get_chapter(DEDICATED)
    assert chapter is not None
    # The whole-book fields stay as they were.
    assert (chapter["index"], chapter["count"]) == (3, 7)
    assert chapter["prev"]["slug"] == "02-second" and chapter["next"]["slug"] == "02b-index-numbers"
    assert sorted(chapter["nav"]) == ["postgrad", "undergrad"]
    undergrad = chapter["nav"]["undergrad"]
    assert (undergrad["index"], undergrad["count"]) == (3, 5)
    assert undergrad["prev"]["slug"] == "02-second"
    # 02b is school only, so an undergraduate goes straight on to 03.
    assert undergrad["next"] == {"slug": "03-third", "title": "Third"}

    second = curriculum.get_chapter("02-second")
    assert second is not None
    assert second["nav"]["school"]["next"]["slug"] == "02b-index-numbers"
    assert second["nav"]["undergrad"]["next"]["slug"] == DEDICATED
    assert second["nav"]["research"]["next"]["slug"] == "03-third"
    assert second["nav"]["school"]["count"] == 5
    assert second["nav"]["research"]["count"] == 5

    last = curriculum.get_chapter("10-tenth")
    assert last is not None
    assert last["nav"]["research"]["prev"]["slug"] == "03a-conformal-prediction"
    assert last["nav"]["school"]["next"] is None
    assert curriculum.tier_nav(DEDICATED, "school") is None


def test_nearest_tier_prefers_the_level_above(book: None) -> None:
    chapters = by_slug()
    dedicated = chapters[DEDICATED]
    assert curriculum.nearest_tier(dedicated, "school") == "undergrad"
    assert curriculum.nearest_tier(dedicated, "research") == "postgrad"
    assert curriculum.nearest_tier(dedicated, "postgrad") == "postgrad"
    assert curriculum.nearest_tier(chapters["02b-index-numbers"], "research") == "school"
    assert curriculum.nearest_tier(chapters["03a-conformal-prediction"], "school") == "research"


# The API -----------------------------------------------------------------------


def test_contents_and_chapter_routes(book: None, teacher: TestClient) -> None:
    client = teacher
    parts = client.get("/api/chapters").json()["parts"]
    listed = {c["slug"]: c for part in parts for c in part["chapters"]}
    assert list(listed) == ORDER
    assert listed[DEDICATED]["levels"] == ["undergrad", "postgrad"]
    assert listed[DEDICATED]["dedicated"] is True
    assert listed["01-first"]["dedicated"] is False

    body = client.get(f"/api/chapters/{DEDICATED}").json()
    assert sorted(body["tiers"]) == ["postgrad", "undergrad"]
    assert body["nav"]["undergrad"]["count"] == 5
    # No lecture and no student slides, and the payload says so with empty maps.
    assert body["lectures"] == {}
    assert body["slides"] == {}

    slides = client.get(f"/api/chapters/{DEDICATED}/slides", params={"tier": "undergrad"})
    assert slides.status_code == 200
    assert slides.json()["slides"] == [] and slides.json()["lecture"] is None
    assert client.get(f"/api/chapters/{DEDICATED}/slides", params={"tier": "school"}).status_code == 404

    hits = client.get("/api/search", params={"q": "design"}).json()["hits"]
    assert [h["slug"] for h in hits] == [DEDICATED]
    assert client.get("/api/lectures").status_code == 200


def test_teacher_views_cover_only_the_levels(book: None, teacher: TestClient) -> None:
    decks_by_tier = teacher.get(f"/api/teach/chapters/{DEDICATED}/slides").json()["slides"]
    assert sorted(decks_by_tier) == ["postgrad", "undergrad"]
    counts = teacher.get("/api/teach/slides").json()["slides"]
    assert {(c["slug"], c["tier"]) for c in counts} == {(DEDICATED, "undergrad"), (DEDICATED, "postgrad")}

    overview = teacher.get("/api/teach/overview").json()
    chapters = {c["slug"]: c for c in overview["chapters"]}
    assert sorted(chapters[DEDICATED]["tiers"]) == ["postgrad", "undergrad"]
    assert overview["totals"]["chapters"] == 7
    assert teacher.get("/api/teach/book").status_code == 200

    cls = teacher.post("/api/classes", json={"name": "Levels", "default_tier": "school"}).json()
    # The class reads at school level, so a lesson on the dedicated chapter
    # opens at the level above, and an explicit missing tier is refused.
    lesson = teacher.post(f"/api/classes/{cls['id']}/lessons", json={"chapter_slug": DEDICATED})
    assert lesson.status_code == 201, lesson.text
    assert lesson.json()["tier"] == "undergrad"
    refused = teacher.post(f"/api/classes/{cls['id']}/lessons", json={"chapter_slug": DEDICATED, "tier": "school"})
    assert refused.status_code == 422
    research = teacher.post(f"/api/classes/{cls['id']}/lessons", json={"chapter_slug": "03a-conformal-prediction"})
    assert research.json()["tier"] == "research"


def test_book_dump_carries_levels(book: None, tmp_path: Path) -> None:
    out = tmp_path / "book.json"
    subprocess.run(
        [sys.executable, str(REPO / "scripts" / "dump_book.py"), str(out)],
        check=True,
        capture_output=True,
        env={**__import__("os").environ, "STATS_CONTENT_DIR": str(FIXTURE)},
    )
    chapters = {c["slug"]: c for c in json.loads(out.read_text())["chapters"]}
    assert list(chapters) == ORDER
    assert chapters[DEDICATED]["levels"] == ["undergrad", "postgrad"]
    assert sorted(chapters[DEDICATED]["tiers"]) == ["postgrad", "undergrad"]


# The validators ------------------------------------------------------------


def load_script(name: str) -> ModuleType:
    spec = importlib.util.spec_from_file_location(name, REPO / "scripts" / f"{name}.py")
    assert spec and spec.loader
    module = importlib.util.module_from_spec(spec)
    sys.modules[name] = module
    spec.loader.exec_module(module)
    return module


check = load_script("check_content")

WORD = "sample"
MINUTES = {"school": 10, "undergrad": 15, "postgrad": 20, "research": 25}


def prose(words: int) -> str:
    """Filler prose of a given length, in short paragraphs."""
    sentence = "The " + " ".join([WORD] * 9) + "."
    return "\n\n".join([sentence] * (words // 10 + 1))


def tier_file(tier: str) -> str:
    low, _ = check.WORD_RANGE[tier]
    per = low // len(check.REQUIRED_SECTIONS[tier]) + 20
    body = prose(60) + "\n\n" + "\n\n".join(f"## {name}\n\n{prose(per)}" for name in check.REQUIRED_SECTIONS[tier])
    if tier == "research":
        body += "\n\n" + "\n".join(f"- [Paper {i}](https://example.org/{i})" for i in range(4))
    questions = "\n".join(
        f'  - q: "Question {i}?"\n    a: "{" ".join([WORD] * 14)}."' for i in range(3)
    )
    return f'---\ntier: {tier}\nminutes: {MINUTES[tier]}\nsources:\n  - "A book"\nquestions:\n{questions}\n---\n\n{body}\n'


def write_chapter(root: Path, name: str, levels: list[str] | None, extra: str = "") -> Path:
    directory = root / name
    directory.mkdir(parents=True)
    tiers = levels or list(check.TIERS)
    minutes = "".join(f"  {t}: {MINUTES[t]}\n" for t in tiers)
    head_levels = f"levels: [{', '.join(levels)}]\n" if levels is not None else ""
    (directory / "chapter.md").write_text(
        f'---\ntitle: A chapter\nslug: {name}\npart: "Part 1 — Start"\nquestion: "Does it pass?"\n'
        f'summary: It passes.\nbuilds_on: "Before."\nleads_to: "After."\n{head_levels}{extra}minutes:\n{minutes}---\n\n'
        f"{prose(200)}\n"
    )
    for tier in tiers:
        (directory / f"{tier}.md").write_text(tier_file(tier))
    return directory


def run_chapter(directory: Path) -> "check.Report":
    report = check.Report()
    check.check_chapter(report, directory, set(), {directory.name}, [])
    return report


def test_a_dedicated_lettered_chapter_passes(tmp_path: Path) -> None:
    report = run_chapter(write_chapter(tmp_path, "22a-analysis-of-variance", ["undergrad", "postgrad"]))
    assert report.errors == []
    # A chapter without levels still needs all four tiers, and passes with them.
    report = run_chapter(write_chapter(tmp_path, "22-the-linear-model", None))
    assert report.errors == []


def test_a_tier_listed_in_levels_must_have_its_file(tmp_path: Path) -> None:
    directory = write_chapter(tmp_path, "22a-x", ["undergrad", "postgrad"])
    (directory / "postgrad.md").unlink()
    assert any("there is no postgrad.md" in e for e in run_chapter(directory).errors)


def test_a_tier_file_outside_levels_is_refused(tmp_path: Path) -> None:
    directory = write_chapter(tmp_path, "22a-x", ["undergrad", "postgrad"])
    (directory / "school.md").write_text(tier_file("school"))
    errors = run_chapter(directory).errors
    assert any("there is a school.md, but the chapter's levels leave school out" in e for e in errors), errors


@pytest.mark.parametrize(
    ("levels", "message"),
    [
        ("levels: [masters]\n", "levels names 'masters'"),
        ("levels: []\n", "levels must be a list"),
        ("levels: undergrad\n", "levels must be a list"),
        ("levels: [postgrad, undergrad]\n", "in the order"),
        ("levels: [undergrad, undergrad]\n", "names a tier twice"),
    ],
)
def test_a_bad_levels_value_is_refused(tmp_path: Path, levels: str, message: str) -> None:
    directory = write_chapter(tmp_path, "22a-x", None)
    head = directory / "chapter.md"
    head.write_text(head.read_text().replace("minutes:\n", f"{levels}minutes:\n", 1))
    errors = run_chapter(directory).errors
    assert any(message in e for e in errors), errors


def test_minutes_problems_and_deep_follow_levels(tmp_path: Path) -> None:
    directory = write_chapter(tmp_path, "22a-x", ["undergrad", "postgrad"])
    head = directory / "chapter.md"
    head.write_text(head.read_text().replace("minutes:\n", "minutes:\n  research: 9\n", 1))
    (directory / "problems.yaml").write_text("school:\n  classwork: []\n")
    (directory / "deep").mkdir()
    (directory / "deep" / "research.md").write_text("---\ntier: research\n---\n")
    errors = run_chapter(directory).errors
    assert any("minutes has an entry for research, which levels leaves out" in e for e in errors), errors
    assert any("'school' has problems, but the chapter's levels leave it out" in e for e in errors), errors
    assert any("deep/research.md: is a deep file for a tier the chapter's levels leave out" in e for e in errors)
    # Undergraduate and postgraduate problems are still required on their own levels.
    assert any("there is no undergrad entry" in e for e in errors), errors
    # A minutes entry missing for a listed level is an error too.
    head.write_text(head.read_text().replace("  postgrad: 20\n", ""))
    assert any("minutes has no entry for postgrad" in e for e in run_chapter(directory).errors)


def test_a_school_only_chapter_needs_no_undergrad_problems(tmp_path: Path) -> None:
    directory = write_chapter(tmp_path, "05a-index-numbers", ["school"])
    (directory / "problems.yaml").write_text("{}\n")
    report = run_chapter(directory)
    assert report.errors == []
    assert any("no school entry" in w for w in report.warnings)


@pytest.mark.parametrize("name", ["22-x", "22a-x", "05b-index-numbers"])
def test_directory_names_that_pass(tmp_path: Path, name: str) -> None:
    assert not any("directory name" in e for e in run_chapter(write_chapter(tmp_path, name, None)).errors)


@pytest.mark.parametrize("name", ["2-x", "22ab-x", "22A-x", "x-22"])
def test_directory_names_that_fail(tmp_path: Path, name: str) -> None:
    errors = run_chapter(write_chapter(tmp_path, name, None)).errors
    assert any("directory name is not NN-slug" in e for e in errors)


def test_thread_ignores_levels() -> None:
    report = check.Report()
    heads = [("01-a", {"leads_to": "x"}), ("01a-b", {"levels": ["research"], "builds_on": "", "leads_to": "y"}), ("02-c", {"builds_on": "z"})]
    check.check_thread(report, heads)
    assert report.errors == ["01a-b/chapter.md: builds_on is empty, and the thread breaks here"]


def test_check_slides_follows_levels(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    slides = load_script("check_slides")
    chapters = tmp_path / "chapters"
    write_chapter(chapters, "22a-x", ["postgrad", "research"])
    deck_dir = tmp_path / "slides" / "22a-x"
    deck_dir.mkdir(parents=True)
    shutil.copy(FIXTURE / "slides" / DEDICATED / "undergrad.md", deck_dir / "undergrad.md")
    monkeypatch.setattr(slides, "CHAPTERS", chapters)
    monkeypatch.setattr(slides, "SLIDES", tmp_path / "slides")
    monkeypatch.setattr(sys, "argv", ["check_slides.py"])
    assert slides.main() == 1
    out = capsys.readouterr().out
    assert "22a-x/undergrad: there is a deck for undergrad, but the chapter's levels leave undergrad out" in out
    # Only postgrad is a deck tier the chapter is written at, so only it is missing.
    assert "22a-x/postgrad: no deck yet" in out
    assert "22a-x/school" not in out
