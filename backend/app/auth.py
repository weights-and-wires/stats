"""Signing in through an OpenID Connect provider, and the session that follows.

The provider is the owner's Authelia instance. This site is a confidential
client using the authorization code flow with PKCE. The provider sits on a
different domain, so its own cookies are no use here: once the provider hands
back a verified identity, this site starts a session of its own, held in an
HttpOnly cookie whose value is a random token. The database stores only the
token's SHA-256, so a copy of the database cannot be replayed as a login.

Authelia 4.39 can leave `groups` and `email` out of the ID token, so both are
read from the userinfo endpoint. The role follows from the groups and is
worked out again on every sign-in, so a change of group takes effect the next
time someone signs in. Students can instead have an account on this site,
with a password. `accounts` has those, and they start the same kind of session.

Anyone signed in reads the whole book, so a new account needs nobody's
approval. `require_user` is what a route serving book content depends on:
signed out is a 401, and that is the only thing it refuses.

Sign-in has to survive a browser that does something unexpected. A pending
sign-in lasts 30 minutes, so a slow provider page doesn't expire it. A
callback that arrives twice, from a double click, the back button, or a
second tab, finds its state already used. When the browser already holds a
session by then, the callback sends it to the dashboard rather than to an
error. Signing out ends this site's session only: the provider's own sign-out
page can't send the browser back here, and it would sign the person out of
every other site that uses the provider.

A teacher can view the site as one of their students. The teacher's own
session then carries the student's id in `acting_as`, and `current_user`
answers with the student, so every page and every query sees exactly what
the student sees. The session still belongs to the teacher: the student's own
sessions are untouched, and stopping clears `acting_as`, which can only ever
lead back to the teacher whose session it is. Viewing as a student is
read-only: a request that writes and asks who is signed in is refused, so the
teacher can't answer a problem, mark progress, or change a password on the
student's behalf by mistake.

Every write under `/api` must carry `X-Requested-With: stats`. A form on
another site cannot set that header, and a script on another site cannot set
it without a CORS preflight this app never grants. Together with a
`SameSite=Lax` cookie and a check on the `Origin` header, that is the
cross-site request forgery defence.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import logging
import re
import secrets
import sqlite3
import time
from dataclasses import dataclass, replace
from typing import Any, Literal
from urllib.parse import quote_plus, urlencode, urlsplit

import httpx
import jwt
from fastapi import APIRouter, Depends, HTTPException, Query, Request, Response
from fastapi.responses import JSONResponse, RedirectResponse
from pydantic import BaseModel, Field

from . import db
from .config import Settings, get_settings

log = logging.getLogger("stats.auth")

router = APIRouter(prefix="/api/auth")

COOKIE = "stats_session"
CSRF_HEADER = "x-requested-with"
CSRF_VALUE = "stats"
AUTH_REQUEST_TTL_MINUTES = 30
DISCOVERY_TTL_SECONDS = 3600


# Users ---------------------------------------------------------------------


@dataclass(frozen=True)
class User:
    id: int
    sub: str
    username: str
    name: str
    email: str
    role: str
    is_admin: bool
    has_password: bool = False
    # The teacher viewing the site as this student, if that is what's happening.
    impersonator: User | None = None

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
            "has_password": self.has_password,
            "impersonator": (
                {
                    "id": self.impersonator.id,
                    "username": self.impersonator.username,
                    "name": self.impersonator.display_name,
                }
                if self.impersonator
                else None
            ),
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
            has_password="password_hash" in row.keys() and bool(row["password_hash"]),
        )


def _groups(value: str) -> set[str]:
    return {g.strip() for g in value.split(",") if g.strip()}


def role_for(groups: list[str], settings: Settings) -> tuple[str, bool]:
    """The role and admin flag a set of provider groups earns."""
    held = set(groups)
    is_admin = bool(held & _groups(settings.admin_groups))
    teacher = is_admin or bool(held & _groups(settings.teacher_groups))
    return ("teacher" if teacher else "student"), is_admin


def upsert_user(
    conn: sqlite3.Connection,
    *,
    sub: str,
    username: str,
    name: str,
    email: str,
    role: str,
    is_admin: bool,
    groups: list[str],
) -> int:
    """Create or update a provider account, returning its id.

    A new account is written as approved, the only status left, so a build
    from before approval went away still lets it in.

    An account with a password signs in with its username, which must stay
    unique among such accounts. If the provider renames someone to a username
    another account with a password already holds, they keep their old one.
    """
    stamp = db.now()
    sql = """
        INSERT INTO users (sub, username, name, email, role, is_admin, groups, created_at, last_login_at, status)
        VALUES (:sub, :username, :name, :email, :role, :admin, :groups, :stamp, :stamp, 'approved')
        ON CONFLICT (sub) DO UPDATE SET
            username = {username},
            name = excluded.name,
            email = excluded.email,
            role = excluded.role,
            is_admin = excluded.is_admin,
            groups = excluded.groups,
            last_login_at = excluded.last_login_at
        RETURNING id
        """
    values = {
        "sub": sub, "username": username, "name": name, "email": email, "role": role,
        "admin": int(is_admin), "groups": db.dumps(groups), "stamp": stamp,
    }
    try:
        row = conn.execute(sql.format(username="excluded.username"), values).fetchone()
    except sqlite3.IntegrityError:
        log.warning("Kept the old username of %s: the new one belongs to another account", _printable(sub))
        row = conn.execute(sql.format(username="users.username"), values).fetchone()
    return int(row["id"])


# Sessions ------------------------------------------------------------------


def _hash(token: str) -> str:
    return hashlib.sha256(token.encode("utf-8")).hexdigest()


def start_session(
    conn: sqlite3.Connection, response: Response, user_id: int, settings: Settings, request: Request
) -> None:
    """Replace any session this browser holds with a fresh one for `user_id`."""
    old = request.cookies.get(COOKIE)
    token = secrets.token_urlsafe(32)
    with db.transaction(conn):
        conn.execute("DELETE FROM sessions WHERE expires_at <= ?", (db.now(),))
        if old:
            conn.execute("DELETE FROM sessions WHERE token_hash = ?", (_hash(old),))
        conn.execute(
            "INSERT INTO sessions (token_hash, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)",
            (_hash(token), user_id, db.now(), db.later(days=settings.session_days)),
        )
    response.set_cookie(
        COOKIE,
        token,
        max_age=settings.session_days * 86400,
        path="/",
        secure=settings.base_url.startswith("https://"),
        httponly=True,
        samesite="lax",
    )


def _clear_cookie(response: Response, settings: Settings) -> None:
    response.delete_cookie(
        COOKIE,
        path="/",
        secure=settings.base_url.startswith("https://"),
        httponly=True,
        samesite="lax",
    )


READ_ONLY = "You're viewing the site as {name}, which is read-only. Go back to your own account to make changes."


def session_row(request: Request, conn: sqlite3.Connection) -> sqlite3.Row | None:
    """This browser's live session, joined to the user whose session it is.

    The session's own columns come back as `session_*`, so they don't clash
    with the user's.
    """
    token = request.cookies.get(COOKIE)
    if not token or len(token) > 256:
        return None
    return conn.execute(
        """
        SELECT users.*, sessions.token_hash AS session_token_hash,
               sessions.created_at AS session_created_at, sessions.acting_as AS session_acting_as
        FROM sessions JOIN users ON users.id = sessions.user_id
        WHERE sessions.token_hash = ? AND sessions.expires_at > ?
        """,
        (_hash(token), db.now()),
    ).fetchone()


def viewable_student(conn: sqlite3.Connection, teacher: User, student_id: int) -> sqlite3.Row | None:
    """The student `teacher` may view the site as, or None: only a teacher, only a linked student."""
    from .access import linked_student  # access imports this module

    return linked_student(conn, teacher, student_id) if teacher.is_teacher else None


def _remote_session(request: Request, conn: sqlite3.Connection, row: sqlite3.Row | None) -> sqlite3.Row | None:
    """With `trust_remote_user`, the session for the proxy's Remote-User.

    A browser whose session belongs to someone else, or that has none, gets a
    new one for the proxy's user; the middleware below sets its cookie.
    """
    settings = get_settings()
    if not settings.trust_remote_user:
        return row
    username = (request.headers.get("remote-user") or "").strip()
    if not re.fullmatch(r"[A-Za-z0-9._@+-]{1,120}", username):
        return row
    sub = f"remote:{username}"
    if row is not None and row["sub"] == sub:
        return row
    groups = [g.strip() for g in (request.headers.get("remote-groups") or "").split(",") if g.strip()]
    role, is_admin = role_for(groups, settings)
    with db.transaction(conn):
        user_id = upsert_user(
            conn,
            sub=sub,
            username=username,
            name=(request.headers.get("remote-name") or "")[:120],
            email=(request.headers.get("remote-email") or "")[:200],
            role=role,
            is_admin=is_admin,
            groups=groups,
        )
        token = secrets.token_urlsafe(32)
        old = request.cookies.get(COOKIE)
        if old:
            conn.execute("DELETE FROM sessions WHERE token_hash = ?", (_hash(old),))
        conn.execute(
            "INSERT INTO sessions (token_hash, user_id, created_at, expires_at) VALUES (?, ?, ?, ?)",
            (_hash(token), user_id, db.now(), db.later(days=settings.session_days)),
        )
    request.state.remote_session_token = token
    return conn.execute(
        """
        SELECT users.*, sessions.token_hash AS session_token_hash,
               sessions.created_at AS session_created_at, sessions.acting_as AS session_acting_as
        FROM sessions JOIN users ON users.id = sessions.user_id
        WHERE sessions.token_hash = ?
        """,
        (_hash(token),),
    ).fetchone()


async def remote_session_middleware(request: Request, call_next: Any) -> Response:
    """Set the cookie for a session `_remote_session` started during the request."""
    response = await call_next(request)
    token = getattr(request.state, "remote_session_token", None)
    if token:
        settings = get_settings()
        response.set_cookie(
            COOKIE,
            token,
            max_age=settings.session_days * 86400,
            path="/",
            secure=settings.base_url.startswith("https://"),
            httponly=True,
            samesite="lax",
        )
    return response


def current_user(request: Request, conn: sqlite3.Connection = Depends(db.get_db)) -> User | None:
    """The signed-in user, or None.

    A teacher viewing the site as a student gets the student, with themselves
    as its `impersonator`, and any write is refused.
    """
    row = _remote_session(request, conn, session_row(request, conn))
    if row is None:
        return None
    user = User.from_row(row)
    if row["session_acting_as"] is None:
        return user
    student = viewable_student(conn, user, row["session_acting_as"])
    if student is None:
        # The teacher can no longer view as this student, say because the
        # student left their class. Drop back to the teacher.
        conn.execute("UPDATE sessions SET acting_as = NULL WHERE token_hash = ?", (row["session_token_hash"],))
        return user
    viewed = replace(User.from_row(student), impersonator=user)
    if request.method not in ("GET", "HEAD"):
        raise HTTPException(status_code=403, detail=READ_ONLY.format(name=viewed.display_name))
    return viewed


def require_user(user: User | None = Depends(current_user)) -> User:
    """Anyone signed in: 401 signed out."""
    if user is None:
        raise HTTPException(status_code=401, detail="Sign in first")
    return user


def require_teacher(user: User = Depends(require_user)) -> User:
    if not user.is_teacher:
        raise HTTPException(status_code=403, detail="Teachers only")
    return user


# Cross-site request forgery ------------------------------------------------


def _origin(url: str) -> str:
    parts = urlsplit(url)
    return f"{parts.scheme.lower()}://{parts.netloc.lower()}"


def csrf_failure(request: Request, settings: Settings) -> str | None:
    """Why a request must be refused as a possible forgery, or None."""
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


# The provider --------------------------------------------------------------

_discovery: dict[str, tuple[float, dict[str, Any]]] = {}
_jwks: dict[str, jwt.PyJWKClient] = {}


def http_client() -> httpx.Client:
    """The client every call to the provider goes through. Tests replace it."""
    return httpx.Client(timeout=10.0, follow_redirects=False)


def _get_once_more(url: str) -> httpx.Response:
    """GET `url`, trying a second time when the first attempt can't connect."""
    try:
        with http_client() as client:
            return client.get(url)
    except httpx.TransportError as error:
        log.info("Request to the provider failed (%s), trying once more", type(error).__name__)
    with http_client() as client:
        return client.get(url)


def discovery(settings: Settings) -> dict[str, Any]:
    """The provider's OpenID configuration, fetched once an hour."""
    issuer = settings.oidc_issuer.strip().rstrip("/")
    cached = _discovery.get(issuer)
    if cached and cached[0] > time.monotonic():
        return cached[1]
    response = _get_once_more(f"{issuer}/.well-known/openid-configuration")
    response.raise_for_status()
    config = response.json()
    if not isinstance(config, dict) or str(config.get("issuer", "")).rstrip("/") != issuer:
        raise ValueError("discovery document names a different issuer")
    # An HTTPS issuer must not send tokens or codes anywhere over plain HTTP.
    scheme = "https://" if issuer.startswith("https://") else "http"
    for key in ("authorization_endpoint", "token_endpoint", "userinfo_endpoint", "jwks_uri"):
        if not isinstance(config.get(key), str) or not config[key].startswith(scheme):
            raise ValueError(f"discovery document has no usable {key}")
    _discovery[issuer] = (time.monotonic() + DISCOVERY_TTL_SECONDS, config)
    return config


def _jwk_client(jwks_uri: str) -> jwt.PyJWKClient:
    if jwks_uri not in _jwks:
        _jwks[jwks_uri] = jwt.PyJWKClient(jwks_uri, cache_keys=True, lifespan=3600, timeout=10)
    return _jwks[jwks_uri]


def reset_provider_cache() -> None:
    _discovery.clear()
    _jwks.clear()


def _pkce_challenge(verifier: str) -> str:
    digest = hashlib.sha256(verifier.encode("ascii")).digest()
    return base64.urlsafe_b64encode(digest).rstrip(b"=").decode("ascii")


def safe_next(value: str | None) -> str:
    """`value` if it is a path on this site, and `/` otherwise.

    `//host` and `/\\host` are both read by browsers as another host, so a
    path must start with one slash and no second slash or backslash.
    """
    if (
        not value
        or len(value) > 512
        or not value.startswith("/")
        or value[1:2] in ("/", "\\")
        or any(ord(c) < 0x21 or c == "\\" for c in value)
    ):
        return "/"
    return value


def _failed(code: str) -> RedirectResponse:
    """Send the browser to the sign-in page, which explains `code` and offers a retry."""
    return RedirectResponse(f"/signin?error={code}", status_code=302)


def _signing_key(jwks_uri: str, id_token: str) -> Any:
    """The key that signed `id_token`, trying the JWKS fetch twice if it can't connect."""
    try:
        return _jwk_client(jwks_uri).get_signing_key_from_jwt(id_token)
    except jwt.PyJWKClientConnectionError:
        log.info("JWKS fetch failed, trying once more")
    return _jwk_client(jwks_uri).get_signing_key_from_jwt(id_token)


def _claims(id_token: str, config: dict[str, Any], settings: Settings, nonce: str) -> dict[str, Any]:
    """The ID token's claims, once its signature, issuer, audience, expiry, and nonce check out."""
    key = _signing_key(config["jwks_uri"], id_token)
    claims = jwt.decode(
        id_token,
        key.key,
        algorithms=["RS256"],
        audience=settings.oidc_client_id,
        issuer=config["issuer"],
        leeway=30,
        options={"require": ["exp", "iat", "iss", "aud", "sub", "nonce"]},
    )
    if not hmac.compare_digest(str(claims.get("nonce", "")).encode(), nonce.encode()):
        raise jwt.InvalidTokenError("nonce mismatch")
    # A token with more than one audience must name this client as the party
    # it was issued to, and any token that names one must name this client.
    aud = claims.get("aud")
    several = isinstance(aud, list) and len(aud) > 1
    if ("azp" in claims or several) and claims.get("azp") != settings.oidc_client_id:
        raise jwt.InvalidTokenError("azp mismatch")
    return claims


def _text(value: Any, limit: int = 200) -> str:
    return value.strip()[:limit] if isinstance(value, str) else ""


def _group_list(value: Any) -> list[str]:
    if isinstance(value, str):
        value = [value]
    if not isinstance(value, list):
        return []
    return [g for g in (_text(v, 100) for v in value) if g][:100]


def _printable(value: str | None, limit: int = 80) -> str:
    """A provider-supplied string made safe to write to the log."""
    return repr((value or "")[:limit])


# Routes --------------------------------------------------------------------


class DevLogin(BaseModel):
    username: str = Field(min_length=1, max_length=64, pattern=r"^[A-Za-z0-9._-]+$")
    name: str | None = Field(default=None, max_length=120)
    role: Literal["teacher", "student"]
    is_admin: bool = False


def auth_state(user: User | None, settings: Settings) -> dict[str, Any]:
    return {
        "user": user.public() if user else None,
        "auth": {
            "configured": settings.oidc_configured,
            "dev_login": settings.dev_login,
            "registration": settings.registration,
        },
    }


@router.get("/me")
def me(
    user: User | None = Depends(current_user), settings: Settings = Depends(get_settings)
) -> dict[str, Any]:
    return auth_state(user, settings)


@router.get("/assistant", status_code=204)
def assistant_identity(user: User | None = Depends(current_user)) -> Response:
    """Who the voice tutor's proxy should treat the caller as.

    Meant for a reverse proxy's forward_auth: 204 with the account's username
    in `X-Assistant-User` when someone is signed in, 401 without it otherwise.
    It reads the session and changes nothing.
    """
    headers = {"Cache-Control": "no-store"}
    if user is None:
        return Response(status_code=401, headers=headers)
    headers["X-Assistant-User"] = user.username or user.sub
    return Response(status_code=204, headers=headers)


@router.get("/login")
def login(
    next: str = Query(default="/dashboard", max_length=512),
    settings: Settings = Depends(get_settings),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> Response:
    """Send the browser to the provider, remembering where to come back to."""
    if not settings.oidc_configured:
        raise HTTPException(status_code=503, detail="Sign-in is not configured")
    try:
        config = discovery(settings)
    except (httpx.HTTPError, ValueError) as error:
        log.warning("OIDC discovery failed: %s", type(error).__name__)
        return _failed("provider")

    state = secrets.token_urlsafe(32)
    nonce = secrets.token_urlsafe(32)
    verifier = secrets.token_urlsafe(64)
    cutoff = db.later(minutes=-AUTH_REQUEST_TTL_MINUTES)
    with db.transaction(conn):
        conn.execute("DELETE FROM auth_requests WHERE created_at < ?", (cutoff,))
        conn.execute(
            "INSERT INTO auth_requests (state, nonce, code_verifier, next_path, created_at) VALUES (?, ?, ?, ?, ?)",
            (state, nonce, verifier, safe_next(next), db.now()),
        )
    query = urlencode(
        {
            "response_type": "code",
            "client_id": settings.oidc_client_id,
            "redirect_uri": f"{settings.base_url}/api/auth/callback",
            "scope": "openid profile email groups",
            "state": state,
            "nonce": nonce,
            "code_challenge": _pkce_challenge(verifier),
            "code_challenge_method": "S256",
        }
    )
    endpoint = config["authorization_endpoint"]
    joiner = "&" if "?" in endpoint else "?"
    return RedirectResponse(f"{endpoint}{joiner}{query}", status_code=302)


@router.get("/callback")
def callback(
    request: Request,
    code: str | None = Query(default=None, max_length=2048),
    state: str | None = Query(default=None, max_length=256),
    error: str | None = Query(default=None, max_length=256),
    error_description: str | None = Query(default=None, max_length=1024),
    settings: Settings = Depends(get_settings),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> Response:
    """Finish a sign-in: check what the provider sent, then start a session.

    Every failure sends the browser to the sign-in page with a short code.
    The reason goes to the log, never to the browser, and no token is ever
    logged.
    """
    if not settings.oidc_configured:
        log.info("Callback while sign-in is not configured")
        return _failed("not_configured")

    pending = None
    if state:
        with db.transaction(conn):
            pending = conn.execute(
                "SELECT * FROM auth_requests WHERE state = ?", (state,)
            ).fetchone()
            conn.execute("DELETE FROM auth_requests WHERE state = ?", (state,))

    if error:
        log.info("Provider refused sign-in: %s %s", _printable(error), _printable(error_description))
        return _failed("denied" if error == "access_denied" else "provider")
    if not code or not state:
        log.info("Callback without a code or a state")
        return _failed("invalid_request")
    if pending is None or pending["created_at"] < db.later(minutes=-AUTH_REQUEST_TTL_MINUTES):
        # A second arrival of a callback that already signed this browser in.
        if current_user(request, conn) is not None:
            log.info("Callback with an unknown or expired state, from a browser already signed in")
            return RedirectResponse("/dashboard", status_code=302)
        log.info("Callback with an unknown or expired state")
        return _failed("expired")

    try:
        config = discovery(settings)
    except (httpx.HTTPError, ValueError) as failure:
        log.warning("OIDC discovery failed: %s", type(failure).__name__)
        return _failed("provider")

    # client_secret_basic form-encodes both halves before joining them.
    basic = httpx.BasicAuth(
        quote_plus(settings.oidc_client_id), quote_plus(settings.oidc_client_secret)
    )
    try:
        with http_client() as client:
            response = client.post(
                config["token_endpoint"],
                data={
                    "grant_type": "authorization_code",
                    "code": code,
                    "redirect_uri": f"{settings.base_url}/api/auth/callback",
                    "code_verifier": pending["code_verifier"],
                },
                auth=basic,
                headers={"Accept": "application/json"},
            )
        tokens = response.json() if response.status_code == 200 else None
    except (httpx.HTTPError, ValueError) as failure:
        log.warning("Token exchange failed: %s", type(failure).__name__)
        return _failed("token")
    if not isinstance(tokens, dict):
        log.warning("Token endpoint answered %s", response.status_code)
        return _failed("token")
    id_token, access_token = tokens.get("id_token"), tokens.get("access_token")
    if not isinstance(id_token, str) or not isinstance(access_token, str):
        log.warning("Token response is missing a token")
        return _failed("token")

    try:
        claims = _claims(id_token, config, settings, pending["nonce"])
    except (jwt.PyJWTError, httpx.HTTPError, ValueError) as failure:
        log.warning("ID token rejected: %s", type(failure).__name__)
        return _failed("id_token")

    try:
        with http_client() as client:
            response = client.get(
                config["userinfo_endpoint"],
                headers={"Authorization": f"Bearer {access_token}", "Accept": "application/json"},
            )
        response.raise_for_status()
        info = response.json()
    except (httpx.HTTPError, ValueError) as failure:
        log.warning("Userinfo request failed: %s", type(failure).__name__)
        return _failed("userinfo")
    if not isinstance(info, dict) or info.get("sub") != claims["sub"]:
        log.warning("Userinfo subject does not match the ID token")
        return _failed("userinfo")

    def pick(key: str) -> Any:
        return info[key] if key in info else claims.get(key)

    groups = _group_list(pick("groups"))
    role, is_admin = role_for(groups, settings)
    sub = _text(claims["sub"], 255)
    # A subject in the `local:` or `dev:` form would take over an account
    # that belongs to this site.
    if not sub or sub.startswith(("local:", "dev:")):
        log.warning("ID token has an empty or reserved subject")
        return _failed("id_token")
    username = _text(pick("preferred_username"), 100)
    user_id = upsert_user(
        conn,
        sub=sub,
        username=username,
        name=_text(pick("name"), 200) or username,
        email=_text(pick("email"), 200),
        role=role,
        is_admin=is_admin,
        groups=groups,
    )
    redirect = RedirectResponse(safe_next(pending["next_path"]), status_code=302)
    start_session(conn, redirect, user_id, settings, request)
    log.info("Signed in user %s as %s%s", user_id, role, " (admin)" if is_admin else "")
    return redirect


@router.post("/logout")
def logout(
    request: Request,
    response: Response,
    settings: Settings = Depends(get_settings),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """End this site's session. The provider's session is left alone."""
    token = request.cookies.get(COOKIE)
    if token:
        conn.execute("DELETE FROM sessions WHERE token_hash = ?", (_hash(token),))
    _clear_cookie(response, settings)
    return {"logout_url": settings.remote_logout_url or None}


@router.post("/dev-login")
def dev_login(
    body: DevLogin,
    request: Request,
    response: Response,
    settings: Settings = Depends(get_settings),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """Sign in as anyone, with any role. Exists only when `STATS_DEV_LOGIN` is on."""
    if not settings.dev_login:
        raise HTTPException(status_code=404, detail="Not found")
    is_admin = body.is_admin and body.role == "teacher"
    user_id = upsert_user(
        conn,
        sub=f"dev:{body.username}",
        username=body.username,
        name=(body.name or "").strip() or body.username,
        email=f"{body.username}@dev.invalid",
        role=body.role,
        is_admin=is_admin,
        groups=(["admins"] if is_admin else []) + ([f"{body.role}s"]),
    )
    start_session(conn, response, user_id, settings, request)
    row = conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone()
    return auth_state(User.from_row(row), settings)
