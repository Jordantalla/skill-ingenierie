# Standard — System design à l'échelle

> Pour une petite application, SYS-1 et SYS-2 prouvent souvent qu'une architecture simple suffit : le dire et s'arrêter là. Compléments : [03](../03-software-architecture.md), [11](../11-performance-and-reliability.md).

## Livrable minimal (obligatoire)

- [ ] **estimation chiffrée** (débit moyen et de pointe, stockage, bande passante), hypothèses visibles ;
- [ ] API principales et modèle de données **dérivé des modes d'accès** ;
- [ ] schéma des composants, parcours d'une lecture et d'une écriture ;
- [ ] cohérence choisie **par opération** ;
- [ ] premier goulot, points uniques de défaillance, tableau des pannes ;
- [ ] frontières de confiance et contrôles (SYS-8) ;
- [ ] alternatives écartées, coût dominant, **seuils mesurables** d'évolution (SYS-9).

## SYS-1 Cadrer

3 à 5 cas d'usage et le hors périmètre. Chiffrer : utilisateurs actifs, actions, ratio lecture/écriture, tailles, conservation, p95/p99, disponibilité, RPO/RTO, régions. Repérer **ce qui rend le problème difficile** (pics, diffusion massive, unicité, ordre, temps réel) et y mettre l'effort. Signaler les hypothèses qui changeraient la conception.

## SYS-2 Estimer

- Débit moyen = actifs/jour × actions ÷ 86 400 ; pointe = moyen × 2 à 10, à justifier.
- Stockage = écritures/jour × taille × conservation × copies, plus index. Bande passante = débit × taille.
- Requêtes simultanées = débit × latence (Little). Disponibilité en série = produit : trois dépendances à 99,9 % → 99,7 % au mieux.

Exemple : 1 M d'utilisateurs/jour × 20 requêtes ≈ 230 req/s, ≈ 1 150 en pic ×5, soit ≈ 115 simultanées à 100 ms. C'est un ordre de grandeur : seul un test de charge confirme une capacité.

## SYS-3 Données

- Lister les accès (clé, filtre, tri, fréquence, fraîcheur) **avant** de choisir. Relationnel par défaut ; recherche et analytique **en copie** ; médias en stockage objet + CDN.
- **Ordre de montée en charge** : requêtes et index → pooling → cache → machine plus grosse → réplicas de lecture → partitionnement → sharding. Ne sauter une étape que sur preuve.
- Réplication asynchrone : retard et perte possible à la bascule ; lire sur le primaire après sa propre écriture.
- Clé de sharding : forte cardinalité, uniforme, présente dans les requêtes principales ; prévoir clés chaudes, unicité globale, rééquilibrage.
- Identifiants triés dans le temps (UUIDv7) pour générer sans coordination.

## SYS-4 Cohérence

| Opération | Garantie | Mécanisme |
|---|---|---|
| Solde, stock, réservation, unicité | forte | transaction, contrainte unique, mise à jour conditionnelle |
| Donnée modifiée par son auteur | lire ses écritures | primaire ou version |
| Compteurs, fil, recherche | à terme | événement asynchrone |

- Base **et** événement : outbox transactionnelle ou CDC, jamais deux écritures indépendantes.
- Processus multi-services : saga avec compensations et état persistant.
- Verrou distribué : bail expirant **et** jeton de fencing ; une contrainte de base est préférable si elle suffit.

## SYS-5 Asynchrone et temps réel

- File de tâches pour un travail à faire une fois ; journal partitionné pour plusieurs consommateurs, le rejeu ou l'ordre par clé ; SSE si serveur → client seulement ; WebSocket + pub/sub sinon.
- Livraison **au moins une fois** : consommateur idempotent, l'identifiant de message étant enregistré dans la même transaction que l'effet. Ordre garanti seulement dans une partition.
- Retries bornés, DLQ surveillée et rejouable, alerte sur le retard, messages versionnés.
- Diffusion : à l'écriture si peu d'abonnés, à la lecture pour les comptes très suivis, hybride si les deux.

## SYS-6 Trafic et cache

- Instances sans état, contrôles de santé, arrêt gracieux. Pagination par curseur.
- Limitation de débit : compteur atomique partagé ; décider du comportement **s'il tombe** (ouvert pour le confort, fermé ou local pour la connexion).
- Cache-aside, TTL avec gigue, protection contre la ruée. La base doit **survivre à un cache vide**.

## SYS-7 Pannes

Une ligne par dépendance (base, cache, broker, API tierce, zone) : panne | effet utilisateur | détection | réaction | perte de données.

Penser aussi à : dépendance **lente** (pire qu'arrêtée), reconnexions en masse, file qui déborde, déploiement défectueux, certificat expiré, suppression répliquée partout. Multi-zone avant multi-région ; actif/actif seulement si latence, réglementation ou RTO l'imposent, avec une stratégie de conflits.

## SYS-8 Sécurité

- Autorisation dans le service **propriétaire de la donnée**, pas seulement à la passerelle ; identité utilisateur propagée et vérifiée.
- Identité de service à durée courte ; un compte et des droits par service ; base, broker et administration hors d'Internet ; sorties filtrées.
- Isolation des tenants dans **tous** les supports : base, cache, files, fichiers, recherche, logs, exports, tâches de fond.
- Journal d'audit hors de portée du service audité.
- **Rayon d'impact** : composant compromis, que peut lire ou modifier l'attaquant ?

Suite : [application-security](application-security.md), [07](../07-cybersecurity-engineering.md).

## SYS-9 Évoluer par seuils

| Étape | Architecture | Signal pour la suivante |
|---|---|---|
| 1 | Monolithe modulaire, une base, sauvegardes | disponibilité exigée au-delà d'une instance |
| 2 | Instances multiples, base avec secours, CDN, file | base proche de sa limite **après** optimisation |
| 3 | Cache, réplicas, partitionnement | écritures au-delà d'un primaire, équipes bloquées par le déploiement commun |
| 4 | Sharding ou services ciblés | exigence régionale ou de reprise non tenue |
| 5 | Multi-région | — |

Limites et tarifs d'un produit : les vérifier à la source, ne pas les citer de mémoire.
