# 10 — DevOps et cloud

## Objectif

Builds reproductibles, déploiements réversibles, exploitation observable.

> Déploiement ou modification de production, permissions IAM, coûts : **accord explicite préalable** (SKILL.md §7).

## Socle technique

Dépôt et `.gitignore` · lockfile · formatter, linter, typage · tests en **une commande** · configuration par variables d'environnement et `.env.example` factice · README vérifié · CI : installation → lint → typage → tests → build → audit des dépendances et des secrets. Le build doit réussir depuis un clone propre.

## Règles

- **Hébergement proportionné** : desktop → installeur signé ; petite application web → PaaS ou VM avec Docker Compose ; plusieurs services → conteneurs managés ; Kubernetes seulement avec une équipe capable de l'exploiter.
- **Choix du cloud** : compétences et contrats existants, localisation des données, conformité (HDS, SecNumCloud), coût total ; tarifs vérifiés à la source, budget et alertes posés.
- **Branches** : GitHub Flow par défaut.
- **CI** : jeton en lecture seule par défaut, actions tierces épinglées par SHA, OIDC plutôt que clés longues, le même artefact promu de test en production.
- **Images** : base minimale épinglée, multi-étapes, non root, aucun secret dans `ARG`/`ENV`, scan. Jamais `latest` en production.
- **Infrastructure en code** : état distant verrouillé et chiffré, `plan` relu avant `apply` ; pas de modification manuelle.
- **Environnements** séparés : comptes, données et secrets distincts.
- **Rollback testé** ; migrations compatibles N-1 ([04](04-database-engineering.md)). Rolling par défaut ; canary ou blue/green si le risque le justifie.
- **Observabilité** : logs structurés avec identifiant de corrélation et sans donnée sensible ; débit, erreurs, durée ; traces dès plusieurs services ; health checks. Alerter sur le symptôme utilisateur, chaque alerte ayant un runbook.

## Livrables

Pipeline et IaC versionnés, environnements décrits, [plan de déploiement](../assets/templates/deployment-plan.md) avec critères de rollback, alertes et runbooks, estimation de coût. Contrôle : [deployment-review](checklists/deployment-review.md), [production-readiness](workflows/production-readiness.md).
