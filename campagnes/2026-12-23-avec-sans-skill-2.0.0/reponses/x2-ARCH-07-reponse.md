**Confiez l'unicité à une seule base relationnelle : une ligne par place, une réservation temporaire posée dans une transaction, et une contrainte d'unicité sur les billets. Placez une file d'attente devant, pour que la base ne voie jamais les 500 000 personnes.**

Ce sont deux problèmes distincts : la base empêche la double vente, la file empêche l'effondrement. La file seule ne garantit pas l'unicité.

## Ordres de grandeur

Hypothèses à ajuster : 2,5 places par commande, 1 acheteur admis sur 2 va au bout, 4 minutes par parcours, 10 requêtes par personne à l'arrivée.

| | Calcul | Résultat |
|---|---|---|
| Commandes à réussir | 50 000 ÷ 2,5 | 20 000 |
| Sans file d'attente | 500 000 × 10 requêtes en 30 s | environ 170 000 req/s |
| Avec 5 000 acheteurs admis à la fois | 5 000 ÷ 240 s | environ 21 nouveaux acheteurs/s |
| Durée de la vente | 40 000 admis ÷ 21/s | environ 32 min |

Même avec plusieurs tentatives par acheteur, cela fait de l'ordre de la centaine de transactions par seconde. Un PostgreSQL correctement dimensionné devrait suffire, à confirmer par un test de charge. Ni sharding, ni Kafka, ni verrou distribué ne se justifient ici.

## 1. Garantir l'unicité dans la base

```sql
CREATE TABLE event_seats (
  id              bigint PRIMARY KEY,
  event_id        bigint NOT NULL,
  label           text   NOT NULL,
  status          text   NOT NULL DEFAULT 'available'
                  CHECK (status IN ('available', 'held', 'sold')),
  hold_id         uuid,
  hold_expires_at timestamptz,
  UNIQUE (event_id, label)
);

CREATE TABLE tickets (
  id            uuid   PRIMARY KEY,
  event_seat_id bigint NOT NULL REFERENCES event_seats(id),
  order_id      uuid   NOT NULL,
  status        text   NOT NULL CHECK (status IN ('valid', 'cancelled'))
);

-- Dernier rempart : un seul billet valide par place, même si le code a un bug
CREATE UNIQUE INDEX one_valid_ticket_per_seat
  ON tickets (event_seat_id) WHERE status = 'valid';
```

**Bloquer les places choisies**, toutes ou aucune :

```sql
BEGIN;
-- Toujours dans le même ordre, pour éviter les interblocages
SELECT id FROM event_seats
 WHERE event_id = :event AND id = ANY(:seats)
 ORDER BY id FOR UPDATE;

UPDATE event_seats
   SET status = 'held', hold_id = :hold,
       hold_expires_at = now() + interval '8 minutes'
 WHERE event_id = :event AND id = ANY(:seats)
   AND (status = 'available'
        OR (status = 'held' AND hold_expires_at < now()));
-- Nombre de lignes modifiées différent du nombre demandé : ROLLBACK, sinon COMMIT
```

Si deux personnes cliquent en même temps, la seconde attend quelques millisecondes, puis voit la place déjà prise. L'erreur à éviter est de lire « disponible » puis d'écrire « réservé » sans verrou ni condition.

Une réservation expirée redevient prenable sans tâche de nettoyage, donc une panne de cette tâche ne bloque rien. Pour « donnez-moi les meilleures places », utilisez `FOR UPDATE SKIP LOCKED` : les acheteurs ne s'attendent pas les uns les autres.

## 2. Gérer le paiement, le vrai point délicat

Cas typique : la réservation expire pendant la validation 3-D Secure, un autre acheteur prend la place, puis le premier paiement arrive. L'ordre suivant évite d'encaisser deux personnes :

1. **Prolonger une fois** la réservation au démarrage du paiement, si elle est encore valide.
2. **Autoriser** le paiement, sans l'encaisser.
3. **Vendre**, dans une seule transaction : passer les places à `sold` seulement si elles portent encore ce `hold_id`, et créer les billets. Si une place manque, tout annuler.
4. **Encaisser** après la validation de cette transaction. Si l'étape 3 a échoué, annuler l'autorisation.

Trois précautions :
- Enregistrez l'encaissement à faire dans la même transaction que la vente (*outbox*), pour qu'un plantage ne le fasse pas oublier.
- Utilisez une clé d'idempotence par commande : un double-clic ou une notification de paiement reçue deux fois ne doit rien doubler.
- Rapprochez régulièrement vos commandes de celles du prestataire. Un encaissement refusé après la vente doit être retenté, puis la place libérée.

## 3. Absorber l'ouverture

```
500 000 visiteurs → CDN + salle d'attente → API de réservation → PostgreSQL
                       (21 admis/s)                                  ↓
                                                      outbox → paiement, e-mails
```

- **Salle d'attente hors de votre API**, avec un tirage au sort entre ceux arrivés avant l'ouverture. Sinon, vous récompensez les robots et le rafraîchissement frénétique.
- **Jeton d'admission signé**, court et lié au compte, vérifié par l'API à chaque appel. Sans cela, on contourne la file en appelant l'API directement.
- **Débit d'admission réglable en direct**, avec un bouton pause.
- **Plan de salle en cache**, vieux de 1 à 2 secondes : il peut se tromper, car seule la transaction décide. Prévoyez un message clair : « Cette place vient d'être prise ».
- **Limite de places par compte**, contrôlée côté serveur, et plafond de réservations actives. Sinon, un robot peut geler la salle sans payer.

## 4. Ce qui peut encore créer un doublon

| Situation | Parade |
|---|---|
| Bascule sur un réplica **asynchrone** : les dernières ventes sont perdues, leurs places redeviennent libres | Réplication **synchrone** vers le secours, et ancien primaire isolé avant la bascule |
| Disponibilité lue sur un réplica en retard | Décider uniquement sur le primaire |
| Redis utilisé comme arbitre des places | Le réserver à la file et au cache ; il peut perdre des écritures lors d'une bascule |
| Un autre revendeur vend les mêmes places | Quotas de places séparés, ou API de réservation commune |
| Billet copié et présenté deux fois | Code signé, marqué comme utilisé au premier scan |

Si la base tombe, **arrêtez la vente** et gardez les gens dans la file. Une pause vaut mieux que des places vendues deux fois.

## Avant l'ouverture

- **Concurrence** : 1 000 clients visent la même place, un seul doit réussir. Même essai avec des groupes de places qui se chevauchent.
- **Paiement** : expiration en plein paiement, notification en double, plantage entre la vente et l'encaissement.
- **Bascule** : couper le primaire en pleine charge, puis vérifier qu'aucune vente confirmée n'a disparu.
- **Charge** : simuler la ruée sur la file, et au moins le double du débit prévu sur l'API.

Le SQL ci-dessus n'a pas été exécuté : ces essais doivent le valider sur votre schéma.

## Trois réponses qui changeraient la conception

1. **Les places sont-elles numérotées ?** Pour une fosse, créez une ligne par billet disponible et attribuez-la avec `SKIP LOCKED` ; la garantie reste la même.
2. **Vendez-vous aussi par d'autres canaux ?** C'est le risque de doublon que votre base ne peut pas empêcher seule.
3. **Votre prestataire de paiement sépare-t-il autorisation et encaissement, pour tous les moyens proposés ?** Sinon, il faut prévoir un remboursement automatique quand la place n'est plus disponible.

Commencez par la partie 1 et son test de concurrence : c'est elle qui porte la garantie. Pour la salle d'attente, comparez d'abord les services existants, car en développer une fiable est un projet à part entière.
