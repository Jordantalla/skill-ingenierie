"""Matériel d'une association."""
from . import validation
from .clock import now_iso
from .database import transaction


def create(conn, admin, body):
    name = validation.text(body, "name")
    quantity = validation.integer(body, "quantity", validation.MAX_QUANTITY)
    with transaction(conn):
        item_id = conn.execute(
            "INSERT INTO items (association_id, name, quantity, created_at) VALUES (?, ?, ?, ?)",
            (admin.association_id, name, quantity, now_iso())).lastrowid
    return {"id": item_id}


def list_all(conn, user):
    rows = conn.execute("SELECT id, name, quantity FROM items WHERE association_id = ? ORDER BY id",
                        (user.association_id,))
    return {"items": [dict(r) for r in rows]}
