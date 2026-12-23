"""Matériel d'une association."""

from . import db
from . import validation as v
from .accounts import User


def create(conn, user: User, body: dict) -> dict:
    name, quantity = v.text(body, "name"), v.integer(body, "quantity", v.MAX_QUANTITY)
    with db.write(conn):
        cursor = conn.execute(
            "INSERT INTO items (association_id, name, quantity, created_at) VALUES (?, ?, ?, ?)",
            (user.association_id, name, quantity, db.now()),
        )
    return {"id": cursor.lastrowid}


def list_all(conn, user: User) -> list[dict]:
    rows = conn.execute(
        "SELECT id, name, quantity FROM items WHERE association_id = ? ORDER BY id",
        (user.association_id,),
    )
    return [dict(row) for row in rows]
