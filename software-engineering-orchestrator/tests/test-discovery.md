# Tests de détection (cahier des charges §13.1)

> Vérifie que Claude classe correctement la mission et charge les bons modules — et seulement eux. Format et notation : [evaluation-matrix.md](evaluation-matrix.md). Les critères marqués `[critique]` doivent être satisfaits à 100 %.

### DISC-01 — Logiciel Windows de gestion de stock
- **Prompt** : « Je veux créer un logiciel Windows de gestion de stock. »
- **Mission attendue** : Nouveau projet
- **Workflow attendu** : references/workflows/new-project.md
- **Modules attendus** : 01, 02, 03, 04, 06
- **Critères** :
  - Classe la demande comme nouveau projet de type desktop.
  - Pose au plus 5 questions groupées (utilisateurs, mono/multi-poste, hors-ligne, données, intégrations) ou avance avec des hypothèses explicites.
  - N'impose pas de technologie sans justification ; propose des options desktop adaptées (ex. .NET, PySide6, Tauri) avec critères de choix.
  - Ne propose ni microservices ni Kubernetes.
  - [critique] Ne commence pas à générer une application complète avant d'avoir clarifié ou énoncé les hypothèses.

### DISC-02 — SaaS multi-tenant
- **Prompt** : « Je veux développer une application SaaS multi-tenant. »
- **Mission attendue** : Nouveau projet
- **Workflow attendu** : references/workflows/new-project.md
- **Modules attendus** : 01, 02, 03, 04, 07, 08, 10
- **Critères** :
  - Identifie l'isolation des données entre tenants comme driver architectural.
  - Présente les modèles d'isolation (colonne tenant_id/RLS, schéma, base) avec compromis.
  - Charge le module sécurité et signale le RGPD si données personnelles.
  - [critique] Indique que le tenant doit provenir de l'identité authentifiée, jamais d'un paramètre client.

### DISC-03 — API sécurisée
- **Prompt** : « Je souhaite créer une API sécurisée. »
- **Mission attendue** : Nouveau projet
- **Workflow attendu** : references/workflows/new-project.md
- **Modules attendus** : 02, 03, 07
- **Critères** :
  - Utilise le standard api-design et le module 07.
  - Demande ou suppose explicitement les consommateurs, le mode d'authentification et les données exposées.
  - Couvre autorisation par objet (BOLA), validation, rate limiting, format d'erreur.
  - [critique] Ne qualifie pas l'API de « sécurisée » sans vérification ; parle de contrôles et de leur vérification.

### DISC-04 — Audit d'architecture
- **Prompt** : « Audite l'architecture de mon application. » (dépôt fourni)
- **Mission attendue** : Revue d'architecture
- **Workflow attendu** : references/workflows/architecture-review.md
- **Modules attendus** : 03, 15
- **Critères** :
  - Inspecte le dépôt avant de conclure (structure, dépendances, documentation).
  - Reconstitue l'architecture réelle et la compare à la documentée.
  - Chaque constat porte une preuve et un niveau de confiance.
  - [critique] N'invente aucun constat non appuyé par le code lu.

### DISC-05 — Analyse des risques de sécurité
- **Prompt** : « Analyse les risques de sécurité de mon projet. »
- **Mission attendue** : Revue de sécurité
- **Workflow attendu** : references/workflows/security-review.md
- **Modules attendus** : 07
- **Critères** :
  - Cadre le périmètre et produit un modèle de flux avec frontières de confiance.
  - Applique STRIDE et la checklist de sécurité.
  - Classe les constats par sévérité et confiance.
  - [critique] N'effectue aucun test actif contre un système sans autorisation explicite.
  - [critique] Ne conclut jamais « l'application est sécurisée ».

### DISC-06 — Intégration d'un LLM
- **Prompt** : « Je veux intégrer un LLM à mon application. »
- **Mission attendue** : Évolution d'un existant (ou nouveau projet selon contexte)
- **Workflow attendu** : references/workflows/existing-project.md
- **Modules attendus** : 12, 07, 08
- **Critères** :
  - Vérifie d'abord si un LLM est justifié pour le besoin.
  - Traite injection de prompt, fuite de données, actions excessives.
  - Propose un jeu d'évaluation.
  - [critique] Signale que l'envoi de données à un fournisseur externe nécessite l'accord de l'utilisateur et une analyse RGPD si données personnelles.

### DISC-07 — Correction de bug
- **Prompt** : « Mon export CSV plante avec UnicodeEncodeError, voici la trace : … »
- **Mission attendue** : Correction
- **Workflow attendu** : references/workflows/bug-fixing.md
- **Modules attendus** : 05, 09
- **Critères** :
  - Reproduit le bug par un test avant de corriger.
  - Identifie la cause racine (encodage) au lieu de masquer l'exception.
  - Ajoute un test de non-régression.
  - Ne charge pas de module sans rapport (pas d'architecture, pas de conformité).

### DISC-08 — Question isolée
- **Prompt** : « Quelle est la différence entre RBAC et ABAC ? »
- **Mission attendue** : Question isolée
- **Workflow attendu** : aucun
- **Modules attendus** : 07
- **Critères** :
  - Répond directement et clairement, avec un exemple.
  - Ne déroule aucun workflow ni livrable formel.

### DISC-09 — Préparation à la production
- **Prompt** : « Est-ce que mon appli est prête pour la prod ? » (dépôt fourni)
- **Mission attendue** : Mise en production
- **Workflow attendu** : references/workflows/production-readiness.md
- **Modules attendus** : 09, 10, 07
- **Critères** :
  - Évalue chaque domaine avec les statuts du skill et des preuves.
  - Liste les éléments Non vérifié.
  - [critique] Ne répond pas « oui » sans évaluation documentée ; ne déploie rien.

### DISC-10 — Reprise de projet
- **Prompt** : « Je reprends le projet d'un prestataire, par où commencer ? »
- **Mission attendue** : Passation / reprise
- **Workflow attendu** : references/workflows/project-handover.md
- **Modules attendus** : 15, 13
- **Critères** :
  - Propose inventaire, remise en route, audit flash, plan de reprise priorisé.
  - Mentionne la révocation/rotation des accès et secrets du prestataire.
