**Faites de la base de données relationnelle le seul arbitre : une ligne par place, réservée par une opération atomique.** Placez devant une file d'attente virtuelle, pour que les 500 000 personnes n'atteignent pas la base en même temps. La file protège la performance, la base garantit l'unicité.

J'ai supposé des places numérotées, PostgreSQL et un prestataire de paiement externe. Le SQL ci-dessous illustre le principe ; je ne l'ai pas exécuté.

## 1. Bloquer la place de façon atomique

L'erreur classique est de lire « la place est libre », puis d'écrire « je la prends » : deux acheteurs peuvent lire en même temps. Il faut verrouiller et vérifier dans la même transaction.

```sql
CREATE TABLE event_seats (
  event_id   bigint NOT NULL,
  seat_id    bigint NOT NULL,
  status     text   NOT NULL DEFAULT 'available'
             CHECK (status IN ('available','held','paying','sold')),
  hold_id    uuid,          -- identifiant du panier
  held_until timestamptz,
  PRIMARY KEY (event_id, seat_id),
  CHECK (status = 'available' OR hold_id IS NOT NULL)
);

BEGIN;
SELECT seat_id FROM event_seats
WHERE event_id = $1 AND seat_id = ANY($2)
  AND (status = 'available' OR (status = 'held' AND held_until < now()))
ORDER BY seat_id
FOR UPDATE SKIP LOCKED;

-- Moins de lignes que de places demandées ? ROLLBACK : « place déjà prise ».

UPDATE event_seats
SET status = 'held', hold_id = $3, held_until = now() + interval '8 minutes'
WHERE event_id = $1 AND seat_id = ANY($2);
COMMIT;
```

- Un groupe obtient toutes ses places ou aucune.
- `SKIP LOCKED` fait échouer le perdant tout de suite, au lieu de le laisser attendre.
- Une réservation expirée est reprenable sans tâche de nettoyage : si cette tâche tombe, rien ne se bloque.

**Filet de sécurité :** dans la table des billets, ajoutez un index unique sur `(event_id, seat_id)` limité aux billets non annulés. Même un bug applicatif ne pourra pas créer deux billets valides pour une place.

## 2. Le vrai piège : le paiement

Alice paie à 7 min 59. Sa réservation expire, Bob prend la place, puis le paiement d'Alice est confirmé. Pour l'éviter :

| Étape | Transition | Règle |
|---|---|---|
| Choix des places | `available` → `held` | Expire après 8 min |
| Clic sur « Payer » | `held` → `paying` | Seulement si la réservation est encore valide, **avant** d'appeler le prestataire |
| Paiement confirmé | `paying` → `sold` | Création des billets dans la même transaction |
| Échec ou abandon | `paying` → `available` | Seulement quand le prestataire confirme que le paiement **ne peut plus aboutir** |

- **`paying` n'expire jamais sur une simple minuterie.** Une tâche interroge le prestataire pour les paiements sans réponse, les annule si nécessaire, puis libère les places.
- Chaque transition vérifie le `hold_id`, l'état attendu et le nombre de lignes modifiées. Le serveur vérifie aussi que le panier appartient bien à l'utilisateur.
- Les notifications du prestataire peuvent arriver deux fois ou dans le désordre : vérifiez leur signature et enregistrez leur identifiant avec une contrainte unique.
- Utilisez l'identifiant de commande comme clé d'idempotence, pour qu'un double clic ne débite pas deux fois.

## 3. Absorber l'ouverture

| Estimation | Résultat |
|---|---|
| 500 000 arrivées en 1 min | ≈ 8 300 personnes/s |
| 50 000 places à 2,5 par commande | 20 000 commandes : **environ 4 % des visiteurs seront servis** |
| Vente étalée sur 30 min | ≈ 11 commandes/s |
| Si 1 admis sur 2 achète, en 8 min | ≈ 22 admissions/s, ≈ 10 700 acheteurs simultanés |

Le volume de ventes est donc modeste pour une base bien configurée. Le danger vient des lectures et des clics simultanés sur les mêmes places.

```text
500 000 visiteurs → CDN + file d'attente → API → PostgreSQL (vérité)
                                            ↕         ↓
                                        paiement   plan de salle en cache (1-2 s)
```

- **File d'attente :** ouvrez-la avant la vente et tirez l'ordre au sort à l'ouverture, pour ne pas récompenser les robots. Délivrez un jeton d'accès signé, lié au compte et de courte durée, vérifié par l'API. La page d'attente reste sur le CDN : 500 000 navigateurs qui interrogent toutes les 15 s font déjà ≈ 33 000 requêtes/s.
- **Débit d'admission :** réglez-le en direct selon la latence de la base et les places restantes.
- **Plan de salle :** il peut avoir 1 ou 2 secondes de retard. Une place affichée libre peut donc être refusée ; proposez alors des places proches, ou un mode « meilleures places disponibles » pour réduire les conflits.
- **Robots :** plafonnez les places par compte et les réservations successives, sinon quelqu'un peut bloquer la salle sans acheter.

## 4. Quand quelque chose tombe

| Panne | Réaction |
|---|---|
| Base principale | Bascule sur un réplica **synchrone**. Avec une réplication asynchrone, une vente validée peut être perdue, et la place **revendue** |
| Cache | Le plan se dégrade, mais aucune double vente n'est possible |
| Prestataire de paiement | Arrêtez les admissions et gardez les places en `paying` jusqu'au rapprochement |
| File d'attente | Fermez l'accès : ne laissez pas passer tout le monde vers l'API |

## Ce que j'éviterais

- **Un verrou Redis comme seule garantie :** il peut expirer ou disparaître lors d'une bascule. Redis convient pour la file et le cache.
- **Kafka, microservices ou sharding dès le départ :** à ≈ 11 commandes/s, rien ne les justifie. Reconsidérez-les si un test de charge montre que la base sature après optimisation.

## À prouver avant l'ouverture

1. 1 000 requêtes simultanées sur la même place : exactement une réussit.
2. Des groupes aux places qui se chevauchent : aucune réservation partielle.
3. Une notification de paiement en double, en retard, ou reçue après un abandon.
4. Une bascule de la base en pleine vente : aucune vente confirmée n'est perdue.
5. Une répétition à la charge cible, y compris les 500 000 personnes en file.

Pendant la vente, alertez sur les paiements sans place attribuée et sur les places bloquées trop longtemps en `paying`.

## Trois réponses qui changeraient la conception

1. **Y a-t-il une fosse ou du placement libre ?** Créez alors une ligne par unité de capacité et attribuez-en une disponible, avec le même mécanisme.
2. **Vendez-vous aussi par des revendeurs ou au guichet ?** Ils doivent passer par la même base, ou recevoir un quota de places séparé. Sinon, la double vente revient par ce canal.
3. **Quels moyens de paiement acceptez-vous ?** Ceux qui se confirment en plusieurs heures ou jours bloqueraient des places ; je les exclurais à l'ouverture.

Commencez par la réservation et le paiement (parties 1 et 2), avec les tests 1 à 3 : c'est là que se joue la garantie.
