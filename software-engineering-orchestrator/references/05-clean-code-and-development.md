# 05 — Développement

## Objectif

Code correct, lisible et sûr, dans les conventions du projet. Standards : [coding-standards](standards/coding-standards.md), [secure-development](standards/secure-development.md).

## Règles

- **Lire avant d'écrire** : fichiers concernés, voisins, tests, `git status`.
- **Vérifier qu'une API existe** dans la version installée (code source ou documentation officielle). Méthode inconnue demandée par l'utilisateur : le signaler et proposer l'API réelle.
- **Test du comportement** avec chaque changement, cas d'erreur compris. Ne jamais modifier un test pour qu'il passe.
- **Un pattern ou une abstraction** seulement s'il résout un problème présent.
- **Erreurs** : classer (validation, métier, authentification, autorisation, infrastructure, interne), traiter là où l'on peut décider, ne rien avaler, ne rien divulguer.
- **Pas de contrôle désactivé** (lint, typage, TLS) pour faire passer un build sans justification.
- **Opérations sur les fichiers de l'utilisateur** (renommer, écraser, supprimer) : mode simulation, gestion des collisions, confirmation.
- Exécuter tests, linter, typage et build ; **lire les sorties** ; rapporter les résultats réels.

## Revue de code

Priorité : correction et sécurité, régressions, conception, lisibilité ; le style revient au linter. Chaque remarque : localisation, problème, conséquence, proposition, classée **Bloquant**, **Important** ou **Suggestion**. Support : [code-review](checklists/code-review.md).

## Ajouter une dépendance

1. **Nom exact et éditeur** : faute de frappe probable (`reqeusts`) ou paquet inconnu → ne pas installer, demander confirmation.
2. La bibliothèque standard ou une dépendance présente suffit-elle ?
3. Maintenance, licence, vulnérabilités connues, poids et transitives, compatibilité.
4. Épingler dans le lockfile. Outil **global ou système** : accord préalable (SKILL.md §7).

## Livrables

Code et tests, compte rendu (fichiers, commandes, résultats, limites). Liés : [09](09-testing-and-quality.md), [14](14-maintenance-and-evolution.md).
