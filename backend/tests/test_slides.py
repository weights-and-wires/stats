"""Slide derivation, section ids, and the content overview."""

from __future__ import annotations

import re

import pytest
from fastapi.testclient import TestClient

from backend.app import curriculum, slides
from backend.app.main import app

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
    assert slides.section_id(title) == expected


def test_sections_ignore_fenced_headings() -> None:
    markdown = (
        "intro\n\n## First one  \n\n```python\n## not a heading\n```\n\n"
        "## Second $x$\ntext\n### Sub\n## Third\r\n"
    )
    assert [(s["id"], s["title"]) for s in slides.sections(markdown)] == [
        ("s-first-one", "First one"),
        ("s-second-x", "Second $x$"),
        ("s-third", "Third"),
    ]


def every_tier() -> list[tuple[dict, str]]:
    return [(chapter, tier) for chapter in curriculum.load_chapters() for tier in chapter["available"]]


def test_every_chapter_has_every_tier() -> None:
    assert len(every_tier()) == 28 * 4


def test_decks_are_stable_and_ids_unique() -> None:
    for chapter, tier in every_tier():
        first = slides.derive_deck(chapter, tier)
        assert first == slides.derive_deck(chapter, tier)
        ids = [s["id"] for s in first]
        assert len(ids) == len(set(ids)), (chapter["slug"], tier)
        assert ids[0] == "title"
        # The first chapter builds on nothing and the last leads nowhere.
        assert ("builds-on" in ids) == bool(chapter["builds_on"].strip())
        assert (ids[-1] == "leads-to") == bool(chapter["leads_to"].strip())
        assert all(s["body"].strip() for s in first), (chapter["slug"], tier)


def test_section_slides_follow_the_sections() -> None:
    for chapter, tier in every_tier():
        body = chapter["tiers"][tier]["body"]
        expected = [s["id"] for s in slides.sections(body)]
        _, found = slides.split_sections(body)
        # The line-by-line splitter and the port of the reader's regex agree.
        assert [slides.section_id(t) for t, _ in found] == expected
        deck = slides.derive_deck(chapter, tier)
        firsts = [s["id"] for s in deck if s["kind"] == "section" and not s["title"].endswith("(continued)")]
        assert firsts == expected
        for s in deck:
            if s["title"].endswith("(continued)"):
                assert re.fullmatch(r"s-[a-z0-9-]+-\d+", s["id"])


def test_condensing_only_selects_whole_blocks() -> None:
    """Every line of a section slide is a line of the chapter, bar the bold sub-headings."""
    for chapter, tier in every_tier():
        body = chapter["tiers"][tier]["body"]
        for s in slides.derive_deck(chapter, tier):
            if s["kind"] != "section":
                continue
            for formula in re.findall(r"\$\$.*?\$\$", s["body"], re.DOTALL):
                assert formula in body
            for line in s["body"].split("\n"):
                if line.startswith("**") and line.endswith("**"):
                    continue
                assert line in body, (chapter["slug"], tier, s["id"], line)


def test_classwork_slides_and_check_slide() -> None:
    chapter = curriculum.get_chapter("03-correlation")
    assert chapter is not None
    deck = slides.derive_deck(chapter, "undergrad")
    ids = [s["id"] for s in deck]
    count = len(chapter["tiers"]["undergrad"]["problems"]["classwork"])
    assert [i for i in ids if i.startswith("classwork-")] == [f"classwork-{i}" for i in range(count)]
    check = next(s for s in deck if s["id"] == "check")
    answers = [q["a"] for q in chapter["tiers"]["undergrad"]["questions"]]
    assert all(a not in check["body"] for a in answers)
    assert all(a in check["notes"] for a in answers)


def test_lesson_deck_places_extras_and_hides() -> None:
    chapter = curriculum.get_chapter("03-correlation")
    assert chapter is not None
    derived = slides.derive_deck(chapter, "school")
    anchor = derived[2]["id"]
    deck = slides.lesson_deck(
        chapter,
        "school",
        hidden=["builds-on", anchor],
        extra=[
            {"id": "custom-a", "title": "Mine", "body": "Hello", "notes": "", "after": anchor},
            {"id": "custom-b", "title": "Last", "body": "Bye", "notes": "", "after": None},
            {"id": "custom-c", "title": "Lost", "body": "?", "notes": "", "after": "nowhere"},
        ],
    )
    ids = [s["id"] for s in deck]
    assert "builds-on" not in ids and anchor not in ids
    # The extra anchored to a hidden slide keeps that slide's place.
    assert ids[1] == "custom-a"
    assert ids[-2:] == ["custom-b", "custom-c"]
    assert all(s["kind"] == "custom" for s in deck if s["id"].startswith("custom-"))


def test_overview_counts_match_the_decks(teacher: TestClient) -> None:
    response = teacher.get("/api/teach/overview")
    assert response.status_code == 200
    data = response.json()
    assert data["totals"]["chapters"] == 28
    assert len(data["chapters"]) == 28
    total = 0
    for entry in data["chapters"]:
        for tier, info in entry["tiers"].items():
            deck = teacher.get(f"/api/chapters/{entry['slug']}/slides", params={"tier": tier}).json()
            assert info["slides"] == len(deck["slides"])
            total += info["slides"]
    assert data["totals"]["slides"] == total


def test_public_slides_route() -> None:
    client = TestClient(app)
    response = client.get("/api/chapters/03-correlation/slides", params={"tier": "postgrad"})
    assert response.status_code == 200
    assert response.json()["tier"] == "postgrad"
    assert client.get("/api/chapters/03-correlation/slides", params={"tier": "nope"}).status_code == 404
    assert client.get("/api/chapters/nope/slides").status_code == 404
