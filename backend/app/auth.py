"""Authentication from Caddy's authenticated Authelia forward-auth headers.

Caddy must remove incoming identity headers, run forward_auth, then inject
Remote-User and the private X-SSO-Proxy secret before proxying to this app.
Requests without both trusted values do not identify a user. The username is
matched to a pre-provisioned database record so the app's persisted role and
learning-data identity remain authoritative; headers cannot create users or
assign roles.
"""

from __future__ import annotations

import hmac
import sqlite3
from dataclasses import dataclass
from typing import Any
from urllib.parse import urlsplit

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from fastapi.responses import JSONResponse

from . import db
from .config import Settings, get_settings

router = APIRouter(prefix="/api/auth")
CSRF_HEADER = "x-requested-with"
CSRF_VALUE = "stats"


@dataclass(frozen=True)
class User:
    id: int
    sub: str
    username: str
    name: str
    email: str
    role: str
    is_admin: bool

    @property
    def is_teacher(self) -> bool:
        return self.role == "teacher"

    @property
    def display_name(self) -> str:
        return self.name or self.username

    def public(self) -> dict[str, Any]:
        return {
            "id": self.id,
            "username": self.username,
            "name": self.name,
            "email": self.email,
            "role": self.role,
            "is_admin": self.is_admin,
        }

    @classmethod
    def from_row(cls, row: sqlite3.Row) -> User:
        return cls(
            id=row["id"],
            sub=row["sub"],
            username=row["username"] or "",
            name=row["name"] or "",
            email=row["email"] or "",
            role=row["role"],
            is_admin=bool(row["is_admin"]),
        )


def current_user(
    request: Request,
    conn: sqlite3.Connection = Depends(db.get_db),
    settings: Settings = Depends(get_settings),
) -> User | None:
    """Resolve only an authenticated proxy identity already known to the app."""
    username = request.headers.get("Remote-User", "").strip()
    supplied_secret = request.headers.get("X-SSO-Proxy", "")
    expected_secret = settings.sso_proxy_secret
    if (
        not username
        or len(username) > 100
        or not expected_secret
        or not supplied_secret
        or not hmac.compare_digest(supplied_secret, expected_secret)
    ):
        return None
    rows = conn.execute(
        "SELECT * FROM users WHERE lower(username) = lower(?) LIMIT 2",
        (username,),
    ).fetchmany(2)
    return User.from_row(rows[0]) if len(rows) == 1 else None


def require_user(user: User | None = Depends(current_user)) -> User:
    if user is None:
        raise HTTPException(status_code=401, detail="Sign in first")
    return user


def require_teacher(user: User = Depends(require_user)) -> User:
    if not user.is_teacher:
        raise HTTPException(status_code=403, detail="Teachers only")
    return user


def _origin(url: str) -> str:
    parts = urlsplit(url)
    return f"{parts.scheme.lower()}://{parts.netloc.lower()}"


def csrf_failure(request: Request, settings: Settings) -> str | None:
    if request.method in ("GET", "HEAD") or not request.url.path.startswith("/api/"):
        return None
    if not hmac.compare_digest(request.headers.get(CSRF_HEADER, "").encode(), CSRF_VALUE.encode()):
        return "Missing X-Requested-With header"
    origin = request.headers.get("origin")
    if origin is not None and origin.lower() != _origin(settings.base_url):
        return "Cross-origin request refused"
    return None


async def csrf_middleware(request: Request, call_next: Any) -> Response:
    reason = csrf_failure(request, get_settings())
    if reason is not None:
        return JSONResponse({"detail": reason}, status_code=403)
    return await call_next(request)


@router.get("/me")
def me(user: User | None = Depends(current_user)) -> dict[str, Any]:
    return {"user": user.public() if user else None}
