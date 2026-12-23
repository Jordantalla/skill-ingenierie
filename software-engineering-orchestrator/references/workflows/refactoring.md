# Workflow — Refactoring et refonte

> Améliorer la structure **sans changer le comportement observable**.

## Livrable minimal (obligatoire)

- [ ] problème concret qui justifie le changement, bénéfice attendu ;
- [ ] comportement protégé par des tests **avant** de modifier ;
- [ ] petites étapes, tests verts entre chacune ;
- [ ] absence de changement observable vérifiée, commandes et résultats réels.

## Déclencheurs

« Nettoyer », « restructurer », « dette technique », « refondre », « migrer vers… ».

## Étapes

1. **Justifier.** Non demandé : le proposer, ne pas l'imposer. Réécriture complète : analyse coût/risque et accord explicite.
2. **Protéger** ([09](../09-testing-and-quality.md)) : baseline, puis tests de caractérisation qui figent aussi les bizarreries ; les corriger est un autre changement. Lister les contrats externes à préserver.
3. **Transformer** ([05](../05-clean-code-and-development.md)) : une étape logique à la fois, jamais mêlée à un changement fonctionnel.
4. **Refonte** : étranglement progressif. Façade devant l'ancien, bascule fonctionnalité par fonctionnalité avec comparaison, suppression de l'ancien quand il n'est plus utilisé. Données en expand/contract ([04](../04-database-engineering.md)).
5. **Rendre compte** : changements de structure, preuves, dette restante ([14](../14-maintenance-and-evolution.md)) ; mesures avant/après si l'objectif était la performance. ADR et docs d'architecture mis à jour.
