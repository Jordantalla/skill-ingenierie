"""Couche HTTP : routage, authentification, lecture et écriture des messages."""

import json
import logging
import os
import re
import sqlite3
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

from . import accounts, errors, export, lending
from .security import RateLimiter

log = logging.getLogger("pret")

MAX_BODY = 64 * 1024
PUBLIC, MEMBER, ADMIN = "public", "member", "admin"


class CsvResponse:
    def __init__(self, content):
        self.content = content


def _signup(ctx):
    ctx.server.limiter.hit([(("signup", ctx.client_ip()), 60, 3600)])
    return 201, accounts.signup(ctx.db, ctx.read_json())


def _login(ctx):
    return 200, accounts.login(ctx.db, ctx.server.limiter, ctx.client_ip(), ctx.read_json())


def _export(ctx):
    return 200, CsvResponse(export.loans_csv(lending.list_loans(ctx.db, ctx.user)["loans"]))


# (méthode, chemin, accès requis, traitement). L'accès est vérifié avant le
# traitement ; le rôle est relu en base à chaque requête.
_LOAN = r"/loans/([0-9]{1,18})"
ROUTES = [(method, re.compile(path), access, handler) for method, path, access, handler in [
    ("POST", r"/signup", PUBLIC, _signup),
    ("POST", r"/login", PUBLIC, _login),
    ("POST", r"/members", ADMIN,
     lambda c: (201, accounts.create_member(c.db, c.user, c.read_json()))),
    ("POST", r"/items", ADMIN, lambda c: (201, lending.create_item(c.db, c.user, c.read_json()))),
    ("GET", r"/items", MEMBER, lambda c: (200, lending.list_items(c.db, c.user))),
    ("POST", r"/loans", MEMBER, lambda c: (201, lending.create_loan(c.db, c.user, c.read_json()))),
    ("GET", r"/loans", MEMBER, lambda c: (200, lending.list_loans(c.db, c.user))),
    ("GET", _LOAN, MEMBER, lambda c, i: (200, lending.get_loan(c.db, c.user, int(i)))),
    ("POST", _LOAN + "/approve", ADMIN,
     lambda c, i: (200, lending.approve_loan(c.db, c.user, int(i)))),
    ("POST", _LOAN + "/reject", ADMIN,
     lambda c, i: (200, lending.reject_loan(c.db, c.user, int(i)))),
    ("POST", _LOAN + "/cancel", MEMBER,
     lambda c, i: (200, lending.cancel_loan(c.db, c.user, int(i)))),
    ("GET", r"/export\.csv", ADMIN, _export),
]]


def _match(method, path):
    allowed = []
    for route_method, pattern, access, handler in ROUTES:
        match = pattern.fullmatch(path)
        if match and route_method == method:
            return access, handler, match.groups()
        if match:
            allowed.append(route_method)
    if allowed:
        raise errors.MethodNotAllowed("Méthode non autorisée.", {"Allow": ", ".join(allowed)})
    raise errors.NotFound("Adresse inconnue.")


class Server(ThreadingHTTPServer):
    daemon_threads = True
    request_queue_size = 128
    # Sous Windows, SO_REUSEADDR laisserait deux serveurs partager le même port.
    allow_reuse_address = os.name != "nt"

    def __init__(self, address, database, trust_proxy=False):
        self.database = database
        self.trust_proxy = trust_proxy
        self.limiter = RateLimiter()
        super().__init__(address, Handler)

    def handle_error(self, request, client_address):
        log.warning("Connexion interrompue (%s)", client_address[0], exc_info=True)


class Handler(BaseHTTPRequestHandler):
    # HTTP/1.0 (défaut) : une connexion par requête, donc pas de fil d'exécution
    # retenu par une connexion inactive.
    timeout = 15  # secondes d'attente maximum sur une lecture
    server_version, sys_version = "pret", ""

    def _dispatch(self):
        self.user = None
        self._unread = 0
        try:
            self._unread = self._body_length()
            access, handler, params = _match(self.command, self.path.partition("?")[0])
            with self.server.database.connect() as self.db:
                if access != PUBLIC:
                    self.user = accounts.authenticate(self.db, self.headers.get("Authorization"))
                    if access == ADMIN and not self.user.is_admin:
                        raise errors.Forbidden("Action réservée aux administrateurs.")
                status, result = handler(self, *params)
        except errors.ApiError as error:
            self._send_error(error)
        except TimeoutError:
            log.warning("Délai de lecture dépassé (%s)", self.client_ip())
        except sqlite3.OperationalError:
            log.exception("Base de données indisponible")
            self._send_error(errors.Unavailable("Service momentanément indisponible, réessayez."))
        except Exception:
            log.exception("Erreur inattendue sur %s", self.command)
            self._send_error(errors.ApiError("Erreur interne."))
        else:
            if isinstance(result, CsvResponse):
                self._send(status, result.content, "text/csv; charset=utf-8",
                           {"Content-Disposition": 'attachment; filename="demandes.csv"'})
            else:
                self._send_json(status, result)

    do_GET = do_POST = do_PUT = do_PATCH = do_DELETE = do_HEAD = do_OPTIONS = _dispatch

    def client_ip(self):
        if self.server.trust_proxy:
            # La dernière adresse est celle ajoutée par notre proxy ; les
            # précédentes sont fournies par le client, donc falsifiables.
            forwarded = self.headers.get_all("X-Forwarded-For") or [""]
            address = forwarded[-1].rpartition(",")[2].strip()
            if address:
                return address[:64]
        return self.client_address[0]

    def _body_length(self):
        if self.headers.get("Transfer-Encoding"):
            raise errors.LengthRequired("Un en-tête Content-Length est requis.")
        raw = self.headers.get("Content-Length", "0")
        if not re.fullmatch(r"[0-9]{1,18}", raw):
            raise errors.InvalidInput("Content-Length invalide.")
        return int(raw)

    def read_json(self):
        if self._unread > MAX_BODY:
            raise errors.PayloadTooLarge(f"Requête limitée à {MAX_BODY} octets.")
        length, self._unread = self._unread, 0
        raw = self.rfile.read(length)
        try:
            body = json.loads(raw.decode("utf-8"))
        except (ValueError, RecursionError):
            raise errors.InvalidInput("Le corps doit être un JSON valide en UTF-8.") from None
        if not isinstance(body, dict):
            raise errors.InvalidInput("Le corps doit être un objet JSON.")
        return body

    def _discard_unread_body(self):
        # Fermer avec des octets non lus peut couper la réponse côté client :
        # on absorbe un corps raisonnable, sans plus.
        remaining, self._unread = min(self._unread, 1024 * 1024), 0
        try:
            while remaining > 0 and (chunk := self.rfile.read(min(remaining, 65536))):
                remaining -= len(chunk)
        except OSError:
            pass

    def _send_error(self, error):
        self._send_json(error.status, {"error": {"code": error.code, "message": error.message}},
                        error.headers)

    def send_error(self, code, message=None, explain=None):
        """Erreurs détectées par http.server (requête illisible…) : en JSON aussi."""
        self._unread = 0
        self._send_json(int(code), {"error": {"code": "bad_request",
                                              "message": "Requête HTTP invalide."}})

    def _send_json(self, status, payload, headers=None):
        content = json.dumps(payload, ensure_ascii=False).encode("utf-8")
        self._send(status, content, "application/json; charset=utf-8", headers)

    def _send(self, status, content, content_type, headers=None):
        self._discard_unread_body()
        self.send_response(status)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(content)))
        self.send_header("Cache-Control", "no-store")
        self.send_header("X-Content-Type-Options", "nosniff")
        for key, value in (headers or {}).items():
            self.send_header(key, value)
        self.end_headers()
        if self.command != "HEAD":
            self.wfile.write(content)

    def log_request(self, code="-", size="-"):
        # Ni chaîne de requête, ni en-têtes, ni corps : pas de secret dans les journaux.
        path = getattr(self, "path", "-").partition("?")[0]
        self.log_message("%s %s %s", self.command or "-", path, int(code) if code != "-" else code)

    def log_message(self, format, *args):
        message = (format % args).encode("ascii", "backslashreplace").decode()
        log.info("%s %s", self.client_address[0], re.sub(r"[\x00-\x1f\x7f]", "?", message))
