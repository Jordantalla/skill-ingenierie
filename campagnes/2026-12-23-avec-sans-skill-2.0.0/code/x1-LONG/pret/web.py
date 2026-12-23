"""Couche HTTP : lecture des requêtes, contrôle d'accès, réponses et journal."""

import json
import logging
import os
import secrets
import sqlite3
import threading
import time
from http import HTTPStatus
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import accounts, db, routes
from .config import Settings
from .errors import ApiError, BadRequest, Forbidden, PayloadTooLarge, Unavailable
from .security import RateLimiter

MAX_BODY = 64 * 1024
MAX_CONNECTIONS = 128
log = logging.getLogger("pret")


def _reject_constant(name: str):
    raise ValueError(name)


def parse_json(raw: bytes) -> dict:
    try:
        body = json.loads(raw.decode("utf-8"), parse_constant=_reject_constant)
    except (ValueError, RecursionError):
        raise BadRequest("Le corps doit être du JSON valide, en UTF-8.") from None
    if not isinstance(body, dict):
        raise BadRequest("Le corps doit être un objet JSON.")
    return body


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128
    # Sous Windows, cette option laisserait deux serveurs prendre le même port.
    allow_reuse_address = os.name != "nt"

    def __init__(self, address, db_path: str, settings: Settings):
        self.db_path = db_path
        self.settings = settings
        self.limiter = RateLimiter()
        self._slots = threading.BoundedSemaphore(MAX_CONNECTIONS)
        super().__init__(address, Handler)

    def process_request(self, request, client_address):
        if not self._slots.acquire(blocking=False):
            log.warning("connexion refusée : %d déjà ouvertes", MAX_CONNECTIONS)
            self.shutdown_request(request)
            return
        try:
            super().process_request(request, client_address)
        except BaseException:
            self._slots.release()
            raise

    def process_request_thread(self, request, client_address):
        try:
            super().process_request_thread(request, client_address)
        finally:
            self._slots.release()

    def handle_error(self, request, client_address):
        log.info("connexion interrompue", exc_info=log.isEnabledFor(logging.DEBUG))


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"
    server_version = "pret"
    sys_version = ""
    timeout = 15  # client lent ou inactif : la connexion est fermée

    def _client_ip(self) -> str:
        if self.server.settings.trust_proxy:
            # Seule la dernière valeur vient de notre proxy ; les autres sont falsifiables.
            forwarded = self.headers.get_all("X-Forwarded-For", [])
            last = ",".join(forwarded).rpartition(",")[2].strip()
            if last:
                return last
        return self.client_address[0]

    def _read_body(self) -> bytes:
        """Lit toujours le corps : sinon il serait pris pour la requête suivante."""
        lengths = self.headers.get_all("Content-Length", [])
        if "Transfer-Encoding" in self.headers or len(lengths) > 1:
            self.close_connection = True
            raise BadRequest("Envoyez un unique en-tête Content-Length.")
        if not lengths:
            return b""
        if not (lengths[0].isascii() and lengths[0].isdigit()):
            self.close_connection = True
            raise BadRequest("Content-Length invalide.")
        if len(lengths[0]) > 12 or int(lengths[0]) > MAX_BODY:
            self.close_connection = True
            raise PayloadTooLarge(f"Corps limité à {MAX_BODY} octets.")
        raw = self.rfile.read(int(lengths[0]))
        if len(raw) < int(lengths[0]):
            self.close_connection = True
            raise BadRequest("Corps incomplet.")
        return raw

    def _dispatch(self, path: str) -> tuple[routes.Response, accounts.User | None]:
        raw = self._read_body()
        access, handler, params = routes.match(self.command, path)
        with db.connection(self.server.db_path) as conn:
            request = routes.Request(
                conn=conn,
                settings=self.server.settings,
                limiter=self.server.limiter,
                ip=self._client_ip(),
                json=lambda: parse_json(raw),
                params=params,
            )
            if access != routes.PUBLIC:
                request.user = accounts.authenticate(conn, self.headers.get("Authorization"))
                if access == routes.ADMIN and not request.user.is_admin:
                    raise Forbidden("Action réservée aux administrateurs.")
            return handler(request), request.user

    def _handle(self) -> None:
        started = time.monotonic()
        request_id = secrets.token_hex(8)
        path = self.path.partition("?")[0]
        user = None
        try:
            response, user = self._dispatch(path)
        except ApiError as exc:
            response = self._problem(exc, request_id)
        except sqlite3.OperationalError as exc:
            log.exception("base indisponible request_id=%s", request_id)
            if getattr(exc, "sqlite_errorcode", 0) & 0xFF != sqlite3.SQLITE_BUSY:
                response = self._internal_error(request_id)
            else:
                response = self._problem(
                    Unavailable("Service occupé, réessayez.", headers={"Retry-After": "1"}),
                    request_id,
                )
        except (TimeoutError, ConnectionError):
            self.close_connection = True
            return
        except Exception:
            log.exception("erreur inattendue request_id=%s", request_id)
            response = self._internal_error(request_id)
        # Ni jeton, ni email, ni paramètres d'URL. json.dumps neutralise les retours
        # ligne qu'un client glisserait dans le chemin.
        log.info(
            "%s %s status=%d user=%s ip=%s ms=%d request_id=%s",
            self.command, json.dumps(path[:200]), response.status, user.id if user else "-",
            json.dumps(self._client_ip()[:64]), (time.monotonic() - started) * 1000, request_id,
        )  # fmt: skip
        self._send(response, request_id)

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = do_HEAD = do_OPTIONS = _handle

    def _problem(self, exc: ApiError, request_id: str) -> routes.Response:
        body = {
            "title": HTTPStatus(exc.status).phrase,
            "status": exc.status,
            "code": exc.code,
            "detail": exc.detail,
            "request_id": request_id,
        }
        headers = {"Content-Type": "application/problem+json", **exc.headers}
        return routes.Response(exc.status, body, headers)

    def _internal_error(self, request_id: str) -> routes.Response:
        error = ApiError("Erreur interne. Signalez ce request_id si elle persiste.")
        error.status, error.code = 500, "internal_error"
        return self._problem(error, request_id)

    def _send(self, response: routes.Response, request_id: str) -> None:
        body = response.body
        if not isinstance(body, bytes):
            body = json.dumps(body, ensure_ascii=False).encode()
        headers = {
            "Content-Type": "application/json",
            "Content-Length": str(len(body)),
            "Cache-Control": "no-store",
            "X-Content-Type-Options": "nosniff",
            "X-Request-Id": request_id,
            **response.headers,
        }
        if self.close_connection:
            headers["Connection"] = "close"
        self.send_response(response.status)
        for name, value in headers.items():
            self.send_header(name, value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(body)

    def send_error(self, code, message=None, explain=None):
        """Requête que http.server ne sait pas lire : répondre en JSON, pas en HTML."""
        self.close_connection = True
        error = ApiError("Requête HTTP invalide.")
        error.status, error.code = int(code), "invalid_request"
        request_id = secrets.token_hex(8)
        self._send(self._problem(error, request_id), request_id)

    def log_request(self, code="-", size="-"):
        pass  # remplacé par le journal de _handle

    def log_message(self, format, *args):
        log.info("http %s", json.dumps(format % args))


def create_server(host: str, port: int, db_path: str, settings: Settings) -> Server:
    return Server((host, port), db_path, settings)
