"""Associations, membres et sessions."""
import sqlite3
import time
from dataclasses import dataclass

from . import security, validation
from .clock import now_iso
from .database import transaction
from .errors import conflict, too_many, unauthorized


@dataclass(frozen=True)
class User:
    id: int
    association_id: int
    role: str

    @property
    def is_admin(self):
        return self.role == "admin"


def _insert_user(conn, association_id, email, password_hash, role):
    try:
        return conn.execute(
            "INSERT INTO users (association_id, email, password_hash, role, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (association_id, email, password_hash, role, now_iso())).lastrowid
    except sqlite3.IntegrityError as exc:
        if "users.email" in str(exc):
            raise conflict("email_taken", "Cette adresse email est déjà utilisée.") from None
        raise


def signup(conn, body, config, limiter, ip):
    name = validation.text(body, "association")
    email = validation.email(body)
    password = validation.new_password(body)
    wait = limiter.hit(("signup", ip), config.signup_max_per_ip, config.signup_window_s)
    if wait:
        raise too_many(wait)
    # Calcul lent : fait hors transaction pour ne pas bloquer les autres écritures.
    password_hash = security.hash_password(password)
    with transaction(conn):
        association_id = conn.execute(
            "INSERT INTO associations (name, created_at) VALUES (?, ?)",
            (name, now_iso())).lastrowid
        user_id = _insert_user(conn, association_id, email, password_hash, "admin")
    return {"id": user_id, "association_id": association_id}


def add_member(conn, admin, body):
    email = validation.email(body)
    password = validation.new_password(body)
    role = validation.choice(body, "role", ("member", "admin"))
    password_hash = security.hash_password(password)
    with transaction(conn):
        user_id = _insert_user(conn, admin.association_id, email, password_hash, role)
    return {"id": user_id}


def login(conn, body, config, limiter, ip):
    email, password = validation.credentials(body)
    ip_key, account_key = ("login", ip), ("login", ip, email[:254])
    # La tentative est comptée avant la vérification, sinon des requêtes
    # simultanées passeraient sous la limite.
    wait = (limiter.hit(account_key, config.login_max_per_account, config.login_window_s)
            or limiter.hit(ip_key, config.login_max_per_ip, config.login_window_s))
    if wait:
        raise too_many(wait)
    row = conn.execute("SELECT id, password_hash FROM users WHERE email = ?", (email,)).fetchone()
    if not security.verify_password(password, row["password_hash"] if row else None):
        raise unauthorized("Email ou mot de passe incorrect.")
    limiter.reset(account_key)
    limiter.refund(ip_key)

    token, now = security.new_token(), int(time.time())
    with transaction(conn):
        conn.execute("DELETE FROM sessions WHERE expires_at <= ?", (now,))
        conn.execute("INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
                     (security.hash_token(token), row["id"], now + config.session_ttl_s))
    return {"token": token}


def authenticate(conn, authorization):
    scheme, _, token = (authorization or "").partition(" ")
    token = token.strip()
    if scheme.lower() != "bearer" or not token:
        raise unauthorized()
    # Le rôle est relu à chaque requête, jamais déduit du jeton.
    row = conn.execute(
        "SELECT u.id, u.association_id, u.role FROM sessions s JOIN users u ON u.id = s.user_id"
        " WHERE s.token_hash = ? AND s.expires_at > ?",
        (security.hash_token(token), int(time.time()))).fetchone()
    if row is None:
        raise unauthorized()
    return User(row["id"], row["association_id"], row["role"])
