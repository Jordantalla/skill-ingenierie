"""Webhook Stripe : passe une commande à « paid » quand sa session Checkout est réellement payée."""
import hashlib
import hmac
import json
import logging
import time

import config

log = logging.getLogger(__name__)

MAX_BODY_BYTES = 1024 * 1024
TOLERANCE_SECONDS = 300
# Moyens de paiement différés (SEPA...) : « completed » arrive impayé, puis « async_payment_succeeded ».
PAYMENT_EVENTS = {"checkout.session.completed", "checkout.session.async_payment_succeeded"}

def signature_is_valid(body, header, secret, now=None):
    """Vérifie l'en-tête Stripe-Signature (t=...,v1=...) sur le corps brut."""
    timestamp, signatures = "", []
    for item in header.split(","):
        key, _, value = item.strip().partition("=")
        if key == "t":
            timestamp = value
        elif key == "v1":
            signatures.append(value.encode("utf-8", "replace"))
    if not (timestamp.isascii() and timestamp.isdigit() and len(timestamp) <= 12):
        return False
    if abs((time.time() if now is None else now) - int(timestamp)) > TOLERANCE_SECONDS:
        return False
    expected = hmac.new(secret.encode(), timestamp.encode() + b"." + body, hashlib.sha256).hexdigest().encode()
    return any(hmac.compare_digest(expected, signature) for signature in signatures)

def handle_webhook(conn, environ):
    secret = config.STRIPE_WEBHOOK_SECRET
    if not secret:
        log.error("STRIPE_WEBHOOK_SECRET absent : webhook refusé")
        return 500, {"error": "Webhook non configuré"}

    length = environ.get("CONTENT_LENGTH") or ""
    if not (length.isascii() and length.isdigit()):
        return 400, {"error": "Content-Length invalide"}
    if len(length) > 10 or int(length) > MAX_BODY_BYTES:
        return 413, {"error": "Corps trop volumineux"}
    body = environ["wsgi.input"].read(int(length))
    if not signature_is_valid(body, environ.get("HTTP_STRIPE_SIGNATURE", ""), secret):
        log.warning("Signature Stripe invalide")
        return 400, {"error": "Signature invalide"}

    try:
        event = json.loads(body)
        event_type, session = event["type"], event["data"]["object"]
    except (ValueError, KeyError, TypeError):
        return 400, {"error": "Événement invalide"}
    if event_type not in PAYMENT_EVENTS or session.get("payment_status") != "paid":
        return 200, {"received": True}
    return mark_paid(conn, event.get("id"), session)

def mark_paid(conn, event_id, session):
    order_id = (session.get("metadata") or {}).get("order_id")
    if order_id is None:  # session du même compte Stripe, étrangère à la boutique
        return 200, {"received": True}

    order = conn.execute("SELECT id, total_cents, currency FROM orders WHERE checkout_session_id = ?",
                         (session.get("id"),)).fetchone()
    # Un code non 2xx fait réessayer Stripe et rend l'anomalie visible dans son tableau de bord.
    if order is None or str(order["id"]) != str(order_id):
        log.error("Stripe %s : session payée %s sans commande correspondante (order_id=%r)",
                  event_id, session.get("id"), order_id)
        return 409, {"error": "Commande non rapprochée"}
    if (session.get("amount_total"), session.get("currency")) != (order["total_cents"], order["currency"].lower()):
        log.error("Stripe %s : montant payé %s %s différent de la commande %s", event_id,
                  session.get("amount_total"), session.get("currency"), order["id"])
        return 409, {"error": "Montant différent"}

    # La condition sur le statut rend l'opération idempotente : Stripe peut livrer un événement plusieurs fois.
    with conn:
        conn.execute("UPDATE orders SET status = 'paid' WHERE id = ? AND status = 'pending'", (order["id"],))
    return 200, {"received": True}
