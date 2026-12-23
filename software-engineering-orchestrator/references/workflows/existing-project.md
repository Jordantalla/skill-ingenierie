# Workflow — Évolution d'un projet existant

> L'existant et ses conventions sont des contraintes, même si d'autres choix seraient préférables.

## Livrable minimal (obligatoire)

- [ ] dépôt inspecté et **tests existants lancés** (baseline), ou `Non vérifié` avec la raison et la commande à lancer ;
- [ ] **tests de caractérisation** autour du code touché non couvert ;
- [ ] tests de la fonctionnalité : nominal, limites, erreurs, autorisation ;
- [ ] diff focalisé, dans le style du projet ;
- [ ] projet mal documenté : carte du projet partagée et minimum documentaire **proposé** ;
- [ ] commandes exécutées et résultats réels.

## Déclencheurs

Dépôt fourni + « ajoute », « modifie », « intègre », « documente ».

## Étapes

1. **Inspecter** [Claude Code] : SKILL.md §6. Préserver les modifications non commitées de l'utilisateur. Projet cassé ou incomplet : établir ce qui compile et passe, le dire, convenir des priorités.
2. **Analyser l'impact** ([14](../14-maintenance-and-evolution.md)) : appelants, données existantes, API publiques, intégrations. Demande contraire à l'architecture : l'expliquer et proposer des options.
3. **Planifier** brièvement. Demander validation si le changement touche l'architecture, une migration, la sécurité, ou supprime un comportement.
4. **Implémenter** ([05](../05-clean-code-and-development.md)). Pas de refactoring opportuniste : le proposer à part. Migration : versionnée, compatible N-1 ([04](../04-database-engineering.md)). API : [api-design](../standards/api-design.md).
5. **Vérifier** : tests, linter, typage, build comparés à la baseline ([09](../09-testing-and-quality.md)) ; contrôle visuel si interface ; [code-review](../checklists/code-review.md) sur le diff.
6. **Livrer** : README, doc d'API et CHANGELOG si le comportement visible change ([13](../13-technical-documentation.md)). Ne documenter que ce qui existe dans le code. Pas de commit sans demande.
