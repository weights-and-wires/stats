"""Application settings, read from the environment or a `.env` file.

The site is stateless. There is no database, no session, and no per-reader
state on the server: a reader's tier and their place in the book live in their
own browser. That leaves settings holding paths and the deployed commit.
"""

from functools import lru_cache
from pathlib import Path

from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env", env_file_encoding="utf-8", extra="ignore"
    )

    content_dir: Path = REPO_ROOT / "content"
    frontend_dist: Path = REPO_ROOT / "frontend" / "dist"
    # The PDF editions and their manifest, written by
    # frontend/scripts/build-book.mjs and mounted into the container.
    book_dir: Path = REPO_ROOT / "book"

    # Reported by /api/health, so a deploy can wait for the commit it shipped.
    git_sha: str = "unknown"


@lru_cache
def get_settings() -> Settings:
    return Settings()
