"""Couche HTTP : lecture des requêtes, écriture des réponses, journalisation."""
import json
import logging
import os
import socket
import sqlite3
import threading
import time
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

from . import database
from .errors import ApiError
from .routes import Request, Response, dispatch
from .security import RateLimiter

log = logging.getLogger("materiel")


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128
    # Sous Windows, SO_REUSEADDR laisserait deux serveurs écouter le même port.
    allow_reuse_address = os.name != "nt"

    def __init__(self, config):
        self.config = config
        self.limiter = RateLimiter()
        self._slots = threading.BoundedSemaphore(config.max_connections)
        super().__init__((config.host, config.port), Handler)

    def process_request(self, request, client_address):
        # Attendre une place borne le nombre de fils ; le délai de socket en libère toujours une.
        self._slots.acquire()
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
        log.warning("connexion interrompue", exc_info=True)


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def setup(self):
        self.timeout = self.server.config.socket_timeout_s
        super().setup()

    def version_string(self):
        return "materiel"

    def _handle(self):
        started = time.monotonic()
        path = urlsplit(self.path).path if self.path.startswith("/") else self.path
        request = None
        try:
            body = self._read_body()
            with closing(database.connect(self.server.config.db_path)) as conn:
                request = Request(self.command, path, self.headers.get("Authorization"), body,
                                  self._client_ip(), conn, self.server.config, self.server.limiter)
                response = dispatch(request)
        except ApiError as exc:
            response = Response(exc.status, exc.to_dict(), exc.headers)
        except (ConnectionError, socket.timeout):
            self.close_connection = True
            return
        except sqlite3.OperationalError as exc:
            log.exception("erreur de base de données")
            busy = "locked" in str(exc) or "busy" in str(exc)
            error = (ApiError(503, "busy", "Service momentanément occupé, réessayez.",
                              headers={"Retry-After": "1"}) if busy else _internal_error())
            response = Response(error.status, error.to_dict(), error.headers)
        except Exception:
            log.exception("erreur inattendue")
            error = _internal_error()
            response = Response(error.status, error.to_dict())
        user = request.user.id if request and request.user else "-"
        # Ni corps, ni jeton, ni paramètres d'URL dans les journaux.
        log.info("%s %s %r %s user=%s %dms", self._client_ip(), self.command, path[:200],
                 response.status, user, (time.monotonic() - started) * 1000)
        try:
            self._send(response)
        except (ConnectionError, socket.timeout):
            self.close_connection = True

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = do_HEAD = do_OPTIONS = _handle

    def _read_body(self):
        lengths = self.headers.get_all("Content-Length") or []
        if self.headers.get("Transfer-Encoding"):
            raise ApiError(411, "length_required", "Content-Length est obligatoire.")
        if not lengths:
            return b""
        value = lengths[0].strip()
        if len(lengths) > 1 or not (value.isascii() and value.isdigit()) or len(value) > 15:
            raise ApiError(400, "invalid_length", "Content-Length invalide.")
        size, limit = int(value), self.server.config.max_body_bytes
        if size > limit:
            # Lire un peu de l'excédent laisse au client le temps de recevoir la réponse.
            self._read_exactly(min(size, 16 * limit))
            raise ApiError(413, "body_too_large", f"Corps limité à {limit} octets.")
        return self._read_exactly(size)

    def _read_exactly(self, size):
        data = self.rfile.read(size)
        if len(data) < size:
            raise ConnectionError("corps incomplet")
        return data

    def _client_ip(self):
        if self.server.config.trust_proxy:
            # La dernière adresse est celle ajoutée par notre proxy ; les autres sont falsifiables.
            last = (self.headers.get_all("X-Forwarded-For") or [""])[-1].split(",")[-1].strip()
            if last:
                return last[:64]
        return self.client_address[0]

    def _send(self, response):
        payload = response.payload
        headers = {"Content-Type": "application/json; charset=utf-8", **response.headers}
        if not isinstance(payload, bytes):
            payload = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self.send_response(response.status)
        for name, value in headers.items():
            self.send_header(name, value)
        self.send_header("Content-Length", str(len(payload)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        self.send_header("Connection", "close")
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(payload)

    def send_error(self, code, message=None, explain=None):
        """Erreurs de protocole détectées par http.server, rendues en JSON."""
        error = ApiError(code, "http_error", "Requête HTTP invalide.")
        self._send(Response(code, error.to_dict()))

    def log_message(self, format, *args):
        pass  # remplacé par la journalisation de _handle


def _internal_error():
    return ApiError(500, "internal_error", "Erreur interne.")


def create_server(config):
    database.initialize(config.db_path)
    return Server(config)
