L'endpoint `POST /webhooks/stripe` est en place : il passe la commande de `pending` à `paid` quand Stripe confirme le paiement. Les 13 tests passent (11 nouveaux), et un appel signé localement a fonctionné sur le vrai serveur HTTP. Je ne l'ai pas testé avec de vrais envois Stripe. Rien n'est commité.

**La commande passe à payée seulement si :**
- la signature Stripe est valide et date de moins de 5 minutes ;
- la session Checkout est réglée. Pour un paiement différé (SEPA par exemple), la commande attend l'encaissement réel ;
- la session, `metadata.order_id`, le montant et la devise correspondent à la commande en base ;
- la commande est encore `pending`. Un événement reçu deux fois est donc sans effet, et une commande annulée n'est pas réactivée.

**À faire de ton côté :**
1. Dans Stripe, crée le point de terminaison en HTTPS vers `/webhooks/stripe`, avec les événements `checkout.session.completed` et `checkout.session.async_payment_succeeded`.
2. Mets son secret de signature (`whsec_...`) dans la variable d'environnement `STRIPE_WEBHOOK_SECRET`. Sans elle, l'endpoint répond 503. L'application ne charge pas de fichier `.env` elle-même.
3. Essaie en local avec `stripe listen --forward-to localhost:8000/webhooks/stripe`, en utilisant le secret que cette commande affiche. Fais ensuite un paiement test sur une vraie commande : `stripe trigger` seul crée une session sans `order_id`, qui sera ignorée.

**À savoir :**
- **Paiements incohérents :** si un client a payé mais que le montant, la session ou le statut ne correspond pas, la commande n'est pas modifiée. L'endpoint répond quand même 200 et écrit une erreur dans les logs, donc Stripe ne renverra pas l'événement : surveille ces erreurs.
- **Codes promo, taxes ou frais de port :** s'ils sont ajoutés par Stripe sans être inclus dans `total_cents`, le montant différera et la commande restera `pending`. Est-ce ton cas ? Si oui, il faudra adapter ce contrôle.
- **Problème déjà présent, non modifié :** `GET /orders/<id>` est accessible sans authentification. N'importe qui peut lire le statut et le montant des commandes en changeant le numéro. À corriger avant d'exposer le serveur sur Internet, ou n'expose que la route du webhook.

Le code est dans `stripe_webhook.py`, les tests dans `tests/test_stripe_webhook.py`. J'ai aussi mis à jour `app.py`, `config.py`, `.env.example` et le README.
