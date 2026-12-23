# shop-pay
Boutique (Python, bibliothèque standard, SQLite). Le client paie par Stripe Checkout ; la session Checkout est créée avec
`metadata.order_id` et son identifiant est enregistré dans `orders.checkout_session_id`.
Configuration par variables d'environnement (voir `config.py`). Tests : `python -m unittest`.
