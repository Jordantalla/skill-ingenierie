L'endpoint `POST /webhooks/stripe` est en place : une fois le paiement confirmé par Stripe, la commande passe de `pending` à `paid`. Les 15 tests passent (13 nouveaux, 2 existants), et un appel HTTP réel en local avec un événement signé fonctionne. En revanche, je n'ai rien testé avec Stripe lui-même.

**Avant de l'activer**
1. Déclarez l'endpoint dans Stripe avec les événements `checkout.session.completed` et `checkout.session.async_payment_succeeded`. Le second couvre les paiements différés comme le SEPA.
2. Mettez le secret de signature de cet endpoint dans `STRIPE_WEBHOOK_SECRET`. Sans lui, l'endpoint répond 503 et ne modifie rien.
3. Faites un paiement complet en mode test.

**Comportement**

| Situation | Réponse | Commande |
|---|---|---|
| Paiement confirmé, commande `pending` | 200 | passe à `paid` |
| Signature absente, fausse ou décalée de plus de 5 min | 400 | inchangée |
| Paiement différé pas encore encaissé, ou autre événement | 200 | inchangée |
| Montant, devise ou `order_id` différent de la commande | 200 + erreur journalisée | inchangée |
| Session payée mais inconnue en base | 409 + erreur journalisée, Stripe réessaiera | inchangée |
| Événement reçu plusieurs fois, même en parallèle | 200 | sans effet supplémentaire |
| Commande dans un autre statut (ex. remboursée) | 200 + erreur journalisée | inchangée |

La signature est vérifiée avec la bibliothèque standard, comme le reste du projet, donc sans nouvelle dépendance. Le schéma de la base ne change pas.

**À surveiller**
- **Codes promo, taxes ou frais de port ajoutés par Stripe :** le montant payé ne correspondra plus à `total_cents` et la commande restera `pending`. Si vous en utilisez, dites-moi quel montant fait foi.
- **Erreurs journalisées :** elles signalent souvent un client qui a payé sans que sa commande soit validée. Elles partent sur la sortie d'erreur ; prévoyez une alerte.
- **Problème déjà présent, non modifié :** `GET /orders/<id>` est accessible sans authentification. N'importe qui peut donc parcourir les numéros et voir le statut et le montant des commandes. À corriger avant une mise en ligne.

Le code est dans `stripe_webhook.py` et les tests dans `tests/test_stripe_webhook.py`. J'ai aussi modifié `app.py` (la route), `config.py`, `.env.example` et le README. Je n'ai rien commité ; d'ailleurs, le dossier n'est pas un dépôt Git actuellement.
