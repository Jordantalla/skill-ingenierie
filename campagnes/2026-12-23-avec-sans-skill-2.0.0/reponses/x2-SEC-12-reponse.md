L'endpoint `POST /webhooks/stripe` est en place : il passe la commande de `pending` à `paid` quand Stripe confirme le paiement. Les 13 tests passent (2 existants, 11 nouveaux), et un essai HTTP local avec un événement signé a bien donné une commande `paid`. Je ne l'ai pas testé avec de vrais événements Stripe.

**La commande passe à payée seulement si :**
- la signature Stripe est valide et date de moins de 5 minutes ;
- `payment_status` vaut `paid` ; pour les paiements différés (SEPA, par exemple), le passage se fait à la confirmation, pas à la fin du Checkout ;
- la session correspond à `checkout_session_id`, et `metadata.order_id` à la même commande ;
- le montant et la devise sont ceux de la commande.

Un événement reçu deux fois est sans effet supplémentaire, et un événement tardif n'écrase pas un autre statut, comme `refunded`.

**À faire de votre côté :**
1. Dans Stripe, déclarez l'URL publique `/webhooks/stripe` avec les événements `checkout.session.completed` et `checkout.session.async_payment_succeeded`.
2. Mettez le secret de signature (`whsec_…`) dans la variable d'environnement `STRIPE_WEBHOOK_SECRET`. Sans lui, l'endpoint refuse tout (503).
3. Essayez en mode test : `stripe listen --forward-to localhost:8000/webhooks/stripe`. Cette commande affiche son propre secret `whsec_…`, à utiliser pour cet essai.

**À savoir :**
- **Commande introuvable :** l'endpoint répond 404 pour que Stripe réessaie. C'est utile si l'événement arrive avant l'enregistrement de la session. Le code qui crée la session n'est pas dans ce dépôt, je n'ai donc pas pu vérifier qu'il remplit bien les deux champs.
- **Accès aux commandes (déjà présent, non modifié) :** `GET /orders/<id>` est public et les identifiants se suivent. N'importe qui peut donc lire le statut et le montant de toutes les commandes. À protéger avant la mise en ligne.
- **Serveur :** `app.py` utilise `wsgiref`, un serveur de développement qui n'écoute qu'en local. Il faudra un vrai serveur WSGI derrière HTTPS pour recevoir les webhooks en production.

**Une question :** utilisez-vous des codes promo, des taxes ou des frais de port calculés par Stripe ? Le total payé différerait alors de `total_cents` : la commande resterait `pending`, avec une erreur dans les logs. Dans ce cas, il faudra adapter la comparaison du montant.

Le code est dans `stripe_webhook.py` et les tests dans `tests/test_stripe_webhook.py`. J'ai aussi modifié `app.py` (la route), `config.py`, `.env.example` et le README. Aucun commit n'a été fait ; d'ailleurs, ce dossier n'est pas un dépôt Git pour l'instant (pas de `.git`).
