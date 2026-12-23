import json
from wsgiref.simple_server import make_server

import config
from db import connect
from stripe_webhook import handle_webhook

def get_order(conn, environ, order_id):
    row = conn.execute("SELECT id, status, total_cents, currency FROM orders WHERE id = ?", (order_id,)).fetchone()
    return (200, dict(row)) if row else (404, {"error": "Commande introuvable"})

def health(conn, environ):
    return 200, {"ok": True}

def route(conn, environ):
    method, path = environ["REQUEST_METHOD"], environ["PATH_INFO"]
    if (method, path) == ("GET", "/health"):
        return health(conn, environ)
    if (method, path) == ("POST", "/webhooks/stripe"):
        return handle_webhook(conn, environ)
    if method == "GET" and path.startswith("/orders/") and path[8:].isdigit():
        return get_order(conn, environ, int(path[8:]))
    return 404, {"error": "Route inconnue"}

def make_app(database):
    def app(environ, start_response):
        conn = connect(database)
        try:
            status, payload = route(conn, environ)
        finally:
            conn.close()
        body = json.dumps(payload).encode()
        start_response(f"{status} ", [("Content-Type", "application/json"), ("Content-Length", str(len(body)))])
        return [body]
    return app

if __name__ == "__main__":
    make_server("127.0.0.1", 8000, make_app(config.DATABASE)).serve_forever()
