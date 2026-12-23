# 14 — Maintenance et évolution

## Objectif

Faire évoluer sans casser. Procédures : [bug-fixing](workflows/bug-fixing.md), [refactoring](workflows/refactoring.md).

## Analyse d'impact

Avant toute évolution significative : éléments modifiés → **tous les usages** (appelants, scripts, rapports) → consommateurs externes (API, exports) → données existantes, y compris invalides pour une nouvelle contrainte → tests à ajouter → classement correctif, mineur ou majeur.

## Règles

- **SemVer** sur une API publique définie (endpoints, formats, CLI, schéma d'export). Incompatible = version majeure et communication.
- **Dépréciation** : annoncer, fournir l'alternative et le guide, maintenir une période fixée, mesurer l'usage restant, puis supprimer.
- **Montée de version** : fin de support vérifiée à la source ; suite verte **avant** ; avertissements de dépréciation d'abord ; étape par étape, une version majeure à la fois si recommandé ; test, puis rollback prévu. Plateforme en fin de support = risque de sécurité à signaler.
- **Dépendances** : détection automatisée, sécurité en priorité, inutilisées supprimées ; pas de mise à jour en masse sans tests.
- **Dette** : registre avec localisation, impact, coût ; priorité aux fichiers complexes **et** souvent modifiés ; part régulière de capacité (10 à 20 %) plutôt qu'un grand nettoyage.
- **Migration de données** : essai à blanc sur copie, comptages et échantillons, plan de bascule et de retour. Accord explicite en production ou si destructive.

## Livrables

Analyse d'impact, CHANGELOG et guide de migration, registre de dette, plan de maintenance (tri des anomalies, délais **convenus et non supposés**, calendrier de mises à jour, sauvegardes).

Liés : [04](04-database-engineering.md), [05](05-clean-code-and-development.md).
