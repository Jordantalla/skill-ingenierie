"""Accès SQLite : connexion, transactions, migrations, sauvegarde."""

import os
import sqlite3
from contextlib import closing, contextmanager
from pathlib import Path

# Migrations appliquées dans l'ordre ; `PRAGMA user_version` retient la dernière.
# Ne jamais modifier une migration déjà déployée : en ajouter une à la suite.
# Une instruction par élément, pour que chaque migration soit une transaction.
#
# Les clés étrangères composites (association_id, …) empêchent, au niveau de la
# base, de relier une demande au matériel ou au membre d'une autre association.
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
            active INTEGER NOT NULL DEFAULT 1 CHECK (active IN (0, 1)),
            created_at TEXT NOT NULL,
            UNIQUE (association_id, id)
        )""",
        """CREATE TABLE sessions (
            token_hash TEXT PRIMARY KEY,
            user_id INTEGER NOT NULL REFERENCES users(id) ON DELETE CASCADE,
            expires_at INTEGER NOT NULL
        )""",
        "CREATE INDEX sessions_user ON sessions(user_id)",
        "CREATE INDEX sessions_expiry ON sessions(expires_at)",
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
            association_id INTEGER NOT NULL,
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
            CHECK (start_date <= end_date),
            CHECK (status <> 'approved' OR decided_by <> requester_id),
            FOREIGN KEY (association_id, item_id) REFERENCES items(association_id, id),
            FOREIGN KEY (association_id, requester_id) REFERENCES users(association_id, id),
            FOREIGN KEY (association_id, decided_by) REFERENCES users(association_id, id)
        )""",
        "CREATE INDEX loans_requester ON loans(association_id, requester_id)",
        "CREATE INDEX loans_availability ON loans(item_id, status, end_date)",
    ],
]


def connect(path):
    # isolation_level=None : aucune transaction implicite, voir `transaction`.
    conn = sqlite3.connect(path, timeout=5, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    conn.execute("PRAGMA secure_delete = ON")  # une donnée effacée l'est vraiment
    return conn


@contextmanager
def transaction(conn):
    """Transaction d'écriture. IMMEDIATE prend le verrou dès le départ : ce qui
    est lu dans le bloc ne peut plus changer avant l'écriture."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield conn
    except BaseException:
        conn.rollback()
        raise
    conn.commit()


def init(path):
    """Crée la base si besoin et applique les migrations manquantes."""
    # Fichier lisible par son seul propriétaire (sans effet sous Windows).
    os.close(os.open(path, os.O_CREAT | os.O_RDWR, 0o600))
    with closing(connect(path)) as conn:
        conn.execute("PRAGMA journal_mode = WAL")
        with transaction(conn):
            version = conn.execute("PRAGMA user_version").fetchone()[0]
            if version > len(MIGRATIONS):
                raise RuntimeError(
                    f"La base (version {version}) est plus récente que le programme."
                )
            for statements in MIGRATIONS[version:]:
                for statement in statements:
                    conn.execute(statement)
            conn.execute(f"PRAGMA user_version = {len(MIGRATIONS)}")


def backup(source, destination):
    """Copie cohérente, service en marche, puis contrôle de la copie."""
    destination = Path(destination)
    # O_EXCL : refuse d'écraser une sauvegarde existante.
    os.close(os.open(destination, os.O_CREAT | os.O_EXCL | os.O_RDWR, 0o600))
    try:
        with closing(connect(source)) as src, closing(sqlite3.connect(destination)) as dst:
            src.backup(dst)
            # Fichier unique, sans -wal à côté : plus simple à transporter.
            dst.execute("PRAGMA journal_mode = DELETE")
            result = dst.execute("PRAGMA integrity_check").fetchone()[0]
        if result != "ok":
            raise RuntimeError(f"Sauvegarde corrompue : {result}")
    except BaseException:
        destination.unlink(missing_ok=True)
        raise
