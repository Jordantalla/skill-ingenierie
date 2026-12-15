# Workflow — Préparation à la mise en production

> Évaluer, preuves à l'appui, si une application peut être mise en production, puis préparer un déploiement sûr et réversible. **Aucune mise en production n'est effectuée sans validation humaine explicite.**

## Déclencheurs

« Est-ce prêt pour la prod ? », « on déploie », « mise en production », « go-live ».

## Étape 1 — Établir le contexte

Niveau de maturité visé, criticité, utilisateurs et volumétrie attendus, données traitées, hébergement cible, obligations (SLA, conformité), équipe d'exploitation.

## Étape 2 — Évaluer la préparation

Passer en revue chaque domaine et attribuer un statut (Conforme / Non conforme / Partiellement conforme / Non vérifié / Non applicable) avec preuve :

| Domaine | Contrôles clés | Référence |
|---|---|---|
| Fonctionnel | Critères d'acceptation des Must vérifiés, recette effectuée | [09](../09-testing-and-quality.md) |
| Tests | Suite automatisée verte en CI, parcours critiques E2E, tests d'autorisation | [testing-review](../checklists/testing-review.md) |
| Sécurité | Modèle de menace à jour, aucun critique/haute ouverte non acceptée, secrets hors dépôt, dépendances auditées, configuration durcie | [security-review](../checklists/security-review.md) |
| Données | Migrations testées, sauvegardes automatiques, **restauration testée**, RPO/RTO définis | [database-review](../checklists/database-review.md) |
| Performance | ENF mesurées (test de charge si trafic significatif) | [11](../11-performance-and-reliability.md) |
| Observabilité | Logs structurés, métriques, alertes avec runbooks, health checks | [10](../10-devops-and-cloud.md) |
| Déploiement | Automatisé, reproductible, rollback défini et testé | [deployment-review](../checklists/deployment-review.md) |
| Conformité | Données personnelles : registre, mentions, durées de conservation, DPA sous-traitants | [08](../08-compliance-and-privacy.md) |
| Accessibilité | Niveau cible vérifié sur les parcours principaux | [accessibility](../standards/accessibility.md) |
| Documentation | Installation, configuration, exploitation, runbooks | [13](../13-technical-documentation.md) |
| Organisation | Astreinte/contact, procédure d'incident, communication | — |

## Étape 3 — Décider

- **Go** : aucun Non conforme bloquant ; les Non vérifié sont listés et acceptés explicitement.
- **Go avec réserves** : risques résiduels acceptés par un responsable identifié, plan de correction daté.
- **No-go** : contrôle bloquant non satisfait (exemples : pas de sauvegarde restaurable, faille critique ouverte, secrets exposés, aucune possibilité de rollback, autorisation défaillante).

La décision appartient à l'utilisateur ; Claude présente les faits et sa recommandation.

## Étape 4 — Préparer le déploiement

Remplir le [plan de déploiement](../../assets/templates/deployment-plan.md) : version et artefact, pré-requis, sauvegarde préalable, étapes, migrations, vérifications post-déploiement (smoke tests, métriques), **critères de rollback** et procédure, fenêtre, communication, responsables.

## Étape 5 — Déployer (avec autorisation)

Exécuter le plan uniquement après validation explicite ; journaliser chaque étape ; vérifier ; surveiller pendant la période d'observation définie ; déclencher le rollback si un critère est atteint.

## Étape 6 — Après

Retour d'expérience, mise à jour du CHANGELOG et de la documentation, clôture des réserves.

## Formulations

- Correct : « Prêt pour une mise en production sous réserve de R1 (restauration non testée) et R2 (pas de test de charge) ; je recommande de traiter R1 avant le go. »
- Interdit : « L'application est prête pour la production » sans évaluation documentée.
