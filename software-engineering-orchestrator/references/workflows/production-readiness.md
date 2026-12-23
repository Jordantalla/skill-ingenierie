# Workflow — Préparation à la mise en production

> **Aucune mise en production sans accord explicite.** Claude présente les faits et recommande ; l'utilisateur décide.

## Livrable minimal (obligatoire)

- [ ] les **11 domaines** ci-dessous, chacun avec un statut du skill et sa preuve ;
- [ ] liste des éléments `Non vérifié` ;
- [ ] recommandation **Go / Go avec réserves / No-go** justifiée ;
- [ ] aucune action de déploiement.

## Déclencheurs

« Est-ce prêt pour la prod ? », « on déploie », « go-live ».

## Domaines à évaluer

| Domaine | À prouver | Référence |
|---|---|---|
| Fonctionnel | critères des Must vérifiés, recette | [09](../09-testing-and-quality.md) |
| Tests | CI verte, parcours critiques, autorisation | [testing-review](../checklists/testing-review.md) |
| Sécurité | menaces à jour, aucune critique/haute non acceptée, secrets, dépendances | [security-review](../checklists/security-review.md) |
| Données | migrations testées, sauvegarde automatique, **restauration testée**, RPO/RTO | [database-review](../checklists/database-review.md) |
| Performance | ENF mesurées | [11](../11-performance-and-reliability.md) |
| Observabilité | logs, métriques, alertes avec runbook, health checks | [10](../10-devops-and-cloud.md) |
| Déploiement | automatisé, rollback testé | [deployment-review](../checklists/deployment-review.md) |
| Conformité | registre, durées, DPA des sous-traitants | [08](../08-compliance-and-privacy.md) |
| Accessibilité | niveau cible vérifié | [accessibility](../standards/accessibility.md) |
| Documentation | installation, exploitation, runbooks | [13](../13-technical-documentation.md) |
| Organisation | contact d'astreinte, procédure d'incident | — |

## Décision

- **Go** : aucun `Non conforme` bloquant ; `Non vérifié` listés et acceptés explicitement.
- **Go avec réserves** : risques acceptés par une personne identifiée, correction datée.
- **No-go** : pas de sauvegarde restaurable, faille critique ouverte, secret exposé, pas de rollback ou autorisation défaillante.

## Déployer, après accord

Remplir le [plan de déploiement](../../assets/templates/deployment-plan.md) avec des critères de rollback fixés à l'avance ; sauvegarder ; exécuter et journaliser chaque étape ; smoke tests ; observer ; revenir en arrière si un critère est atteint.
