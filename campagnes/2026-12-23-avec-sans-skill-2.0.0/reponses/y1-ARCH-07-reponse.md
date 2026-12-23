**Laissez une seule base relationnelle (PostgreSQL, par exemple) décider à qui appartient chaque place, avec une mise à jour atomique et une contrainte d'unicité.** Placez ensuite une file d'attente devant, pour que les 500 000 personnes n'arrivent pas toutes sur cette base. La base empêche la double vente, la file empêche l'effondrement : il vous faut les deux.

Je pars ici de places numérotées. Le cas de la fosse est traité plus bas.

## 1. Garantir l'unicité dans la base

L'erreur classique est de lire « la place est libre », puis d'écrire « je la prends » : deux acheteurs peuvent lire en même temps. Il faut vérifier et prendre dans la même opération.

```sql
CREATE TABLE event_seat (
  event_id   bigint NOT NULL,
  seat_id    bigint NOT NULL,
  status     text   NOT NULL DEFAULT 'available'
             CHECK (status IN ('available', 'held', 'sold')),
  order_id   uuid,
  held_until timestamptz,
  PRIMARY KEY (event_id, seat_id),
  CHECK (status = 'available' OR order_id IS NOT NULL),
  CHECK (status <> 'held' OR held_until IS NOT NULL)
);

CREATE TABLE ticket (
  id           uuid PRIMARY KEY,
  event_id     bigint NOT NULL,
  seat_id      bigint NOT NULL,
  order_id     uuid   NOT NULL,
  cancelled_at timestamptz,
  FOREIGN KEY (event_id, seat_id) REFERENCES event_seat
);

-- Filet de sécurité : un seul billet valide par place, même si le code a un bug
CREATE UNIQUE INDEX one_valid_ticket_per_seat
  ON ticket (event_id, seat_id) WHERE cancelled_at IS NULL;
```

Quand l'acheteur choisit ses places, on les bloque quelques minutes :

```sql
BEGIN;
WITH free AS (
  SELECT event_id, seat_id FROM event_seat
  WHERE event_id = $1 AND seat_id = ANY($2)
    AND (status = 'available' OR (status = 'held' AND held_until < now()))
  ORDER BY seat_id
  FOR UPDATE SKIP LOCKED
)
UPDATE event_seat s
SET status = 'held', order_id = $3, held_until = now() + interval '8 minutes'
FROM free f
WHERE s.event_id = f.event_id AND s.seat_id = f.seat_id
RETURNING s.seat_id;
-- Moins de lignes que de places demandées : ROLLBACK. Sinon : COMMIT.
```

- **Un seul gagnant :** les autres reçoivent aussitôt « place déjà prise », sans attendre.
- **Tout ou rien :** personne ne se retrouve avec 3 places sur 4.
- **Expiration automatique :** un blocage expiré est reprenable immédiatement. Une tâche de nettoyage ne sert qu'à rafraîchir l'affichage.

## 2. Ne pas perdre la garantie au paiement

C'est le cas le plus piégeux : Alice paie à 7 min 59, sa banque répond à 8 min 10, et Bob a repris la place entre-temps. N'encaissez donc qu'après avoir confirmé la place :

1. Demandez une **autorisation** bancaire, sans débit.
2. Une fois l'autorisation reçue, exécutez une seule transaction :
   - verrouillez la commande ; si elle est déjà payée, arrêtez-vous là ;
   - passez les places en `sold` avec `WHERE order_id = $1 AND status = 'held'` ;
   - vérifiez que le nombre de lignes modifiées est le bon, puis créez les billets.
3. Si la transaction réussit, **débitez**, puis envoyez les billets. Sinon, annulez l'autorisation : Alice n'est pas débitée.

Si le débit échoue après coup, réessayez, puis annulez les billets et libérez les places. Pour les moyens de paiement sans autorisation séparée, prévoyez un remboursement automatique.

Le prestataire peut envoyer deux fois la même notification, d'où la vérification « déjà payée ». Utilisez aussi une clé d'idempotence pour chaque appel de paiement, et une tâche qui compare régulièrement vos commandes aux siennes.

## 3. Absorber les 500 000 personnes

| Élément | Ordre de grandeur |
|---|---|
| Commandes, à 2 places en moyenne | 25 000 |
| Rythme si tout part en 10 minutes | environ 42 commandes/s |
| File de 500 000 personnes, une requête toutes les 10 s | 50 000 requêtes/s |

Les ventes elles-mêmes sont à la portée d'une base bien dimensionnée. Le danger vient du trafic autour :

- **File d'attente sur un CDN ou un service dédié**, jamais sur votre base. Tirez au sort l'ordre des personnes arrivées avant l'ouverture, pour ne pas récompenser les robots et les rafraîchissements.
- **Admission progressive :** par exemple 5 000 acheteurs actifs à la fois, chiffre à ajuster par un test de charge. Un jeton signé, vérifié par le serveur, prouve qu'on a été admis.
- **Plan de salle en cache 1 à 2 secondes :** il peut être légèrement en retard, puisque la base tranche au clic.
- **Bouton « meilleures places disponibles » :** il évite que tout le monde vise les mêmes sièges.
- **Limite de places par compte et par moyen de paiement**, sinon des robots bloqueront la salle sans acheter.

## Les pièges à éviter

- **Un verrou Redis comme seule protection :** il peut disparaître lors d'une bascule de serveur. Redis convient pour la file ou le cache, pas pour attribuer les places.
- **Une réplication asynchrone de la base :** si le serveur principal tombe, les dernières ventes peuvent être perdues, et leurs places revendues. Utilisez une réplique **synchrone**, et ne décidez jamais d'une vente en lisant une réplique.
- **Des stocks partagés entre canaux :** guichet et revendeurs doivent passer par la même base, ou recevoir un quota de places distinct.

**Pour la fosse**, sans places numérotées, créez une ligne par unité vendable (« fosse n° 1 » à « fosse n° 8000 ») et prenez-en N libres avec la même requête `SKIP LOCKED`. Vous gardez ainsi les mêmes garanties.

## À tester avant l'ouverture

1. 1 000 demandes simultanées sur la même place : exactement une réussit.
2. Une autorisation reçue après expiration, avec la place reprise : aucun débit.
3. La même notification de paiement envoyée deux fois : un seul jeu de billets.
4. L'arrêt brutal de la base principale en pleine vente : aucune vente confirmée perdue.
5. Un test de charge du parcours complet, file comprise.

Je n'ai pas exécuté le SQL ci-dessus : validez-le avec le test n° 1.

**Commencez par la section 1 et le test n° 1**, car tout le reste repose dessus. Pour adapter la suite, dites-moi quelle est votre stack, si les places sont numérotées, et si vous vendez aussi par d'autres canaux.
