# Workflow — Correction d'anomalie

> Corriger la **cause racine**, prouver la correction par un test, vérifier l'absence d'effet de bord.

## Déclencheurs

« bug », « erreur », « ça plante », stack trace, « ça marchait avant », comportement inattendu.

## Étape 1 — Qualifier

- Symptôme exact, résultat attendu vs obtenu.
- Environnement : version, OS, navigateur, données, configuration.
- Fréquence : systématique, intermittent, sous charge.
- Depuis quand : dernière version fonctionnelle connue (permet `git bisect`).
- Sévérité et impact (données corrompues ? faille de sécurité ? → priorité et éventuel confinement).

Si l'information manque, demander les éléments précis (message d'erreur complet, étapes, logs) plutôt que deviner.

## Étape 2 — Reproduire

1. Reproduire localement avec les mêmes conditions.
2. Écrire un **test automatisé qui échoue** et démontre le bug (unitaire si possible, sinon intégration).
3. Si non reproductible : instrumenter (logs ciblés), analyser les logs disponibles, formuler des hypothèses classées par probabilité ; le dire explicitement.

## Étape 3 — Diagnostiquer la cause racine

- Lire la stack trace de bas en haut jusqu'au code du projet.
- Tracer les données réelles (valeurs, types, encodage, fuseau horaire, null).
- Techniques : bisection Git, réduction du cas, débogueur, comparaison avec un cas qui fonctionne.
- Se demander **pourquoi** jusqu'à la cause (« 5 pourquoi ») : le symptôme (`NoneType has no attribute`) n'est pas la cause (le service renvoie `None` quand l'article est archivé).
- Causes fréquentes : cas limite non géré, concurrence, état partagé, cache périmé, différence d'environnement, dépendance mise à jour, données invalides en base, fuseau/encodage, hypothèse implicite.

## Étape 4 — Corriger

- Corriger à l'endroit de la cause, pas masquer le symptôme (pas de `try/except` qui avale l'erreur, pas de `if x is None: return` sans comprendre pourquoi `x` est `None`).
- Correction minimale ; le refactoring éventuel est séparé.
- Si des données ont été corrompues : script de correction des données distinct, testé, avec sauvegarde préalable et **validation humaine** avant exécution en production.

## Étape 5 — Vérifier

1. Le test de l'étape 2 passe.
2. La suite complète passe (pas de régression).
3. Rechercher les **occurrences similaires** du même défaut ailleurs dans le code.
4. Vérifier les effets de bord sur les appelants.

## Étape 6 — Documenter

- Message de commit / PR : symptôme, cause racine, correction, test ajouté.
- CHANGELOG (section Fixed ; Security si faille).
- Si faille de sécurité : suivre aussi [07](../07-cybersecurity-engineering.md) P3 (évaluer l'exposition des données, obligations de notification).

## Compte rendu type

> **Cause** : `calcul_remise()` utilisait un `float` ; 0,1 + 0,2 ≠ 0,3 provoquait un arrondi erroné au centime.
> **Correction** : passage à `Decimal` avec arrondi `ROUND_HALF_UP` (`pricing/remise.py`).
> **Tests** : `test_remise_arrondi_centime` ajouté (échouait avant, passe après). `pytest` : 128 réussis, 0 échec.
> **Vérifié aussi** : 2 autres calculs en `float` trouvés dans `facture.py` — signalés, non modifiés (hors périmètre, à valider).
