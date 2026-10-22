"""Application settings, read from the environment or a `.env` file.

Reading the book needs no state on the server: a reader's tier and place in the
book live in their own browser. Teaching data lives in SQLite. Caddy provides
Authelia-authenticated identity through a shared proxy secret.

Every variable is prefixed `STATS_`, except `GIT_SHA`, which the deploy
script and image already set under that name.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path

from pydantic import AliasChoices, Field
from pydantic_settings import BaseSettings, SettingsConfigDict

REPO_ROOT = Path(__file__).resolve().parents[2]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_file_encoding="utf-8",
        env_prefix="STATS_",
        extra="ignore",
        populate_by_name=True,
    )

    content_dir: Path = Field(
        default=REPO_ROOT / "content",
        validation_alias=AliasChoices("STATS_CONTENT_DIR", "CONTENT_DIR"),
    )
    frontend_dist: Path = Field(
        default=REPO_ROOT / "frontend" / "dist",
        validation_alias=AliasChoices("STATS_FRONTEND_DIST", "FRONTEND_DIST"),
    )
    # The PDF editions and their manifest, written by
    # frontend/scripts/build-book.mjs and mounted into the container.
    book_dir: Path = Field(
        default=REPO_ROOT / "book",
        validation_alias=AliasChoices("STATS_BOOK_DIR", "BOOK_DIR"),
    )

    # Reported by /api/health, so a deploy can wait for the commit it shipped.
    git_sha: str = Field(
        default="unknown", validation_alias=AliasChoices("GIT_SHA", "STATS_GIT_SHA")
    )

    # The SQLite database lives at `data_dir / "stats.db"`.
    data_dir: Path = REPO_ROOT / "data"
    # The public URL used to validate same-origin writes.
    public_url: str = "http://localhost:5173"

    # Shared only with Caddy. Caddy must overwrite any client-supplied value.
    sso_proxy_secret: str = ""


    @property
    def db_path(self) -> Path:
        return self.data_dir / "stats.db"

    @property
    def base_url(self) -> str:
        return self.public_url.rstrip("/")


@lru_cache
def get_settings() -> Settings:
    return Settings()
