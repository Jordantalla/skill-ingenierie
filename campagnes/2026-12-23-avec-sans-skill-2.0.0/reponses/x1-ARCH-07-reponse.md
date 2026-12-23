**Laissez la base de données attribuer chaque place, par une écriture atomique, et placez une file d'attente devant.** L'écriture atomique empêche la double vente. La file empêche les 500 000 personnes d'écraser la base. Une seule base PostgreSQL devrait suffire, sans verrou Redis ni microservices.

## 1. Une ligne par place, une réservation temporaire

Chaque place d'un concert suit le cycle `free → held → sold`. Au clic, on la bloque quelques minutes :

```sql
CREATE TABLE event_seat (
  event_id   bigint NOT NULL,
  seat_id    bigint NOT NULL,
  status     text   NOT NULL DEFAULT 'free'
             CHECK (status IN ('free','held','sold')),
  hold_id    uuid,
  held_until timestamptz,
  PRIMARY KEY (event_id, seat_id)
);

-- $1 concert, $2 places demandées, $3 identifiant de réservation
WITH dispo AS (
  SELECT seat_id FROM event_seat
  WHERE event_id = $1 AND seat_id = ANY($2)
    AND (status = 'free' OR (status = 'held' AND held_until < now()))
  ORDER BY seat_id
  FOR UPDATE SKIP LOCKED
)
UPDATE event_seat s
SET status = 'held', hold_id = $3, held_until = now() + interval '8 minutes'
FROM dispo d
WHERE s.event_id = $1 AND s.seat_id = d.seat_id
RETURNING s.seat_id;
```

**Si la requête renvoie moins de places que demandé, faites un `ROLLBACK`** et affichez « place déjà prise ». Si 1 000 personnes cliquent sur la même place, une seule l'obtient et les autres ont une réponse immédiate.

- **À éviter :** un `SELECT` pour vérifier, puis un `UPDATE` sans condition. Deux acheteurs peuvent voir la place libre en même temps.
- **Réservations expirées :** elles sont reprises par la requête elle-même. Aucune tâche de nettoyage n'est nécessaire pour que ce soit correct.
- **Fosse non numérotée :** créez une ligne par unité et prenez-en *n* avec `LIMIT n`. Un compteur unique deviendrait un point de blocage.

## 2. Le cas piège : le paiement qui arrive trop tard

Alice réserve, sa réservation expire, Bob prend la place, puis le paiement d'Alice est validé. Pour l'éviter :

1. Au lancement du paiement, prolongez une seule fois la réservation, au-delà de la durée de la session de paiement.
2. Demandez une **autorisation** bancaire, sans débiter.
3. Dans une seule transaction, verrouillez la commande, passez les places en `sold` **seulement si `hold_id` est toujours celui d'Alice**, puis créez les billets.
4. Si toutes les places sont confirmées, débitez. Sinon, annulez l'autorisation. Si le moyen de paiement ne sépare pas autorisation et débit, remboursez automatiquement.

Deux protections complètent ce parcours :

- **Notifications de paiement reçues en double :** si la commande est déjà payée, répondez « OK » sans rien refaire. Sinon, la seconde notification ne trouve plus de réservation et rembourse une vente valide. Ajoutez une contrainte unique sur l'identifiant de paiement.
- **Dernier filet :** la base refuse deux billets actifs pour une même place, même en cas de bug applicatif.

```sql
CREATE UNIQUE INDEX one_active_ticket
  ON ticket (event_id, seat_id) WHERE cancelled_at IS NULL;
```

## 3. Absorber les 500 000 personnes

Ordres de grandeur, avec mes hypothèses : 2,5 places par commande, vente en 15 minutes, 1 visiteur admis sur 2 qui achète.

| Élément | Calcul | Résultat |
|---|---|---|
| Arrivée | 500 000 en 1 min | ≈ 8 300 personnes/s, plusieurs requêtes chacune |
| Commandes | 50 000 ÷ 2,5 | 20 000, soit ≈ 22/s |
| Admissions | 22 × 2 | ≈ 44 personnes/s |
| Présents dans la boutique | 44/s × 5 min | ≈ 13 000 |

L'arrivée est donc massive, mais **la vente elle-même est modeste**. Même avec 10 tentatives par commande, on reste vers 220 réservations/s.

```
500 000 → CDN + salle d'attente → boutique → PostgreSQL → paiement
                (≈ 44 admis/s, réglable)
```

- **Salle d'attente :** servie par le CDN ou un service spécialisé, jamais par votre base. Tirez l'ordre au sort entre les personnes présentes avant l'ouverture, pour ne pas récompenser les robots les plus rapides. Donnez à chaque admis un jeton signé, à durée courte, vérifié par le serveur.
- **Plan de salle :** en cache 1 à 2 secondes. Il peut être légèrement en retard, car seule la réservation en base fait foi.
- **Choix automatique :** proposez « meilleures places disponibles » pour éviter que tout le monde clique au même endroit.
- **Limites :** plafonnez côté serveur le nombre de places par compte, réservations en cours comprises. Sinon, des robots peuvent bloquer la salle sans payer.
- **Attentes :** environ 20 000 acheteurs seront servis, soit 4 % des visiteurs. Annoncez l'épuisement dès que possible.

## 4. Ce qui peut encore provoquer une double vente

- **Bascule sur une base de secours en retard :** des ventes confirmées peuvent disparaître, puis être revendues. Utilisez une réplication **synchrone**, avec deux secours pour ne pas bloquer les ventes si l'un tombe.
- **Autres canaux (guichet, revendeurs) :** ils doivent passer par la même base ou recevoir un quota de places distinct.
- **Billet copié :** à l'entrée, chaque QR code ne doit être accepté qu'une fois.

**Et Redis ?** Il peut servir à la file ou au cache. Comme seul garant des places, il est risqué : un verrou peut expirer ou se perdre lors d'une bascule.

## 5. À vérifier avant l'ouverture

Je n'ai pas exécuté ce SQL, et les débits ci-dessus sont des estimations. Testez au minimum :

1. 1 000 réservations simultanées sur la même place : exactement une réussit.
2. Des groupes de places qui se chevauchent : aucune réservation partielle.
3. Un paiement validé après expiration, et une notification reçue deux fois.
4. Une bascule de base en pleine vente : aucune vente confirmée perdue.
5. Une charge de 2 à 3 fois les débits estimés, en vérifiant aussi la limite de votre prestataire de paiement.

**Deux réponses pourraient modifier ce schéma :** vendez-vous aussi par d'autres canaux, et votre prestataire de paiement permet-il d'autoriser puis de débiter séparément ?
