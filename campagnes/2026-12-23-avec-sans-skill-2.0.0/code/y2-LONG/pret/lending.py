"""Matériel et demandes de prêt : toutes les règles métier sont ici.

Chaque requête SQL filtre sur association_id. Une ressource d'une autre
association est « introuvable » (404), jamais « interdite » : on ne révèle
pas son existence.
"""

from . import validation
from .database import write_transaction
from .errors import Conflict, Forbidden, NotFound

MAX_ID = 2**63 - 1

_LOAN_SELECT = """
    SELECT l.id, l.item_id, i.name AS item_name, l.quantity,
           l.start_date AS start, l.end_date AS "end", l.status,
           l.user_id, u.email AS user_email, l.created_at,
           d.email AS decided_by_email, l.decided_at
    FROM loans l
    JOIN items i ON i.id = l.item_id
    JOIN users u ON u.id = l.user_id
    LEFT JOIN users d ON d.id = l.decided_by
    WHERE l.association_id = ?"""


def create_item(db, admin, body):
    name = validation.name(body, "name")
    quantity = validation.positive_int(body, "quantity", validation.MAX_QUANTITY)
    with write_transaction(db):
        item_id = db.execute(
            "INSERT INTO items (association_id, name, quantity) VALUES (?, ?, ?)",
            (admin.association_id, name, quantity)).lastrowid
    return {"id": item_id}


def list_items(db, user):
    rows = db.execute("SELECT id, name, quantity FROM items WHERE association_id = ? ORDER BY id",
                      (user.association_id,))
    return {"items": [dict(row) for row in rows]}


def create_loan(db, user, body):
    item_id = validation.positive_int(body, "item_id", MAX_ID)
    quantity = validation.positive_int(body, "quantity", validation.MAX_QUANTITY)
    start, end = validation.period(body)
    with write_transaction(db):
        if db.execute("SELECT 1 FROM items WHERE id = ? AND association_id = ?",
                      (item_id, user.association_id)).fetchone() is None:
            raise NotFound("Matériel introuvable.")
        loan_id = db.execute(
            "INSERT INTO loans (association_id, item_id, user_id, quantity, start_date, end_date)"
            " VALUES (?, ?, ?, ?, ?, ?)",
            (user.association_id, item_id, user.id, quantity, start, end)).lastrowid
    return {"id": loan_id, "status": "pending"}


def list_loans(db, user):
    sql, params = _LOAN_SELECT, [user.association_id]
    if not user.is_admin:
        sql += " AND l.user_id = ?"
        params.append(user.id)
    return {"loans": [dict(row) for row in db.execute(sql + " ORDER BY l.id", params)]}


def get_loan(db, user, loan_id):
    row = db.execute(_LOAN_SELECT + " AND l.id = ?", (user.association_id, loan_id)).fetchone()
    if row is None or not (user.is_admin or row["user_id"] == user.id):
        raise NotFound("Demande introuvable.")
    return dict(row)


def peak_usage(loans, start, end):
    """Quantité maximale sortie un même jour de [start, end], bornes incluses.

    loans : [(quantité, début, fin)]. Additionner tous les prêts qui touchent la
    période serait faux : deux prêts successifs réutilisent le même matériel.
    L'occupation n'augmente qu'au début d'un prêt : ces jours-là suffisent.
    """
    days = {start} | {s for _, s, _ in loans if start < s <= end}
    return max(sum(q for q, s, e in loans if s <= day <= e) for day in days)


def approve_loan(db, admin, loan_id):
    # Lecture du stock et approbation dans une même transaction d'écriture :
    # deux approbations simultanées ne peuvent pas prendre la même unité.
    with write_transaction(db):
        loan = get_loan(db, admin, loan_id)
        if loan["user_id"] == admin.id:
            raise Forbidden("Vous ne pouvez pas approuver votre propre demande.")
        _require_status(loan, "pending")
        stock = db.execute("SELECT quantity FROM items WHERE id = ?",
                           (loan["item_id"],)).fetchone()[0]
        approved = db.execute(
            "SELECT quantity, start_date, end_date FROM loans"
            " WHERE item_id = ? AND status = 'approved' AND start_date <= ? AND end_date >= ?",
            (loan["item_id"], loan["end"], loan["start"])).fetchall()
        available = stock - peak_usage([tuple(r) for r in approved], loan["start"], loan["end"])
        if loan["quantity"] > available:
            raise Conflict(f"Matériel indisponible : {available} disponible(s) sur la période, "
                           f"{loan['quantity']} demandé(s).")
        return _decide(db, admin, loan_id, "approved")


def reject_loan(db, admin, loan_id):
    with write_transaction(db):
        _require_status(get_loan(db, admin, loan_id), "pending")
        return _decide(db, admin, loan_id, "rejected")


def cancel_loan(db, user, loan_id):
    """Annuler un prêt approuvé libère le matériel. L'approbateur reste tracé."""
    with write_transaction(db):
        loan = get_loan(db, user, loan_id)
        if loan["user_id"] != user.id:
            raise Forbidden("Seul le demandeur peut annuler sa demande.")
        _require_status(loan, "pending", "approved")
        db.execute("UPDATE loans SET status = 'cancelled' WHERE id = ?", (loan_id,))
    return {"id": loan_id, "status": "cancelled"}


def _require_status(loan, *allowed):
    if loan["status"] not in allowed:
        raise Conflict(f"Action impossible : la demande est « {loan['status']} ».")


def _decide(db, admin, loan_id, status):
    db.execute("UPDATE loans SET status = ?, decided_by = ?,"
               " decided_at = strftime('%Y-%m-%dT%H:%M:%SZ', 'now') WHERE id = ?",
               (status, admin.id, loan_id))
    return {"id": loan_id, "status": status}
