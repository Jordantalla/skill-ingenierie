"""Connexion SQLite, transactions et migrations.

Pour faire évoluer le schéma : ajouter une entrée à la fin de MIGRATIONS,
sans jamais modifier une entrée déjà déployée.
"""
import os
import sqlite3
from contextlib import closing, contextmanager

# Les clés étrangères composites (association_id, …) font garantir par la base
# qu'une demande ne relie jamais des données de deux associations.
MIGRATIONS = [
    [
        """CREATE TABLE associations (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            name TEXT NOT NULL,
            created_at TEXT NOT NULL
        )""",
        """CREATE TABLE users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            association_id INTEGER NOT NULL REFERENCES associations(id),
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK (role IN ('member', 'admin')),
            created_at TEXT NOT NULL,
            UNIQUE (association_id, id)
        )""",
        """CREATE TABLE sessions (
            token_hash TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            expires_at INTEGER NOT NULL
        )""",
        "CREATE INDEX sessions_expiry ON sessions(expires_at)",
        "CREATE INDEX sessions_user ON sessions(user_id)",
        """CREATE TABLE items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            association_id INTEGER NOT NULL REFERENCES associations(id),
            name TEXT NOT NULL,
            quantity INTEGER NOT NULL CHECK (quantity > 0),
            created_at TEXT NOT NULL,
            UNIQUE (association_id, id)
        )""",
        """CREATE TABLE loans (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            association_id INTEGER NOT NULL REFERENCES associations(id),
            item_id INTEGER NOT NULL,
            requester_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL CHECK (quantity > 0),
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending'
                CHECK (status IN ('pending', 'approved', 'rejected', 'cancelled')),
            created_at TEXT NOT NULL,
            decided_by INTEGER,
            decided_at TEXT,
            cancelled_at TEXT,
            CHECK (start_date <= end_date),
            FOREIGN KEY (association_id, item_id) REFERENCES items(association_id, id),
            FOREIGN KEY (association_id, requester_id) REFERENCES users(association_id, id),
            FOREIGN KEY (association_id, decided_by) REFERENCES users(association_id, id)
        )""",
        "CREATE INDEX loans_availability ON loans(association_id, item_id, status, end_date)",
        "CREATE INDEX loans_requester ON loans(association_id, requester_id)",
    ],
]


class SchemaError(Exception):
    pass


def connect(path):
    # isolation_level=None : les transactions sont ouvertes explicitement.
    conn = sqlite3.connect(path, timeout=10, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def transaction(conn):
    """Transaction d'écriture. Le verrou est pris dès le début, donc ce qui est
    lu dans le bloc reste vrai jusqu'au commit."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield
        conn.execute("COMMIT")
    except BaseException:
        if conn.in_transaction:
            conn.execute("ROLLBACK")
        raise


def initialize(path):
    # Créé avec des droits restreints : la base contient des données personnelles.
    os.close(os.open(path, os.O_CREAT | os.O_RDWR, 0o600))
    try:
        with closing(connect(path)) as conn:
            conn.execute("PRAGMA journal_mode = WAL")
            with transaction(conn):
                version = conn.execute("PRAGMA user_version").fetchone()[0]
                if version > len(MIGRATIONS):
                    raise SchemaError("la base a été créée par une version plus récente du service")
                for statements in MIGRATIONS[version:]:
                    for statement in statements:
                        conn.execute(statement)
                conn.execute(f"PRAGMA user_version = {len(MIGRATIONS)}")
    except sqlite3.Error as exc:
        raise SchemaError(f"base inutilisable ({exc})") from exc
