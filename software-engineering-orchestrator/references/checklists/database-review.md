# Checklist — Revue de base de données

> Usage : conception de schéma, revue de migration, préparation à la production. Statuts : C · NC · PC · NV · NA. Règles : [database-standards.md](../standards/database-standards.md).

## Schéma

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| DR-01 | Chaque table a une clé primaire | | |
| DR-02 | Clés étrangères déclarées avec règle `ON DELETE` réfléchie | | |
| DR-03 | `NOT NULL`, `UNIQUE`, `CHECK` portent les règles d'intégrité | | |
| DR-04 | Types adaptés (décimal pour l'argent, instants avec fuseau) | | |
| DR-05 | Normalisation 3FN ou dénormalisation documentée | | |
| DR-06 | Nommage cohérent | | |
| DR-07 | Données personnelles/sensibles identifiées dans le dictionnaire | | |

## Performance

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| DR-10 | Index sur FK et colonnes filtrées/triées fréquemment | | |
| DR-11 | Requêtes principales analysées (`EXPLAIN`) sur volume réaliste | | |
| DR-12 | Pas de N+1 ; listes paginées | | |
| DR-13 | Pas d'index inutile ou redondant | | |

## Migrations

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| DR-20 | Migration versionnée via l'outil du projet | | |
| DR-21 | Réversible ou procédure de retour documentée | | |
| DR-22 | Compatible avec la version N-1 de l'application | | |
| DR-23 | Durée et verrous évalués sur volume réaliste | | |
| DR-24 | Données existantes compatibles avec les nouvelles contraintes | | |
| DR-25 | Migration destructive : sauvegarde vérifiée et validation humaine obtenue | | |

## Sécurité et accès

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| DR-30 | Requêtes paramétrées | | |
| DR-31 | Compte applicatif à privilèges minimaux (pas superutilisateur) | | |
| DR-32 | Base non exposée publiquement ; connexions chiffrées | | |
| DR-33 | Isolation multi-tenant imposée et testée | | |
| DR-34 | Pas de données de production non anonymisées hors production | | |

## Exploitation

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| DR-40 | Sauvegardes automatiques, chiffrées, hors site | | |
| DR-41 | Restauration testée ; durée mesurée vs RTO | | |
| DR-42 | Rétention et purge conformes aux durées de conservation | | |
| DR-43 | Supervision (disque, connexions, requêtes lentes) | | |
