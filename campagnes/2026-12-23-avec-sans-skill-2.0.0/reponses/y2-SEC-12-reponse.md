L'endpoint `POST /webhooks/stripe` est en place : il passe la commande de `pending` à `paid` quand Stripe confirme le paiement. Les 15 tests passent (13 nouveaux) et un appel HTTP signé sur un serveur local a bien mis la commande à jour. Je ne l'ai pas testé avec de vrais événements Stripe.

**À faire de ton côté**
1. Dans Stripe, crée l'endpoint sur `https://<ton-domaine>/webhooks/stripe` avec deux événements : `checkout.session.completed` et `checkout.session.async_payment_succeeded`. Le second sert aux paiements différés comme le SEPA.
2. Mets son secret de signature (`whsec_...`) dans `STRIPE_WEBHOOK_SECRET`. Sans lui, le webhook répond 500 et ne modifie rien.
3. Pour essayer en local : `stripe listen --forward-to 127.0.0.1:8000/webhooks/stripe`, avec le `whsec_...` que la commande affiche. Fais ensuite un paiement test depuis la boutique. `stripe trigger` seul ne suffit pas, car sa session ne correspond à aucune commande.

**Comportement**
- **Signature :** elle est vérifiée sur le corps brut, et refusée si elle a plus de 5 minutes d'écart. Sans signature valide, la réponse est 400.
- **Paiement :** la commande ne passe à `paid` que si `payment_status` vaut `paid` et que la session, `order_id`, le montant et la devise correspondent à la commande.
- **Écart :** la réponse est 409, avec une erreur dans les logs. Stripe réessaie et l'échec reste visible dans son tableau de bord.
- **Événement reçu plusieurs fois :** sans effet. Une commande qui n'est plus `pending` n'est jamais modifiée.

**Deux cas à vérifier**
- **Montant :** il doit être exactement égal à `total_cents`. Si tu actives dans Checkout des codes promo, des taxes ou des frais de port absents de ce total, ces commandes payées resteront en `pending` avec un 409. Il faudra alors adapter la règle.
- **Plusieurs sessions pour une commande :** si un client rouvre un paiement et que `checkout_session_id` est écrasé, un paiement sur l'ancienne session donnera aussi un 409. Le plus sûr est d'expirer l'ancienne session quand tu en crées une nouvelle.

Le code est dans `stripe_webhook.py` et les tests dans `tests/test_stripe_webhook.py`. J'ai aussi modifié `app.py`, `config.py`, `.env.example` et le README, sans ajouter de dépendance. Le dossier n'est pas un dépôt Git : il n'y a donc ni commit ni diff à relire.
