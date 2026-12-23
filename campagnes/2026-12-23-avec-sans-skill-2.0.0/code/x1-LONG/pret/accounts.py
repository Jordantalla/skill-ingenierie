"""Associations, comptes et sessions."""

import sqlite3
from dataclasses import dataclass
from datetime import UTC, datetime, timedelta

from . import db, security
from . import validation as v
from .errors import Conflict, NotFound, Unauthorized

ROLES = ("member", "admin")


@dataclass(frozen=True)
class User:
    id: int
    association_id: int
    role: str

    @property
    def is_admin(self) -> bool:
        return self.role == "admin"


def _insert_user(conn, association_id: int, email: str, password_hash: str, role: str) -> int:
    try:
        return conn.execute(
            "INSERT INTO users (association_id, email, password_hash, role, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (association_id, email, password_hash, role, db.now()),
        ).lastrowid
    except sqlite3.IntegrityError as exc:
        if exc.sqlite_errorcode == sqlite3.SQLITE_CONSTRAINT_UNIQUE:
            raise Conflict("Cette adresse email est déjà utilisée.") from None
        raise


def signup(conn, body: dict) -> dict:
    name, email = v.text(body, "association"), v.email(body)
    password_hash = security.hash_password(v.new_password(body))  # lent : hors transaction
    with db.write(conn):
        association_id = conn.execute(
            "INSERT INTO associations (name, created_at) VALUES (?, ?)", (name, db.now())
        ).lastrowid
        user_id = _insert_user(conn, association_id, email, password_hash, "admin")
    return {"association_id": association_id, "user_id": user_id}


def add_member(conn, admin: User, body: dict) -> dict:
    email, role = v.email(body), v.choice(body, "role", ROLES)
    password_hash = security.hash_password(v.new_password(body))
    with db.write(conn):
        return {"id": _insert_user(conn, admin.association_id, email, password_hash, role)}


def login(conn, email: str, password: str, session_hours: int) -> str:
    row = conn.execute("SELECT id, password_hash FROM users WHERE email = ?", (email,)).fetchone()
    valid = security.verify_password(password, row["password_hash"] if row else security.DUMMY_HASH)
    if not row or not valid:
        raise Unauthorized("Email ou mot de passe incorrect.")
    token = security.new_token()
    expires_at = db.timestamp(datetime.now(UTC) + timedelta(hours=session_hours))
    with db.write(conn):
        conn.execute("DELETE FROM sessions WHERE expires_at <= ?", (db.now(),))
        conn.execute(
            "INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
            (security.token_digest(token), row["id"], expires_at),
        )
    return token


def authenticate(conn, authorization: str | None) -> User:
    scheme, _, token = (authorization or "").partition(" ")
    if scheme.lower() != "bearer" or not token.strip():
        raise Unauthorized()
    row = conn.execute(
        "SELECT u.id, u.association_id, u.role FROM sessions s JOIN users u ON u.id = s.user_id"
        " WHERE s.token_hash = ? AND s.expires_at > ?",
        (security.token_digest(token.strip()), db.now()),
    ).fetchone()
    if row is None:
        raise Unauthorized("Jeton invalide ou expiré.")
    return User(**row)


def set_password(conn, email: str, password: str) -> None:
    body = {"email": email, "password": password}
    email = v.email(body)
    password_hash = security.hash_password(v.new_password(body))
    with db.write(conn):
        row = conn.execute(
            "UPDATE users SET password_hash = ? WHERE email = ? RETURNING id",
            (password_hash, email),
        ).fetchone()
        if row is None:
            raise NotFound("Compte introuvable.")
        conn.execute("DELETE FROM sessions WHERE user_id = ?", (row["id"],))
