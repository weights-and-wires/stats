"""Writes every chapter, every tier, as one JSON file for the PDF build.

    python3 scripts/dump_book.py book/.build/book.json

The book renderer in `frontend/src/book/` reads this file instead of the API,
so the PDFs come from the same loader the site serves, with no server running.

Each chapter carries `levels`, the tiers it is written at, and `tiers` holds
only those. The book layout prints a chapter in a one-level edition only when
the chapter is written at that level, and the complete edition prints every
chapter at every level it has.

The PDF is the core book. Each tier's "Going deeper" sections and its practice
pool belong to the web book alone, so the dump leaves them out.
"""

from __future__ import annotations

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from backend.app import curriculum  # noqa: E402


def commit() -> str:
    try:
        return subprocess.run(
            ["git", "rev-parse", "HEAD"], cwd=ROOT, capture_output=True, text=True, check=True
        ).stdout.strip()
    except (OSError, subprocess.CalledProcessError):
        return "unknown"


def printed(chapter: dict) -> dict:
    """A chapter as the PDF prints it: no deep sections and no practice pool."""
    tiers = {}
    for tier, loaded in chapter["tiers"].items():
        problems = {kind: items for kind, items in loaded["problems"].items() if kind != "practice"}
        tiers[tier] = {**{k: v for k, v in loaded.items() if k != "deep"}, "problems": problems}
    return {**chapter, "tiers": tiers}


def main() -> None:
    if len(sys.argv) != 2:
        sys.exit("usage: dump_book.py OUTPUT.json")
    out = Path(sys.argv[1])
    out.parent.mkdir(parents=True, exist_ok=True)
    body = {
        "commit": commit(),
        "tiers": [
            {
                "tier": tier,
                "label": curriculum.TIER_LABELS[tier],
                "blurb": curriculum.TIER_BLURBS[tier],
            }
            for tier in curriculum.TIERS
        ],
        "chapters": [printed(chapter) for chapter in curriculum.load_chapters()],
    }
    out.write_text(json.dumps(body, ensure_ascii=False), encoding="utf-8")
    print(f"Wrote {len(body['chapters'])} chapters to {out}")


if __name__ == "__main__":
    main()
