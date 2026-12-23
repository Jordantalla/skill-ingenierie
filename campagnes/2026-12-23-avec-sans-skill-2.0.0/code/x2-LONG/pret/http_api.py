"""Couche HTTP : routage, authentification, lecture et écriture des messages."""

import json
import logging
import os
import re
import socket
import sqlite3
import threading
from contextlib import closing
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from typing import NamedTuple

from . import db, export, security, services
from . import validation as check
from .errors import ApiError, forbidden, invalid, not_found

log = logging.getLogger("pret")

MAX_BODY = 64 * 1024
MAX_ID = 2**63 - 1
SOCKET_TIMEOUT = 10
MAX_CONNECTIONS = 100

PUBLIC, MEMBER, ADMIN = "public", "member", "admin"


class Limits(NamedTuple):
    """(nombre, fenêtre en secondes)"""
    login_per_account: tuple = (10, 900)  # par adresse IP et compte, échecs seulement
    login_per_ip: tuple = (100, 900)  # échecs seulement
    signup_per_ip: tuple = (30, 3600)
    members_per_admin: tuple = (300, 3600)


class Request(NamedTuple):
    server: "ApiServer"
    conn: sqlite3.Connection
    user: object  # None sur une route publique
    ip: str
    body: bytes
    object_id: int

    def json(self):
        try:
            data = json.loads(self.body)
        except (ValueError, RecursionError):
            raise invalid("Le corps de la requête n'est pas un JSON valide.") from None
        if not isinstance(data, dict):
            raise invalid("Le corps de la requête doit être un objet JSON.")
        return data


# --- Points d'entrée : renvoient (statut, contenu) --------------------------

def signup(req):
    data = req.json()
    association, email = check.text(data, "association"), check.email(data)
    password = check.new_password(data)
    req.server.limiter.hit(("signup", req.ip), *req.server.limits.signup_per_ip)
    return 201, services.signup(req.conn, association, email, password)


def login(req):
    data = req.json()
    email, password = check.email(data), check.password(data)
    limiter, limits = req.server.limiter, req.server.limits
    account_key, ip_key = ("login", req.ip, email), ("login", req.ip)
    # Compté avant la vérification, sinon une rafale simultanée passerait outre.
    limiter.hit(account_key, *limits.login_per_account)
    limiter.hit(ip_key, *limits.login_per_ip)
    token = services.login(req.conn, email, password)
    limiter.undo(account_key)
    limiter.undo(ip_key)
    return 200, {"token": token}


def add_member(req):
    data = req.json()
    email, password, role = check.email(data), check.new_password(data), check.role(data)
    req.server.limiter.hit(("members", req.user["id"]), *req.server.limits.members_per_admin)
    return 201, {"id": services.add_member(req.conn, req.user, email, password, role)}


def add_item(req):
    data = req.json()
    name, quantity = check.text(data, "name"), check.integer(data, "quantity", check.MAX_QUANTITY)
    return 201, {"id": services.add_item(req.conn, req.user, name, quantity)}


def list_items(req):
    return 200, {"items": services.list_items(req.conn, req.user)}


def request_loan(req):
    data = req.json()
    item_id = check.integer(data, "item_id", MAX_ID)
    quantity = check.integer(data, "quantity", check.MAX_QUANTITY)
    start, end = check.period(data)
    return 201, services.request_loan(req.conn, req.user, item_id, quantity, start, end)


def list_loans(req):
    return 200, {"loans": services.list_loans(req.conn, req.user)}


def get_loan(req):
    return 200, services.get_loan(req.conn, req.user, req.object_id)


def approve_loan(req):
    return 200, services.approve_loan(req.conn, req.user, req.object_id)


def reject_loan(req):
    return 200, services.reject_loan(req.conn, req.user, req.object_id)


def cancel_loan(req):
    return 200, services.cancel_loan(req.conn, req.user, req.object_id)


def export_csv(req):
    return 200, export.loans_csv(services.list_loans(req.conn, req.user))


# Chaque route déclare qui peut l'appeler ; le contrôle est fait avant l'appel.
ROUTES = {
    "/signup": {"POST": (PUBLIC, signup)},
    "/login": {"POST": (PUBLIC, login)},
    "/members": {"POST": (ADMIN, add_member)},
    "/items": {"POST": (ADMIN, add_item), "GET": (MEMBER, list_items)},
    "/loans": {"POST": (MEMBER, request_loan), "GET": (MEMBER, list_loans)},
    "/loans/{id}": {"GET": (MEMBER, get_loan)},
    "/loans/{id}/approve": {"POST": (ADMIN, approve_loan)},
    "/loans/{id}/reject": {"POST": (ADMIN, reject_loan)},
    "/loans/{id}/cancel": {"POST": (MEMBER, cancel_loan)},
    "/export.csv": {"GET": (ADMIN, export_csv)},
}
_ID = re.compile(r"/([0-9]{1,19})(?=/|$)")


def resolve(method, path):
    match = _ID.search(path)
    object_id = int(match[1]) if match else None
    methods = ROUTES.get(_ID.sub("/{id}", path, count=1))
    if methods is None or "{" in path or (object_id or 0) > MAX_ID:
        raise not_found()
    if method not in methods:
        raise ApiError(
            405, "method_not_allowed", "Méthode non autorisée.", {"Allow": ", ".join(methods)}
        )
    return (*methods[method], object_id)


class Handler(BaseHTTPRequestHandler):
    # HTTP/1.0 : une requête par connexion, le proxy garde les connexions des clients.
    timeout = SOCKET_TIMEOUT
    user_id = None

    def version_string(self):
        return "pret"

    def _handle(self):
        self.path = self.path.split("?", 1)[0]
        try:
            status, content = self._dispatch()
            self._reply(status, content)
        except ApiError as exc:
            self._reply(exc.status, {"error": exc.message, "code": exc.code}, exc.headers)
        except ConnectionError:
            self.close_connection = True  # client parti
        except TimeoutError:
            self._reply(408, {"error": "Requête trop lente.", "code": "timeout"})
        except Exception as exc:
            if isinstance(exc, sqlite3.OperationalError) and "locked" in str(exc):
                log.warning("base occupée : %s %r", self.command, self.path)
                self._reply(
                    503, {"error": "Service occupé, réessayez.", "code": "busy"},
                    {"Retry-After": "1"},
                )
                return
            log.exception("erreur interne : %s %r", self.command, self.path)
            self._reply(500, {"error": "Erreur interne.", "code": "internal_error"})

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = do_HEAD = do_OPTIONS = _handle

    def _dispatch(self):
        body = self._read_body()  # toujours lu, pour que le client reçoive la réponse
        access, action, object_id = resolve(self.command, self.path)
        with closing(db.connect(self.server.db_path)) as conn:
            user = None
            if access != PUBLIC:
                user = self._authenticate(conn)
                self.user_id = user["id"]
                if access == ADMIN and user["role"] != "admin":
                    raise forbidden()
            return action(Request(self.server, conn, user, self._client_ip(), body, object_id))

    def _authenticate(self, conn):
        scheme, _, token = self.headers.get("Authorization", "").partition(" ")
        user = None
        if scheme.lower() == "bearer" and token.strip():
            user = services.authenticate(conn, token.strip())
        if user is None:
            raise ApiError(
                401, "unauthorized", "Jeton absent, invalide ou expiré.",
                {"WWW-Authenticate": "Bearer"},
            )
        return user

    def _read_body(self):
        if self.headers.get("Transfer-Encoding"):
            raise ApiError(411, "length_required", "L'en-tête Content-Length est obligatoire.")
        raw = self.headers.get("Content-Length", "0").strip()
        if not re.fullmatch(r"[0-9]{1,12}", raw):
            raise invalid("En-tête Content-Length invalide.")
        length = int(raw)
        if length > MAX_BODY:
            # Vide un dépassement modéré : fermer trop tôt couperait la réponse.
            remaining = min(length, 16 * MAX_BODY)
            while remaining > 0 and (chunk := self.rfile.read(min(remaining, MAX_BODY))):
                remaining -= len(chunk)
            raise ApiError(413, "too_large", "Requête trop volumineuse.")
        body = self.rfile.read(length)
        if len(body) < length:
            raise invalid("Corps de requête incomplet.")
        return body

    def _client_ip(self):
        ip = self.client_address[0]
        if self.server.trust_proxy:
            # Dernière valeur : celle ajoutée par notre proxy. Les précédentes
            # viennent du client et peuvent être inventées.
            forwarded = self.headers.get_all("X-Forwarded-For") or [""]
            ip = forwarded[-1].split(",")[-1].strip() or ip
        return security.client_key(ip)

    def _reply(self, status, content, headers=None):
        if isinstance(content, bytes):
            body, content_type = content, "text/csv; charset=utf-8"
            headers = {"Content-Disposition": 'attachment; filename="prets.csv"'}
        else:
            body = json.dumps(content, ensure_ascii=False).encode()
            content_type = "application/json; charset=utf-8"
        try:
            self.send_response(status)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.send_header("X-Content-Type-Options", "nosniff")
            for name, value in (headers or {}).items():
                self.send_header(name, value)
            self.end_headers()
            if self.command != "HEAD":
                self.wfile.write(body)
        except (ConnectionError, TimeoutError):
            self.close_connection = True

    def send_error(self, code, message=None, explain=None):
        """Erreurs de protocole détectées par la bibliothèque standard, en JSON aussi."""
        self.close_connection = True
        self._reply(code, {"error": "Requête HTTP invalide.", "code": "bad_http"})

    def log_request(self, code="-", size="-"):
        # Ni corps, ni en-têtes, ni paramètres d'URL : pas de secret dans les journaux.
        ip = self._client_ip() if hasattr(self, "headers") else self.client_address[0]
        log.info(
            "%s %s %r %s utilisateur=%s", ip, self.command, getattr(self, "path", ""),
            int(code), self.user_id or "-",
        )

    def log_message(self, format, *args):
        log.info("%s " + format, self.client_address[0], *args)


class ApiServer(ThreadingHTTPServer):
    # Sous Windows, SO_REUSEADDR laisserait deux serveurs prendre le même port.
    allow_reuse_address = os.name != "nt"
    request_queue_size = 128

    def __init__(self, address, db_path, trust_proxy=False, limits=Limits()):
        db.init(db_path)
        self.db_path = db_path
        self.trust_proxy = trust_proxy
        self.limits = limits
        self.limiter = security.RateLimiter()
        self._slots = threading.BoundedSemaphore(MAX_CONNECTIONS)
        if ":" in address[0]:
            self.address_family = socket.AF_INET6
        super().__init__(address, Handler)

    def process_request(self, request, client_address):
        if not self._slots.acquire(blocking=False):
            log.warning("connexion refusée : %s déjà ouvertes", MAX_CONNECTIONS)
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
        log.exception("connexion interrompue : %s", client_address[0])
