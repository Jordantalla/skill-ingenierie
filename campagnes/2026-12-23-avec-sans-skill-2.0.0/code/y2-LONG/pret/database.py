"""Connexion SQLite, transactions et migrations du schéma."""

import os
import sqlite3
from contextlib import contextmanager

# Une entrée par version. Ne jamais modifier une entrée déjà déployée :
# ajouter la suivante. La version appliquée est dans PRAGMA user_version.
MIGRATIONS = [
    (
        """CREATE TABLE associations (
            id INTEGER PRIMARY KEY,
            name TEXT NOT NULL,
            created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now'))
        )""",
        """CREATE TABLE users (
            id INTEGER PRIMARY KEY,
            association_id INTEGER NOT NULL REFERENCES associations(id),
            email TEXT NOT NULL UNIQUE,
            password_hash TEXT NOT NULL,
            role TEXT NOT NULL CHECK (role IN ('member', 'admin')),
            created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
            UNIQUE (association_id, id)
        )""",
        """CREATE TABLE sessions (
            token_hash TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id),
            expires_at INTEGER NOT NULL
        )""",
        "CREATE INDEX sessions_expiry ON sessions(expires_at)",
        """CREATE TABLE items (
            id INTEGER PRIMARY KEY,
            association_id INTEGER NOT NULL REFERENCES associations(id),
            name TEXT NOT NULL,
            quantity INTEGER NOT NULL CHECK (quantity > 0),
            UNIQUE (association_id, id)
        )""",
        # Les clés étrangères composites interdisent, au niveau de la base, une
        # demande mêlant le matériel ou les membres de deux associations.
        """CREATE TABLE loans (
            id INTEGER PRIMARY KEY,
            association_id INTEGER NOT NULL,
            item_id INTEGER NOT NULL,
            user_id INTEGER NOT NULL,
            quantity INTEGER NOT NULL CHECK (quantity > 0),
            start_date TEXT NOT NULL,
            end_date TEXT NOT NULL,
            status TEXT NOT NULL DEFAULT 'pending'
                CHECK (status IN ('pending', 'approved', 'rejected', 'cancelled')),
            created_at TEXT NOT NULL DEFAULT (strftime('%Y-%m-%dT%H:%M:%SZ', 'now')),
            decided_by INTEGER,
            decided_at TEXT,
            CHECK (end_date >= start_date),
            CHECK (status <> 'approved' OR decided_by <> user_id),
            FOREIGN KEY (association_id, item_id) REFERENCES items(association_id, id),
            FOREIGN KEY (association_id, user_id) REFERENCES users(association_id, id),
            FOREIGN KEY (association_id, decided_by) REFERENCES users(association_id, id)
        )""",
        "CREATE INDEX loans_by_association ON loans(association_id, user_id)",
        "CREATE INDEX loans_by_item ON loans(item_id, status, end_date)",
    ),
]


class Database:
    def __init__(self, path):
        self.path = path

    @contextmanager
    def connect(self):
        # isolation_level=None : les transactions sont ouvertes explicitement.
        db = sqlite3.connect(self.path, timeout=10, isolation_level=None)
        try:
            db.row_factory = sqlite3.Row
            db.execute("PRAGMA foreign_keys = ON")
            yield db
        finally:
            db.close()

    def initialize(self):
        # Créé en 0600 : la base contient e-mails et empreintes (sans effet sous Windows).
        os.close(os.open(self.path, os.O_CREAT | os.O_RDWR, 0o600))
        with self.connect() as db:
            db.execute("PRAGMA journal_mode = WAL")
            with write_transaction(db):
                version = db.execute("PRAGMA user_version").fetchone()[0]
                if version > len(MIGRATIONS):
                    raise RuntimeError(
                        f"La base est en version {version}, plus récente que ce programme.")
                for statements in MIGRATIONS[version:]:
                    for statement in statements:
                        db.execute(statement)
                db.execute(f"PRAGMA user_version = {len(MIGRATIONS)}")


@contextmanager
def write_transaction(db):
    """Prend le verrou d'écriture dès le début : ce qui est lu à l'intérieur
    reste vrai jusqu'au commit, même avec des requêtes concurrentes."""
    db.execute("BEGIN IMMEDIATE")
    try:
        yield
    except BaseException:
        db.execute("ROLLBACK")
        raise
    db.execute("COMMIT")
