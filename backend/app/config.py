"""Application settings, read from the environment or a `.env` file.

Reading the book needs no state on the server: a reader's tier and their place
in the book live in their own browser. Teaching does need state, because a
class, its lessons, and who has finished what belong to more than one person.
That state lives in one SQLite file under `data_dir`, and signing in goes
through an OpenID Connect provider, so settings also hold where the provider
is and how this site introduces itself to it.

Every variable is prefixed `STATS_`, except `GIT_SHA`, which the deploy
script and the image already set under that name. The fields that existed
before the prefix still read their old unprefixed names too.
"""

from __future__ import annotations

from functools import lru_cache
from pathlib import Path
from typing import Literal

from pydantic import AliasChoices, Field, field_validator, model_validator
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

    # The address readers type, with no trailing slash. The OIDC redirect URI
    # is built from it, a write's `Origin` header must match it, and the
    # session cookie is marked `Secure` when it is HTTPS.
    public_url: str = "http://localhost:5173"

    # Sign-in is configured only when both the issuer and the secret are set.
    oidc_issuer: str = ""
    oidc_client_id: str = "stats"
    oidc_client_secret: str = ""

    # Comma-separated group names from the provider's `groups` claim. Only
    # the owner is a teacher, so only `admins` makes one by default; anyone
    # else who signs in through the provider is a student.
    teacher_groups: str = "admins"
    admin_groups: str = "admins"

    # A sign-in form that trusts whatever name and role it is given. Only for
    # a laptop: anyone who can reach a server with this on can become admin,
    # so it stays off whenever the site is served over HTTPS.
    dev_login: bool = False

    session_days: int = 14

    # Trust the Remote-User, Remote-Groups, Remote-Name and Remote-Email
    # headers that a forward-auth proxy (Authelia behind Caddy) sets, and sign
    # the reader in as that user. Only for a site where the proxy gates every
    # request and drops those headers when a client sends them.
    trust_remote_user: bool = False
    # Where "Sign out" sends the browser when signing in is the proxy's job.
    remote_logout_url: str = ""

    # Where the browser fetches the lecture media from. The manifests point at
    # the bucket's public host (MEDIA_PUBLIC_BASE), whose CORS rule lists only
    # some origins. Set this to a same-origin path, such as `/media/`, that the
    # proxy forwards to the bucket, and the site needs no CORS rule at all.
    media_url: str = ""

    # The key that encrypts each password a second time, beside its hash, so
    # the teacher can read a student's password back. It is a Fernet key: 32
    # random bytes in URL-safe base64. Make one with
    #
    #     python -c "import base64, os; print(base64.urlsafe_b64encode(os.urandom(32)).decode())"
    #
    # and keep it out of the repository. Without it passwords still work for
    # signing in, but none is kept readable, so the teacher can't see any.
    # Changing it makes every kept password unreadable until it is set again.
    password_key: str = ""

    # Who may create an account on this site: anyone (`open`), only someone
    # with a class or lesson code (`invite`), or no one (`off`). Teachers sign
    # in through the provider whatever this says.
    registration: Literal["open", "invite", "off"] = "open"

    @field_validator("registration", mode="before")
    @classmethod
    def _registration_case(cls, value: object) -> object:
        return value.strip().lower() if isinstance(value, str) else value

    @model_validator(mode="after")
    def _no_dev_login_in_production(self) -> Settings:
        if self.dev_login and self.base_url.startswith("https://"):
            self.dev_login = False
        return self

    @property
    def db_path(self) -> Path:
        return self.data_dir / "stats.db"

    @property
    def base_url(self) -> str:
        return self.public_url.rstrip("/")

    @property
    def oidc_configured(self) -> bool:
        return bool(self.oidc_issuer.strip() and self.oidc_client_secret)


@lru_cache
def get_settings() -> Settings:
    return Settings()
