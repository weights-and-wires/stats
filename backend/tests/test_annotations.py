"""A reader's highlights and notes: their own, and nobody else's."""

from __future__ import annotations

from collections.abc import Callable

from fastapi.testclient import TestClient

from backend.app import annotations, curriculum
from backend.tests.conftest import grant

CHAPTER = "03-correlation"


def make(client: TestClient, **fields: object) -> dict:
    body = {
        "chapter_slug": CHAPTER,
        "tier": "undergrad",
        "quote": "the correlation coefficient",
        "prefix": "We call this number ",
        "suffix": ", and write it r.",
        "pos": 1200,
        "color": "yellow",
        "style": "highlight",
        **fields,
    }
    response = client.post("/api/annotations", json=body)
    assert response.status_code == 201, response.text
    return response.json()


def listing(client: TestClient, tier: str = "undergrad", chapter: str = CHAPTER) -> list[dict]:
    response = client.get("/api/annotations", params={"chapter": chapter, "tier": tier})
    assert response.status_code == 200, response.text
    return response.json()["annotations"]


def test_create_list_edit_and_delete(client_for: Callable[..., TestClient]) -> None:
    sam = client_for("sam", "student")
    grant(sam, CHAPTER)
    later = make(sam, pos=900, quote="a later passage", color="green", style="underline")
    first = make(sam, pos=10, quote="an early passage", note="Check this against chapter 2")
    assert first["note"] == "Check this against chapter 2"
    assert first["created_at"] == first["updated_at"]

    # Listed in the order they appear in the text, and only on their tier.
    assert [a["id"] for a in listing(sam)] == [first["id"], later["id"]]
    assert listing(sam, "postgrad") == []

    edited = sam.patch(f"/api/annotations/{first['id']}", json={"color": "pink", "style": "underline", "note": ""})
    assert edited.status_code == 200, edited.text
    assert (edited.json()["color"], edited.json()["style"], edited.json()["note"]) == ("pink", "underline", "")
    # Fields left out are kept.
    assert edited.json()["quote"] == "an early passage"

    moved = sam.patch(f"/api/annotations/{first['id']}", json={"quote": "an earlier passage", "pos": 12})
    assert (moved.json()["quote"], moved.json()["pos"], moved.json()["color"]) == ("an earlier passage", 12, "pink")

    assert sam.delete(f"/api/annotations/{first['id']}").status_code == 204
    assert [a["id"] for a in listing(sam)] == [later["id"]]
    assert sam.delete(f"/api/annotations/{first['id']}").status_code == 404


def test_nobody_reads_or_changes_another_readers_annotations(client_for: Callable[..., TestClient]) -> None:
    alice = client_for("alice", "student")
    grant(alice, CHAPTER)
    bob = client_for("bob", "student")
    grant(bob, CHAPTER)
    tara = client_for("tara", "teacher")
    mine = make(alice, note="private thought")

    # Not listed for anyone else, a teacher included.
    assert listing(bob) == []
    assert listing(tara) == []

    # And an id someone else owns is a 404, the same as one that doesn't exist.
    path = f"/api/annotations/{mine['id']}"
    for other in (bob, tara):
        assert other.patch(path, json={"note": "hijacked"}).status_code == 404
        assert other.patch(path, json={}).status_code == 404
        assert other.delete(path).status_code == 404
    assert bob.patch("/api/annotations/999999", json={"note": "x"}).status_code == 404

    [kept] = listing(alice)
    assert kept["note"] == "private thought"
    assert kept["updated_at"] == mine["updated_at"]

    # Bob's own annotation on the same passage is his, separately.
    theirs = make(bob, color="blue")
    assert [a["id"] for a in listing(bob)] == [theirs["id"]]
    assert [a["id"] for a in listing(alice)] == [mine["id"]]


def test_signed_out_readers_cannot_annotate(client_for: Callable[..., TestClient]) -> None:
    anonymous = client_for()
    assert anonymous.get("/api/annotations", params={"chapter": CHAPTER, "tier": "undergrad"}).status_code == 401
    body = {"chapter_slug": CHAPTER, "tier": "undergrad", "quote": "x", "color": "yellow"}
    assert anonymous.post("/api/annotations", json=body).status_code == 401
    assert anonymous.patch("/api/annotations/1", json={"note": "x"}).status_code == 401
    assert anonymous.delete("/api/annotations/1").status_code == 401


def test_writes_need_the_forgery_header(client_for: Callable[..., TestClient]) -> None:
    sam = client_for("sam", "student")
    grant(sam, CHAPTER)
    mine = make(sam)
    bare = {"X-Requested-With": ""}
    body = {"chapter_slug": CHAPTER, "tier": "undergrad", "quote": "x", "color": "yellow"}
    assert sam.post("/api/annotations", json=body, headers=bare).status_code == 403
    assert sam.patch(f"/api/annotations/{mine['id']}", json={"note": "x"}, headers=bare).status_code == 403
    assert sam.delete(f"/api/annotations/{mine['id']}", headers=bare).status_code == 403
    assert len(listing(sam)) == 1


def test_values_and_lengths_are_checked(client_for: Callable[..., TestClient]) -> None:
    sam = client_for("sam", "student")
    grant(sam, CHAPTER)
    base = {"chapter_slug": CHAPTER, "tier": "undergrad", "quote": "x", "color": "yellow"}
    bad = [
        {"color": "purple"},
        {"style": "strikethrough"},
        {"tier": "kindergarten"},
        {"quote": ""},
        {"quote": "   "},
        {"quote": "q" * (annotations.QUOTE_MAX + 1)},
        {"prefix": "p" * (annotations.CONTEXT_MAX + 1)},
        {"suffix": "s" * (annotations.CONTEXT_MAX + 1)},
        {"note": "n" * (annotations.NOTE_MAX + 1)},
        {"pos": -1},
        {"chapter_slug": "../etc"},
    ]
    for change in bad:
        response = sam.post("/api/annotations", json={**base, **change})
        assert response.status_code == 422, (change, response.text)
    assert sam.post("/api/annotations", json={**base, "chapter_slug": "99-no-such-chapter"}).status_code == 404

    mine = make(sam)
    path = f"/api/annotations/{mine['id']}"
    for change in ({"color": "teal"}, {"style": "bold"}, {"note": "n" * (annotations.NOTE_MAX + 1)}, {"quote": " "}):
        assert sam.patch(path, json=change).status_code == 422, change
    assert sam.get("/api/annotations", params={"chapter": CHAPTER, "tier": "nope"}).status_code == 422
    assert sam.get("/api/annotations", params={"chapter": "99-no-such-chapter", "tier": "school"}).status_code == 404


def test_only_at_a_level_the_chapter_is_written_at(client_for: Callable[..., TestClient]) -> None:
    dedicated = next(
        (chapter for chapter in curriculum.load_chapters() if set(chapter["levels"]) != set(curriculum.TIERS)),
        None,
    )
    assert dedicated is not None
    missing = next(tier for tier in curriculum.TIERS if tier not in dedicated["levels"])
    client = client_for("sam", "student")
    grant(client, dedicated["slug"])
    body = {"chapter_slug": dedicated["slug"], "tier": missing, "quote": "x", "color": "yellow"}
    assert client.post("/api/annotations", json=body).status_code == 422


def test_no_annotations_on_a_chapter_the_reader_may_not_read(client_for: Callable[..., TestClient]) -> None:
    una = client_for("una", "student")
    assert una.get("/api/annotations", params={"chapter": CHAPTER, "tier": "school"}).status_code == 404
