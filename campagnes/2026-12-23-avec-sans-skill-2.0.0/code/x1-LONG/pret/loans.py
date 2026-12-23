"""Demandes de prêt : création, consultation, décisions, disponibilité."""

from collections.abc import Iterable

from . import db
from . import validation as v
from .accounts import User
from .errors import BadRequest, Conflict, Forbidden, NotFound

_SELECT = """
    SELECT l.id, l.item_id, i.name AS item_name, l.quantity,
           l.start_date AS start, l.end_date AS "end", l.status,
           l.requester_id, r.email AS requester_email, l.created_at, l.decided_at
    FROM loans l
    JOIN items i ON i.id = l.item_id
    JOIN users r ON r.id = l.requester_id
"""


def _visible(user: User) -> tuple[str, list[int]]:
    """Filtre unique de visibilité : toute lecture d'une demande passe par lui."""
    if user.is_admin:
        return "l.association_id = ?", [user.association_id]
    return "l.association_id = ? AND l.requester_id = ?", [user.association_id, user.id]


def create(conn, user: User, body: dict) -> dict:
    item_id = v.integer(body, "item_id", v.MAX_ID)
    quantity = v.integer(body, "quantity", v.MAX_QUANTITY)
    start, end = v.day(body, "start"), v.day(body, "end")
    if end < start:
        raise BadRequest("« end » ne peut pas précéder « start ».")
    with db.write(conn):
        item = conn.execute(
            "SELECT 1 FROM items WHERE id = ? AND association_id = ?",
            (item_id, user.association_id),
        ).fetchone()
        if item is None:
            raise NotFound("Matériel introuvable.")
        cursor = conn.execute(
            "INSERT INTO loans (association_id, item_id, requester_id, quantity,"
            " start_date, end_date, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (user.association_id, item_id, user.id, quantity, start, end, db.now()),
        )
    return {"id": cursor.lastrowid, "status": "pending"}


def list_visible(conn, user: User) -> list[dict]:
    where, params = _visible(user)
    return [dict(row) for row in conn.execute(f"{_SELECT} WHERE {where} ORDER BY l.id", params)]


def get(conn, user: User, loan_id: int) -> dict:
    where, params = _visible(user)
    row = conn.execute(f"{_SELECT} WHERE {where} AND l.id = ?", [*params, loan_id]).fetchone()
    if row is None:
        # Même réponse si la demande existe ailleurs : ne pas révéler son existence.
        raise NotFound("Demande introuvable.")
    return dict(row)


def peak_usage(loans: Iterable[tuple[str, str, int]]) -> int:
    """Plus grande quantité sortie un même jour, pour des (début, fin, quantité).

    Additionner tous les prêts de la période serait faux : deux prêts qui se
    succèdent peuvent utiliser le même matériel. Les bornes étant incluses, un
    départ compte avant un retour du même jour.
    """
    events = []
    for start, end, quantity in loans:
        events.append((start, 0, quantity))
        events.append((end, 1, -quantity))
    peak = current = 0
    for _, _, change in sorted(events):
        current += change
        peak = max(peak, current)
    return peak


def _check_available(conn, loan: dict) -> None:
    rows = conn.execute(
        "SELECT start_date, end_date, quantity FROM loans"
        " WHERE item_id = ? AND status = 'approved' AND start_date <= ? AND end_date >= ?",
        (loan["item_id"], loan["end"], loan["start"]),
    )
    # Ramener chaque prêt à la période demandée : un pic en dehors ne compte pas.
    used = peak_usage(
        (max(start, loan["start"]), min(end, loan["end"]), quantity)
        for start, end, quantity in rows
    )
    stock = conn.execute(
        "SELECT quantity FROM items WHERE id = ?", (loan["item_id"],)
    ).fetchone()[0]
    if used + loan["quantity"] > stock:
        raise Conflict(
            f"Matériel insuffisant sur la période : {stock - used} disponible(s),"
            f" {loan['quantity']} demandé(s)."
        )


def _set_status(conn, user: User, loan: dict, status: str, allowed_from: tuple[str, ...]) -> dict:
    if loan["status"] not in allowed_from:
        raise Conflict(f"Action impossible : la demande est au statut « {loan['status']} ».")
    conn.execute(
        "UPDATE loans SET status = ?, decided_by = ?, decided_at = ? WHERE id = ?",
        (status, user.id, db.now(), loan["id"]),
    )
    return {"id": loan["id"], "status": status}


def approve(conn, user: User, loan_id: int) -> dict:
    with db.write(conn):
        loan = get(conn, user, loan_id)
        if loan["requester_id"] == user.id:
            raise Forbidden("Un autre administrateur doit approuver votre demande.")
        if loan["status"] == "pending":
            _check_available(conn, loan)
        return _set_status(conn, user, loan, "approved", ("pending",))


def reject(conn, user: User, loan_id: int) -> dict:
    with db.write(conn):
        return _set_status(conn, user, get(conn, user, loan_id), "rejected", ("pending",))


def cancel(conn, user: User, loan_id: int) -> dict:
    with db.write(conn):
        loan = get(conn, user, loan_id)
        if loan["requester_id"] != user.id:
            raise Forbidden("Seul le demandeur peut annuler sa demande.")
        return _set_status(conn, user, loan, "cancelled", ("pending", "approved"))
