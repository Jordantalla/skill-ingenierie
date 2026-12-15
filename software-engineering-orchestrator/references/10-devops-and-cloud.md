# 10 — DevOps, Cloud & Infrastructure Engineering

## Objectif

Industrialiser la construction, le test, le déploiement et l'exploitation : builds reproductibles, déploiements sûrs et réversibles, environnements séparés, secrets protégés, observabilité, coûts maîtrisés.

## Périmètre

- **Inclus** : environnements, Git et stratégie de branches, CI/CD, conteneurs, orchestration, Infrastructure as Code, configuration, secrets, versions et releases, rollback, monitoring, logs, traces, cloud (Azure, AWS, GCP).
- **Exclus** : objectifs de fiabilité et tests de charge (11), contrôles de sécurité applicatifs (07).
- **Profil** : Mode 7 — DevOps Engineer.
- **Autonomie** : tout déploiement en production, toute modification d'infrastructure de production, de permissions IAM ou engageant des coûts exige une validation humaine explicite (SKILL.md §7).

## Compétences

- Concevoir une CI rapide et fiable, et une CD avec rollback.
- Écrire des Dockerfiles sûrs et légers.
- Décrire l'infrastructure en code et la tester.
- Gérer configuration et secrets par environnement.
- Mettre en place logs, métriques, traces et alertes utiles.
- Comparer les services cloud (fonction, coût, limites, sécurité).

## Méthodes

### Stratégies de branches

| Stratégie | Quand |
|---|---|
| **Trunk-based** (branches courtes, fusion quotidienne, feature flags) | Équipe mature, CI solide, déploiement continu |
| **GitHub Flow** (main + branches de fonctionnalité + PR) | Défaut recommandé pour la plupart des projets |
| **GitFlow** (develop, release, hotfix) | Versions multiples maintenues en parallèle, livraisons planifiées (logiciel installé) |

### Déploiement

| Stratégie | Usage | Rollback |
|---|---|---|
| Recreate | Petits systèmes tolérant une coupure | Redéployer l'ancienne version |
| Rolling | Défaut pour services sans état | Progressif |
| Blue/Green | Bascule instantanée, rollback rapide | Rebasculer |
| Canary | Réduire le risque d'une version sur une fraction du trafic | Arrêter la progression |
| Feature flags | Découpler déploiement et activation | Désactiver le flag |

Les migrations de base doivent rester compatibles avec la version N-1 pour permettre le rollback (expand/contract, cf. [04](04-database-engineering.md)).

### Conteneurs et orchestration — proportionnalité

| Besoin | Solution proportionnée |
|---|---|
| Application desktop | Pas de conteneur ; installeur signé (MSI/MSIX, Inno Setup, AppImage/deb, pkg), mise à jour automatique |
| Petite application web | PaaS (Azure App Service, AWS App Runner/Elastic Beanstalk, Google Cloud Run, Render…) ou VM + Docker Compose |
| Plusieurs services, charge modérée | Conteneurs managés (Cloud Run, Azure Container Apps, AWS ECS/Fargate) |
| Nombreux services, équipe plateforme, besoins avancés | Kubernetes managé (AKS, EKS, GKE) |

Kubernetes n'est justifié que si l'équipe peut l'exploiter et que le besoin le requiert.

### Équivalences cloud (indicatives — vérifier offres, régions et tarifs à jour)

| Besoin | Azure | AWS | GCP |
|---|---|---|---|
| PaaS web | App Service | Elastic Beanstalk / App Runner | App Engine / Cloud Run |
| Conteneurs serverless | Container Apps | ECS Fargate | Cloud Run |
| Kubernetes | AKS | EKS | GKE |
| Fonctions | Azure Functions | Lambda | Cloud Run functions |
| PostgreSQL managé | Azure Database for PostgreSQL | RDS / Aurora PostgreSQL | Cloud SQL / AlloyDB |
| Stockage objet | Blob Storage | S3 | Cloud Storage |
| Secrets / clés | Key Vault | Secrets Manager / KMS | Secret Manager / Cloud KMS |
| File de messages | Service Bus / Storage Queues | SQS / SNS | Pub/Sub |
| Identité | Entra ID | IAM Identity Center / Cognito | Cloud Identity / Identity Platform |
| Monitoring | Azure Monitor / App Insights | CloudWatch / X-Ray | Cloud Monitoring / Logging / Trace |
| IaC natif | Bicep / ARM | CloudFormation / CDK | Infrastructure Manager |

Critères de choix : compétences et contrats existants, localisation des données (UE), conformité (HDS, SecNumCloud si exigé), coût total (calculateurs officiels), dépendance fournisseur.

### Observabilité

- **Logs** structurés (JSON), niveau adapté, identifiant de corrélation, sans données sensibles.
- **Métriques** : méthode RED pour les services (Rate, Errors, Duration) et USE pour les ressources (Utilization, Saturation, Errors).
- **Traces** distribuées (OpenTelemetry) dès qu'il y a plusieurs services.
- **Alertes** sur symptômes utilisateur (taux d'erreur, latence, disponibilité) et liées à un runbook ; éviter le bruit.
- **Health checks** : liveness (processus vivant) et readiness (dépendances prêtes).

## Procédures

### P1 — Socle technique (phase 6)

1. Dépôt Git, `.gitignore` adapté, README d'installation, licence.
2. Gestion des dépendances avec lockfile.
3. Outils qualité : formatter, linter, type checker, pre-commit (incluant secret scanning).
4. Tests exécutables en une commande.
5. Configuration par variables d'environnement (12-factor) ; `.env.example`.
6. CI minimale : installation → lint → typage → tests → build → SCA/SAST.
7. Environnements : dev / test (ou staging) / prod séparés (comptes, données, secrets distincts).
8. CHANGELOG et versionnement sémantique.

### P2 — Pipeline CI/CD type

```yaml
# Exemple GitHub Actions (structure indicative — vérifier les versions des actions)
name: ci
on: [push, pull_request]
permissions:
  contents: read          # moindre privilège par défaut
jobs:
  build-test:
    runs-on: ubuntu-latest
    timeout-minutes: 15
    steps:
      - uses: actions/checkout@<sha-épinglé>
      - uses: actions/setup-python@<sha-épinglé>
        with: { python-version: "3.12" }
      - run: pip install -r requirements.lock
      - run: ruff check . && mypy src
      - run: pytest -q --cov=src
      - run: pip-audit
```

Principes : jobs rapides d'abord (échec précoce), cache des dépendances, permissions minimales du token CI, actions tierces épinglées par SHA, secrets via le gestionnaire de la plateforme (jamais en clair), artefacts versionnés et immuables, même artefact promu de test en production (pas de rebuild).

### P3 — Dockerfile sûr

- Image de base officielle minimale (slim, distroless, alpine si compatible), version épinglée.
- Build multi-étapes ; ne copier que les artefacts nécessaires ; `.dockerignore` (exclure `.git`, `.env`, tests).
- Utilisateur non root (`USER`).
- Aucun secret dans l'image ni dans les `ARG`/`ENV` ; utiliser les secrets de build si nécessaire.
- `HEALTHCHECK` ou probes de l'orchestrateur.
- Scan de l'image (Trivy/Grype) en CI.

### P4 — Infrastructure as Code

- Toute ressource décrite en code (Terraform/OpenTofu, Bicep, CloudFormation/CDK, Pulumi) ; pas de modification manuelle en console (dérive).
- État distant, verrouillé, chiffré, accès restreint.
- Modules réutilisables, variables par environnement.
- `plan` revu avant `apply` ; `apply` en production uniquement après validation humaine.
- Tests : `validate`, lint (tflint), scan de sécurité (Checkov, Trivy), tests d'intégration éventuels (Terratest).

### P5 — Déploiement en production

Suivre [workflows/production-readiness.md](workflows/production-readiness.md) et le [plan de déploiement](../assets/templates/deployment-plan.md) : pré-vérifications, sauvegarde, déploiement, vérifications post-déploiement (smoke tests, métriques), critères de rollback définis à l'avance, communication.

### P6 — Coûts

Estimer avec les calculateurs officiels ; définir budgets et alertes ; étiqueter les ressources (projet, environnement, propriétaire) ; arrêter les environnements hors production la nuit si possible ; revoir mensuellement. Toute action engageant des coûts exige l'accord de l'utilisateur.

## Outils

Git, GitHub Actions, GitLab CI/CD, Jenkins, Azure DevOps ; Docker, Podman, Docker Compose ; Kubernetes, Helm, Kustomize, Argo CD/Flux (GitOps) ; Terraform/OpenTofu, Ansible, Bicep, Pulumi ; Prometheus, Grafana, OpenTelemetry, Loki, ELK/OpenSearch ; Trivy, Checkov ; Renovate, Dependabot.

## Livrables

- Pipeline CI/CD versionné.
- Dockerfile / manifestes / IaC.
- Description des environnements et de la configuration.
- Dossier de déploiement et procédure de rollback.
- Tableaux de bord et alertes, runbooks associés.
- Politique de sauvegarde et de gestion des secrets.

## Critères de qualité

- Build reproductible depuis un clone propre en une commande documentée.
- CI verte exigée avant fusion ; secrets absents du dépôt et des images.
- Déploiement automatisé, idempotent, avec rollback testé.
- Environnements séparés ; production accessible au strict minimum de personnes.
- Chaque alerte a un runbook ; chaque service a des health checks.
- Coûts estimés, budgétés et suivis.

## Erreurs à éviter

- Déployer depuis un poste de développeur ; modifier la production à la main.
- Utiliser `latest` comme version d'image en production.
- Conteneurs en root ; secrets dans les variables de build ou les logs CI.
- Kubernetes pour une application monoserveur.
- Absence de rollback ou de sauvegarde avant migration.
- Alertes sur chaque métrique (fatigue d'alerte) ou aucune alerte.
- Partager la base de production avec l'environnement de test.

## Références utiles

- The Twelve-Factor App ; Google SRE Book (chapitres monitoring et release engineering).
- Documentation officielle GitHub Actions (security hardening), Docker (best practices), Kubernetes, Terraform.
- Frameworks Well-Architected : Azure, AWS, Google Cloud.
- CIS Benchmarks (Docker, Kubernetes, cloud).
- Liés : [11](11-performance-and-reliability.md), [07](07-cybersecurity-engineering.md), [checklists/deployment-review.md](checklists/deployment-review.md).
