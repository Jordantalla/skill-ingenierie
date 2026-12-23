"""Accès SQLite : connexions, transactions, migrations, sauvegarde."""

import os
import sqlite3
from contextlib import closing, contextmanager
from datetime import UTC, datetime
from pathlib import Path

MIGRATIONS = Path(__file__).parent / "migrations"


class SchemaError(RuntimeError):
    pass


def now() -> str:
    """Horodatage UTC, à format fixe donc comparable en SQL."""
    return timestamp(datetime.now(UTC))


def timestamp(moment: datetime) -> str:
    return moment.strftime("%Y-%m-%dT%H:%M:%SZ")


def connect(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path, timeout=5, isolation_level=None)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


@contextmanager
def connection(path: str):
    with closing(connect(path)) as conn:
        yield conn


@contextmanager
def write(conn: sqlite3.Connection):
    """Transaction d'écriture. IMMEDIATE prend le verrou dès le début : ce qui est
    lu dans le bloc (stock, statut) reste vrai jusqu'au COMMIT."""
    conn.execute("BEGIN IMMEDIATE")
    try:
        yield conn
    except BaseException:
        conn.execute("ROLLBACK")
        raise
    conn.execute("COMMIT")


def migrate(path: str) -> None:
    """Applique les fichiers NNN_nom.sql manquants, chacun dans sa transaction."""
    scripts = sorted(MIGRATIONS.glob("[0-9][0-9][0-9]_*.sql"))
    with connection(path) as conn:
        conn.execute("PRAGMA journal_mode = WAL")
        current = conn.execute("PRAGMA user_version").fetchone()[0]
        latest = int(scripts[-1].name[:3])
        if current > latest:
            raise SchemaError(
                f"base en version {current}, code en version {latest} : déployer un code plus récent"
            )
        for script in scripts:
            version = int(script.name[:3])
            if version <= current:
                continue
            sql = script.read_text(encoding="utf-8")
            try:
                conn.executescript(
                    f"BEGIN IMMEDIATE;\n{sql}\nPRAGMA user_version = {version};\nCOMMIT;"
                )
            except sqlite3.Error:
                if conn.in_transaction:
                    conn.execute("ROLLBACK")
                raise


def backup(source: str, target: str) -> None:
    if os.path.exists(target):
        raise SchemaError(f"le fichier existe déjà : {target}")
    with connection(source) as src, closing(sqlite3.connect(target)) as dst:
        src.backup(dst)
        result = dst.execute("PRAGMA integrity_check").fetchone()[0]
    if result != "ok":
        raise SchemaError(f"sauvegarde corrompue : {result}")
