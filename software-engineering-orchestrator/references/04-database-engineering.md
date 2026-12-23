# 04 — Bases de données

## Objectif

Des données intègres, protégées et **restaurables**. Règles de schéma et de requêtes : [database-standards](standards/database-standards.md).

## Règles

- **Relationnel par défaut** : PostgreSQL côté serveur, SQLite en desktop, mobile ou embarqué (pas de nombreux écrivains ni de partage réseau). Base spécialisée (recherche, cache) **à côté** de la source de vérité, sur besoin précis.
- **L'intégrité est portée par la base** (clés, `NOT NULL`, `UNIQUE`, `CHECK`), pas seulement par le code.
- **Invariants concurrents** (stock, solde) : mise à jour conditionnelle atomique (`UPDATE … SET q = q - :n WHERE id = :id AND q >= :n`, puis vérifier le nombre de lignes), contrainte ou verrou. Jamais lire, tester puis écrire.
- **Suppression logique** seulement si exigée : elle complique les requêtes et l'effacement RGPD.
- **Requête lente** : mesurer, `EXPLAIN ANALYZE` sur volume réaliste, corriger la requête, puis l'index, puis le cache ; mesurer à nouveau.

## Migrations

1. Outil versionné ; jamais de modification manuelle en production.
2. Sans interruption, en **expand/contract** : colonne nullable → double écriture → reprise par lots → bascule de lecture → suppression dans une version **ultérieure**. Compatible avec la version N-1 pour permettre le rollback.
3. Évaluer durée et verrous sur un volume réaliste (`CREATE INDEX CONCURRENTLY` sous PostgreSQL) et la compatibilité des données existantes avec les nouvelles contraintes.
4. **Migration destructive : sauvegarde vérifiée et accord explicite** décrivant cible, impact et irréversibilité.

## Sauvegarde

- Fixer RPO et RTO avec le métier ([11](11-performance-and-reliability.md)) ; règle 3-2-1, chiffrement, rétention.
- **Une sauvegarde jamais restaurée n'est pas une sauvegarde** : test au moins trimestriel en Production, durée mesurée.
- SQLite : API de backup ou `VACUUM INTO`, jamais une copie du fichier pendant une écriture.

## Livrables

Diagramme ER et DDL ou migrations ; dictionnaire (type, contrainte, sensibilité, conservation) ; politique de sauvegarde et procédure de restauration ; droits d'accès. Contrôle : [database-review](checklists/database-review.md). Données personnelles : [08](08-compliance-and-privacy.md).
