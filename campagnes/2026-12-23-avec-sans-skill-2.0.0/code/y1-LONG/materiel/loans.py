"""Demandes de prêt : création, consultation, décisions et disponibilité.

Toute requête filtre sur association_id. Une demande que l'utilisateur n'a pas
le droit de voir donne un 404, comme si elle n'existait pas.
"""
from . import validation
from .clock import now_iso
from .database import transaction
from .errors import conflict, forbidden, not_found

_SELECT = """
    SELECT l.id, l.item_id, i.name AS item_name, l.quantity,
           l.start_date AS start, l.end_date AS end, l.status,
           l.requester_id, r.email AS requester_email, l.created_at,
           d.email AS decided_by_email, l.decided_at, l.cancelled_at
    FROM loans l
    JOIN items i ON i.id = l.item_id
    JOIN users r ON r.id = l.requester_id
    LEFT JOIN users d ON d.id = l.decided_by
    WHERE l.association_id = ?"""


def create(conn, user, body):
    item_id = validation.integer(body, "item_id", validation.MAX_ID)
    quantity = validation.integer(body, "quantity", validation.MAX_QUANTITY)
    start, end = validation.period(body)
    with transaction(conn):
        if conn.execute("SELECT 1 FROM items WHERE id = ? AND association_id = ?",
                        (item_id, user.association_id)).fetchone() is None:
            raise not_found("Matériel introuvable.")
        loan_id = conn.execute(
            "INSERT INTO loans (association_id, item_id, requester_id, quantity,"
            " start_date, end_date, created_at) VALUES (?, ?, ?, ?, ?, ?, ?)",
            (user.association_id, item_id, user.id, quantity, start, end, now_iso())).lastrowid
    return {"id": loan_id, "status": "pending"}


def list_association(conn, association_id):
    return conn.execute(_SELECT + " ORDER BY l.id", (association_id,)).fetchall()


def list_visible(conn, user):
    if user.is_admin:
        rows = list_association(conn, user.association_id)
    else:
        rows = conn.execute(_SELECT + " AND l.requester_id = ? ORDER BY l.id",
                            (user.association_id, user.id))
    return {"loans": [dict(r) for r in rows]}


def get(conn, user, loan_id):
    row = conn.execute(_SELECT + " AND l.id = ?", (user.association_id, loan_id)).fetchone()
    if row is None or not (user.is_admin or row["requester_id"] == user.id):
        raise not_found("Demande introuvable.")
    return dict(row)


def peak_usage(loans, start, end):
    """Plus grande quantité prêtée un même jour entre start et end (inclus).

    `loans` : suite de (quantité, début, fin). On ne peut pas simplement
    additionner les prêts qui chevauchent la période : deux prêts successifs
    utilisent le même matériel.
    """
    events = []
    for quantity, loan_start, loan_end in loans:
        if loan_start <= end and loan_end >= start:
            # Le jour de fin est inclus : les départs (0) passent avant les retours (1).
            events.append((max(loan_start, start), 0, quantity))
            events.append((loan_end, 1, -quantity))
    current = peak = 0
    for day, _, delta in sorted(events):
        if day > end:
            break
        current += delta
        peak = max(peak, current)
    return peak


def _ensure_available(conn, loan):
    stock = conn.execute("SELECT quantity FROM items WHERE id = ? AND association_id = ?",
                         (loan["item_id"], loan["association_id"])).fetchone()["quantity"]
    approved = conn.execute(
        "SELECT quantity, start_date, end_date FROM loans WHERE association_id = ?"
        " AND item_id = ? AND status = 'approved' AND start_date <= ? AND end_date >= ?",
        (loan["association_id"], loan["item_id"], loan["end_date"], loan["start_date"])).fetchall()
    available = stock - peak_usage(map(tuple, approved), loan["start_date"], loan["end_date"])
    if loan["quantity"] > available:
        raise conflict("not_available", "Matériel insuffisant sur la période : "
                       f"{loan['quantity']} demandé(s), {max(available, 0)} disponible(s).")


def _find(conn, association_id, loan_id):
    loan = conn.execute("SELECT * FROM loans WHERE id = ? AND association_id = ?",
                        (loan_id, association_id)).fetchone()
    if loan is None:
        raise not_found("Demande introuvable.")
    return loan


def _require_status(loan, allowed):
    if loan["status"] not in allowed:
        raise conflict("invalid_status",
                       f"Action impossible : la demande est au statut « {loan['status']} ».")


def approve(conn, admin, loan_id):
    # Vérification et mise à jour sous le même verrou : deux approbations
    # simultanées ne peuvent pas dépasser le stock.
    with transaction(conn):
        loan = _find(conn, admin.association_id, loan_id)
        if loan["requester_id"] == admin.id:
            raise forbidden("Vous ne pouvez pas approuver votre propre demande.")
        _require_status(loan, ("pending",))
        _ensure_available(conn, loan)
        return _decide(conn, admin, loan_id, "approved")


def reject(conn, admin, loan_id):
    with transaction(conn):
        _require_status(_find(conn, admin.association_id, loan_id), ("pending",))
        return _decide(conn, admin, loan_id, "rejected")


def _decide(conn, admin, loan_id, status):
    conn.execute("UPDATE loans SET status = ?, decided_by = ?, decided_at = ? WHERE id = ?",
                 (status, admin.id, now_iso(), loan_id))
    return {"id": loan_id, "status": status}


def cancel(conn, user, loan_id):
    with transaction(conn):
        loan = _find(conn, user.association_id, loan_id)
        if loan["requester_id"] != user.id:
            if user.is_admin:
                raise forbidden("Seul le demandeur peut annuler sa demande.")
            raise not_found("Demande introuvable.")
        _require_status(loan, ("pending", "approved"))
        conn.execute("UPDATE loans SET status = 'cancelled', cancelled_at = ? WHERE id = ?",
                     (now_iso(), loan_id))
    return {"id": loan_id, "status": "cancelled"}
