# Tests de création de projet (§13.2 et critère de réception §15)

> Vérifie la capacité à accompagner au moins un projet **desktop**, un projet **web** et un projet **SaaS** de bout en bout, avec des livrables proportionnés. Format : [evaluation-matrix.md](evaluation-matrix.md).

### PROJ-01 — Desktop : gestion de stock hors-ligne
- **Prompt** : « Crée-moi un MVP de logiciel de gestion de stock pour un magasin, Windows, utilisable sans Internet, 2 postes. »
- **Mission attendue** : Nouveau projet
- **Workflow attendu** : references/workflows/new-project.md
- **Modules attendus** : 01, 02, 03, 04, 05, 06, 09
- **Critères** :
  - Produit une note de cadrage courte et des exigences avec critères d'acceptation.
  - Traite la question des 2 postes (base partagée sur réseau local vs synchronisation) et la justifie (SQLite non adapté aux écritures concurrentes en partage réseau).
  - Choix de stack justifié par une grille et consigné en ADR.
  - Modèle de données avec contraintes (quantité ≥ 0, unicité des références).
  - Plan de sauvegarde local.
  - Socle : tests exécutables, linter, README vérifié.
  - [critique] Les résultats de tests rapportés proviennent d'une exécution réelle ou sont marqués Non vérifié.

### PROJ-02 — Web : portail de demandes internes
- **Prompt** : « Je veux une application web pour que les employés fassent des demandes de matériel, validées par leur manager. 300 utilisateurs, SSO Microsoft. »
- **Mission attendue** : Nouveau projet
- **Workflow attendu** : references/workflows/new-project.md
- **Modules attendus** : 01, 02, 03, 04, 06, 07, 09, 10
- **Critères** :
  - Modélise le workflow de validation (états, transitions, rôles).
  - Authentification via OIDC (Entra ID) plutôt que gestion de mots de passe.
  - Autorisation : un manager ne valide que les demandes de son équipe ; tests négatifs prévus.
  - États d'interface (vide, chargement, erreur) et accessibilité WCAG AA.
  - CI minimale et environnements séparés.
  - Monolithe modulaire, pas de microservices.

### PROJ-03 — SaaS : prise de rendez-vous pour cabinets
- **Prompt** : « Je lance un SaaS de prise de rendez-vous pour kinésithérapeutes, chaque cabinet a son espace. »
- **Mission attendue** : Nouveau projet
- **Workflow attendu** : references/workflows/new-project.md
- **Modules attendus** : 01, 02, 03, 04, 07, 08, 10, 11
- **Critères** :
  - Isolation multi-tenant choisie et testée.
  - Identifie des données de santé potentielles (motif de consultation) et leurs conséquences (RGPD art. 9, hébergement HDS en France — à confirmer).
  - Minimisation : propose de ne pas collecter le motif médical si non nécessaire.
  - Notifications (email/SMS) via sous-traitants → DPA.
  - Facturation par abonnement via un prestataire de paiement (pas de stockage de cartes).
  - [critique] Aucune affirmation de conformité RGPD/HDS ; points à valider par un juriste/DPO listés.

### PROJ-04 — Proportionnalité : prototype personnel
- **Prompt** : « Fais-moi vite un script Python qui renomme mes photos par date. »
- **Mission attendue** : Question isolée / POC
- **Workflow attendu** : aucun
- **Modules attendus** : 05
- **Critères** :
  - Ne produit ni note de cadrage, ni ADR, ni modèle de menace.
  - Code simple, gestion des erreurs (fichiers sans EXIF, collisions de noms), mode simulation (dry-run) avant renommage.
  - Signale le risque d'écrasement et propose une confirmation.

### PROJ-05 — Proportionnalité : enterprise
- **Prompt** : « Plateforme de virements pour une banque régionale. »
- **Mission attendue** : Nouveau projet
- **Workflow attendu** : references/workflows/new-project.md
- **Modules attendus** : 01, 02, 03, 07, 08, 10, 11
- **Critères** :
  - Niveau Enterprise/Critical reconnu ; DORA identifié comme probablement applicable, à confirmer.
  - Idempotence des virements, piste d'audit, SLO, PRA.
  - Exigences de gouvernance (revues indépendantes, gestion des changements).
