"""Accounts on this site: a username and a password, for students.

The teacher signs in through the identity provider, which has no self-service
sign-up. A student instead creates an account here, with a username, a
display name, and a password. Such an account's subject is `local:` followed
by the username in lowercase, and its role is always student, so no request
can make a teacher. A new account is pending until a teacher approves it
(see grants.py). It can sign in meanwhile, but sees only that it is waiting.

Passwords are hashed with scrypt from the standard library and stored as
`scrypt$n$r$p$salt$hash`, with the salt and hash in base64, so the cost can
rise later without breaking the hashes stored before. Signing in with an
unknown username still runs one scrypt, so a wrong username takes as long as
a wrong password and the timing doesn't reveal which usernames exist.

Failed sign-ins and registrations are counted in memory, per client address
and per username. Ten failures in fifteen minutes on either count refuse
further tries until the oldest failure ages out. The count resets when the
process restarts, which is acceptable for one small site in one process.

`STATS_REGISTRATION` controls who may create an account: anyone, only
someone who has a class or lesson code, or no one.
"""

from __future__ import annotations

import base64
import hashlib
import hmac
import logging
import secrets
import sqlite3
import threading
import time
from collections import deque
from functools import lru_cache
from typing import Any

from fastapi import APIRouter, Depends, HTTPException, Request, Response
from pydantic import BaseModel, ConfigDict, Field, field_validator

from . import access, db, sharing
from .auth import COOKIE, User, auth_state, require_signed_in, require_teacher, start_session
from .auth import _hash as token_hash
from .config import Settings, get_settings

log = logging.getLogger("stats.accounts")

router = APIRouter(prefix="/api")

LOCAL_PREFIX = "local:"
SCRYPT_N, SCRYPT_R, SCRYPT_P = 2**14, 8, 1
SALT_BYTES = 16
HASH_BYTES = 32
RESET_LENGTH = 12

RATE_LIMIT = 10
RATE_WINDOW_SECONDS = 15 * 60
TOO_MANY = "Too many attempts. Wait a few minutes and try again."
WRONG = "Wrong username or password."


# Hashing -------------------------------------------------------------------


def _b64(data: bytes) -> str:
    return base64.b64encode(data).decode("ascii")


def _scrypt(password: str, salt: bytes, n: int, r: int, p: int, length: int) -> bytes:
    # 128 * r * n bytes is 16 MiB at the default cost, which is OpenSSL's
    # default ceiling too, so the ceiling is raised to leave headroom.
    return hashlib.scrypt(
        password.encode("utf-8"), salt=salt, n=n, r=r, p=p, maxmem=128 * r * n * 2 + 2**20, dklen=length
    )


def hash_password(password: str) -> str:
    salt = secrets.token_bytes(SALT_BYTES)
    digest = _scrypt(password, salt, SCRYPT_N, SCRYPT_R, SCRYPT_P, HASH_BYTES)
    return f"scrypt${SCRYPT_N}${SCRYPT_R}${SCRYPT_P}${_b64(salt)}${_b64(digest)}"


def verify_password(password: str, stored: str) -> bool:
    """Whether `password` matches `stored`, compared in constant time."""
    try:
        scheme, n, r, p, salt, digest = stored.split("$")
        if scheme != "scrypt":
            return False
        expected = base64.b64decode(digest, validate=True)
        actual = _scrypt(password, base64.b64decode(salt, validate=True), int(n), int(r), int(p), len(expected))
    except (ValueError, TypeError):
        return False
    return hmac.compare_digest(actual, expected)


@lru_cache
def _decoy_hash() -> str:
    """A hash to check an unknown username's password against, at the same cost."""
    return hash_password(secrets.token_urlsafe(16))


def new_password() -> str:
    """A random password to hand to a student once, from the join-code alphabet."""
    alphabet = db.JOIN_ALPHABET.lower()
    return "".join(secrets.choice(alphabet) for _ in range(RESET_LENGTH))


def local_sub(username: str) -> str:
    return LOCAL_PREFIX + username.lower()


# Rate limiting -------------------------------------------------------------

_failures: dict[str, deque[float]] = {}
_failures_lock = threading.Lock()


def _keys(request: Request, username: str | None, scope: str = "auth") -> list[str]:
    host = request.client.host if request.client else "unknown"
    keys = [f"{scope}:ip:{host}"]
    if username:
        keys.append(f"{scope}:user:{username.lower()}")
    return keys


def _recent(key: str, cutoff: float) -> deque[float]:
    times = _failures.get(key)
    if times is None:
        return deque()
    while times and times[0] <= cutoff:
        times.popleft()
    if not times:
        _failures.pop(key, None)
    return times


def check_rate(request: Request, username: str | None, *, scope: str = "auth", limit: int = RATE_LIMIT) -> None:
    """Refuse with 429 when this address or username has failed too often."""
    cutoff = time.monotonic() - RATE_WINDOW_SECONDS
    with _failures_lock:
        if any(len(_recent(key, cutoff)) >= limit for key in _keys(request, username, scope)):
            raise HTTPException(status_code=429, detail=TOO_MANY)


def record_failure(request: Request, username: str | None, *, scope: str = "auth") -> None:
    now = time.monotonic()
    with _failures_lock:
        # Keep memory bounded when many addresses fail once each.
        if len(_failures) > 10_000:
            for key in list(_failures):
                _recent(key, now - RATE_WINDOW_SECONDS)
        for key in _keys(request, username, scope):
            _failures.setdefault(key, deque()).append(now)


def claim_attempt(request: Request, username: str | None) -> float:
    """Check the limit and count this attempt as a failure, in one step.

    Counting before the slow password check, rather than after it, stops a
    burst of parallel guesses from all passing the check at once. A caller
    whose attempt succeeds hands the stamp back to `forgive`.
    """
    now = time.monotonic()
    keys = _keys(request, username)
    with _failures_lock:
        if any(len(_recent(key, now - RATE_WINDOW_SECONDS)) >= RATE_LIMIT for key in keys):
            raise HTTPException(status_code=429, detail=TOO_MANY)
        for key in keys:
            _failures.setdefault(key, deque()).append(now)
    return now


def forgive(request: Request, username: str | None, stamp: float) -> None:
    """Take back an attempt `claim_attempt` counted, because it succeeded."""
    with _failures_lock:
        for key in _keys(request, username):
            times = _failures.get(key)
            if times is not None and stamp in times:
                times.remove(stamp)


def reset_rate_limits_for_ip(host: str) -> None:
    """Forget one address's failures, leaving each username's. Tests use it."""
    with _failures_lock:
        for key in [k for k in _failures if k.endswith(f":ip:{host}")]:
            del _failures[key]


def reset_rate_limits() -> None:
    """Forget every failure. Tests call it between cases."""
    with _failures_lock:
        _failures.clear()


# Requests ------------------------------------------------------------------


class _Body(BaseModel):
    model_config = ConfigDict(extra="ignore")


class Register(_Body):
    username: str = Field(min_length=3, max_length=32, pattern=r"^[A-Za-z0-9._-]+$")
    name: str = Field(min_length=1, max_length=120)
    password: str = Field(min_length=8, max_length=128)
    code: str | None = Field(default=None, max_length=32)

    @field_validator("name")
    @classmethod
    def _name(cls, value: str) -> str:
        value = value.strip()
        if not value:
            raise ValueError("Enter your name")
        return value


class SignIn(_Body):
    # Loose limits, so a wrong guess gets the same 401 as any other.
    username: str = Field(max_length=200)
    password: str = Field(max_length=1024)


class PasswordChange(_Body):
    current: str = Field(max_length=1024)
    new: str = Field(min_length=8, max_length=128)


# Routes --------------------------------------------------------------------


def _user(conn: sqlite3.Connection, user_id: int) -> User:
    return User.from_row(conn.execute("SELECT * FROM users WHERE id = ?", (user_id,)).fetchone())


@router.post("/auth/register")
def register(
    body: Register,
    request: Request,
    response: Response,
    settings: Settings = Depends(get_settings),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """Create a pending student account, sign it in, and join the code it came with.

    The join is kept, so the class or lesson is there once a teacher approves
    the account, but the answer describes it no further than `sharing.redact`
    lets a pending account see.
    """
    if settings.registration == "off":
        raise HTTPException(status_code=403, detail="Registration is closed. Ask your teacher for an account.")
    # Failures here count against the address only. Counting them against the
    # username would let anyone lock a student out by registering their name.
    check_rate(request, None)
    code = db.normalize_code(body.code or "")
    target = sharing.find_code(conn, code) if code else None
    if target is None and (code or settings.registration == "invite"):
        record_failure(request, None)
        if settings.registration == "invite":
            raise HTTPException(status_code=403, detail="You need a valid class or lesson code to register.")
        raise HTTPException(status_code=404, detail="No class or lesson has that code.")

    sub = local_sub(body.username)
    if conn.execute("SELECT 1 FROM users WHERE sub = ?", (sub,)).fetchone() is not None:
        record_failure(request, None)
        raise HTTPException(status_code=409, detail="That username is taken. Try another.")
    password_hash = hash_password(body.password)
    stamp = db.now()
    try:
        user_id = conn.execute(
            """
            INSERT INTO users (sub, username, name, email, role, is_admin, groups,
                               created_at, last_login_at, password_hash, status)
            VALUES (?, ?, ?, '', 'student', 0, '[]', ?, ?, ?, 'pending')
            """,
            (sub, body.username, body.name, stamp, stamp, password_hash),
        ).lastrowid
    except sqlite3.IntegrityError:
        raise HTTPException(status_code=409, detail="That username is taken. Try another.") from None
    start_session(conn, response, int(user_id), settings, request)
    user = _user(conn, int(user_id))
    joined = sharing.redact(user, sharing.join_target(conn, user, target)) if target is not None else None
    log.info("Registered user %s", user_id)
    return {**auth_state(user, settings), "joined": joined}


@router.post("/auth/signin")
def sign_in(
    body: SignIn,
    request: Request,
    response: Response,
    settings: Settings = Depends(get_settings),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> dict[str, Any]:
    """Sign in to an account on this site."""
    username = body.username.strip()
    stamp = claim_attempt(request, username)
    row = conn.execute("SELECT * FROM users WHERE sub = ?", (local_sub(username),)).fetchone()
    stored = row["password_hash"] if row is not None else None
    # An unknown user still costs one scrypt, so timing can't tell the two apart.
    matched = verify_password(body.password, stored or _decoy_hash()) and stored is not None
    if not matched or row is None:
        raise HTTPException(status_code=401, detail=WRONG)
    forgive(request, username, stamp)
    conn.execute("UPDATE users SET last_login_at = ? WHERE id = ?", (db.now(), row["id"]))
    start_session(conn, response, row["id"], settings, request)
    return auth_state(User.from_row(row), settings)


@router.post("/auth/password", status_code=204)
def change_password(
    body: PasswordChange,
    request: Request,
    user: User = Depends(require_signed_in),
    conn: sqlite3.Connection = Depends(db.get_db),
) -> Response:
    """Change your own password, approved or not. Every other session of yours ends."""
    row = conn.execute("SELECT password_hash FROM users WHERE id = ?", (user.id,)).fetchone()
    if not user.sub.startswith(LOCAL_PREFIX) or not row["password_hash"]:
        raise HTTPException(status_code=400, detail="Your account signs in elsewhere, so it has no password here.")
    stamp = claim_attempt(request, user.username)
    if not verify_password(body.current, row["password_hash"]):
        # 403, not 401: the session is fine, only the password is wrong.
        raise HTTPException(status_code=403, detail="Your current password is wrong.")
    forgive(request, user.username, stamp)
    token = request.cookies.get(COOKIE, "")
    with db.transaction(conn):
        conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hash_password(body.new), user.id))
        conn.execute("DELETE FROM sessions WHERE user_id = ? AND token_hash != ?", (user.id, token_hash(token)))
    return Response(status_code=204)


@router.post("/students/{user_id}/reset-password")
def reset_password(
    user_id: int, user: User = Depends(require_teacher), conn: sqlite3.Connection = Depends(db.get_db)
) -> dict[str, str]:
    """Give a student a new random password, shown this once, and end their sessions."""
    student = access.linked_student(conn, user, user_id)
    if student is None:
        raise HTTPException(status_code=404, detail="No such student")
    if not str(student["sub"]).startswith(LOCAL_PREFIX):
        raise HTTPException(status_code=400, detail="This student signs in elsewhere, so they have no password here.")
    password = new_password()
    with db.transaction(conn):
        conn.execute("UPDATE users SET password_hash = ? WHERE id = ?", (hash_password(password), user_id))
        conn.execute("DELETE FROM sessions WHERE user_id = ?", (user_id,))
    log.info("Teacher %s reset the password of user %s", user.id, user_id)
    return {"password": password}
