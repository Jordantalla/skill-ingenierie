# 01 — Gestion de projet

## Objectif

Cadrer, planifier et piloter jusqu'à la livraison. Exigences détaillées : [02](02-requirements-engineering.md).

## Règles

- **Méthode selon le contexte** : itérations courtes si le besoin évolue ; Kanban léger pour un solo ou un flux de demandes ; cycle en V si le contrat ou la réglementation exigent une recette formelle. Ne pas imposer Scrum à un développeur seul.
- **Périmètre** en trois listes : inclus, exclu, plus tard. Objectifs mesurables.
- **Découpage** par parcours utilisateur (UI + logique + données), jamais « tout le backend, puis tout le frontend ». MVP = le plus petit ensemble de Must qui délivre l'objectif de bout en bout.
- **Jalons** : socle → parcours critique complet → compléments → durcissement et recette.
- **Estimation** : tâches de 0,5 à 3 jours (au-delà de 5, redécouper) ; toujours une fourchette avec hypothèses, incluant tests, revue, documentation et déploiement. Jamais présentée comme un engagement.
- **Risques** : « Si [cause], alors [événement], entraînant [conséquence] » ; probabilité × impact de 1 à 5 ; ≥ 15 traitement immédiat, 8 à 14 plan d'action, ≤ 7 surveillance ; un propriétaire et une échéance. Traiter tôt les incertitudes techniques.
- **Changement de périmètre** : estimer l'impact, puis remplacer, reporter ou refuser ; tracer la décision.
- **Avancement** = ce qui atteint la définition de fini, pas le « presque terminé ».

**Définition de fini par défaut** : critères d'acceptation vérifiés, tests passants, code revu, ni secret ni vulnérabilité critique connue, documentation à jour, déployable en test.

## Livrables

| | POC | MVP | Production | Enterprise |
|---|---|---|---|---|
| [Cadrage](../assets/templates/project-charter.md) | ½ page | oui | oui | validé par le sponsor |
| Backlog | liste | user stories | oui | + traçabilité |
| [Risques](../assets/templates/risk-register.md) | 3-5 | oui | oui | revus à chaque comité |
| Planning | — | jalons | oui | + dépendances |

Contrôle : [project-readiness](checklists/project-readiness.md).
