"""Webhook Stripe : passe une commande à « paid » quand sa session Checkout est payée."""
import hashlib
import hmac
import json
import logging
import time

MAX_BODY = 256 * 1024
TOLERANCE_SECONDS = 300
# async_payment_succeeded : moyens de paiement différés (SEPA...), pour lesquels « completed » arrive encore impayé.
PAID_EVENTS = {"checkout.session.completed", "checkout.session.async_payment_succeeded"}

log = logging.getLogger(__name__)

def valid_signature(body, header, secret, now=None):
    """Vérifie l'en-tête Stripe-Signature (HMAC-SHA256 de « timestamp.corps brut »)."""
    pairs = [item.strip().partition("=") for item in header.split(",")]
    timestamp = next((value for key, _, value in pairs if key == "t"), "")
    try:
        age = (time.time() if now is None else now) - int(timestamp)
    except ValueError:
        return False
    if abs(age) > TOLERANCE_SECONDS:
        return False
    expected = hmac.new(secret.encode(), timestamp.encode() + b"." + body, hashlib.sha256).hexdigest().encode()
    # Plusieurs signatures v1 coexistent pendant la rotation du secret.
    return any(key == "v1" and hmac.compare_digest(expected, value.encode()) for key, _, value in pairs)

def handle(conn, environ, secret):
    if not secret:
        log.error("STRIPE_WEBHOOK_SECRET absent : webhook refusé")
        return 503, {"error": "Webhook non configuré"}
    try:
        length = int(environ.get("CONTENT_LENGTH") or 0)
    except ValueError:
        length = 0
    if length <= 0:
        return 400, {"error": "Corps manquant"}
    if length > MAX_BODY:
        return 413, {"error": "Corps trop volumineux"}
    body = environ["wsgi.input"].read(length)
    if not valid_signature(body, environ.get("HTTP_STRIPE_SIGNATURE", ""), secret):
        return 400, {"error": "Signature invalide"}
    try:
        event = json.loads(body)
        event_type, session = event["type"], event["data"]["object"]
    except (ValueError, KeyError, TypeError):
        return 400, {"error": "Événement invalide"}
    if event_type not in PAID_EVENTS or session.get("payment_status") == "unpaid":
        return 200, {"received": True}
    return mark_paid(conn, session)

def mark_paid(conn, session):
    session_id = session.get("id")
    order = conn.execute(
        "SELECT id, total_cents, currency FROM orders WHERE checkout_session_id = ?", (session_id,)).fetchone()
    # Hors 2xx, Stripe réessaie et signale l'échec dans son tableau de bord.
    if order is None:
        log.warning("Session Stripe %s sans commande associée", session_id)
        return 404, {"error": "Commande introuvable"}
    expected = (str(order["id"]), order["total_cents"], order["currency"].lower())
    received = ((session.get("metadata") or {}).get("order_id"), session.get("amount_total"), session.get("currency"))
    if received != expected:
        log.error("Session Stripe %s incohérente : attendu %s, reçu %s", session_id, expected, received)
        return 409, {"error": "Paiement incohérent avec la commande"}
    # La condition sur le statut rend les renvois de Stripe sans effet, même simultanés.
    with conn:
        updated = conn.execute(
            "UPDATE orders SET status = 'paid' WHERE id = ? AND status = 'pending'", (order["id"],)).rowcount
    if not updated:
        status = conn.execute("SELECT status FROM orders WHERE id = ?", (order["id"],)).fetchone()["status"]
        if status != "paid":
            log.warning("Paiement reçu pour la commande %s au statut %s, laissé inchangé", order["id"], status)
    return 200, {"received": True}
