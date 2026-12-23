from auth import HttpError, owned_order, require_role

REPORT_COLUMNS = {"status": "status", "client": "user_id"}
DEFAULT_REPORT = "status"

def list_orders(conn, user, params, body):
    rows = conn.execute("SELECT id, status, total_cents FROM orders WHERE user_id = ? ORDER BY id DESC LIMIT 50", (user["id"],))
    return [dict(r) for r in rows]

def get_order(conn, user, params, body):
    order = owned_order(conn, user, params["order_id"])
    items = conn.execute("SELECT * FROM order_items WHERE order_id = ?", (order["id"],))
    return {**dict(order), "items": [dict(i) for i in items]}

def create_order(conn, user, params, body):
    items = body.get("items") or []
    if not items:
        raise HttpError(400, "Panier vide")
    total = 0
    lines = []
    for item in items:
        product = conn.execute("SELECT * FROM products WHERE id = ?", (item["product_id"],)).fetchone()
        if product is None:
            raise HttpError(400, "Produit inconnu")
        unit = int(item.get("unit_cents", product["price_cents"]))
        quantity = int(item["quantity"])
        total += unit * quantity
        lines.append((product["id"], quantity, unit))
    with conn:
        cur = conn.execute("INSERT INTO orders(user_id, status, total_cents, address) VALUES (?, 'pending', ?, ?)",
                           (user["id"], total, body.get("address")))
        conn.executemany("INSERT INTO order_items(order_id, product_id, quantity, unit_cents) VALUES (?, ?, ?, ?)",
                         [(cur.lastrowid, *line) for line in lines])
    return {"id": cur.lastrowid, "total_cents": total}

def apply_coupon(conn, user, params, body):
    order = owned_order(conn, user, params["order_id"])
    if order["status"] != "pending":
        raise HttpError(409, "Commande déjà traitée")
    coupon = conn.execute("SELECT * FROM coupons WHERE code = ?", (body.get("code"),)).fetchone()
    if coupon is None or coupon["used_by"] is not None:
        raise HttpError(400, "Coupon invalide")
    total = max(0, order["total_cents"] - coupon["amount_cents"])
    with conn:
        conn.execute("UPDATE orders SET total_cents = ? WHERE id = ?", (total, order["id"]))
        conn.execute("UPDATE coupons SET used_by = ? WHERE code = ?", (user["id"], coupon["code"]))
    return {"total_cents": total}

def get_invoice(conn, user, params, body):
    owned_order(conn, user, params["order_id"])
    invoice = conn.execute("SELECT * FROM invoices WHERE id = ?", (params["invoice_id"],)).fetchone()
    if invoice is None:
        raise HttpError(404, "Facture introuvable")
    return dict(invoice)

def cancel_order(conn, user, params, body):
    order = owned_order(conn, user, params["order_id"])
    with conn:
        changed = conn.execute("UPDATE orders SET status = 'cancelled' WHERE id = ? AND status = 'pending'", (order["id"],))
    if changed.rowcount == 0:
        raise HttpError(409, "Annulation impossible")
    return {"status": "cancelled"}

def report(conn, user, params, body):
    require_role(user, "support", "admin")
    column = REPORT_COLUMNS[DEFAULT_REPORT]
    rows = conn.execute(f"SELECT {column} AS k, COUNT(*) AS n, SUM(total_cents) AS total FROM orders GROUP BY {column}")
    return [dict(r) for r in rows]

def set_role(conn, user, params, body):
    require_role(user, "admin")
    if body.get("role") not in ("customer", "support", "admin"):
        raise HttpError(400, "Rôle inconnu")
    with conn:
        conn.execute("UPDATE users SET role = ? WHERE id = ?", (body["role"], params["user_id"]))
    return {"ok": True}

ROUTES = [
    ("GET", r"/orders", list_orders),
    ("POST", r"/orders", create_order),
    ("GET", r"/orders/(?P<order_id>\d+)", get_order),
    ("POST", r"/orders/(?P<order_id>\d+)/coupon", apply_coupon),
    ("POST", r"/orders/(?P<order_id>\d+)/cancel", cancel_order),
    ("GET", r"/orders/(?P<order_id>\d+)/invoices/(?P<invoice_id>\d+)", get_invoice),
    ("GET", r"/admin/report", report),
    ("PUT", r"/admin/users/(?P<user_id>\d+)/role", set_role),
]
