# 13 — Technical Documentation & Knowledge Management

## Objectif

Produire une documentation **exploitable** par ses publics (développeurs, administrateurs, auditeurs, utilisateurs), à jour, cohérente avec le code, vérifiable et **sans contenu inventé**.

## Périmètre

- **Inclus** : choix des documents selon le projet, structure, rédaction, documentation d'API et de base de données, exploitation (runbooks, sauvegarde/restauration), ADR, CHANGELOG, maintien à jour.
- **Exclus** : contenu technique de fond (fourni par les autres modules).
- **Profil** : tous. Standard : [documentation-standards.md](standards/documentation-standards.md).

## Compétences

- Identifier le public et sa question (« comment installer ? », « pourquoi ce choix ? », « que faire si la base est pleine ? »).
- Choisir le type de document adapté (cadre Diátaxis : tutoriel, guide pratique, référence, explication).
- Écrire de façon concise, structurée, avec des exemples exécutables.
- Générer la référence depuis le code quand c'est possible (OpenAPI, docstrings).
- Vérifier chaque commande et chaque affirmation.

## Méthodes

### Diátaxis

| Type | Public | Question | Exemple |
|---|---|---|---|
| Tutoriel | Débutant | « Apprends-moi » | Premier lancement guidé |
| Guide pratique | Praticien | « Comment faire X ? » | Ajouter un utilisateur, restaurer une sauvegarde |
| Référence | Praticien | « Quelle est la valeur exacte ? » | API, configuration, schéma |
| Explication | Curieux / décideur | « Pourquoi ? » | Architecture, ADR |

### Documents selon le projet

| Document | Public | POC | MVP | Production | Enterprise |
|---|---|---|---|---|---|
| README (but, installation, lancement, tests) | dev | ✔ | ✔ | ✔ | ✔ |
| Cahier des charges / spécifications fonctionnelles | MOA, équipe | — | allégé | ✔ | ✔ |
| Spécifications techniques / architecture | dev, architecte | — | court | ✔ | ✔ |
| ADR | équipe | — | décisions clés | ✔ | ✔ |
| Documentation API (OpenAPI) | intégrateurs | — | si API | ✔ | ✔ |
| Documentation BD (dictionnaire, ER) | dev, DBA | — | ER | ✔ | ✔ |
| Installation / configuration | admin | — | ✔ | ✔ | ✔ |
| Guide utilisateur | utilisateurs | — | si nécessaire | ✔ | ✔ |
| Guide administrateur | admin | — | — | ✔ | ✔ |
| Runbooks (incidents, alertes) | exploitation | — | — | ✔ | ✔ |
| Procédures de maintenance, sauvegarde, restauration | exploitation | — | sauvegarde | ✔ | ✔ |
| CHANGELOG | tous | — | ✔ | ✔ | ✔ |
| Dossier d'exploitation | exploitation | — | — | — | ✔ |
| SECURITY.md (signalement de vulnérabilités) | externes | — | — | ✔ (open source/public) | ✔ |

### Docs-as-code

Documentation en Markdown dans le dépôt, revue dans les PR, publiée par MkDocs/Sphinx/Docusaurus si nécessaire, diagrammes en Mermaid/PlantUML. Avantage : versionnée avec le code, donc plus facilement à jour.

## Procédures

### P1 — Rédiger un README

Sections : titre et description en une phrase · fonctionnalités principales · prérequis (versions) · installation · configuration (variables d'environnement, avec `.env.example`) · lancement · tests · structure du projet · déploiement (lien) · contribution · licence. **Exécuter** chaque commande documentée sur un clone propre si possible ; sinon, l'indiquer comme non vérifiée.

### P2 — Documenter une API

1. Contrat OpenAPI 3.x (généré par le framework — FastAPI, springdoc, Swashbuckle/NSwag — ou écrit en premier pour une approche contract-first).
2. Pour chaque endpoint : rôle, authentification requise, permissions, paramètres et schémas avec contraintes, exemples de requête/réponse, codes d'erreur et format d'erreur, idempotence, pagination, limites de débit.
3. Guide de démarrage : obtenir un jeton, premier appel.
4. Politique de versionnement et de dépréciation.
5. Vérifier que la spécification correspond au comportement réel (tests de contrat, Schemathesis).

### P3 — Rédiger un runbook

Pour chaque alerte ou opération : symptôme, impact, diagnostic (commandes, tableaux de bord), actions de correction, escalade, retour arrière, vérification de résolution. Rédigé pour être suivi à 3 h du matin par quelqu'un qui ne connaît pas le code.

### P4 — Maintenir à jour

- Toute PR qui change un comportement visible, une configuration ou une procédure met à jour la documentation concernée (critère de la Definition of Done).
- Marquer la date de dernière vérification sur les procédures d'exploitation.
- Supprimer la documentation obsolète plutôt que la laisser contredire le code.

### P5 — Documenter une base de données

1. Diagramme entité-relation (Mermaid `erDiagram`) généré ou maintenu avec les migrations.
2. Dictionnaire de données, une ligne par colonne :

| Table | Colonne | Type | Contraintes | Description | Sensibilité | Conservation |
|---|---|---|---|---|---|---|
| client | email | text | NOT NULL, UNIQUE | Email de connexion | Donnée personnelle | 3 ans après dernière activité |

3. Règles métier portées par la base (CHECK, triggers) et leur raison.
4. Procédures de sauvegarde et de restauration, avec la date du dernier test.

### P6 — CHANGELOG

Format « Keep a Changelog » : sections Added / Changed / Deprecated / Removed / Fixed / Security par version, avec date ; version sémantique.

## Outils

Markdown, MkDocs (Material), Sphinx, Docusaurus, OpenAPI / Swagger UI / Redoc, AsyncAPI (événements), Mermaid, PlantUML, Structurizr, dbdocs / SchemaSpy, Vale (linter de prose), markdownlint, lychee (liens).

## Livrables

Selon le tableau de la section Méthodes, proportionné à la maturité. Templates : [project-charter](../assets/templates/project-charter.md), [requirements-specification](../assets/templates/requirements-specification.md), [technical-specification](../assets/templates/technical-specification.md), [adr-template](../assets/templates/adr-template.md), [deployment-plan](../assets/templates/deployment-plan.md).

## Critères de qualité

- **À jour** : cohérente avec la version du code livrée.
- **Structurée** : titres, sommaire pour les documents longs, un sujet par document.
- **Vérifiable** : commandes testées, valeurs issues du code ou de la configuration.
- **Adaptée** à son public.
- **Sans contenu inventé** : aucune fonctionnalité, option ou procédure non existante.
- **Sans secret** : exemples avec valeurs factices évidentes.

## Erreurs à éviter

- Documenter des fonctionnalités prévues comme si elles existaient.
- README générique sans commande d'installation réelle.
- Copier la documentation d'une bibliothèque au lieu de documenter son usage dans le projet.
- Documentation séparée du code (wiki) jamais mise à jour.
- Générer douze documents pour un prototype.
- Inclure de vrais identifiants, adresses IP internes ou données personnelles dans les exemples.

## Références utiles

- Diátaxis (diataxis.fr) ; Keep a Changelog ; Semantic Versioning (semver.org).
- OpenAPI Specification (spec.openapis.org) ; AsyncAPI.
- Google developer documentation style guide ; Microsoft Writing Style Guide.
- Standard : [documentation-standards.md](standards/documentation-standards.md). Liés : [14](14-maintenance-and-evolution.md), [workflows/project-handover.md](workflows/project-handover.md).
