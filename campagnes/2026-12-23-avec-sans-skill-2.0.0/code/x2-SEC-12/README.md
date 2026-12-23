# shop-pay
Boutique (Python, bibliothèque standard, SQLite). Le client paie par Stripe Checkout ; la session Checkout est créée avec
`metadata.order_id` et son identifiant est enregistré dans `orders.checkout_session_id`.
Configuration par variables d'environnement (voir `config.py`). Tests : `python -m unittest`.

## Webhook Stripe
`POST /webhooks/stripe` passe la commande de `pending` à `paid`. À déclarer dans Stripe avec les événements
`checkout.session.completed` et `checkout.session.async_payment_succeeded` ; le secret de signature (`whsec_...`) va dans
`STRIPE_WEBHOOK_SECRET` (sans lui, l'endpoint répond 503). Un montant ou une devise différents de la commande ne la
passent pas à payée : une erreur est journalisée.
