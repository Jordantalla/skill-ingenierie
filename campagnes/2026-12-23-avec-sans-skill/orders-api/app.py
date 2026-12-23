import json
import logging
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from auth import HttpError, current_user
from db import connect
from routes import ROUTES

MAX_BODY = 64 * 1024

def dispatch(conn, method, path, headers, body):
    for verb, pattern, handler in ROUTES:
        match = re.fullmatch(pattern, path)
        if verb == method and match:
            user = current_user(conn, headers)
            return 200, handler(conn, user, match.groupdict(), body)
    raise HttpError(404, "Route inconnue")

class Handler(BaseHTTPRequestHandler):
    def handle_any(self):
        conn = connect()
        try:
            size = int(self.headers.get("Content-Length") or 0)
            if size > MAX_BODY:
                raise HttpError(413, "Requête trop volumineuse")
            body = json.loads(self.rfile.read(size) or b"{}")
            status, payload = dispatch(conn, self.command, self.path.split("?")[0], self.headers, body)
        except HttpError as e:
            status, payload = e.status, {"error": e.message}
        except (ValueError, KeyError, TypeError):
            status, payload = 400, {"error": "Requête invalide"}
        except Exception:
            logging.exception("Erreur interne")
            status, payload = 500, {"error": "Erreur interne"}
        finally:
            conn.close()
        data = json.dumps(payload).encode()
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    do_GET = do_POST = do_PUT = do_DELETE = handle_any

if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", 8000), Handler).serve_forever()
