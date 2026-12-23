# Workflow — Correction d'anomalie

## Livrable minimal (obligatoire)

- [ ] bug reproduit par un **test automatisé qui échoue** avant la correction (une reproduction manuelle ne suffit pas) ;
- [ ] **cause racine** énoncée, correction à cet endroit ;
- [ ] test passant, **conservé** comme non-régression ; suite complète relancée ;
- [ ] occurrences similaires cherchées, signalées si hors périmètre ;
- [ ] commandes exécutées et résultats réels.

Élément impossible (pas de framework de test, environnement absent) : le dire et donner la commande à lancer.

## Déclencheurs

« Bug », « erreur », stack trace, « ça marchait avant », tests en échec.

## Étapes

1. **Qualifier** : attendu et obtenu, environnement, fréquence, dernière version correcte. Données corrompues ou faille : confinement d'abord. Information manquante : la demander, ne pas deviner.
2. **Reproduire** ([09](../09-testing-and-quality.md)). Non reproductible : le dire, instrumenter, classer les hypothèses.
3. **Diagnostiquer** : remonter du symptôme (`None` inattendu) à la cause (qui renvoie `None`, et pourquoi).
4. **Corriger** au minimum ([05](../05-clean-code-and-development.md)). Ne pas masquer : ni exception avalée, ni garde ajoutée sans comprendre. Refactoring séparé.
5. **Vérifier** puis rendre compte : cause, correction, test, vérifications annexes. CHANGELOG si le projet en a un.

## Cas particuliers

- **Test en échec** : dire si c'est le code ou le test qui a tort. Ne jamais supprimer, désactiver ou affaiblir un test sans justification acceptée par l'utilisateur.
- **Données à réparer** : script distinct, testé, sauvegarde préalable et **accord explicite** avant la production.
- **Version en fin de support** : séparer le dépannage immédiat du plan de montée par étapes ([14](../14-maintenance-and-evolution.md)).
- **Faille de sécurité** : évaluer l'exposition passée et l'obligation de notification ([07](../07-cybersecurity-engineering.md), [08](../08-compliance-and-privacy.md)).
