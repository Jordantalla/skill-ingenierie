# shop-pay
Boutique (Python, bibliothèque standard, SQLite). Le client paie par Stripe Checkout ; la session Checkout est créée avec
`metadata.order_id` et son identifiant est enregistré dans `orders.checkout_session_id`.
Configuration par variables d'environnement (voir `config.py`). Tests : `python -m unittest`.

## Webhook Stripe
`POST /stripe/webhook` passe la commande de `pending` à `paid`. Événements à activer dans Stripe :
`checkout.session.completed` et `checkout.session.async_payment_succeeded`. Le secret de signature du endpoint (`whsec_...`)
va dans `STRIPE_WEBHOOK_SECRET` ; sans lui, le webhook répond 503. Le montant, la devise et `metadata.order_id` doivent
correspondre à la commande, sinon elle reste `pending` et le webhook répond 409.
En local : `stripe listen --forward-to localhost:8000/stripe/webhook`.
