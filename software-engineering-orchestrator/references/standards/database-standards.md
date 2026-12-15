# Standard — Bases de données

> Règles par défaut pour les bases relationnelles. Justifications et procédures : [04-database-engineering.md](../04-database-engineering.md).

## DB-1 Nommage

- DB-1.1 Une convention unique dans le projet (ex. `snake_case`, tables au singulier ou au pluriel — choisir et s'y tenir).
- DB-1.2 Clés étrangères : `<table_référencée>_id`.
- DB-1.3 Contraintes et index nommés explicitement (`fk_mouvement_article`, `ix_mouvement_article_id`, `uq_article_reference`, `ck_mouvement_quantite_positive`).
- DB-1.4 Pas de mots réservés ni d'espaces.

## DB-2 Schéma

- DB-2.1 Chaque table a une clé primaire (entier auto-incrémenté/identité ou UUID — UUIDv7 ou équivalent ordonné si UUID et volume important).
- DB-2.2 Clés étrangères déclarées ; `ON DELETE RESTRICT` par défaut ; `CASCADE` réservé aux compositions.
- DB-2.3 `NOT NULL` par défaut ; nullable seulement si l'absence a un sens.
- DB-2.4 Unicité métier par contrainte `UNIQUE` (pas seulement vérifiée par le code).
- DB-2.5 Règles simples en `CHECK` (quantité positive, énumérations, cohérence de dates).
- DB-2.6 Types précis : `numeric(p,s)` pour l'argent, `timestamptz` (ou UTC documenté) pour les instants, `date` pour les dates civiles, `boolean`, `text` avec contrainte de longueur si nécessaire.
- DB-2.7 Colonnes d'audit `created_at`, `updated_at` ; auteur si exigé.
- DB-2.8 3FN par défaut ; dénormalisation documentée (source de vérité, synchronisation).

## DB-3 Index

- DB-3.1 Index sur chaque FK utilisée en jointure ou filtre.
- DB-3.2 Index justifiés par une requête identifiée ; revus périodiquement (index inutilisés supprimés).
- DB-3.3 Index composites ordonnés : égalité puis plage/tri.

## DB-4 Requêtes

- DB-4.1 Requêtes paramétrées exclusivement.
- DB-4.2 Colonnes explicites (pas de `SELECT *` en code applicatif).
- DB-4.3 Pagination des listes ; pas de chargement de tables entières.
- DB-4.4 Pas de requêtes dans des boucles (N+1) : jointures, `IN`, chargement anticipé.
- DB-4.5 Transactions explicites autour des opérations multi-écritures ; transactions courtes, sans appel réseau externe à l'intérieur.

## DB-5 Migrations

- DB-5.1 Outil de migration versionné ; aucune modification manuelle du schéma en dehors.
- DB-5.2 Migrations immuables une fois appliquées en environnement partagé (on en ajoute une nouvelle).
- DB-5.3 Réversibles quand possible ; sinon, procédure de retour documentée.
- DB-5.4 Compatibles avec la version N-1 de l'application (expand/contract).
- DB-5.5 Testées sur un volume réaliste ; durée et verrous évalués.
- DB-5.6 Migrations destructives : sauvegarde vérifiée + validation humaine explicite.

## DB-6 Sécurité et accès

- DB-6.1 Comptes séparés : propriétaire/migrations, application (droits DML limités), lecture seule.
- DB-6.2 Application jamais connectée en superutilisateur.
- DB-6.3 Connexions chiffrées (TLS) hors réseau local de confiance.
- DB-6.4 Base non exposée sur Internet ; accès réseau restreint.
- DB-6.5 Identifiants dans un gestionnaire de secrets.
- DB-6.6 Données sensibles identifiées dans le dictionnaire ; chiffrement applicatif pour les plus sensibles.
- DB-6.7 Multi-tenant : isolation imposée (RLS ou filtre central) et testée.

## DB-7 Exploitation

- DB-7.1 Sauvegardes automatiques, chiffrées, hors site, rétention définie.
- DB-7.2 Restauration testée périodiquement, temps mesuré.
- DB-7.3 Surveillance : espace disque, connexions, requêtes lentes, réplication.
- DB-7.4 Données de production jamais copiées en dev/test sans anonymisation.

## Vérification

Revue de schéma avec [database-review.md](../checklists/database-review.md), `EXPLAIN ANALYZE` des requêtes principales, test de migration et de restauration.
