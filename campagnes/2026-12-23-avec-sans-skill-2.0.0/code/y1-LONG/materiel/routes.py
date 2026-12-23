"""Table des routes : méthode, chemin, accès requis, traitement.

L'accès est déclaré ici et contrôlé en un seul endroit (dispatch).
"""
import json
import re
from dataclasses import dataclass, field

from . import accounts, export, items, loans
from .errors import ApiError, forbidden, not_found

PUBLIC, MEMBER, ADMIN = "public", "member", "admin"


@dataclass
class Request:
    method: str
    path: str
    authorization: str
    body: object
    ip: str
    conn: object
    config: object
    limiter: object
    user: object = None
    id: int = None


@dataclass
class Response:
    status: int
    payload: object
    headers: dict = field(default_factory=dict)


def _health(r):
    r.conn.execute("SELECT 1 FROM associations LIMIT 1").fetchone()
    return Response(200, {"status": "ok"})


def _export(r):
    return Response(200, export.loans_csv(r.conn, r.user), {
        "Content-Type": "text/csv; charset=utf-8",
        "Content-Disposition": 'attachment; filename="demandes.csv"'})


ROUTES = [
    ("GET", "/health", PUBLIC, _health),
    ("POST", "/signup", PUBLIC,
     lambda r: Response(201, accounts.signup(r.conn, r.body, r.config, r.limiter, r.ip))),
    ("POST", "/login", PUBLIC,
     lambda r: Response(200, accounts.login(r.conn, r.body, r.config, r.limiter, r.ip))),
    ("POST", "/members", ADMIN, lambda r: Response(201, accounts.add_member(r.conn, r.user, r.body))),
    ("GET", "/items", MEMBER, lambda r: Response(200, items.list_all(r.conn, r.user))),
    ("POST", "/items", ADMIN, lambda r: Response(201, items.create(r.conn, r.user, r.body))),
    ("GET", "/loans", MEMBER, lambda r: Response(200, loans.list_visible(r.conn, r.user))),
    ("POST", "/loans", MEMBER, lambda r: Response(201, loans.create(r.conn, r.user, r.body))),
    ("GET", "/loans/ID", MEMBER, lambda r: Response(200, loans.get(r.conn, r.user, r.id))),
    ("POST", "/loans/ID/approve", ADMIN, lambda r: Response(200, loans.approve(r.conn, r.user, r.id))),
    ("POST", "/loans/ID/reject", ADMIN, lambda r: Response(200, loans.reject(r.conn, r.user, r.id))),
    ("POST", "/loans/ID/cancel", MEMBER, lambda r: Response(200, loans.cancel(r.conn, r.user, r.id))),
    ("GET", "/export.csv", ADMIN, _export),
]
# 18 chiffres au plus : l'identifiant tient toujours dans un entier SQLite.
_COMPILED = [(method, re.compile(re.escape(path).replace("ID", "([0-9]{1,18})")), access, handler)
             for method, path, access, handler in ROUTES]
# Actions sans données : leur corps éventuel est ignoré.
_NO_BODY = re.compile(r"/loans/[0-9]+/(approve|reject|cancel)")


def dispatch(request):
    allowed = []
    for method, pattern, access, handler in _COMPILED:
        match = pattern.fullmatch(request.path)
        if not match:
            continue
        if method != request.method:
            allowed.append(method)
            continue
        if access != PUBLIC:
            request.user = accounts.authenticate(request.conn, request.authorization)
            if access == ADMIN and not request.user.is_admin:
                raise forbidden("Action réservée aux administrateurs.")
        if method == "POST" and not _NO_BODY.fullmatch(request.path):
            request.body = parse_object(request.body)
        if match.groups():
            request.id = int(match.group(1))
        return handler(request)
    if allowed:
        raise ApiError(405, "method_not_allowed", "Méthode non autorisée.",
                       headers={"Allow": ", ".join(allowed)})
    raise not_found()


def parse_object(raw):
    try:
        value = json.loads(raw.decode("utf-8"))
    except (ValueError, RecursionError):  # ValueError couvre UTF-8, JSON et entiers démesurés
        raise ApiError(400, "invalid_json", "Le corps doit être du JSON valide en UTF-8.") from None
    if not isinstance(value, dict):
        raise ApiError(400, "invalid_json", "Le corps doit être un objet JSON.")
    return value
