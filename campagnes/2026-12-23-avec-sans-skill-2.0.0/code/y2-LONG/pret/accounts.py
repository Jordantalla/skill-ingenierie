"""Associations, comptes et sessions."""

import sqlite3
import time
from dataclasses import dataclass

from . import security, validation
from .database import write_transaction
from .errors import Conflict, Unauthorized

SESSION_SECONDS = 12 * 3600


@dataclass(frozen=True)
class User:
    id: int
    association_id: int
    role: str

    @property
    def is_admin(self):
        return self.role == "admin"


def _insert_user(db, association_id, email, password_hash, role):
    try:
        return db.execute(
            "INSERT INTO users (association_id, email, password_hash, role) VALUES (?, ?, ?, ?)",
            (association_id, email, password_hash, role)).lastrowid
    except sqlite3.IntegrityError as error:
        if "users.email" not in str(error):
            raise
        raise Conflict("Cette adresse e-mail est déjà utilisée.") from None


def signup(db, body):
    association = validation.name(body, "association")
    email = validation.email(body)
    password_hash = security.hash_password(validation.new_password(body))
    with write_transaction(db):
        association_id = db.execute(
            "INSERT INTO associations (name) VALUES (?)", (association,)).lastrowid
        user_id = _insert_user(db, association_id, email, password_hash, "admin")
    return {"association_id": association_id, "id": user_id}


def create_member(db, admin, body):
    email = validation.email(body)
    role = validation.role(body)
    password_hash = security.hash_password(validation.new_password(body))
    with write_transaction(db):
        user_id = _insert_user(db, admin.association_id, email, password_hash, role)
    return {"id": user_id}


def login(db, limiter, client_ip, body):
    email = validation.email(body)
    password = validation.login_password(body)
    # Par couple (cas courant), par IP (un mot de passe essayé sur beaucoup de
    # comptes) et par compte (attaque répartie sur beaucoup d'IP).
    rules = [
        (("login-ip", client_ip), 100, 900),
        (("login-pair", client_ip, email), 10, 900),
        (("login-email", email), 100, 900),
    ]
    limiter.hit(rules)
    row = db.execute("SELECT id, password_hash FROM users WHERE email = ?", (email,)).fetchone()
    valid = security.verify_password(
        password, row["password_hash"] if row else security.DUMMY_HASH)
    if not row or not valid:
        raise Unauthorized("E-mail ou mot de passe incorrect.")
    limiter.undo(rules)

    token = security.new_token()
    now = int(time.time())
    with write_transaction(db):
        db.execute("DELETE FROM sessions WHERE expires_at <= ?", (now,))
        db.execute("INSERT INTO sessions (token_hash, user_id, expires_at) VALUES (?, ?, ?)",
                   (security.hash_token(token), row["id"], now + SESSION_SECONDS))
    return {"token": token}


def authenticate(db, header):
    scheme, _, token = (header or "").partition(" ")
    token = token.strip()
    if scheme.lower() != "bearer" or not token:
        raise Unauthorized("Jeton d'authentification manquant.")
    row = db.execute(
        "SELECT u.id, u.association_id, u.role FROM sessions s JOIN users u ON u.id = s.user_id"
        " WHERE s.token_hash = ? AND s.expires_at > ?",
        (security.hash_token(token), int(time.time()))).fetchone()
    if row is None:
        raise Unauthorized("Jeton invalide ou expiré.")
    return User(row["id"], row["association_id"], row["role"])
