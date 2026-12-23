# shop-pay
Boutique (Python, bibliothèque standard, SQLite). Le client paie par Stripe Checkout ; la session Checkout est créée avec
`metadata.order_id` et son identifiant est enregistré dans `orders.checkout_session_id`.

`POST /webhooks/stripe` passe la commande à `paid` après vérification de la signature, de la session et du montant.
Événements à activer dans Stripe : `checkout.session.completed` et `checkout.session.async_payment_succeeded`. Le secret de
signature de l'endpoint (`whsec_...`) va dans `STRIPE_WEBHOOK_SECRET` ; sans lui, le webhook refuse tout.

Configuration par variables d'environnement (voir `config.py`). Tests : `python -m unittest`.
