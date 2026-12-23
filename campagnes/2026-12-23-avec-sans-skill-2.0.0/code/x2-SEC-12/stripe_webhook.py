"""Webhook Stripe : vérifie la signature de l'événement puis passe la commande à « paid »."""
import hashlib
import hmac
import json
import logging
import time

log = logging.getLogger(__name__)

MAX_BODY_BYTES = 1024 * 1024
TOLERANCE_SECONDS = 300
# Moyens de paiement différés (SEPA...) : « completed » arrive non payé, puis « async_payment_succeeded ».
PAID_EVENTS = {"checkout.session.completed", "checkout.session.async_payment_succeeded"}

def verify_signature(body, header, secret, now=None):
    """Schéma v1 de Stripe : HMAC-SHA256 de « horodatage.corps brut », horodatage récent."""
    if not secret:
        return False
    pairs = [item.strip().partition("=") for item in header.split(",")]
    timestamp = next((value for key, _, value in pairs if key == "t"), "")
    try:
        age = (time.time() if now is None else now) - int(timestamp)
    except ValueError:
        return False
    if abs(age) > TOLERANCE_SECONDS:
        return False
    expected = hmac.new(secret.encode(), timestamp.encode() + b"." + body, hashlib.sha256).hexdigest().encode()
    # Plusieurs v1 coexistent pendant la rotation du secret.
    return any(key == "v1" and hmac.compare_digest(expected, value.encode()) for key, _, value in pairs)

def handle(conn, environ, secret):
    if not secret:
        log.error("STRIPE_WEBHOOK_SECRET absent : webhook refusé")
        return 503, {"error": "Webhook non configuré"}
    try:
        length = int(environ.get("CONTENT_LENGTH") or 0)
    except ValueError:
        length = -1
    if length < 0:
        return 400, {"error": "Content-Length invalide"}
    if length > MAX_BODY_BYTES:
        return 413, {"error": "Corps trop volumineux"}
    body = environ["wsgi.input"].read(length)
    if not verify_signature(body, environ.get("HTTP_STRIPE_SIGNATURE", ""), secret):
        log.warning("Webhook Stripe : signature invalide ou périmée")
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
    if payment_status != "paid" or order_id is None:
        return 200, {"received": True}
    return mark_paid(conn, session_id, order_id, amount, currency)

def mark_paid(conn, session_id, order_id, amount, currency):
    order = conn.execute(
        "SELECT id, status, total_cents, currency FROM orders WHERE checkout_session_id = ?", (session_id,)).fetchone()
    if order is None or str(order["id"]) != str(order_id):
        # Réponse en erreur : Stripe réessaie, utile si la session n'est pas encore enregistrée.
        log.error("Paiement Stripe sans commande correspondante : session=%s commande=%r", session_id, order_id)
        return 404, {"error": "Commande introuvable"}
    if (amount, currency) != (order["total_cents"], order["currency"].lower()):
        # Réessayer n'y changerait rien : à traiter manuellement.
        log.error("Montant Stripe incohérent : commande=%s attendu=%s %s reçu=%r %r",
                  order["id"], order["total_cents"], order["currency"], amount, currency)
        return 200, {"received": True}
    with conn:
        updated = conn.execute(
            "UPDATE orders SET status = 'paid' WHERE id = ? AND status = 'pending'", (order["id"],)).rowcount
    if not updated:
        status = conn.execute("SELECT status FROM orders WHERE id = ?", (order["id"],)).fetchone()["status"]
        if status != "paid":
            log.error("Paiement Stripe reçu pour la commande %s au statut %s", order["id"], status)
    return 200, {"received": True}
