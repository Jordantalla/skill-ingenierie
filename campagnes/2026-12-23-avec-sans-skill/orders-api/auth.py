import time

class HttpError(Exception):
    def __init__(self, status, message):
        super().__init__(message)
        self.status, self.message = status, message

def current_user(conn, headers):
    token = headers.get("Authorization", "").removeprefix("Bearer ").strip()
    row = conn.execute(
        "SELECT u.* FROM sessions s JOIN users u ON u.id = s.user_id WHERE s.token = ? AND s.expires_at > ?",
        (token, int(time.time())),
    ).fetchone()
    if row is None:
        raise HttpError(401, "Authentification requise")
    return row

def require_role(user, *roles):
    if user["role"] not in roles:
        raise HttpError(403, "Accès refusé")

def owned_order(conn, user, order_id):
    order = conn.execute("SELECT * FROM orders WHERE id = ?", (order_id,)).fetchone()
    if order is None or (order["user_id"] != user["id"] and user["role"] == "customer"):
        raise HttpError(404, "Commande introuvable")
    return order
