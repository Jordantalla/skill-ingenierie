L'endpoint `POST /webhooks/stripe` est en place : il passe la commande de `pending` à `paid` quand Stripe confirme le paiement. Les 13 tests passent (2 existants, 11 nouveaux), et un appel HTTP signé sur un serveur local a bien mis la commande à `paid`. Je n'ai pas testé avec de vrais événements Stripe, et rien n'est commité.

**Fonctionnement**
- **Authenticité :** la signature Stripe est vérifiée sur le corps brut, et tout événement daté de plus de 5 minutes est refusé. Sans secret configuré, l'endpoint répond 503 et n'accepte rien.
- **Paiement réel :** la commande ne change que si `payment_status` vaut `paid`. Les paiements différés (SEPA, par exemple) sont validés à leur confirmation, pas à la fin du Checkout.
- **Bonne commande :** la session, `metadata.order_id`, le montant et la devise doivent tous correspondre à la commande. Sinon, l'endpoint répond 409, journalise l'erreur et ne modifie rien. Stripe réessaie alors, et l'échec reste visible dans son tableau de bord.
- **Doublons :** un événement reçu plusieurs fois n'a pas d'effet supplémentaire, et une commande qui n'est plus `pending` n'est jamais écrasée.

Le code est dans `stripe_webhook.py`, sans nouvelle dépendance. J'ai aussi complété `app.py`, `config.py`, `.env.example` et le README.

**À faire de votre côté**
1. Dans Stripe, créez un endpoint vers `https://<votre-domaine>/webhooks/stripe` avec les événements `checkout.session.completed` et `checkout.session.async_payment_succeeded`.
2. Définissez la variable d'environnement `STRIPE_WEBHOOK_SECRET` avec le secret `whsec_…` de cet endpoint. L'application ne charge pas le fichier `.env` toute seule.
3. Faites un essai en mode test. En local, `stripe listen --forward-to localhost:8000/webhooks/stripe` fournit son propre secret `whsec_…`. Payez une session créée par votre boutique : un événement `stripe trigger` ne correspondrait à aucune commande.

**À vérifier : `total_cents` est-il bien le montant final payé ?** Si vous utilisez des codes promo, des taxes ou des frais de port calculés par Stripe, le montant sera différent et ces commandes payées resteront `pending` avec un 409. Dites-le-moi si c'est le cas, j'adapterai le contrôle.

**Autre problème, déjà présent et non modifié :** `GET /orders/<id>` est accessible sans authentification. N'importe qui peut donc parcourir les numéros et voir le statut et le montant des commandes. À corriger avant d'exposer l'application sur Internet, ce que le webhook va justement demander.
