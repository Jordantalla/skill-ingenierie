# 01 — Software Project Management

## Objectif

Encadrer le projet depuis l'expression initiale du besoin jusqu'à la livraison : cadrer le périmètre, choisir une méthode adaptée, planifier, piloter les risques et maintenir la visibilité sur l'avancement réel.

## Périmètre

- **Inclus** : cadrage, faisabilité, parties prenantes, objectifs SMART, backlog, estimation, planification, risques projet, gestion du changement, suivi d'avancement, plan de livraison.
- **Exclus** (autres modules) : rédaction détaillée des exigences (02), risques de sécurité (07), planification technique de déploiement (10).
- **Profil** : Mode 1 — Project Manager.

## Compétences

| Compétence | Ce que cela signifie concrètement |
|---|---|
| Analyse du besoin | Reformuler le problème en une phrase, identifier qui en souffre et ce que coûte l'inaction |
| Étude de faisabilité | Technique, financière, organisationnelle, calendaire, réglementaire |
| Définition du périmètre | Liste « dans le périmètre / hors périmètre / plus tard » |
| Parties prenantes | Sponsor, utilisateurs, exploitants, DPO/RSSI, fournisseurs |
| Objectifs SMART | Spécifique, Mesurable, Atteignable, Réaliste, Temporellement défini |
| Estimation | Fourchettes (optimiste/probable/pessimiste), jamais une valeur unique |
| Gestion des risques | Registre vivant, probabilité × impact, propriétaire, action |
| Gestion du changement | Toute demande hors périmètre est évaluée (coût, délai, risque) avant acceptation |

## Méthodes

### Choisir la méthode

| Situation | Méthode recommandée | Pourquoi |
|---|---|---|
| Besoin évolutif, utilisateur disponible, livraisons fréquentes possibles | **Scrum** (sprints 1-2 semaines) | Feedback rapide, réduit le risque de produit inadapté |
| Flux continu de demandes (support, maintenance, petite équipe) | **Kanban** | Pas de cadence artificielle, limite du WIP |
| Exigences stables, contractualisées, validation formelle (secteur public, réglementé) | **Cycle en V** | Traçabilité exigence ↔ test, recette formelle |
| Cadre contractuel fixe mais besoin à affiner | **Hybride** : cadrage et architecture en V, réalisation en itérations | Combine engagement et adaptation |
| Développeur solo / projet personnel | **Kanban léger** + jalons | Le formalisme Scrum n'apporte rien seul |
| Recherche d'efficacité, élimination du gaspillage | **Lean** (principes) | Limiter le travail en cours, livrer petit |
| Gouvernance multi-acteurs | Principes **PRINCE2** : justification continue, gestion par exception, rôles définis | Utile pour les comités de pilotage |

### Estimation

- **Décomposer** en tâches de 0,5 à 3 jours ; ce qui dépasse 5 jours est mal compris.
- **Trois points** : E = (O + 4P + Pe) / 6. Communiquer la fourchette, pas seulement E.
- **Points de story** + vélocité observée après 2-3 sprints ; ne pas convertir des points en heures promises.
- Ajouter explicitement : tests, revue, documentation, déploiement, intégration — souvent oubliés (ils représentent fréquemment 30 à 50 % de la charge).
- Pour Claude : ne jamais annoncer une estimation en jours de calendrier comme un engagement ; l'exprimer comme une hypothèse dépendant de l'équipe.

### Priorisation

- **MoSCoW** (Must/Should/Could/Won't) pour le périmètre d'une version.
- **Valeur / effort** (matrice 2×2) pour ordonner le backlog.
- **Risque d'abord** : traiter tôt les éléments techniquement incertains (spike) pour réduire l'incertitude.

## Procédures

### P1 — Cadrage d'un projet (phase 0)

1. Reformuler le besoin en une phrase : « Permettre à [qui] de [faire quoi] afin de [bénéfice] ».
2. Identifier la catégorie (desktop, web, mobile, SaaS, API, cloud, IA, SI) et le niveau de maturité (POC, MVP, Production, Enterprise).
3. Lister les parties prenantes et leur rôle (décideur, utilisateur, exploitant, conformité).
4. Établir le périmètre : Inclus / Exclu / Plus tard.
5. Définir 2 à 5 objectifs SMART. Exemple : « Réduire de 50 % le temps de saisie d'un inventaire d'ici la v1.0, mesuré sur 10 inventaires réels ».
6. Lister contraintes (budget, délai, techno imposée, réglementation) et hypothèses.
7. Identifier les 5 premiers risques.
8. Produire la **note de cadrage** ([template](../assets/templates/project-charter.md)).

### P2 — Construire le backlog

1. Découper par **parcours utilisateur** (verticalement : UI + logique + données), pas par couche technique.
2. Rédiger les user stories avec critères d'acceptation (voir [02](02-requirements-engineering.md)).
3. Prioriser (MoSCoW + valeur/effort).
4. Définir le **MVP** : le plus petit ensemble de Must qui délivre l'objectif principal.
5. Organiser en jalons : J1 socle technique, J2 parcours critique de bout en bout, J3 compléments, J4 durcissement et recette.

### P3 — Gestion des risques projet

| Champ | Contenu |
|---|---|
| ID | R-001 |
| Description | « Si [cause], alors [événement], entraînant [conséquence] » |
| Probabilité | 1 (rare) à 5 (quasi certain) |
| Impact | 1 (négligeable) à 5 (critique) |
| Criticité | P × I ; ≥ 15 = traitement immédiat, 8-14 = plan d'action, ≤ 7 = surveillance |
| Stratégie | Éviter / Réduire / Transférer / Accepter |
| Action, propriétaire, échéance | Concrète et datée |

Registre : [risk-register.md](../assets/templates/risk-register.md). Risques typiques : dépendance à une API tierce, compétence manquante, données de migration de mauvaise qualité, exigences réglementaires découvertes tard, périmètre mouvant.

### P4 — Suivi d'avancement

- Mesurer le **fait et vérifié** (Definition of Done atteinte), pas le « presque fini ».
- Indicateurs simples : stories terminées / prévues, burndown, défauts ouverts par sévérité, risques critiques ouverts.
- Signaler tôt les dérives avec options : réduire le périmètre, décaler, ajouter des ressources (rarement efficace à court terme).

### P5 — Gestion du changement

Toute nouvelle demande : (1) la reformuler, (2) estimer l'impact sur délai, coût, risques, architecture, (3) proposer : intégrer en remplaçant autre chose, reporter, refuser, (4) tracer la décision.

### Definition of Done (par défaut, à adapter)

- Code revu, conforme aux conventions.
- Tests automatisés écrits et passants pour la fonctionnalité.
- Critères d'acceptation vérifiés.
- Aucun secret, aucune vulnérabilité critique connue introduite.
- Documentation mise à jour si comportement visible changé.
- Déployable sur l'environnement de test.

## Outils

Jira, GitHub Projects/Issues, GitLab Issues/Boards, Azure Boards, Linear, Trello (petits projets). Diagrammes de Gantt : Mermaid `gantt`, MS Project, GanttProject. Le choix d'outil est secondaire : utiliser celui que l'équipe pratique déjà.

## Livrables

| Livrable | POC | MVP | Production | Enterprise |
|---|---|---|---|---|
| Note de cadrage | courte (½ page) | oui | oui | oui + validation sponsor |
| Étude de faisabilité | implicite | courte | oui | formelle |
| Cahier des charges | — | allégé | oui | complet, versionné |
| Backlog + user stories | liste | oui | oui | oui + traçabilité |
| Roadmap / planning | — | jalons | oui | oui + dépendances |
| Registre des risques | 3-5 risques | oui | oui | revu à chaque comité |
| Plan de livraison | — | court | oui | oui + gestion du changement |

## Critères de qualité

- Le périmètre distingue explicitement inclus / exclus / plus tard.
- Chaque objectif est mesurable.
- Chaque estimation est une fourchette avec hypothèses.
- Chaque risque a une stratégie, un propriétaire et une échéance.
- Le MVP délivre l'objectif principal de bout en bout.
- Le planning inclut tests, revue, documentation et déploiement.

## Erreurs à éviter

- Planifier par couches techniques (« tout le backend, puis tout le frontend ») : l'intégration arrive trop tard.
- Estimer sans décomposer, ou donner une date unique sans fourchette.
- Imposer Scrum à un développeur solo ou un cycle en V à une startup en exploration.
- Accepter des changements de périmètre sans en mesurer l'impact.
- Registre des risques rédigé une fois puis jamais relu.
- Confondre « développé » et « terminé » (non testé, non déployé).
- Multiplier les documents de gestion pour un projet personnel.

## Références utiles

- Scrum Guide (scrumguides.org) — version officielle à jour.
- Kanban Guide (kanban.university / prokanban.org).
- ISO 21502 (gestion de projet) et principes PRINCE2 (AXELOS / PeopleCert).
- Modules liés : [02 Exigences](02-requirements-engineering.md), [09 Tests](09-testing-and-quality.md), [14 Maintenance](14-maintenance-and-evolution.md).
- Checklist : [project-readiness](checklists/project-readiness.md).
