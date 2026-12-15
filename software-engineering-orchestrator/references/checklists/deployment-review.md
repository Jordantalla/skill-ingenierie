# Checklist — Revue de déploiement

> Usage : avant chaque mise en production ([workflow](../workflows/production-readiness.md), [plan de déploiement](../../assets/templates/deployment-plan.md)). Statuts : C · NC · PC · NV · NA. Lignes ⚠ bloquantes si NC. **Le déploiement lui-même exige une validation humaine explicite.**

## Avant

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| DP-01 ⚠ | Artefact identifié, versionné, issu de la CI verte | | |
| DP-02 | Même artefact que celui validé en test (pas de rebuild) | | |
| DP-03 ⚠ | Sauvegarde récente vérifiée avant déploiement | | |
| DP-04 ⚠ | Procédure de rollback définie et testée | | |
| DP-05 | Critères de rollback définis à l'avance (taux d'erreur, latence, fonction KO) | | |
| DP-06 | Migrations testées ; compatibles N-1 | | |
| DP-07 | Configuration et secrets de production en place (gestionnaire de secrets) | | |
| DP-08 | Revue de sécurité et de tests sans bloquant ouvert | | |
| DP-09 | Fenêtre, responsables, contacts, communication définis | | |
| DP-10 | Coûts d'infrastructure estimés et validés | | |

## Environnement

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| DP-20 | Environnements séparés (comptes, données, secrets) | | |
| DP-21 | Infrastructure décrite en code ; plan revu | | |
| DP-22 | Accès production limités et journalisés | | |
| DP-23 | Configuration durcie (debug off, ports minimaux, non root) | | |
| DP-24 | TLS et certificats valides, renouvellement automatisé | | |

## Pendant et après

| ID | Contrôle | Statut | Preuve |
|---|---|---|---|
| DP-30 | Déploiement automatisé et journalisé | | |
| DP-31 | Health checks verts | | |
| DP-32 | Smoke tests des parcours critiques passants | | |
| DP-33 | Métriques et logs observés pendant la période définie | | |
| DP-34 | Alertes actives et reliées à des runbooks | | |
| DP-35 | CHANGELOG / notes de version publiés | | |
| DP-36 | Retour d'expérience si incident | | |
