**Faites de la base de données transactionnelle le seul arbitre : une ligne par place, réservée par une opération atomique.** Le risque de double vente se règle là. Les 500 000 personnes sont un autre problème, qui se règle avec une file d'attente en amont.

Je pars sur PostgreSQL et des places numérotées (pour une fosse, voir la fin).

## 1. Bloquer la place, de façon atomique

Le bug classique consiste à lire « la place est libre », puis à écrire « je la prends » : deux acheteurs peuvent lire « libre » en même temps. La vérification et l'écriture doivent se faire sous le même verrou.

```sql
CREATE TABLE event_seats (
  event_id        bigint NOT NULL,
  seat_id         bigint NOT NULL,
  status          text   NOT NULL DEFAULT 'available'
                  CHECK (status IN ('available','held','paying','sold')),
  hold_id         uuid,
  hold_expires_at timestamptz,
  order_id        bigint,
  PRIMARY KEY (event_id, seat_id)
);

-- Bloquer plusieurs places : tout ou rien
BEGIN;
SELECT seat_id FROM event_seats
WHERE event_id = $1 AND seat_id = ANY($2)
  AND (status = 'available' OR (status = 'held' AND hold_expires_at < now()))
FOR UPDATE SKIP LOCKED;
-- Moins de lignes que demandé ? ROLLBACK + « place déjà prise »

UPDATE event_seats
SET status = 'held', hold_id = $3, hold_expires_at = now() + interval '8 minutes'
WHERE event_id = $1 AND seat_id = ANY($2);
COMMIT;
```

- Si deux personnes cliquent en même temps, une seule obtient la place et l'autre reçoit une réponse immédiate.
- Un blocage expiré est repris par la requête elle-même : rien ne dépend d'un cron de nettoyage.
- Ajoutez un filet de sécurité : un index unique sur `tickets(event_id, seat_id)` pour les billets non annulés. Même un bug applicatif ne pourra pas émettre deux billets.

## 2. Le paiement : le cas le plus souvent oublié

Le blocage expire pendant la validation 3-D Secure, la place est reprise par quelqu'un d'autre, puis le premier paiement aboutit. Pour l'éviter :

1. **Avant de payer**, passez les places de `held` à `paying`, seulement si `hold_id` est le bon et n'a pas expiré. Une place `paying` ne peut pas être reprise automatiquement.
2. **Demandez une autorisation bancaire**, sans débiter.
3. **Confirmez la vente** : `UPDATE … SET status='sold' WHERE hold_id = $1 AND status = 'paying'`, avec création de la commande et des billets dans la même transaction. Vérifiez que le nombre de lignes modifiées est celui attendu.
4. **Débitez ensuite.** Si l'étape 3 échoue, annulez l'autorisation. Si le débit échoue, relancez-le ou annulez la commande ; n'envoyez le billet qu'une fois le débit confirmé.

Certains moyens de paiement débitent immédiatement : prévoyez alors un remboursement automatique si l'étape 3 échoue.

Deux protections complètent ce parcours :
- **Idempotence** : une clé unique par tentative de paiement, et l'identifiant de chaque webhook stocké avec une contrainte unique. Double-clics et webhooks répétés deviennent sans effet.
- **Réconciliation** : une tâche reprend les places bloquées en `paying`, interroge le prestataire, puis confirme la vente ou annule le paiement **avant** de libérer la place. Ne libérez jamais sur simple délai.

## 3. Absorber les 500 000 personnes

Au plus une personne sur dix aura une place. Inutile de toutes les laisser atteindre la base.

**Navigateur → CDN + salle d'attente → API de réservation → PostgreSQL**

Ordre de grandeur, avec des hypothèses à ajuster :

| Élément | Calcul | Résultat |
|---|---|---|
| Commandes | 50 000 places ÷ 2,5 par commande | 20 000 |
| Rythme pour tout vendre en 30 min | 20 000 ÷ 1 800 s | ≈ 11 commandes/s |
| Admissions si 1 admis sur 2 achète | 11 × 2 | ≈ 22 personnes/s |
| Acheteurs simultanés à 8 min par visite | 22 × 480 s | ≈ 10 700 |

Onze commandes par seconde restent modestes pour une seule base PostgreSQL. Il y aura davantage de tentatives de blocage, car tout le monde vise les mêmes places : c'est ce qu'il faut mesurer en test de charge.

- **Salle d'attente** : page statique servie par le CDN, hors de votre application. Tirez l'ordre au sort parmi les personnes arrivées avant l'ouverture, pour ne pas récompenser les bots et les rafraîchissements.
- **Jeton d'admission** signé, à durée courte, lié à la session et vérifié par l'API. Sinon, on contourne la file en appelant l'API directement.
- **Plan de salle** en cache 1 à 2 secondes. Il peut être légèrement en retard : seule la requête de blocage fait foi.
- **Bouton « meilleures places disponibles »** : il réduit fortement les conflits sur les mêmes sièges.
- **Limite de places par compte**, vérifiée côté serveur, et limitation de débit contre les bots.

Je recommande d'acheter la salle d'attente (Queue-it, Cloudflare Waiting Room…) plutôt que de la développer : c'est le composant qui encaisse le pic, et vous n'aurez qu'un essai le jour J.

## Ce que j'éviterais

- **Un verrou Redis comme seule garantie** : expiration mal placée ou bascule de serveur, et deux clients croient détenir la place. Redis convient pour le cache et la file, pas pour décider de la vente.
- **Une lecture sur un réplica** pour décider si une place est libre : il peut être en retard.
- **Kafka, microservices ou sharding dès le départ** : ces volumes ne le justifient pas.

## À tester avant l'ouverture

1. 1 000 requêtes simultanées sur la même place : exactement 1 succès.
2. Demandes qui se chevauchent (A+B contre B+C) : jamais de réservation partielle.
3. Webhook reçu deux fois, en retard, ou jamais.
4. Arrêt brutal du serveur entre l'autorisation et la confirmation.
5. Bascule de la base en pleine vente : utilisez une réplication synchrone, sinon des ventes confirmées peuvent être perdues, puis leurs places revendues.
6. Test de charge complet, salle d'attente comprise.

Le SQL ci-dessus est un schéma de départ que je n'ai pas exécuté ; le test 1 est le premier à écrire.

## Trois questions qui peuvent changer la conception

1. **Places numérotées, fosse, ou les deux ?** Pour une fosse, créez une ligne par billet et prenez-en N libres avec `LIMIT N FOR UPDATE SKIP LOCKED` ; le reste ne change pas.
2. **Vendez-vous aussi via des revendeurs** (Fnac, Ticketmaster…) ? Il faut alors leur attribuer des quotas de places distincts, ou les faire passer par votre API de blocage. Sinon, la double vente revient par là.
3. **Quelle stack et quel prestataire de paiement ?** Avec ces réponses, je peux écrire le module de réservation et son test de concurrence.
