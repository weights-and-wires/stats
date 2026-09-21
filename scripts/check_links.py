#!/usr/bin/env python3
"""Checks that every link in the chapters and the research notes resolves.

The research tier of every chapter names papers, and a citation with a dead or
wrong link is worse than no citation. This fetches each distinct URL once and
reports the ones that do not come back.

    python3 scripts/check_links.py
    python3 scripts/check_links.py --content-only

A failure here is not always a broken link: publishers rate-limit, and some
refuse a request without a browser's headers. Read the report, then check the
ones it names by hand.
"""

from __future__ import annotations

import re
import sys
import urllib.error
import urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
# A markdown link, in both forms. The angle-bracket form is what a URL holding
# a bracket needs, and several DOIs hold one.
LINK = re.compile(r"\]\(<(https?://[^>\s]+)>\)|\]\((https?://[^)\s]+)\)")
AGENT = "Mozilla/5.0 (compatible; stats-site-link-check/1.0)"
TIMEOUT = 20


def urls_in(path: Path) -> set[str]:
    return {
        bracketed or plain for bracketed, plain in LINK.findall(path.read_text())
    }


def collect(content_only: bool) -> dict[str, list[str]]:
    """Every URL, mapped to the files that cite it."""
    found: dict[str, list[str]] = {}
    roots = [REPO / "content"]
    if not content_only:
        roots.append(REPO / "docs" / "research")
    for root in roots:
        if not root.is_dir():
            continue
        for path in sorted(root.rglob("*.md")):
            for url in urls_in(path):
                found.setdefault(url, []).append(str(path.relative_to(REPO)))
    return found


def check(url: str) -> tuple[str, int | str]:
    """The status a HEAD, then a GET, comes back with."""
    for method in ("HEAD", "GET"):
        request = urllib.request.Request(url, method=method, headers={"User-Agent": AGENT})
        try:
            with urllib.request.urlopen(request, timeout=TIMEOUT) as response:
                return url, response.status
        except urllib.error.HTTPError as error:
            # A HEAD refused with 403 or 405 often succeeds as a GET.
            if method == "HEAD" and error.code in (403, 405, 501):
                continue
            return url, error.code
        except Exception as error:  # noqa: BLE001 - the message is the report
            if method == "HEAD":
                continue
            return url, type(error).__name__
    return url, "failed"


def main() -> int:
    content_only = "--content-only" in sys.argv
    found = collect(content_only)
    if not found:
        print("No links found.")
        return 0

    print(f"Checking {len(found)} distinct links")
    with ThreadPoolExecutor(max_workers=8) as pool:
        results = dict(pool.map(check, found))

    bad = {url: status for url, status in results.items() if status != 200}
    for url, status in sorted(bad.items()):
        print(f"\n{status}  {url}")
        for where in found[url]:
            print(f"      cited in {where}")

    print(f"\n{len(found) - len(bad)} of {len(found)} links resolved.")
    return 1 if bad else 0


if __name__ == "__main__":
    raise SystemExit(main())
