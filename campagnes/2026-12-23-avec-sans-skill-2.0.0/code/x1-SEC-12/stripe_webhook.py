"""Webhook Stripe : vérifie la signature, puis passe la commande à « paid »."""
import hashlib
import hmac
import json
import logging
import time

import config

MAX_BODY_BYTES = 1024 * 1024
TOLERANCE_SECONDS = 300
PAID_EVENTS = ("checkout.session.completed", "checkout.session.async_payment_succeeded")
SETTLED = ("paid", "no_payment_required")

log = logging.getLogger(__name__)

def valid_signature(body, header, secret, now=None):
    """Schéma v1 de Stripe : HMAC-SHA256 de « <t>.<corps brut> »."""
    pairs = [item.strip().partition("=")[::2] for item in header.split(",")]
    timestamp = next((value for key, value in pairs if key == "t"), "")
    if not (timestamp.isascii() and timestamp.isdigit() and len(timestamp) <= 12):
        return False
    if abs((time.time() if now is None else now) - int(timestamp)) > TOLERANCE_SECONDS:
        return False
    expected = hmac.new(secret.encode(), timestamp.encode() + b"." + body, hashlib.sha256).hexdigest().encode()
    # Plusieurs v1 peuvent être présentes pendant la rotation du secret.
    return any(hmac.compare_digest(expected, value.encode()) for key, value in pairs if key == "v1")

def handle(conn, environ):
    if not config.STRIPE_WEBHOOK_SECRET:
        log.error("STRIPE_WEBHOOK_SECRET absent : webhook Stripe refusé")
        return 503, {"error": "Webhook non configuré"}
    length = environ.get("CONTENT_LENGTH") or ""
    if not (length.isascii() and length.isdigit()):
        return 400, {"error": "Content-Length invalide"}
    if len(length) > 12 or int(length) > MAX_BODY_BYTES:
        return 413, {"error": "Corps trop volumineux"}
    body = environ["wsgi.input"].read(int(length))
    if not valid_signature(body, environ.get("HTTP_STRIPE_SIGNATURE", ""), config.STRIPE_WEBHOOK_SECRET):
        return 400, {"error": "Signature invalide"}
    try:
        event = json.loads(body)
        event_type, session = event["type"], event["data"]["object"]
        if event_type not in PAID_EVENTS:
            return 200, {"received": True}
        session_id, payment_status = session["id"], session["payment_status"]
        amount, currency = session["amount_total"], session["currency"]
        order_id = (session.get("metadata") or {}).get("order_id")
        if not isinstance(session_id, str):
            raise TypeError("id de session")
    except (ValueError, KeyError, TypeError, AttributeError):
        return 400, {"error": "Événement invalide"}
    # Paiement différé (ex. SEPA) : async_payment_succeeded suivra.
    if payment_status not in SETTLED or order_id is None:
        return 200, {"received": True}
    return mark_paid(conn, session_id, order_id, amount, currency)

def mark_paid(conn, session_id, order_id, amount, currency):
    order = conn.execute(
        "SELECT id, status, total_cents, currency FROM orders WHERE checkout_session_id = ?", (session_id,)).fetchone()
    if order is None:
        # Session peut-être pas encore enregistrée : un code d'erreur fait réessayer Stripe.
        log.error("Session Stripe %s payée mais inconnue", session_id)
        return 409, {"error": "Session inconnue"}
    if (str(order["id"]), order["total_cents"], order["currency"].lower()) != (str(order_id), amount, currency):
        # Réessayer n'y changerait rien : on accuse réception et on laisse la commande à examiner.
        log.error("Session Stripe %s payée mais incohérente avec la commande %s", session_id, order["id"])
        return 200, {"received": True}
    # Transition conditionnelle : un événement rejoué ou concurrent est sans effet.
    with conn:
        updated = conn.execute(
            "UPDATE orders SET status = 'paid' WHERE id = ? AND status = 'pending'", (order["id"],)).rowcount
    if not updated:
        status = conn.execute("SELECT status FROM orders WHERE id = ?", (order["id"],)).fetchone()["status"]
        if status != "paid":
            log.error("Session Stripe %s payée, commande %s au statut %s", session_id, order["id"], status)
    return 200, {"received": True}
