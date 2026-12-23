L'endpoint `POST /stripe/webhook` est en place : une commande `pending` passe à `paid` quand Stripe confirme le paiement. Les 13 tests passent (11 nouveaux), et un essai HTTP local avec un événement signé a bien passé la commande à `paid`. Je ne l'ai pas testé avec le vrai Stripe.

**À faire de ton côté**
1. Dans Stripe, crée un endpoint vers `https://<ton-domaine>/stripe/webhook` avec les événements `checkout.session.completed` et `checkout.session.async_payment_succeeded` (paiements différés, comme le SEPA).
2. Mets son secret de signature (`whsec_...`) dans la variable d'environnement `STRIPE_WEBHOOK_SECRET`. Sans lui, l'endpoint répond 503 et ne modifie rien.
3. Pour essayer en local : `stripe listen --forward-to localhost:8000/stripe/webhook`, avec le secret affiché par cette commande, puis paie une commande de test. `stripe trigger` seul donnera un 404, car sa session ne correspond à aucune commande.

**Comportement**
- **Signature :** elle est vérifiée sur le corps brut, et les événements signés depuis plus de 5 minutes sont refusés (400).
- **Commande :** elle est retrouvée par `checkout_session_id`. Si le montant, la devise ou `metadata.order_id` diffère, elle reste `pending`, avec une erreur dans les logs et une réponse 409.
- **Session inconnue :** réponse 404, donc Stripe réessaiera.
- **Renvois :** un événement reçu deux fois n'a pas d'effet supplémentaire.
- **Autres statuts :** une commande qui n'est plus `pending` (annulée, par exemple) n'est pas modifiée. Un avertissement est écrit dans les logs, car il faudra peut-être rembourser.

Le code est dans `stripe_webhook.py`, sans nouvelle dépendance. J'ai aussi modifié `app.py`, `config.py`, `.env.example` et le README.

**À vérifier**
- **Montant :** `total_cents` doit être le montant final payé. Si tu actives les codes promo, les taxes ou les frais de port dans Stripe Checkout, les montants différeront et ces commandes resteront `pending`. Est-ce ton cas ? Si oui, il faudra adapter ce contrôle.
- **Port 8000 :** un serveur Django (`D:\Projet`) l'occupe déjà sur ta machine. Arrête-le avant de lancer `app.py`, sinon les webhooks peuvent arriver chez lui. Mon premier essai lui a envoyé un faux événement par erreur ; il a répondu 404.
- **Git :** ce dossier n'est pas un dépôt Git, donc tu n'auras pas de diff à relire.
