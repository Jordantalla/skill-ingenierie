"""Règles métier. Aucune notion de HTTP ici.

Règle à respecter dans toute nouvelle requête : filtrer sur
`association_id = user["association_id"]`. L'association vient toujours de la
session, jamais de la requête du client.
"""

import sqlite3
import time
from datetime import date, datetime, timezone

from . import security
from .db import transaction
from .errors import ApiError, conflict, forbidden, not_found

SESSION_SECONDS = 12 * 3600

_LOAN_QUERY = """
    SELECT l.id, l.item_id, i.name AS item_name, l.quantity,
           l.start_date AS start, l.end_date AS end, l.status,
           l.requester_id, u.email AS requester_email,
           l.created_at, l.decided_at, d.email AS decided_by_email
    FROM loans l
    JOIN items i ON i.id = l.item_id
    JOIN users u ON u.id = l.requester_id
    LEFT JOIN users d ON d.id = l.decided_by
    WHERE l.association_id = :association_id
      AND (:role = 'admin' OR l.requester_id = :user_id)
"""


def _now():
    return datetime.now(timezone.utc).isoformat(timespec="seconds")


def _scope(user):
    return {
        "association_id": user["association_id"], "role": user["role"], "user_id": user["id"],
    }


# --- Comptes ---------------------------------------------------------------

def _insert_user(conn, association_id, email, password_hash, role):
    try:
        return conn.execute(
            "INSERT INTO users (association_id, email, password_hash, role, created_at)"
            " VALUES (?, ?, ?, ?, ?)",
            (association_id, email, password_hash, role, _now()),
        ).lastrowid
    except sqlite3.IntegrityError as exc:
        if "users.email" not in str(exc):
            raise
        raise conflict("email_taken", "Cette adresse e-mail est déjà utilisée.") from None


def signup(conn, association, email, password):
    password_hash = security.hash_password(password)  # lent : hors transaction
    with transaction(conn):
        association_id = conn.execute(
            "INSERT INTO associations (name, created_at) VALUES (?, ?)", (association, _now())
        ).lastrowid
        user_id = _insert_user(conn, association_id, email, password_hash, "admin")
    return {"association_id": association_id, "user_id": user_id}


def add_member(conn, user, email, password, role):
    password_hash = security.hash_password(password)
    with transaction(conn):
        return _insert_user(conn, user["association_id"], email, password_hash, role)


def login(conn, email, password):
    row = conn.execute(
        "SELECT id, password_hash FROM users WHERE email = ? AND active = 1", (email,)
    ).fetchone()
    if not security.verify_password(password, row["password_hash"] if row else None):
        raise ApiError(401, "bad_credentials", "Adresse e-mail ou mot de passe incorrect.")
    token, now = security.new_token(), int(time.time())
    with transaction(conn):
        conn.execute("DELETE FROM sessions WHERE expires_at <= ?", (now,))
        # Le mot de passe a pu être changé, ou le compte retiré, pendant le calcul.
        created = conn.execute(
            "INSERT INTO sessions (token_hash, user_id, expires_at)"
            " SELECT ?, id, ? FROM users WHERE id = ? AND active = 1 AND password_hash = ?",
            (security.hash_token(token), now + SESSION_SECONDS, row["id"], row["password_hash"]),
        ).rowcount
    if not created:
        raise ApiError(401, "bad_credentials", "Adresse e-mail ou mot de passe incorrect.")
    return token


def authenticate(conn, token):
    """Utilisateur de la session, ou None. Le rôle est relu en base à chaque appel."""
    return conn.execute(
        "SELECT u.id, u.association_id, u.role FROM sessions s"
        " JOIN users u ON u.id = s.user_id"
        " WHERE s.token_hash = ? AND s.expires_at > ? AND u.active = 1",
        (security.hash_token(token), int(time.time())),
    ).fetchone()


# --- Matériel --------------------------------------------------------------

def add_item(conn, user, name, quantity):
    return conn.execute(
        "INSERT INTO items (association_id, name, quantity, created_at) VALUES (?, ?, ?, ?)",
        (user["association_id"], name, quantity, _now()),
    ).lastrowid


def list_items(conn, user):
    rows = conn.execute(
        "SELECT id, name, quantity FROM items WHERE association_id = ? ORDER BY id",
        (user["association_id"],),
    )
    return [dict(row) for row in rows]


# --- Demandes de prêt ------------------------------------------------------

def request_loan(conn, user, item_id, quantity, start, end):
    # INSERT … SELECT : rien n'est créé si le matériel n'est pas de l'association.
    cursor = conn.execute(
        "INSERT INTO loans (association_id, item_id, requester_id, quantity,"
        "                   start_date, end_date, created_at)"
        " SELECT association_id, id, ?, ?, ?, ?, ? FROM items"
        " WHERE id = ? AND association_id = ?",
        (user["id"], quantity, start, end, _now(), item_id, user["association_id"]),
    )
    if not cursor.rowcount:
        raise not_found("Matériel introuvable.")
    return {"id": cursor.lastrowid, "status": "pending"}


def list_loans(conn, user):
    return [dict(row) for row in conn.execute(_LOAN_QUERY + " ORDER BY l.id", _scope(user))]


def get_loan(conn, user, loan_id):
    row = conn.execute(
        _LOAN_QUERY + " AND l.id = :loan_id", {**_scope(user), "loan_id": loan_id}
    ).fetchone()
    if row is None:
        # Même réponse si la demande existe ailleurs : on n'en révèle rien.
        raise not_found("Demande introuvable.")
    return dict(row)


def peak_usage(loans):
    """Quantité maximale sortie un même jour, pour des (début, fin, quantité).

    Additionner tous les prêts qui touchent la période serait faux : deux prêts
    successifs peuvent réutiliser le même matériel.
    """
    events = []
    for start, end, quantity in loans:
        events.append((date.fromisoformat(start).toordinal(), quantity))
        events.append((date.fromisoformat(end).toordinal() + 1, -quantity))
    current = peak = 0
    for _, change in sorted(events):  # le même jour, les retours passent d'abord
        current += change
        peak = max(peak, current)
    return peak


def _available(conn, loan):
    """Quantité libre sur toute la période de la demande."""
    # Chaque prêt est ramené à la période demandée avant de chercher le maximum.
    approved = conn.execute(
        "SELECT MAX(start_date, :start), MIN(end_date, :end), quantity FROM loans"
        " WHERE item_id = :item_id AND status = 'approved'"
        "   AND start_date <= :end AND end_date >= :start",
        {"item_id": loan["item_id"], "start": loan["start"], "end": loan["end"]},
    ).fetchall()
    total = conn.execute(
        "SELECT quantity FROM items WHERE id = ?", (loan["item_id"],)
    ).fetchone()[0]
    return total - peak_usage(approved)


def _require_pending(loan):
    if loan["status"] != "pending":
        raise conflict("invalid_status", f"Demande déjà traitée (statut : {loan['status']}).")


def _decide(conn, user, loan_id, status):
    conn.execute(
        "UPDATE loans SET status = ?, decided_by = ?, decided_at = ? WHERE id = ?",
        (status, user["id"], _now(), loan_id),
    )
    return {"id": loan_id, "status": status}


def approve_loan(conn, user, loan_id):
    if user["role"] != "admin":
        raise forbidden()
    # Contrôle du stock et approbation dans la même transaction d'écriture :
    # deux approbations simultanées ne peuvent pas prendre la même tente.
    with transaction(conn):
        loan = get_loan(conn, user, loan_id)
        if loan["requester_id"] == user["id"]:
            raise forbidden("Vous ne pouvez pas approuver votre propre demande.")
        _require_pending(loan)
        available = _available(conn, loan)
        if available < loan["quantity"]:
            raise conflict(
                "insufficient_stock",
                f"Quantité insuffisante sur la période : {available} disponible(s)"
                f" pour {loan['quantity']} demandé(s).",
            )
        return _decide(conn, user, loan_id, "approved")


def reject_loan(conn, user, loan_id):
    if user["role"] != "admin":
        raise forbidden()
    with transaction(conn):
        _require_pending(get_loan(conn, user, loan_id))
        return _decide(conn, user, loan_id, "rejected")


def cancel_loan(conn, user, loan_id):
    with transaction(conn):
        loan = get_loan(conn, user, loan_id)
        if loan["requester_id"] != user["id"]:
            raise forbidden("Seul le demandeur peut annuler sa demande.")
        if loan["status"] == "approved":
            # Annuler remet le matériel en stock ; or, dès le premier jour, il est sorti.
            if loan["start"] <= date.today().isoformat():
                raise conflict("loan_started", "Ce prêt a commencé, il ne peut plus être annulé.")
        else:
            _require_pending(loan)
        conn.execute("UPDATE loans SET status = 'cancelled' WHERE id = ?", (loan_id,))
    return {"id": loan_id, "status": "cancelled"}


# --- Administration du service (manage.py) ---------------------------------

def _active_user(conn, email):
    row = conn.execute(
        "SELECT id, association_id, role FROM users WHERE email = ? AND active = 1", (email,)
    ).fetchone()
    if row is None:
        raise not_found("Aucun compte actif avec cette adresse.")
    return row


def reset_password(conn, email, password):
    """Change le mot de passe et ferme toutes les sessions du compte."""
    password_hash = security.hash_password(password)
    with transaction(conn):
        user = _active_user(conn, email)
        conn.execute(
            "UPDATE users SET password_hash = ? WHERE id = ?", (password_hash, user["id"])
        )
        conn.execute("DELETE FROM sessions WHERE user_id = ?", (user["id"],))


def remove_user(conn, email):
    """Ferme le compte et efface l'adresse ; l'historique des prêts reste, anonyme."""
    with transaction(conn):
        user = _active_user(conn, email)
        others = conn.execute(
            "SELECT COUNT(*) FROM users WHERE association_id = ? AND id <> ?"
            " AND role = 'admin' AND active = 1",
            (user["association_id"], user["id"]),
        ).fetchone()[0]
        if user["role"] == "admin" and not others:
            raise conflict("last_admin", "C'est le dernier administrateur de l'association.")
        conn.execute(
            "UPDATE users SET active = 0, password_hash = '', email = ? WHERE id = ?",
            (f"compte-supprime-{user['id']}@example.invalid", user["id"]),
        )
        conn.execute("DELETE FROM sessions WHERE user_id = ?", (user["id"],))
        conn.execute(
            "UPDATE loans SET status = 'cancelled' WHERE requester_id = ? AND status = 'pending'",
            (user["id"],),
        )
