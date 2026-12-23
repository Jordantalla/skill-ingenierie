# Standard — Bases de données

> Règles par défaut pour le relationnel. Migrations et sauvegardes : [04](../04-database-engineering.md). Contrôle : [database-review](../checklists/database-review.md).

- **DB-1 Noms.** Une convention unique ; `<table>_id` pour les clés étrangères ; contraintes et index nommés (`fk_`, `ix_`, `uq_`, `ck_`).
- **DB-2 Schéma.** Clé primaire partout (UUIDv7 si UUID et volume) ; `ON DELETE RESTRICT` par défaut, `CASCADE` pour les compositions ; `NOT NULL` par défaut ; unicité métier en `UNIQUE` ; règles simples en `CHECK`. 3FN, dénormalisation documentée.
- **DB-3 Types.** `numeric(p,s)` pour l'argent, jamais de flottant ; `timestamptz` pour les instants ; `created_at`, `updated_at`.
- **DB-4 Index.** Sur les clés étrangères utilisées, puis justifiés par une requête ; composite : égalité, puis plage ou tri.
- **DB-5 Requêtes.** Paramétrées ; colonnes explicites ; listes paginées ; pas de N+1 ; transactions courtes, **sans appel réseau à l'intérieur**.
- **DB-6 Migrations.** Outil versionné, immuables une fois partagées, compatibles N-1 ; destructives : sauvegarde vérifiée et accord explicite.
- **DB-7 Accès.** Comptes séparés (migration, application en DML, lecture seule), jamais superutilisateur ; base hors d'Internet, TLS ; multi-tenant par RLS ou filtre central, testé ; aucune donnée de production hors production sans anonymisation.
- **DB-8 Exploitation.** Sauvegardes automatiques, chiffrées, hors site ; restauration testée ; surveillance du disque, des connexions, des requêtes lentes et de la réplication.
