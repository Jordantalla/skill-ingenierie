# 04 — Database Engineering

## Objectif

Concevoir des systèmes de données **fiables, cohérents, sécurisés et performants**, de la modélisation conceptuelle à l'exploitation (migrations, sauvegardes, restauration).

## Périmètre

- **Inclus** : choix du SGBD, MCD/MLD/MPD, normalisation, contraintes d'intégrité, index, transactions et isolation, optimisation, migrations, sauvegardes/restauration, réplication, partitionnement, droits d'accès, sécurité des données.
- **Exclus** : choix d'architecture applicative global (03), conformité juridique (08).
- **Profil** : Mode 5 — Database Architect. Standards : [database-standards.md](standards/database-standards.md).

## Compétences

- Modéliser : MCD (Merise) / diagramme de classes UML → modèle relationnel → schéma physique.
- Normaliser jusqu'à la 3FN, dénormaliser **consciemment** et de manière documentée.
- Garantir l'intégrité par la base (PK, FK, UNIQUE, NOT NULL, CHECK) et pas seulement par le code.
- Choisir et justifier les index à partir des requêtes réelles.
- Maîtriser transactions, ACID, niveaux d'isolation et anomalies associées.
- Lire un plan d'exécution (`EXPLAIN`/`EXPLAIN ANALYZE`).
- Écrire des migrations sûres et réversibles ; tester une restauration.

## Méthodes

### Choix du SGBD

| SGBD | Usage adapté | À éviter quand |
|---|---|---|
| **PostgreSQL** (défaut serveur recommandé) | Applications métier, SaaS, JSONB, RLS multi-tenant, géospatial (PostGIS) | Rarement inadapté pour du transactionnel |
| **SQLite** | Desktop, mobile, embarqué, hors-ligne, prototypes, faible concurrence d'écriture | Nombreux écrivains concurrents, accès réseau multi-postes |
| **MySQL / MariaDB** | Web classique, écosystème LAMP, hébergement mutualisé | Besoins avancés (RLS, types riches) |
| **SQL Server** | SI Microsoft, .NET, licences existantes | Contrainte de coût de licence |
| **Oracle** | SI d'entreprise existant, exigences spécifiques | Nouveaux projets sans contrainte (coût) |
| **MongoDB** | Documents hétérogènes, schéma évolutif, agrégats autonomes | Données fortement relationnelles, transactions multi-entités fréquentes |
| **Redis** | Cache, sessions, files légères, rate limiting, compteurs | Source de vérité durable (sans configuration de persistance adaptée) |
| **Elasticsearch / OpenSearch** | Recherche plein texte, logs, analytics | Source de vérité transactionnelle |
| **Cassandra** | Écritures massives distribuées, séries temporelles à grande échelle | Requêtes ad hoc, petites volumétries |
| **DynamoDB** | Serverless AWS, accès par clé à grande échelle | Requêtes relationnelles complexes, portabilité |

Règle : un SGBD relationnel est le choix par défaut tant qu'un besoin précis ne justifie pas autre chose. Ajouter une base spécialisée (recherche, cache) **à côté**, pas à la place.

### Normalisation

- **1FN** : valeurs atomiques, pas de groupes répétés (pas de « tel1, tel2, tel3 »).
- **2FN** : chaque attribut non-clé dépend de toute la clé.
- **3FN** : aucun attribut non-clé ne dépend d'un autre attribut non-clé.
- Dénormaliser seulement pour une performance **mesurée**, en documentant la source de vérité et le mécanisme de synchronisation.

### Transactions et isolation

| Niveau | Anomalies évitées | Usage |
|---|---|---|
| Read Committed (défaut PostgreSQL) | lectures sales | majorité des cas |
| Repeatable Read | + lectures non répétables | rapports cohérents |
| Serializable | + fantômes, anomalies d'écriture | règles d'invariant complexes ; prévoir les retries sur échec de sérialisation |

Pour les invariants de stock/solde : `SELECT … FOR UPDATE`, contrainte `CHECK (quantite >= 0)`, ou mise à jour conditionnelle atomique (`UPDATE … SET q = q - :n WHERE id = :id AND q >= :n` puis vérifier le nombre de lignes affectées).

### Indexation

- Indexer : clés étrangères, colonnes de filtre et de tri fréquentes, colonnes d'unicité métier.
- Index composite : ordre = colonnes d'égalité d'abord, puis plage/tri.
- Chaque index coûte en écriture et en stockage : justifier par une requête.
- Vérifier avec `EXPLAIN ANALYZE` sur un volume réaliste.

## Procédures

### P1 — Modéliser une base

1. Lister les entités métier et leurs attributs à partir des exigences ([02](02-requirements-engineering.md)).
2. Identifier les associations et cardinalités (MCD).
3. Traduire en relationnel : une table par entité, tables d'association pour N-N, FK pour 1-N.
4. Choisir les types précis (`numeric(12,2)` pour les montants — jamais de flottant ; `timestamptz` pour les instants ; `text` + `CHECK` pour les énumérations simples).
5. Ajouter contraintes : PK, FK (avec `ON DELETE` réfléchi : `RESTRICT` par défaut, `CASCADE` seulement pour les compositions), `NOT NULL`, `UNIQUE`, `CHECK`.
6. Colonnes techniques : `created_at`, `updated_at` ; `deleted_at` seulement si la suppression logique est une exigence (sinon elle complique toutes les requêtes et la conformité).
7. Identifier les données personnelles et sensibles (→ [08](08-compliance-and-privacy.md)) : minimisation, durée de conservation, chiffrement éventuel.
8. Définir les index à partir des requêtes prévues.
9. Documenter le schéma (diagramme ER Mermaid + dictionnaire de données).

Exemple Mermaid :

```mermaid
erDiagram
    ARTICLE ||--o{ MOUVEMENT : "concerne"
    ENTREPOT ||--o{ MOUVEMENT : "localise"
    ARTICLE { int id PK
              text reference UK
              text libelle
              numeric seuil_alerte }
    MOUVEMENT { int id PK
                int article_id FK
                int entrepot_id FK
                text type "ENTREE|SORTIE"
                numeric quantite "CHECK > 0"
                timestamptz cree_le }
```

### P2 — Migration sûre

1. Toujours via un outil de migration versionné (Alembic, Flyway, Liquibase, EF Core Migrations, Prisma Migrate, Django migrations).
2. Une migration = un changement logique, avec script de retour (`down`) quand c'est possible.
3. **Changements sans interruption** (expand / contract) : (a) ajouter la nouvelle colonne nullable, (b) déployer le code qui écrit les deux, (c) migrer les données par lots, (d) basculer la lecture, (e) supprimer l'ancienne colonne dans une version ultérieure.
4. Attention aux verrous : création d'index sur grosse table → `CREATE INDEX CONCURRENTLY` (PostgreSQL) ; ajout de colonne avec valeur par défaut volatile → vérifier le comportement de la version du SGBD.
5. Tester la migration sur une copie anonymisée de volume réaliste ; mesurer sa durée.
6. **Sauvegarde vérifiée avant toute migration destructive** ; validation humaine explicite requise (SKILL.md §7).

### P3 — Sauvegarde et restauration

- Définir **RPO** (perte de données maximale admissible) et **RTO** (durée maximale d'indisponibilité) ([11](11-performance-and-reliability.md)).
- Stratégie : sauvegardes complètes + journaux (PITR pour PostgreSQL : sauvegarde de base + archivage WAL) ; règle 3-2-1 (3 copies, 2 supports, 1 hors site) ; chiffrement des sauvegardes ; rétention définie.
- **Une sauvegarde non restaurée n'est pas une sauvegarde** : planifier un test de restauration (au moins trimestriel en Production) et mesurer le temps réel.
- Desktop/SQLite : copie via l'API de backup ou `VACUUM INTO` (pas une copie de fichier pendant une écriture), rotation, emplacement distinct.

### P4 — Optimiser une requête lente

1. Mesurer (journal des requêtes lentes, `pg_stat_statements`, APM).
2. `EXPLAIN ANALYZE` : chercher scans séquentiels sur grosses tables, estimations de lignes erronées, tris coûteux, boucles imbriquées massives.
3. Corriger dans l'ordre : requête (N+1, colonnes inutiles, `SELECT *`) → index → statistiques (`ANALYZE`) → structure → cache.
4. Re-mesurer et consigner le gain.

### P5 — Sécurité des données

- Requêtes **toujours paramétrées** ; jamais de concaténation de valeurs utilisateur dans le SQL (y compris pour `ORDER BY` : liste blanche de colonnes).
- Comptes distincts : migration (DDL), application (DML sur ses tables), lecture seule (reporting). Jamais l'application en superutilisateur.
- Row-Level Security pour le multi-tenant quand le SGBD le permet.
- Chiffrement : en transit (TLS), au repos (disque/service managé), applicatif pour les champs très sensibles (avec gestion des clés hors base).
- Environnements séparés ; pas de données de production réelles en développement sans anonymisation.
- Journaliser les accès administratifs et les opérations sensibles.

## Outils

Clients : psql, DBeaver, pgAdmin, Azure Data Studio, DB Browser for SQLite. Modélisation : Looping, Visual Paradigm, dbdiagram.io, Mermaid `erDiagram`. Migrations : Alembic, Flyway, Liquibase, EF Core, Prisma. Analyse : `EXPLAIN ANALYZE`, `pg_stat_statements`, pgBadger. Sauvegarde : pg_dump/pg_restore, pgBackRest, Barman, services managés.

## Livrables

- Modèle conceptuel (MCD / classes), logique (relationnel), physique (DDL).
- Scripts SQL / migrations versionnées.
- Dictionnaire de données (table, colonne, type, contrainte, sensibilité, durée de conservation).
- Stratégie de migration (pour les évolutions).
- Politique de sauvegarde et procédure de restauration testée.
- Matrice des droits d'accès à la base.

## Critères de qualité

- Intégrité garantie par des contraintes en base, pas uniquement par le code.
- Aucun montant en flottant, aucun instant sans fuseau.
- Chaque index justifié par une requête ; chaque FK indexée si utilisée en jointure.
- Migrations versionnées, testées, avec plan de retour.
- Restauration testée avec temps mesuré (Production).
- Données sensibles identifiées et protégées.

## Erreurs à éviter

- Concaténer des entrées utilisateur dans du SQL.
- Stocker des listes dans une colonne texte séparée par des virgules.
- Utiliser `float` pour de l'argent.
- Suppression logique partout « au cas où ».
- Modifier le schéma de production à la main.
- Ajouter des index à l'aveugle ou n'en mettre aucun.
- Croire qu'un ORM empêche toute injection (les requêtes brutes et l'interpolation restent dangereuses) ou toute requête N+1.
- MongoDB choisi pour « éviter de faire un schéma » : le schéma existe quand même, implicite et non contrôlé.

## Références utiles

- Documentation officielle PostgreSQL (chapitres Concurrency Control, Performance Tips, Backup and Restore, Row Security Policies).
- SQLite : « Appropriate Uses For SQLite », documentation de l'API de backup.
- OWASP SQL Injection Prevention Cheat Sheet ; OWASP Query Parameterization Cheat Sheet.
- Standards : [database-standards.md](standards/database-standards.md). Checklist : [database-review.md](checklists/database-review.md).
