**Faites arbitrer chaque place par une seule base transactionnelle (PostgreSQL, par exemple) : une ligne par place, et une mise à jour qui ne réussit que si la place est encore libre.** Mettez ensuite une file d'attente devant, pour que les 500 000 personnes n'arrivent pas toutes sur cette base.

La base empêche la double vente, la file empêche l'effondrement. Il faut les deux.

## 1. Bloquer la place de façon atomique

L'erreur classique est de lire « la place est libre », puis d'écrire « je la prends » : deux acheteurs peuvent lire en même temps. La vérification et la prise doivent former une seule opération.

```sql
CREATE TABLE event_seat (
  event_id        bigint NOT NULL,
  seat_id         bigint NOT NULL,
  status          text   NOT NULL DEFAULT 'available'
                  CHECK (status IN ('available','held','paying','sold')),
  hold_id         uuid,
  hold_expires_at timestamptz,
  order_id        bigint,
  PRIMARY KEY (event_id, seat_id),              -- une place = une seule ligne
  CHECK (status <> 'sold' OR order_id IS NOT NULL)
);

-- Réserver 1 à N places, tout ou rien
BEGIN;
WITH libres AS (
  SELECT event_id, seat_id FROM event_seat
  WHERE event_id = $1 AND seat_id = ANY($2)
    AND (status = 'available'
         OR (status = 'held' AND hold_expires_at < now()))
  FOR UPDATE SKIP LOCKED
)
UPDATE event_seat s
SET status = 'held', hold_id = $3, hold_expires_at = now() + interval '8 minutes'
FROM libres l
WHERE s.event_id = l.event_id AND s.seat_id = l.seat_id
RETURNING s.seat_id;
-- Autant de lignes que de places demandées : COMMIT.
-- Sinon : ROLLBACK, puis « place déjà prise, choisissez-en une autre ».
```

- `SKIP LOCKED` : le perdant reçoit sa réponse tout de suite, au lieu d'attendre derrière les autres.
- Une réservation expirée est reprenable dès la requête suivante. La sécurité ne dépend donc pas d'une tâche de nettoyage.
- `hold_id` est généré côté serveur et rattaché à la session de l'acheteur. Vérifiez ce lien à chaque étape.

## 2. Sécuriser le paiement

C'est le cas le plus souvent oublié : la réservation expire pendant la validation 3-D Secure, un autre acheteur prend la place, et les deux paiements passent.

1. **Avant le paiement**, passez de `held` à `paying`, seulement si `hold_id` correspond et n'a pas expiré. Une place en `paying` ne peut plus être reprise.
2. **Autorisez** le paiement sans l'encaisser, avec une clé d'idempotence par commande.
3. **Marquez la place vendue** :
   ```sql
   UPDATE event_seat SET status = 'sold', order_id = $1
   WHERE event_id = $2 AND hold_id = $3 AND status = 'paying';
   ```
4. **Si le nombre de lignes est le bon**, validez la transaction, encaissez, puis émettez le billet. Sinon, annulez l'autorisation.

Deux précautions :

- **Webhooks du prestataire de paiement** : ils peuvent arriver en double, en retard ou dans le désordre. Enregistrez leur identifiant avec une contrainte d'unicité.
- **Places bloquées en `paying`** : une tâche interroge le prestataire, puis finalise, ou annule le paiement avant de libérer la place. Ne libérez jamais sur simple délai, car le paiement a peut-être abouti.

Si un moyen de paiement ne sépare pas autorisation et encaissement, prévoyez un remboursement automatique à la place de l'annulation.

## 3. Absorber l'ouverture

La vente elle-même représente peu de trafic. Ce sont les visiteurs qui pèsent :

| Hypothèse à ajuster | Résultat |
|---|---|
| 50 000 places, 2,5 par commande | 20 000 commandes |
| Vente étalée sur 30 min | environ 11 commandes/s |
| 1 réservation sur 2 aboutit | environ 22 réservations/s |
| 500 000 arrivées en 1 min | environ 8 300 arrivées/s, avant tout rechargement |

Une base PostgreSQL correctement dimensionnée devrait absorber sans peine quelques dizaines de réservations par seconde, mais pas les 500 000 visiteurs en direct.

- **Salle d'attente** : une page statique servie par un CDN, hors de votre application. Tirez au sort l'ordre des personnes arrivées avant l'ouverture, sinon les robots et les rechargements frénétiques gagnent.
- **Admission au débit** : avec environ 22 entrées/s et 5 min par visite, vous avez environ 6 600 acheteurs actifs. Réglez ce débit en direct selon la charge.
- **Jeton signé à l'admission** : court, lié à la session et vérifié par l'API. Sans lui, on contourne la file en appelant l'API directement.
- **Plan de salle en cache 1 à 2 s** : il peut être légèrement faux, car seule la réservation fait foi.
- **Bouton « meilleures places disponibles »** : il évite que des milliers de personnes cliquent sur les mêmes sièges du premier rang.
- **Limite de places par compte**, vérifiée côté serveur.

Pour la file, **je prendrais un service existant** (Queue-it, Cloudflare Waiting Room…) plutôt que d'en développer un : elle subit le pire pic et ne se teste vraiment qu'une fois, le jour J.

## Les pièges

- **Redis comme seul arbitre** : sa réplication est asynchrone, donc une bascule peut perdre un verrou déjà accordé. Il convient pour le cache ou la file, pas pour décider qui possède la place.
- **Lire la disponibilité sur un réplica pour décider** : il peut être en retard. La décision se prend sur la base primaire.
- **Bascule de la base** : utilisez une réplication synchrone, sinon des ventes confirmées peuvent disparaître et leurs places être revendues.
- **Plusieurs canaux de vente** (guichet, revendeurs) : ils passent par la même base, ou reçoivent des quotas de places distincts.
- **Entrée de la salle** : un billet copié ressemble à une double vente. Chaque code doit être unique et accepté une seule fois.

## À prouver avant l'ouverture

1. 1 000 requêtes simultanées sur la même place : exactement une réussit.
2. Des groupes de places qui se chevauchent : aucune réservation partielle.
3. Un paiement validé après un long délai, et un webhook reçu deux fois : une seule vente, un seul encaissement.
4. L'arrêt de la base primaire en pleine charge : aucune vente confirmée perdue.
5. Un test de charge complet, file comprise, à au moins 500 000 visiteurs simulés.

Je n'ai pas exécuté le SQL ci-dessus ; le test 1 est le premier à écrire.

## Trois points à me préciser

- **Les places sont-elles numérotées ?** J'ai supposé que oui. Pour une fosse, créez une ligne par billet et attribuez-en une libre : le mécanisme reste le même.
- **Quelle base et quel prestataire de paiement utilisez-vous ?** Le principe tient avec toute base transactionnelle, mais la syntaxe et le parcours de paiement changent.
- **Y a-t-il d'autres canaux de vente ?** C'est ce qui pourrait le plus modifier l'architecture.

Avec les deux premières réponses, je peux écrire le module de réservation et son test de concurrence.
