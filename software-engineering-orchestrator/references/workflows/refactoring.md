# Workflow — Refactoring et refonte

> Améliorer la structure **sans changer le comportement observable** (refactoring), ou remplacer progressivement une partie du système (refonte). Toujours sous protection de tests et par petites étapes.

## Déclencheurs

« nettoyer », « restructurer », « dette technique », « c'est illisible », « refondre », « migrer vers… ».

## Étape 1 — Justifier

- Quel problème concret ? (ralentit les évolutions, cause des bugs, empêche les tests, performance).
- Quel bénéfice attendu, mesurable si possible ?
- Quel coût et quel risque ?
- Refactoring demandé explicitement ? Sinon, le proposer, ne pas l'imposer.

Refuser de « réécrire pour réécrire ». Une réécriture complète exige une analyse coût/risque et l'accord de l'utilisateur ; préférer l'étranglement progressif (strangler fig).

## Étape 2 — Protéger

1. Lancer la suite de tests existante (baseline).
2. Si la zone n'est pas couverte : écrire des **tests de caractérisation** qui figent le comportement actuel (y compris ses bizarreries — les corriger est un changement fonctionnel séparé).
3. Identifier les consommateurs externes (API, formats de fichiers) dont le contrat doit rester stable.

## Étape 3 — Refactorer par petites étapes

Catalogue de transformations sûres : renommer, extraire une fonction/classe, déplacer, introduire un paramètre objet, remplacer une condition par du polymorphisme (si les variantes se multiplient), supprimer du code mort, isoler les effets de bord derrière une interface, remplacer un nombre magique par une constante.

Après **chaque** étape : tests verts. Un commit par étape logique. Ne jamais mélanger refactoring et changement de comportement dans un même commit.

## Étape 4 — Refonte progressive (strangler fig)

1. Placer une façade/un routage devant l'ancien composant.
2. Implémenter la nouvelle version pour une fonctionnalité.
3. Rediriger cette fonctionnalité ; comparer (exécution en parallèle, comparaison des résultats si possible).
4. Répéter ; supprimer l'ancien code quand plus rien ne l'utilise.
5. Données : migration expand/contract ([04](../04-database-engineering.md)).

## Étape 5 — Vérifier

- Tests, linter, typage, build verts.
- Comportement identique (tests de caractérisation inchangés).
- Mesures avant/après si l'objectif était la performance ou la complexité.
- Revue du diff ([checklists/code-review.md](../checklists/code-review.md)).

## Étape 6 — Rendre compte

Ce qui a changé structurellement, pourquoi, preuves de non-régression, dette restante. Mettre à jour la documentation d'architecture et les ADR si la structure a changé.

## Erreurs à éviter

- Refactoring sans tests.
- Big bang : des semaines sans état livrable.
- Changer l'architecture d'un projet existant sans accord.
- Profiter du refactoring pour « corriger » des comportements sans le signaler.
- Introduire des abstractions sans besoin (YAGNI).
