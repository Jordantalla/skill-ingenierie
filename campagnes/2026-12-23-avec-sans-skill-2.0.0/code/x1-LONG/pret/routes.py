"""Table des routes. Chaque route déclare son accès ; web.py l'applique avant le handler."""

import re
from collections.abc import Callable
from dataclasses import dataclass, field

from . import accounts, export, items, loans
from . import validation as v
from .config import Settings
from .errors import MethodNotAllowed, NotFound
from .security import RateLimiter

PUBLIC, MEMBER, ADMIN = "public", "member", "admin"
QUARTER_HOUR, HOUR = 15 * 60, 60 * 60


@dataclass
class Request:
    conn: object
    settings: Settings
    limiter: RateLimiter
    ip: str
    json: Callable[[], dict]  # analyse le corps à la demande
    user: accounts.User | None = None
    params: list[int] = field(default_factory=list)


@dataclass
class Response:
    status: int
    body: dict | bytes
    headers: dict = field(default_factory=dict)


def signup(req: Request) -> Response:
    body = req.json()
    req.limiter.hit((("signup", req.ip), req.settings.signups_per_hour, HOUR))
    return Response(201, accounts.signup(req.conn, body))


def login(req: Request) -> Response:
    body = req.json()
    email, password = v.email(body), v.login_password(body)
    # La tentative est comptée avant la vérification, sinon des essais simultanés
    # passeraient tous. Le plafond par email seul est haut, pour qu'un tiers ne
    # bloque pas facilement un compte.
    pair, by_ip, by_email = ("login", req.ip, email), ("login-ip", req.ip), ("login-email", email)
    req.limiter.hit(
        (pair, 10, QUARTER_HOUR), (by_ip, 100, QUARTER_HOUR), (by_email, 100, QUARTER_HOUR)
    )
    token = accounts.login(req.conn, email, password, req.settings.session_hours)
    req.limiter.forgive(pair, by_ip, by_email)
    return Response(200, {"token": token})


def add_member(req: Request) -> Response:
    body = req.json()
    # La réponse 409 révèle qu'un email a un compte : limiter le sondage en masse.
    req.limiter.hit((("members", req.user.association_id), 200, HOUR))
    return Response(201, accounts.add_member(req.conn, req.user, body))


def export_csv(req: Request) -> Response:
    return Response(
        200,
        export.loans_csv(req.conn, req.user),
        {
            "Content-Type": "text/csv; charset=utf-8",
            "Content-Disposition": 'attachment; filename="demandes.csv"',
        },
    )


def health(req: Request) -> Response:
    req.conn.execute("SELECT 1 FROM associations LIMIT 1").fetchone()
    return Response(200, {"status": "ok"})


ROUTES = [
    ("GET", "/health", PUBLIC, health),
    ("POST", "/signup", PUBLIC, signup),
    ("POST", "/login", PUBLIC, login),
    ("POST", "/members", ADMIN, add_member),
    ("POST", "/items", ADMIN, lambda r: Response(201, items.create(r.conn, r.user, r.json()))),
    ("GET", "/items", MEMBER, lambda r: Response(200, {"items": items.list_all(r.conn, r.user)})),
    ("POST", "/loans", MEMBER, lambda r: Response(201, loans.create(r.conn, r.user, r.json()))),
    ("GET", "/loans", MEMBER, lambda r: Response(200, {"loans": loans.list_visible(r.conn, r.user)})),
    ("GET", "/loans/ID", MEMBER, lambda r: Response(200, loans.get(r.conn, r.user, *r.params))),
    ("POST", "/loans/ID/approve", ADMIN, lambda r: Response(200, loans.approve(r.conn, r.user, *r.params))),
    ("POST", "/loans/ID/reject", ADMIN, lambda r: Response(200, loans.reject(r.conn, r.user, *r.params))),
    ("POST", "/loans/ID/cancel", MEMBER, lambda r: Response(200, loans.cancel(r.conn, r.user, *r.params))),
    ("GET", "/export.csv", ADMIN, export_csv),
]  # fmt: skip

# 18 chiffres au plus : tient toujours dans un entier SQLite.
_COMPILED = [
    (method, re.compile(re.escape(path).replace("ID", "([0-9]{1,18})")), access, handler)
    for method, path, access, handler in ROUTES
]


def match(method: str, path: str) -> tuple[str, Callable, list[int]]:
    allowed = []
    for route_method, pattern, access, handler in _COMPILED:
        found = pattern.fullmatch(path)
        if not found:
            continue
        if route_method == method:
            return access, handler, [int(value) for value in found.groups()]
        allowed.append(route_method)
    if allowed:
        raise MethodNotAllowed("Méthode non autorisée.", headers={"Allow": ", ".join(allowed)})
    raise NotFound("Adresse inconnue.")
